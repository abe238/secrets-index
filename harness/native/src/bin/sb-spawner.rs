//! sb-spawner: one long-lived helper per entrant. It runs INSIDE that entrant's boundary (macOS: started once
//! under sandbox-exec with the entrant's profile, so every child inherits the sandbox at no per-sample cost;
//! Linux: started as root, drops to the entrant's own uid with --uid/--gid before reading any request).
//!
//! It is deliberately dumb: it never sees expected values. It spawns what the coordinator asks, times
//! spawn-to-reap with the monotonic clock, and returns raw exit status, nanoseconds, stdout and stderr.
//! All judging happens in the coordinator, outside the boundary.
//!
//! Requests and replies use the framed format in lib.rs over this process's stdin/stdout.
//!   request  = [kind, deadline_ms, copies, cwd, argc, argv..., envc, env(K=V)..., stdin_bytes]
//!   kind run      -> [ "ok", total_ns, copies, then per copy: status, code, ns, stdout, stderr,
//!                      stdout_truncated, stderr_truncated, pipes_held ]
//!   kind detach   -> [ "ok", pid ]   (daemon start: own process group, stdio /dev/null, killed at quit)
//!   kind selfloop -> [ "ok", "ns,ns,..." ]  copies = iterations; the native spawn loop (no IPC per sample)
//!   kind quit     -> [ "ok" ] then exit after stopping detached daemons
//! status: exit | signal | timeout | spawnfail.  pipes_held = 1 when the child was reaped but a descendant
//! still held its stdout/stderr open (output after that point is not captured; the sample is still timed
//! to the reap of the direct child).
//!
//! Timing: t0 is taken immediately before spawn (Command objects are built before t0); t_end is the first
//! observation that the child has been reaped (try_wait) after its pipes reached EOF. While pipes are open
//! the loop polls with a 1 ms tick; once both pipes are at EOF it spins on try_wait (yield, then 20 us sleeps).

use sbnative::{read_msg, write_msg};
use std::ffi::OsStr;
use std::io::{ErrorKind, Read, Write};
use std::os::fd::AsRawFd;
use std::os::unix::ffi::OsStrExt;
use std::os::unix::process::{CommandExt, ExitStatusExt};
use std::process::{Child, ChildStderr, ChildStdout, Command, ExitStatus, Stdio};
use std::time::{Duration, Instant};

#[repr(C)]
struct PollFd {
    fd: i32,
    events: i16,
    revents: i16,
}
#[cfg(target_os = "macos")]
type NfdsT = u32;
#[cfg(target_os = "linux")]
type NfdsT = u64;
#[cfg(target_os = "macos")]
const O_NONBLOCK: i32 = 0x0004;
#[cfg(target_os = "linux")]
const O_NONBLOCK: i32 = 0x0800;
const F_GETFL: i32 = 3;
const F_SETFL: i32 = 4;
const POLLIN: i16 = 0x0001;
const SIGKILL: i32 = 9;
const SIGTERM: i32 = 15;
const CAP: usize = 1 << 20;

extern "C" {
    fn poll(fds: *mut PollFd, n: NfdsT, timeout: i32) -> i32;
    fn kill(pid: i32, sig: i32) -> i32;
    fn fcntl(fd: i32, cmd: i32, ...) -> i32;
}
#[cfg(target_os = "linux")]
extern "C" {
    fn setgroups(n: usize, list: *const u32) -> i32;
    fn setgid(g: u32) -> i32;
    fn setuid(u: u32) -> i32;
    fn getuid() -> u32;
    fn getgid() -> u32;
    fn prctl(option: i32, ...) -> i32;
}

fn set_nonblocking(fd: i32) {
    unsafe {
        let fl = fcntl(fd, F_GETFL);
        fcntl(fd, F_SETFL, fl | O_NONBLOCK);
    }
}

/// Reads whatever is available. Returns true at EOF (or on a read error, which ends the stream).
fn drain<R: Read>(r: &mut R, buf: &mut Vec<u8>, trunc: &mut bool) -> bool {
    let mut tmp = [0u8; 65536];
    loop {
        match r.read(&mut tmp) {
            Ok(0) => return true,
            Ok(n) => {
                let room = CAP.saturating_sub(buf.len());
                if n > room {
                    *trunc = true;
                    buf.extend_from_slice(&tmp[..room]);
                } else {
                    buf.extend_from_slice(&tmp[..n]);
                }
            }
            Err(e) if e.kind() == ErrorKind::WouldBlock => return false,
            Err(e) if e.kind() == ErrorKind::Interrupted => continue,
            Err(_) => return true,
        }
    }
}

struct Run {
    child: Option<Child>,
    out: Option<ChildStdout>,
    err: Option<ChildStderr>,
    obuf: Vec<u8>,
    ebuf: Vec<u8>,
    otr: bool,
    etr: bool,
    status: Option<ExitStatus>,
    t_start: Instant,
    t_end: Option<Instant>,
    timed_out: bool,
    held: bool,
    spawnfail: bool,
}

impl Run {
    fn done(&self) -> bool {
        (self.spawnfail || self.status.is_some() || self.timed_out) && self.out.is_none() && self.err.is_none()
    }
}

fn build_cmd(argv: &[Vec<u8>], env: &[Vec<u8>], cwd: &[u8]) -> Command {
    let mut c = Command::new(OsStr::from_bytes(&argv[0]));
    c.args(argv[1..].iter().map(|a| OsStr::from_bytes(a)));
    c.env_clear();
    for kv in env {
        if let Some(p) = kv.iter().position(|&b| b == b'=') {
            c.env(OsStr::from_bytes(&kv[..p]), OsStr::from_bytes(&kv[p + 1..]));
        }
    }
    if !cwd.is_empty() {
        c.current_dir(OsStr::from_bytes(cwd));
    }
    c.process_group(0);
    c
}

fn kill_group(child: &mut Child) {
    let pid = child.id() as i32;
    unsafe {
        kill(-pid, SIGKILL);
        kill(pid, SIGKILL);
    }
    let _ = child.wait();
}

fn run(argv: &[Vec<u8>], env: &[Vec<u8>], cwd: &[u8], stdin: &[u8], deadline_ms: u64, copies: usize) -> (u128, Vec<Run>) {
    let mut cmds: Vec<Command> = (0..copies)
        .map(|_| {
            let mut c = build_cmd(argv, env, cwd);
            c.stdin(if stdin.is_empty() { Stdio::null() } else { Stdio::piped() })
                .stdout(Stdio::piped())
                .stderr(Stdio::piped());
            c
        })
        .collect();
    let t0 = Instant::now();
    let dl = t0 + Duration::from_millis(deadline_ms);
    let mut rs: Vec<Run> = Vec::with_capacity(copies);
    for c in cmds.iter_mut() {
        let ts = Instant::now();
        match c.spawn() {
            Ok(mut ch) => {
                let out = ch.stdout.take();
                let err = ch.stderr.take();
                if let Some(o) = &out {
                    set_nonblocking(o.as_raw_fd());
                }
                if let Some(e) = &err {
                    set_nonblocking(e.as_raw_fd());
                }
                if let Some(mut sin) = ch.stdin.take() {
                    let data = stdin.to_vec();
                    std::thread::spawn(move || {
                        let _ = sin.write_all(&data);
                    });
                }
                rs.push(Run { child: Some(ch), out, err, obuf: Vec::new(), ebuf: Vec::new(), otr: false, etr: false,
                              status: None, t_start: ts, t_end: None, timed_out: false, held: false, spawnfail: false });
            }
            Err(e) => {
                rs.push(Run { child: None, out: None, err: None, obuf: Vec::new(), ebuf: format!("spawn failed: {e}").into_bytes(),
                              otr: false, etr: false, status: None, t_start: ts, t_end: Some(Instant::now()), timed_out: false,
                              held: false, spawnfail: true });
            }
        }
    }
    let mut spins: u32 = 0;
    loop {
        // 1. reap
        for r in rs.iter_mut() {
            if r.status.is_none() && !r.timed_out {
                if let Some(ch) = r.child.as_mut() {
                    if let Ok(Some(st)) = ch.try_wait() {
                        r.t_end = Some(Instant::now());
                        r.status = Some(st);
                    }
                }
            }
            // a reaped child whose pipes are still open: drain once; anything still open is held by a descendant
            if r.status.is_some() {
                if let Some(o) = r.out.as_mut() {
                    if !drain(o, &mut r.obuf, &mut r.otr) {
                        r.held = true;
                    }
                    r.out = None;
                }
                if let Some(e) = r.err.as_mut() {
                    if !drain(e, &mut r.ebuf, &mut r.etr) {
                        r.held = true;
                    }
                    r.err = None;
                }
            }
        }
        if rs.iter().all(|r| r.done()) {
            break;
        }
        let now = Instant::now();
        if now >= dl {
            for r in rs.iter_mut() {
                if r.status.is_none() && !r.spawnfail {
                    if let Some(ch) = r.child.as_mut() {
                        kill_group(ch);
                    }
                    r.timed_out = true;
                    r.t_end = Some(now);
                }
                if let Some(o) = r.out.as_mut() {
                    drain(o, &mut r.obuf, &mut r.otr);
                }
                if let Some(e) = r.err.as_mut() {
                    drain(e, &mut r.ebuf, &mut r.etr);
                }
                r.out = None;
                r.err = None;
            }
            break;
        }
        // 2. wait for output, EOF, or the next tick
        let mut fds: Vec<PollFd> = Vec::new();
        for r in rs.iter() {
            if let Some(o) = &r.out {
                fds.push(PollFd { fd: o.as_raw_fd(), events: POLLIN, revents: 0 });
            }
            if let Some(e) = &r.err {
                fds.push(PollFd { fd: e.as_raw_fd(), events: POLLIN, revents: 0 });
            }
        }
        if fds.is_empty() {
            // pipes closed, child not yet reaped: spin briefly, then short sleeps
            spins += 1;
            if spins < 200 {
                std::thread::yield_now();
            } else {
                std::thread::sleep(Duration::from_micros(20));
            }
            continue;
        }
        unsafe {
            poll(fds.as_mut_ptr(), fds.len() as NfdsT, 1);
        }
        for r in rs.iter_mut() {
            if let Some(o) = r.out.as_mut() {
                if drain(o, &mut r.obuf, &mut r.otr) {
                    r.out = None;
                }
            }
            if let Some(e) = r.err.as_mut() {
                if drain(e, &mut r.ebuf, &mut r.etr) {
                    r.err = None;
                }
            }
        }
    }
    let t_last = rs.iter().filter_map(|r| r.t_end).max().unwrap_or(t0);
    (t_last.duration_since(t0).as_nanos(), rs)
}

fn num(f: &[u8]) -> u64 {
    std::str::from_utf8(f).ok().and_then(|s| s.parse().ok()).unwrap_or(0)
}

fn reply_run(total: u128, rs: &[Run]) -> Vec<Vec<u8>> {
    let mut f: Vec<Vec<u8>> = vec![b"ok".to_vec(), total.to_string().into_bytes(), rs.len().to_string().into_bytes()];
    for r in rs {
        let (st, code) = if r.spawnfail {
            ("spawnfail", 0)
        } else if r.timed_out {
            ("timeout", 0)
        } else {
            match r.status {
                Some(s) => match s.code() {
                    Some(c) => ("exit", c),
                    None => ("signal", s.signal().unwrap_or(0)),
                },
                None => ("timeout", 0),
            }
        };
        let ns = r.t_end.map(|t| t.duration_since(r.t_start).as_nanos()).unwrap_or(0);
        f.push(st.as_bytes().to_vec());
        f.push(code.to_string().into_bytes());
        f.push(ns.to_string().into_bytes());
        f.push(r.obuf.clone());
        f.push(r.ebuf.clone());
        f.push(if r.otr { b"1".to_vec() } else { b"0".to_vec() });
        f.push(if r.etr { b"1".to_vec() } else { b"0".to_vec() });
        f.push(if r.held { b"1".to_vec() } else { b"0".to_vec() });
    }
    f
}

#[cfg(target_os = "linux")]
fn drop_to(uid: u32, gid: u32) {
    unsafe {
        if setgroups(0, std::ptr::null()) != 0 || setgid(gid) != 0 || setuid(uid) != 0 {
            eprintln!("sb-spawner: could not drop to uid {uid} gid {gid}");
            std::process::exit(3);
        }
        if getuid() != uid || getgid() != gid || setuid(0) == 0 {
            eprintln!("sb-spawner: privilege drop did not hold");
            std::process::exit(3);
        }
        prctl(38, 1u64, 0u64, 0u64, 0u64); // PR_SET_NO_NEW_PRIVS
    }
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let mut i = 0;
    let (mut uid, mut gid): (Option<u32>, Option<u32>) = (None, None);
    while i < args.len() {
        match args[i].as_str() {
            "--uid" => {
                uid = args.get(i + 1).and_then(|s| s.parse().ok());
                i += 2;
            }
            "--gid" => {
                gid = args.get(i + 1).and_then(|s| s.parse().ok());
                i += 2;
            }
            "--version" => {
                println!("sb-spawner {}", env!("CARGO_PKG_VERSION"));
                return;
            }
            _ => {
                eprintln!("usage: sb-spawner [--uid N --gid N]   (requests on stdin, replies on stdout)");
                std::process::exit(2);
            }
        }
    }
    if let (Some(u), Some(g)) = (uid, gid) {
        #[cfg(target_os = "linux")]
        drop_to(u, g);
        #[cfg(not(target_os = "linux"))]
        {
            let _ = (u, g);
            eprintln!("sb-spawner: --uid is Linux only");
            std::process::exit(2);
        }
    }
    let stdin = std::io::stdin();
    let stdout = std::io::stdout();
    let mut rin = stdin.lock();
    let mut wout = stdout.lock();
    let mut daemons: Vec<Child> = Vec::new();
    loop {
        let m = match read_msg(&mut rin) {
            Ok(Some(m)) => m,
            _ => break,
        };
        let bad = |w: &mut std::io::StdoutLock, why: &str| {
            let _ = write_msg(w, &[b"err", why.as_bytes()]);
        };
        if m.is_empty() {
            bad(&mut wout, "empty request");
            continue;
        }
        let kind = m[0].clone();
        if kind == b"quit" {
            break;
        }
        // parse common layout
        if m.len() < 7 {
            bad(&mut wout, "short request");
            continue;
        }
        let deadline_ms = num(&m[1]).max(1);
        let copies = (num(&m[2]) as usize).max(1);
        let cwd = m[3].clone();
        let argc = num(&m[4]) as usize;
        if argc == 0 || m.len() < 5 + argc + 2 {
            bad(&mut wout, "bad argv");
            continue;
        }
        let argv: Vec<Vec<u8>> = m[5..5 + argc].to_vec();
        let envc = num(&m[5 + argc]) as usize;
        if m.len() < 6 + argc + envc + 1 {
            bad(&mut wout, "bad env");
            continue;
        }
        let env: Vec<Vec<u8>> = m[6 + argc..6 + argc + envc].to_vec();
        let sin: Vec<u8> = m[6 + argc + envc].clone();
        match kind.as_slice() {
            b"run" => {
                let (total, rs) = run(&argv, &env, &cwd, &sin, deadline_ms, copies);
                let f = reply_run(total, &rs);
                let refs: Vec<&[u8]> = f.iter().map(|x| x.as_slice()).collect();
                if write_msg(&mut wout, &refs).is_err() {
                    break;
                }
            }
            b"selfloop" => {
                let mut v: Vec<String> = Vec::with_capacity(copies);
                for _ in 0..copies {
                    let (t, _) = run(&argv, &env, &cwd, &[], deadline_ms, 1);
                    v.push(t.to_string());
                }
                let s = v.join(",");
                if write_msg(&mut wout, &[b"ok", s.as_bytes()]).is_err() {
                    break;
                }
            }
            b"detach" => {
                let mut c = build_cmd(&argv, &env, &cwd);
                c.stdin(Stdio::null()).stdout(Stdio::null()).stderr(Stdio::null());
                match c.spawn() {
                    Ok(ch) => {
                        let pid = ch.id().to_string();
                        daemons.push(ch);
                        let _ = write_msg(&mut wout, &[b"ok", pid.as_bytes()]);
                    }
                    Err(e) => bad(&mut wout, &format!("spawn failed: {e}")),
                }
            }
            _ => bad(&mut wout, "unknown kind"),
        }
    }
    // stop detached daemons: TERM the group, then KILL
    for d in daemons.iter() {
        unsafe {
            kill(-(d.id() as i32), SIGTERM);
        }
    }
    let t = Instant::now();
    for d in daemons.iter_mut() {
        loop {
            if let Ok(Some(_)) = d.try_wait() {
                break;
            }
            if t.elapsed() > Duration::from_millis(1000) {
                kill_group(d);
                break;
            }
            std::thread::sleep(Duration::from_millis(5));
        }
    }
    let _ = write_msg(&mut wout, &[b"ok"]);
}
