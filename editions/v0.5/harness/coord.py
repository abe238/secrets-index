#!/usr/bin/env python3
"""agent-secrets-bench v0.2 coordinator. Implements round2/PROTOCOL.md. DUMMY DATA ONLY.

The coordinator never runs inside an entrant's boundary. It holds the fixtures and the results in
RUNROOT/private (mode 0700), which no entrant can read. Each entrant gets ONE long-lived spawner helper
(native/sb-spawner) that runs inside the entrant's boundary:
  macOS: the helper is started once under sandbox-exec with a per-entrant profile; children inherit it.
  Linux: the coordinator runs as root inside the --network none container; each helper drops to its own uid
         and can only reach its own 0700 entrant directory.
The helper times spawn-to-reap natively; the coordinator only judges the outputs against the contracts.

Commands
  init     RUNROOT --bin DIR                     make the layout, copy sb-spawner and sb-child, write fixtures
  stage    RUNROOT NAME=PATH [NAME=PATH ...]      copy a tool artifact into RUNROOT/tools/NAME/ (e.g. fastsecrets)
  setup    CASES RUNROOT [--entrants a,b]         run each entrant's setup steps (fixture data goes in on stdin)
  validate CASES RUNROOT [--attempts 5] [--only ids] [--entrants a,b] [--deadline-ms N]
  session  CASES RUNROOT --seed N [--rounds 300] [--warmup 20] [--slow-rounds 60] [--slow-warmup 3]
           [--only ids] [--entrants a,b] [--deadline-ms 10000] [--label X] [--kind main|par20|cold]
           --kind (protocol v0.3): main drops par20 rows, par20 keeps only par20 rows, cold keeps the given rows;
           the kind is written to session.json. Without --kind the session is v0.2-shaped (every given row).
  overhead RUNROOT [--n 1000]                    coordinator overhead against a native spawn loop
  profile  RUNROOT ENTRANT                       print the sandbox profile an entrant gets (macOS)

Placeholders in argv/env/cwd: {entrant} {state} {home} {tmp} {child} {nonce} {tools} {bin}
"""
import gc, hashlib, json, os, platform, random, re, shutil, statistics, struct, subprocess, sys, time

HARNESS_VERSION = "0.4.0"
KINDS = ("main", "par20", "cold")
OPS = ("floor", "get1", "get5", "dump", "get1big", "run1", "run1-masked", "run5", "miss", "wrongkey", "cold", "par20")
ZERO_EXIT = {"floor", "get1", "get5", "dump", "get1big", "run1", "run1-masked", "run5", "cold", "par20"}
SLOW_MS = 250.0
DEADLINE_MS = 10_000
IS_MAC = sys.platform == "darwin"
CF_VAR = "__CF_USER_TEXT_ENCODING"


def cf_user_text_encoding():
    """Protocol v0.3 fairness fix (macOS). A login session exports __CF_USER_TEXT_ENCODING=0x<uid hex>:<enc>:<region>,
    built from ~/.CFUserTextEncoding ("0x0:0x0" on the bench Macs); without it every CoreFoundation-loading tool pays
    extra start-up work. Derived here, outside the sandbox (the entrant profile denies the home folder)."""
    try:
        enc, reg = open(os.path.expanduser("~/.CFUserTextEncoding")).read().strip().split(":")[:2]
        enc, reg = (int(x, 16) if x.lower().startswith("0x") else int(x) for x in (enc, reg))
    except (OSError, ValueError):
        enc, reg = 0, 0
    return f"0x{os.getuid():X}:0x{enc:X}:0x{reg:X}"


# added to EVERY environment the spawner gets (case runs, pre steps, setup steps, daemons, ready checks), all entrants
SPAWN_ENV = {CF_VAR: cf_user_text_encoding()} if IS_MAC else {}
CHILD_NAMES_RE = re.compile(rb"^SBCHILD names (\S+)$", re.M)
CHILD_DIGEST_RE = re.compile(rb"^SBCHILD digest (\S+) (\S+)$", re.M)
RAW_RE = re.compile(rb"SBRAW\[(.*?)\]SBRAW", re.S)


# ------------------------------------------------------------------ fixtures
def _hex(n):
    return os.urandom(n).hex()


def make_fixtures(priv):
    fx = os.path.join(priv, "fixtures")
    os.makedirs(fx, mode=0o700, exist_ok=True)
    shapes = {
        "main": [(f"BENCH_TOKEN_{i:02d}", _hex(20)) for i in range(1, 51)] + [("BENCH_BIG_4K", _hex(2048))],
        "s500": [(f"BENCH_S500_{i:04d}", _hex(20)) for i in range(1, 501)],
        "s5000": [(f"BENCH_S5000_{i:04d}", _hex(20)) for i in range(1, 5001)],
    }
    for k in range(1, 6):  # 5-scope store: scopes 2 and 4 are encrypted to a key this machine does not hold
        shapes[f"scope5-{k}"] = [(f"BENCH_SC{k}_{i:02d}", _hex(20)) for i in range(1, 21)]
    for name, rows in shapes.items():
        p = os.path.join(fx, name + ".env")
        fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write("".join(f"{k}={v}\n" for k, v in rows))


def load_fixtures(priv):
    fx = os.path.join(priv, "fixtures")
    out = {}
    for fn in os.listdir(fx):
        if fn.endswith(".env"):
            d = {}
            for line in open(os.path.join(fx, fn)):
                k, _, v = line.rstrip("\n").partition("=")
                if k:
                    d[k] = v
            out[fn[:-4]] = d
    scope = {}
    for k in range(1, 6):
        scope.update(out.get(f"scope5-{k}", {}))
    out["scope5"] = scope
    return out


def fixture_bytes(priv, spec):
    """'fixture:main' -> the plaintext lines, given to a setup step on stdin (never as a file)."""
    if not spec:
        return b""
    assert spec.startswith("fixture:"), spec
    name = spec.split(":", 1)[1]
    with open(os.path.join(priv, "fixtures", name + ".env"), "rb") as f:
        return f.read()


# ------------------------------------------------------------------ layout and isolation
def realp(p):
    return os.path.realpath(p)


def entrant_dir(root, name):
    return os.path.join(root, "entrants", name)


def uid_for(root, name):
    """Stable per-entrant uid on Linux: 20000 + index in the sorted entrant list file."""
    lst = json.load(open(os.path.join(root, "private", "entrant-uids.json")))
    return lst[name]


EXEC_NO_SANDBOX_OK = {"/bin/ps"}  # the only setuid system binary an entrant may declare (see sandbox_profile)


def sandbox_profile(root, name, exc=None):
    """Protocol v0.4: per-entrant sandbox exceptions, declared in the entrant's cases entry (none for most entrants; with
    none, the profile is byte-identical to v0.3.1's). Bypass 0.5.0 needs two, and nothing else uses them:
      "sandbox_write_regex": paths the tool hard-codes outside its own dir (Bypass: its IPC socket dir
          /private/tmp/bypass-<uid>-<hash>, internal/run/protocol.go SocketPath). Only patterns anchored under
          ^/private/tmp/ are accepted.
      "sandbox_exec_no_sandbox": setuid system binaries the tool runs (Bypass: /bin/ps, which its IPC peer check runs
          on both ends of every request, internal/run/auth_darwin.go). A sandboxed process cannot exec a setuid binary
          at all; with this rule that one binary runs outside the sandbox. Only paths in EXEC_NO_SANDBOX_OK."""
    root = realp(root)
    home = realp(os.path.expanduser("~"))
    ed = realp(entrant_dir(root, name))
    exc = exc or {}
    extra = ""
    for rx in exc.get("sandbox_write_regex", []):
        if not rx.startswith("^/private/tmp/") or '"' in rx or "\\" in rx:
            sys.exit(f"entrant {name}: sandbox_write_regex {rx!r} must be anchored under ^/private/tmp/")
        extra += f'(allow file-write* (regex #"{rx}"))\n'
    for p in exc.get("sandbox_exec_no_sandbox", []):
        if p not in EXEC_NO_SANDBOX_OK:
            sys.exit(f"entrant {name}: sandbox_exec_no_sandbox {p!r} is not one of {sorted(EXEC_NO_SANDBOX_OK)}")
        extra += f'(allow process-exec (literal "{p}") (with no-sandbox))\n'
    return f"""(version 1)
(allow default)
(deny file-write* (subpath "/"))
(allow file-write* (subpath "/dev") (subpath "/private/var/folders"))
{extra}(deny file-read* file-write* (subpath "{home}"))
(deny file-read* file-write* (subpath "{root}"))
(allow file-read-metadata (literal "{root}") (literal "{root}/entrants"))
(allow file-read* (subpath "{root}/bin") (subpath "{root}/tools"))
(allow file-read* file-write* (subpath "{ed}"))
(deny network-outbound)
(allow network-outbound (remote ip "localhost:*"))
(allow network-outbound (remote unix-socket))
"""


def init(root, bindir):
    os.makedirs(root, mode=0o755, exist_ok=True)
    for d, m in (("private", 0o700), ("private/results", 0o700), ("private/profiles", 0o700), ("bin", 0o755),
                 ("tools", 0o755), ("entrants", 0o755)):
        os.makedirs(os.path.join(root, d), mode=m, exist_ok=True)
        os.chmod(os.path.join(root, d), m)
    for b in ("sb-spawner", "sb-child"):
        shutil.copy2(os.path.join(bindir, b), os.path.join(root, "bin", b))
        os.chmod(os.path.join(root, "bin", b), 0o755)
    if not os.path.exists(os.path.join(root, "private", "fixtures")):
        make_fixtures(os.path.join(root, "private"))
    if IS_MAC and realp(root).startswith(realp(os.path.expanduser("~")) + "/"):
        sys.exit("RUNROOT must be outside the home folder (the entrant profile denies the home folder)")
    print(f"initialized {root}")


def stage(root, pairs):
    """NAME=SRC copies SRC to tools/NAME/<basename of SRC>; NAME/FILE=SRC copies it to tools/NAME/FILE
    (use fastsecrets/fastsecrets=PATH for the pluggable author entrant, whatever PATH is called)."""
    for p in pairs:
        name, _, src = p.partition("=")
        sub, _, fname = name.partition("/")
        d = os.path.join(root, "tools", sub)
        os.makedirs(d, mode=0o755, exist_ok=True)
        dst = os.path.join(d, fname or os.path.basename(src))
        shutil.copy2(src, dst)
        os.chmod(dst, 0o755)
        print(f"staged {name}: {dst} sha256={sha256_file(dst)}")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def prepare_entrant(root, name, all_names):
    ed = entrant_dir(root, name)
    for sub in ("", "home", "tmp", "state"):
        os.makedirs(os.path.join(ed, sub), mode=0o700, exist_ok=True)
    if not IS_MAC and os.geteuid() == 0:
        upath = os.path.join(root, "private", "entrant-uids.json")
        m = json.load(open(upath)) if os.path.exists(upath) else {}
        for n in sorted(set(all_names) | set(m)):
            if n not in m:
                m[n] = 20000 + len(m)
        json.dump(m, open(upath, "w"))
        u = m[name]
        for dp, dns, fns in os.walk(ed):
            os.chown(dp, u, u)
            for f in fns:
                os.chown(os.path.join(dp, f), u, u, follow_symlinks=False)
        os.chmod(ed, 0o700)


# ------------------------------------------------------------------ helper (spawner) client
def _frame(fields):
    out = [struct.pack("<I", len(fields))]
    for f in fields:
        if isinstance(f, str):
            f = f.encode()
        out.append(struct.pack("<I", len(f)))
        out.append(f)
    return b"".join(out)


def _readn(f, n):
    b = f.read(n)
    if b is None or len(b) != n:
        raise EOFError("helper closed its pipe")
    return b


def _read_frame(f):
    (n,) = struct.unpack("<I", _readn(f, 4))
    out = []
    for _ in range(n):
        (l,) = struct.unpack("<I", _readn(f, 4))
        out.append(_readn(f, l) if l else b"")
    return out


class Helper:
    def __init__(self, root, name, isolate=True, log=None, exc=None):
        self.name = name
        sp = os.path.join(root, "bin", "sb-spawner")
        if not isolate:
            argv = [sp]
        elif IS_MAC:
            prof = os.path.join(root, "private", "profiles", name + ".sb")
            with open(prof, "w") as f:
                f.write(sandbox_profile(root, name, exc))
            argv = ["/usr/bin/sandbox-exec", "-f", prof, sp]
        elif os.geteuid() == 0:
            u = uid_for(root, name)
            argv = [sp, "--uid", str(u), "--gid", str(u)]
        else:
            sys.exit("Linux isolation needs the coordinator to run as root inside the --network none container")
        self.p = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log or subprocess.DEVNULL,
                                  close_fds=True, cwd="/", env={"PATH": "/usr/bin:/bin"})

    def request(self, kind, argv, env, cwd="", stdin=b"", deadline_ms=DEADLINE_MS, copies=1):
        envl = [f"{k}={v}" for k, v in {**env, **SPAWN_ENV}.items()]
        fields = [kind, str(deadline_ms), str(copies), cwd or "", str(len(argv)), *argv, str(len(envl)), *envl, stdin]
        msg = _frame(fields)
        t = time.perf_counter_ns()
        self.p.stdin.write(msg)
        self.p.stdin.flush()
        rep = _read_frame(self.p.stdout)
        rt = time.perf_counter_ns() - t
        if rep[0] != b"ok":
            raise RuntimeError(f"helper {self.name}: {rep[1].decode(errors='replace') if len(rep) > 1 else '?'}")
        return rep, rt

    def run(self, argv, env, cwd="", stdin=b"", deadline_ms=DEADLINE_MS, copies=1):
        rep, rt = self.request("run", argv, env, cwd, stdin, deadline_ms, copies)
        total = int(rep[1])
        n = int(rep[2])
        res = []
        for i in range(n):
            st, code, ns, out, err, otr, etr, held = rep[3 + 8 * i: 11 + 8 * i]
            res.append({"status": st.decode(), "code": int(code), "ns": int(ns), "out": out, "err": err,
                        "out_trunc": otr == b"1", "err_trunc": etr == b"1", "held": held == b"1"})
        return total, rt, res

    def detach(self, argv, env, cwd=""):
        rep, _ = self.request("detach", argv, env, cwd)
        return int(rep[1])

    def selfloop(self, argv, n):
        rep, _ = self.request("selfloop", argv, {"PATH": "/usr/bin:/bin"}, copies=n)
        return [int(x) for x in rep[1].split(b",")]

    def quit(self):
        try:
            self.p.stdin.write(_frame(["quit"]))
            self.p.stdin.flush()
            self.p.stdin.close()
            self.p.wait(timeout=5)
        except Exception:
            self.p.kill()


# ------------------------------------------------------------------ placeholders and contracts
def subst(x, m):
    if isinstance(x, str):
        for k, v in m.items():
            x = x.replace("{" + k + "}", v)
        return x
    if isinstance(x, list):
        return [subst(y, m) for y in x]
    if isinstance(x, dict):
        return {k: subst(v, m) for k, v in x.items()}
    return x


def placeholders(root, case_or_entrant, case_id=None):
    ed = entrant_dir(root, case_or_entrant)
    m = {"entrant": ed, "home": ed + "/home", "tmp": ed + "/tmp", "child": os.path.join(root, "bin", "sb-child"),
         "tools": os.path.join(root, "tools"), "bin": os.path.join(root, "bin")}
    if case_id:
        m["state"] = os.path.join(ed, "state", case_id)
    return m


def values_for(fx, case):
    d = fx[case.get("fixture", "main")]
    return d


def first_line(b, secrets):
    line = b.split(b"\n", 1)[0][:200].decode("utf-8", "replace")
    if not line:
        return line
    for v in secrets:
        if v and v in line:
            line = line.replace(v, "[fixture value]")
    # a 200-char cut can split the 4 KB value: scrub any long hex run that is part of a fixture value
    for run in re.findall(r"[0-9a-f]{16,}", line):
        if any(run in v for v in secrets):
            line = line.replace(run, "[fixture value part]")
    return line


def check(case, fx, r, nonce):
    """Returns None if the attempt meets its contract, else a short reason. Never includes a value."""
    op = case["op"]
    if r["status"] == "timeout":
        return "timeout"
    if r["status"] == "spawnfail":
        return "spawn failed"
    if r["status"] == "signal":
        return f"killed by signal {r['code']}"
    rc, out, err = r["code"], r["out"], r["err"]
    if op in ZERO_EXIT and rc != 0:
        return f"exit {rc}"
    if op in ("miss", "wrongkey"):
        if rc == 0:
            return "exit 0 on a case that must fail"
        return None if out == b"" else "stdout not empty on a failing case"
    if op == "floor":
        return None
    vals = values_for(fx, case)
    names = case.get("names", [])
    if r["out_trunc"]:
        return "stdout over 1 MiB"
    if op in ("get1", "get1big", "cold", "par20"):
        got = out[:-1] if out.endswith(b"\n") else out
        return None if got == vals[names[0]].encode() else "stdout is not exactly the value"
    if op == "get5":
        miss = [n for n in names if vals[n].encode() not in out]
        if miss:
            return f"{len(miss)} of {len(names)} values missing"
        extra = sum(1 for k, v in fx["main"].items() if k not in names and v.encode() in out)
        return None if extra == 0 else f"output holds {extra} fixture value(s) that were not asked for"
    if op == "dump":
        miss = sum(1 for v in vals.values() if v.encode() not in out)
        return None if miss == 0 else f"{miss} values missing from dump"
    if op in ("run1", "run1-masked", "run5"):
        nl = CHILD_NAMES_RE.findall(out)
        if len(nl) != 1:
            return f"child ran {len(nl)} times (want 1)"
        got = [] if nl[0] == b"-" else nl[0].split(b",")
        want = sorted(n.encode() for n in names)
        if sorted(got) != want:
            extra = len(set(got) - set(want))
            return f"child inherited {len(got)} fixture variables, {extra} not asked for" if extra else "child is missing a requested variable"
        digs = dict(CHILD_DIGEST_RE.findall(out))
        for n in names:
            want_d = hashlib.sha256(vals[n].encode() + nonce.encode()).hexdigest().encode()
            if digs.get(n.encode()) != want_d:
                return "digest wrong or absent (child did not receive the value)"
        if op == "run1-masked":
            mark = re.compile(case["mark"].encode())
            for sname, s in (("stdout", out), ("stderr", err)):
                for n in names:
                    if vals[n].encode() in s:
                        return f"raw value present on {sname}"
                inner = RAW_RE.findall(s)
                if len(inner) != len(names):
                    return f"delimited text on {sname} not intact ({len(inner)} of {len(names)})"
                for x in inner:
                    if not mark.search(x):
                        return f"redaction mark missing on {sname}"
        return None
    return f"unknown op {op}"


# ------------------------------------------------------------------ machine info and load
def machine():
    m = {"platform": platform.platform(), "machine": platform.machine(), "cores": os.cpu_count(),
         "python": platform.python_version(), "harness": HARNESS_VERSION}
    try:
        if IS_MAC:
            m["model"] = subprocess.run(["/usr/sbin/sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
        else:
            for line in open("/proc/cpuinfo"):
                if line.startswith("model name"):
                    m["model"] = line.split(":", 1)[1].strip()
                    break
    except OSError:
        pass
    return m


def load1():
    return os.getloadavg()[0]


class OutsideCpu:
    """Protocol v0.3, par20 sessions only: busy cores used OUTSIDE the bench's own process tree, read in QUIET PROBES,
    short pauses between timed rounds while the bench spawns nothing.
    Why quiet probes (2026-12-02, REVIEW finding 1): a reading taken while 20 concurrent readers run measures the CPU
    outside processes GOT, about cores x outside / (outside + bench) under contention, not the CPU they WANTED. On the
    M5, 10 burners that read 12.1 cores with no bench read 5.8 to 8.1 during a par20 session, and the session was kept.
    While the bench is idle, outside processes get what they ask for (up to every core), so a probe reads their demand.
    Probe: before the first timed round of a pass, after every PROBE_EVERY timed rounds, and after the last. A timed
    round is judged on the larger of the probes just before and just after it; then the 5% rule (load_verdict).
    Probe = (host busy share x cores) - bench tree CPU / wall, over the probe.
      macOS: host_statistics(HOST_CPU_LOAD_INFO) user+system+nice vs all ticks. The kernel publishes these counters in
      batches about once per second (measured on the M5), so a probe waits for one batch (an "edge"), then spans EDGES
      more batches (~2 s); the busy share between two edges needs no wall-clock alignment.
      Linux: /proc/stat (live), busy = user+nice+system+irq+softirq+steal (steal = other tenants of the VM host,
      counted as outside load), all = those + idle + iowait, over LINUX_PROBE_S.
    Bench tree: coord.py and every live descendant (helpers, their daemons, running children), each with its own CPU
    time plus that of its exited, reaped children (macOS proc_pid_rusage v2, Linux /proc/<pid>/stat utime, stime,
    cutime, cstime). Its share is recorded per probe (reporting only). No process is spawned to take a sample.
    Ceilings (documented, not fixed): CPU the bench causes in OTHER processes that is still running during a probe
    (securityd, the Secure Enclave and CryptoTokenKit daemons, a daemon that re-parented itself out of the tree) counts
    as outside load; outside load that comes and goes between two probes is not seen; other users' processes are seen
    only through the host counters (macOS does not let a non-root process read their CPU time)."""

    PROBE_EVERY = 10      # timed rounds between probes (= the stats bootstrap block)
    EDGES = 2             # macOS: host-counter batches a probe spans (~1 s each)
    EDGE_POLL_S = 0.01
    EDGE_WAIT_S = 5.0     # give up waiting for a batch after this long (then the probe spans what it got)
    LINUX_PROBE_S = 2.0

    def __init__(self):
        self.me = os.getpid()
        self.ncpu = os.cpu_count()
        self.tick_s = 1.0 / os.sysconf("SC_CLK_TCK")  # macOS host_statistics ticks are 100 Hz too (checked on the M5)
        if IS_MAC:
            import ctypes
            self.ct = ctypes
            self.libc = ctypes.CDLL(None)
            self.libc.mach_host_self.restype = ctypes.c_uint
            self.host = self.libc.mach_host_self()  # once: each call adds a port reference
            self.lp = ctypes.CDLL("/usr/lib/libproc.dylib")

            class TB(ctypes.Structure):
                _fields_ = [("numer", ctypes.c_uint32), ("denom", ctypes.c_uint32)]

            class RU(ctypes.Structure):  # struct rusage_info_v2 (sys/resource.h)
                _fields_ = [("uuid", ctypes.c_uint8 * 16)] + [(n, ctypes.c_uint64) for n in (
                    "user", "system", "pkg_idle_wkups", "interrupt_wkups", "pageins", "wired", "resident", "footprint",
                    "start_abstime", "exit_abstime", "child_user", "child_system", "child_pkg_idle_wkups",
                    "child_interrupt_wkups", "child_pageins", "child_elapsed_abstime", "diskio_bytesread",
                    "diskio_byteswritten")] + [("spare", ctypes.c_uint64 * 32)]  # spare: never let the kernel write past
            tb = TB()
            self.libc.mach_timebase_info(ctypes.byref(tb))
            self.mach_s = tb.numer / tb.denom / 1e9  # mach time units -> seconds
            self.RU = RU
            self.last_ticks = None
            self.busy_ticks = self.all_ticks = 0

    def host_s(self):
        """(busy, all) host CPU seconds, cumulative."""
        if IS_MAC:
            ct = self.ct
            info = (ct.c_uint * 4)()  # CPU_STATE_USER, SYSTEM, IDLE, NICE
            cnt = ct.c_uint(4)
            if self.libc.host_statistics(self.host, 3, info, ct.byref(cnt)) != 0:
                raise OSError("host_statistics failed")
            t = list(info)
            if self.last_ticks is not None:  # natural_t counters: take deltas mod 2^32
                d = [(t[i] - self.last_ticks[i]) % (1 << 32) for i in range(4)]
                self.busy_ticks += d[0] + d[1] + d[3]
                self.all_ticks += sum(d)
            self.last_ticks = t
            return self.busy_ticks * self.tick_s, self.all_ticks * self.tick_s
        v = [int(x) for x in open("/proc/stat").readline().split()[1:9]]  # user nice system idle iowait irq softirq steal
        busy = v[0] + v[1] + v[2] + v[5] + v[6] + v[7]
        return busy * self.tick_s, (busy + v[3] + v[4]) * self.tick_s

    def tree_s(self):
        total = 0.0
        if IS_MAC:
            ct = self.ct
            todo, seen = [self.me], set()
            while todo:
                p = todo.pop()
                if p in seen:
                    continue
                seen.add(p)
                r = self.RU()
                if self.lp.proc_pid_rusage(p, 2, ct.byref(r)) == 0:
                    total += (r.user + r.system + r.child_user + r.child_system) * self.mach_s
                buf = (ct.c_int * 4096)()
                n = self.lp.proc_listchildpids(p, buf, ct.sizeof(buf))
                todo += [buf[i] for i in range(max(n, 0)) if buf[i] > 0]
            return total
        kids, cpu = {}, {}
        for d in os.listdir("/proc"):
            if d.isdigit():
                try:
                    f = open(f"/proc/{d}/stat").read().rsplit(")", 1)[1].split()
                except (OSError, IndexError):
                    continue
                kids.setdefault(int(f[1]), []).append(int(d))
                cpu[int(d)] = sum(int(x) for x in f[11:15]) * self.tick_s  # utime stime cutime cstime
        todo, seen = [self.me], set()
        while todo:
            p = todo.pop()
            if p in seen:
                continue
            seen.add(p)
            total += cpu.get(p, 0.0)
            todo += kids.get(p, [])
        return total

    def sample(self):
        busy, alls = self.host_s()
        return time.perf_counter(), busy, alls, self.tree_s()

    def edge(self):
        """macOS: poll until the host counters publish a batch (all-CPU time jumps by 0.3 s per core or more), then
        sample. Returns (sample, True), or (sample, False) after EDGE_WAIT_S without a batch."""
        t0 = time.perf_counter()
        last = self.host_s()[1]
        while time.perf_counter() - t0 < self.EDGE_WAIT_S:
            time.sleep(self.EDGE_POLL_S)
            busy, alls = self.host_s()
            if alls - last >= 0.3 * self.ncpu:
                return (time.perf_counter(), busy, alls, self.tree_s()), True
            last = alls
        return self.sample(), False

    def probe(self):
        """One quiet probe (the caller spawns nothing meanwhile): {outside, tree, s, edges_ok}."""
        if IS_MAC:
            a, ok = self.edge()
            b = a
            for _ in range(self.EDGES):
                b, ok2 = self.edge()
                ok = ok and ok2
        else:
            a, ok = self.sample(), True
            time.sleep(self.LINUX_PROBE_S)
            b = self.sample()
        wall, busy, alls, tree = (y - x for x, y in zip(a, b))
        host = busy / alls * self.ncpu if alls > 0 else 0.0
        tree_c = tree / wall if wall > 0 else 0.0
        return {"outside": round(host - tree_c, 3), "tree": round(tree_c, 3), "s": round(wall, 3), "edges_ok": ok}

    @staticmethod
    def per_round(probes, idx):
        """Judged outside cores per timed round: idx[r] = index of the probe taken just before round r; the round
        gets the larger of that probe and the next one (a completed pass always ends with a probe)."""
        return [max(probes[i], probes[min(i + 1, len(probes) - 1)]) for i in idx]  # min(): a session cut short


def load_verdict(samples, threshold):
    """The protocol's 5% rule: (rounds over the threshold, discard?)."""
    over = sum(1 for x in samples if x > threshold)
    return over, bool(samples) and over > 0.05 * len(samples)


# ------------------------------------------------------------------ cases file handling
def load_cases(path, only=None, entrants=None):
    spec = json.load(open(path))
    cases = spec["cases"]
    if only:
        keep = set(only.split(","))
        cases = [c for c in cases if c["id"] in keep]
    if entrants:
        keep = set(entrants.split(","))
        cases = [c for c in cases if c["entrant"] in keep]
    for c in cases:
        assert c["op"] in OPS, c["id"]
    ids = [c["id"] for c in cases]
    assert len(ids) == len(set(ids)), "duplicate case id"
    return spec, cases


SANDBOX_EXCEPTIONS = ("sandbox_write_regex", "sandbox_exec_no_sandbox")


def exceptions_of(spec, entrant):
    """Protocol v0.4: the sandbox exceptions an entrant declares (see sandbox_profile); {} for every v0.3.1 entrant."""
    e = spec.get("entrants", {}).get(entrant, {})
    return {k: list(e[k]) for k in SANDBOX_EXCEPTIONS if e.get(k)}


class Bench:
    def __init__(self, root, spec, cases, deadline_ms, isolate=True):
        self.root = realp(root)
        self.priv = os.path.join(self.root, "private")
        self.fx = load_fixtures(self.priv)
        self.allvals = [v for d in self.fx.values() for v in d.values()]
        self.spec, self.cases, self.deadline_ms = spec, cases, deadline_ms
        self.ents = sorted({c["entrant"] for c in cases})
        all_ents = sorted(set(spec.get("entrants", {})) | set(self.ents))
        for e in self.ents:
            prepare_entrant(self.root, e, all_ents)
            for c in cases:
                if c["entrant"] == e:
                    sd = os.path.join(entrant_dir(self.root, e), "state", c["id"])
                    os.makedirs(sd, mode=0o700, exist_ok=True)
            prepare_entrant(self.root, e, all_ents)  # re-chown the new state dirs on Linux
        self.helperlog = open(os.path.join(self.priv, "helpers.log"), "ab")
        self.helpers = {e: Helper(self.root, e, isolate, self.helperlog, exceptions_of(spec, e)) for e in self.ents}
        self.daemon_pids = {}

    def resolved(self, c, nonce="N"):
        m = placeholders(self.root, c["entrant"], c["id"])
        m["nonce"] = nonce
        return subst(c["argv"], m), subst(c.get("env", {}), m), subst(c.get("cwd", ""), m), m

    def start_daemons(self):
        for e in self.ents:
            for d in self.spec.get("entrants", {}).get(e, {}).get("daemons", []):
                m = placeholders(self.root, e)
                pid = self.helpers[e].detach(subst(d["argv"], m), subst(d.get("env", {}), m), subst(d.get("cwd", ""), m))
                self.daemon_pids.setdefault(e, []).append(pid)
                if d.get("ready"):
                    t = time.time()
                    while time.time() - t < 30:
                        _, _, rr = self.helpers[e].run(subst(d["ready"], m), subst(d.get("env", {}), m), subst(d.get("cwd", ""), m), deadline_ms=5000)
                        if rr[0]["status"] == "exit" and rr[0]["code"] == 0:
                            break
                        time.sleep(0.1)

    def attempt(self, c, rec, sess, phase, rnd):
        nonce = os.urandom(8).hex()
        argv, env, cwd, m = self.resolved(c, nonce)
        h = self.helpers[c["entrant"]]
        for pre in c.get("pre") or []:  # untimed (cold cases): stop the daemon, delete caches
            h.run(subst(pre, m), env, cwd, deadline_ms=self.deadline_ms)
        copies = 20 if c["op"] == "par20" else 1
        total, rt, res = h.run(argv, env, cwd, deadline_ms=self.deadline_ms, copies=copies)
        why = None
        for r in res:
            why = check(c, self.fx, r, nonce)
            if why:
                break
        if why is None and total > rt:
            why = "implausible timing (helper reported more than the coordinator round trip)"
        r0 = res[0]
        a = {"s": sess, "p": phase, "r": rnd, "c": c["id"], "ns": total, "rt": rt, "ok": why is None, "why": why,
             "st": r0["status"], "rc": r0["code"], "ol": len(r0["out"]), "el": len(r0["err"]),
             "e1": first_line(r0["err"], self.allvals), "held": any(r["held"] for r in res), "load": None}
        if copies > 1:
            a["copies_ok"] = sum(1 for r in res if check(c, self.fx, r, nonce) is None)
        rec(a)
        return a

    def close(self):
        for h in self.helpers.values():
            h.quit()


def cmd_setup(cases_path, root, entrants):
    spec, _ = load_cases(cases_path)
    root = realp(root)
    priv = os.path.join(root, "private")
    allvals = [v for d in load_fixtures(priv).values() for v in d.values()]
    names = sorted(spec.get("entrants", {}))
    if entrants:
        names = [n for n in names if n in entrants.split(",")]
    failed = []
    for e in names:
        prepare_entrant(root, e, sorted(spec.get("entrants", {})))
        steps = spec["entrants"][e].get("setup", [])
        if not steps:
            continue
        h = Helper(root, e, True, open(os.path.join(priv, "helpers.log"), "ab"), exceptions_of(spec, e))
        m = placeholders(root, e)
        for i, s in enumerate(steps):
            _, _, rr = h.run(subst(s["argv"], m), subst(s.get("env", {}), m), subst(s.get("cwd", ""), m),
                             stdin=fixture_bytes(priv, s.get("stdin", "")), deadline_ms=s.get("deadline_ms", 600_000))
            r = rr[0]
            ok = r["status"] == "exit" and r["code"] == 0
            if not ok:
                failed.append({"entrant": e, "step": i + 1, "label": s.get("label", ""), "status": r["status"], "code": r["code"],
                               "stderr": first_line(r["err"], allvals)})
            print(f"setup {e} step {i + 1}/{len(steps)} {s.get('label', '')}: {'ok' if ok else 'FAIL ' + r['status'] + ' ' + str(r['code'])}"
                  + ("" if ok else " | " + first_line(r["err"], allvals)))
        h.quit()
    return failed


def cmd_validate(cases_path, root, attempts, only, entrants, deadline_ms):
    spec, cases = load_cases(cases_path, only, entrants)
    b = Bench(root, spec, cases, deadline_ms)
    rows = []
    try:
        b.start_daemons()
        for c in cases:
            got = []
            for k in range(attempts):
                b.attempt(c, got.append, "validate", "validate", k)
            ok = [a for a in got if a["ok"]]
            med = statistics.median([a["ns"] for a in ok]) / 1e6 if ok else None
            why = sorted({a["why"] for a in got if a["why"]})
            rows.append({"id": c["id"], "ok": len(ok), "attempts": attempts, "median_ms": med, "why": why,
                         "stderr_first_line": got[0]["e1"], "stderr_bytes": got[0]["el"]})
            print(f"validate {c['id']:44s} {len(ok)}/{attempts} ok"
                  + (f"  median {med:8.2f} ms" if med is not None else "")
                  + (f"  FAIL: {'; '.join(why)}" if why else "")
                  + (f"  stderr[{got[0]['el']}B]: {got[0]['e1'][:80]}" if got[0]["el"] else ""))
    finally:
        b.close()
    out = os.path.join(b.priv, "results", f"validate-{time.strftime('%Y%m%dT%H%M%S')}.json")
    json.dump({"machine": machine(), "spawn_env_added": SPAWN_ENV, "rows": rows}, open(out, "w"), indent=1)
    print(f"wrote {out}")
    return rows


def cmd_session(cases_path, root, seed, rounds, warmup, slow_rounds, slow_warmup, only, entrants, deadline_ms, label, kind=None):
    spec, cases = load_cases(cases_path, only, entrants)
    if kind is not None:  # protocol v0.3: par20 rows run in their own sessions
        if kind not in KINDS:
            sys.exit(f"--kind must be one of {', '.join(KINDS)}")
        if kind == "main":
            cases = [c for c in cases if c["op"] != "par20"]
        elif kind == "par20":
            cases = [c for c in cases if c["op"] == "par20"]
        if not cases:
            sys.exit(f"no cases left for a {kind} session")
    b = Bench(root, spec, cases, deadline_ms)
    sid = f"{time.strftime('%Y%m%dT%H%M%S')}-seed{seed}" + (f"-{label}" if label else "")
    od = os.path.join(b.priv, "results", "session-" + sid)
    os.makedirs(od, mode=0o700)
    af = open(os.path.join(od, "attempts.jsonl"), "w")
    rec = lambda a: af.write(json.dumps(a, separators=(",", ":")) + "\n")
    rng = random.Random(seed)
    cores = os.cpu_count()
    meta = {"session": sid, "seed": seed, "kind": kind, "machine": machine(), "utc_start": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "rounds": rounds, "warmup": warmup, "slow_rounds": slow_rounds, "slow_warmup": slow_warmup, "deadline_ms": deadline_ms,
            "cases_file": realp(cases_path), "cases_sha256": sha256_file(cases_path), "load": {"fast": [], "slow": []},
            # v0.3, reporting only (never judged): the 1-minute load read right after the round's last case exited
            "load_end_of_round": {"fast": [], "slow": []},
            "spawn_env_added": SPAWN_ENV,
            "harness_sha256": {f: sha256_file(os.path.join(os.path.dirname(realp(__file__)), f)) for f in ("coord.py",)},
            "bin_sha256": {x: sha256_file(os.path.join(b.root, "bin", x)) for x in ("sb-spawner", "sb-child")},
            "isolation": "sandbox-exec per entrant helper" if IS_MAC else "per-entrant uid helper (root coordinator)",
            # v0.4: the edition named by the cases file, and every per-entrant sandbox exception (none for most entrants)
            "edition": spec.get("edition"),
            "sandbox_exceptions": {e: exceptions_of(spec, e) for e in b.ents if exceptions_of(spec, e)}}
    cinfo = {}
    for c in cases:
        art = subst(c.get("artifact", ""), placeholders(b.root, c["entrant"]))
        cinfo[c["id"]] = {k: c.get(k) for k in ("entrant", "tool", "config", "op", "version", "key_at_rest", "resident",
                                                 "mode", "composition", "author", "argv", "notes", "provenance")}
        cinfo[c["id"]]["artifact"] = art
        cinfo[c["id"]]["artifact_sha256"] = sha256_file(art) if art and os.path.isfile(art) else "MISSING"
        if c.get("artifact_sha256") and cinfo[c["id"]]["artifact_sha256"] not in ("MISSING", c["artifact_sha256"]):
            cinfo[c["id"]]["artifact_sha256_mismatch"] = c["artifact_sha256"]
    meta["cases"] = cinfo
    timeouts = {c["id"]: 0 for c in cases}
    status = {c["id"]: "running" for c in cases}
    meter, pidx = None, {"fast": [], "slow": []}
    if kind == "par20":  # v0.3: par20 sessions are judged on CPU used outside the bench's own process tree
        meter = OutsideCpu()
        meta["outside_load"] = {"fast": [], "slow": []}    # judged, one value per timed round
        meta["outside_probes"] = {"fast": [], "slow": []}  # every quiet probe: outside, tree, s, edges_ok
    try:
        b.start_daemons()
        gc.collect()
        gc.freeze()
        gc.disable()
        # pilot: 5 attempts, also the slow-case classification
        pilot = {}
        for c in cases:
            got = []
            for k in range(5):
                b.attempt(c, lambda a: (got.append(a), rec(a)), sid, "pilot", k)
            ok = [a["ns"] for a in got if a["ok"]]
            pilot[c["id"]] = {"ok": len(ok), "median_ms": statistics.median(ok) / 1e6 if ok else None}
            if not ok:
                status[c["id"]] = "failed validation (0 of 5 pilot attempts met the contract)"
        live = [c for c in cases if status[c["id"]] == "running"]
        fast = [c for c in live if pilot[c["id"]]["median_ms"] <= SLOW_MS]
        slow = [c for c in live if pilot[c["id"]]["median_ms"] > SLOW_MS]
        meta["pilot"] = pilot
        meta["pass_of"] = {c["id"]: "fast" for c in fast} | {c["id"]: "slow" for c in slow}
        for passname, group, nw, nr in (("fast", fast, warmup, rounds), ("slow", slow, slow_warmup, slow_rounds)):
            if not group:
                continue
            budget = {c["id"]: int(0.01 * nr) for c in group}
            for phase, n in (("warmup", nw), ("timed", nr)):
                for i in range(n):
                    if meter and phase == "timed" and i % OutsideCpu.PROBE_EVERY == 0:
                        meta["outside_probes"][passname].append(meter.probe())  # quiet: nothing of the bench runs
                    order = [c for c in group if status[c["id"]] == "running"]
                    rng.shuffle(order)
                    ld = load1()  # pre-round: read before any case of this round spawns (the sample the load rule judges)
                    if phase == "timed":
                        meta["load"][passname].append(ld)
                    for c in order:
                        a = b.attempt(c, lambda a: (a.__setitem__("load", ld), rec(a)), sid, f"{passname}-{phase}", i)
                        if a["why"] == "timeout" and phase == "timed":
                            timeouts[c["id"]] += 1
                            if timeouts[c["id"]] > budget[c["id"]]:
                                status[c["id"]] = f"stopped: {timeouts[c['id']]} timeouts already exceed 1% of {nr} rounds (cannot be ranked)"
                    if meter and phase == "timed":
                        pidx[passname].append(len(meta["outside_probes"][passname]) - 1)
                    if phase == "timed":
                        meta["load_end_of_round"][passname].append(load1())
                    gc.collect()
                if meter and phase == "timed" and n:
                    meta["outside_probes"][passname].append(meter.probe())  # after the last timed round of the pass
        for c in cases:
            if status[c["id"]] == "running":
                status[c["id"]] = "complete"
    finally:
        gc.enable()
        b.close()
        af.close()
        meta["status"] = status
        meta["utc_end"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        allload = meta["load"]["fast"] + meta["load"]["slow"]
        over = sum(1 for x in allload if x > cores / 2)
        meta["load_rule"] = {"cores": cores, "threshold": cores / 2, "rounds_over": over, "rounds": len(allload),
                             "discard": bool(allload) and over > 0.05 * len(allload),
                             "sample": "pre-round: 1-minute load read before any case of the round spawns"}
        endl = meta["load_end_of_round"]["fast"] + meta["load_end_of_round"]["slow"]
        meta["load_end_of_round_over"] = sum(1 for x in endl if x > cores / 2)  # reporting only
        what = "load"
        if meter:  # v0.3 par20 rule: same threshold and 5% rule, applied to outside-the-bench busy cores per timed round
            for k in pidx:
                meta["outside_load"][k] = OutsideCpu.per_round([p["outside"] for p in meta["outside_probes"][k]], pidx[k])
            outs = meta["outside_load"]["fast"] + meta["outside_load"]["slow"]
            o_over, o_discard = load_verdict(outs, cores / 2)
            meta["load_rule"] = {"cores": cores, "threshold": cores / 2, "rounds_over": o_over, "rounds": len(outs),
                                 "discard": o_discard,
                                 "sample": "outside load: busy cores used by processes outside coord.py's process tree, "
                                           "read in quiet probes (nothing of the bench running) before the first timed "
                                           f"round of a pass, after every {OutsideCpu.PROBE_EVERY} and after the last; a "
                                           "round is judged on the larger of the probes just before and just after it",
                                 "load1_rounds_over_not_judged": over}
            over, allload, what = o_over, outs, "outside load"
        json.dump(meta, open(os.path.join(od, "session.json"), "w"), indent=1)
    print(f"session {sid}: {kind + ', ' if kind else ''}{len(cases)} cases, {what} over {cores / 2:g} in {over}/{len(allload)} rounds"
          f"{' -> DISCARD' if meta['load_rule']['discard'] else ''}; results in {od}")
    for k, v in status.items():
        if v != "complete":
            print(f"  {k}: {v}")
    return od


def cmd_overhead(root, n):
    """The coordinator's own overhead against a native spawn loop, all on /usr/bin/true."""
    root = realp(root)
    true = "/usr/bin/true"
    env = {"PATH": "/usr/bin:/bin"}
    out = {"machine": machine(), "n": n, "load_before": os.getloadavg()}
    q = lambda v: {"p50": round(statistics.median(v) / 1e6, 4), "p90": round(sorted(v)[int(0.9 * len(v)) - 1] / 1e6, 4),
                   "p99": round(sorted(v)[int(0.99 * len(v)) - 1] / 1e6, 4), "min": round(min(v) / 1e6, 4)}
    prepare_entrant(root, "overhead", ["overhead"])
    for iso in (True, False):
        tag = "sandboxed" if iso else "unsandboxed"
        h = Helper(root, "overhead", isolate=iso)
        h.selfloop([true], 50)
        out[f"{tag}: native loop inside the helper (no IPC per sample)"] = q(h.selfloop([true], n))
        hv, rv = [], []
        gc.disable()
        for _ in range(n):
            total, rt, _ = h.run([true], env)
            hv.append(total)
            rv.append(rt)
        gc.enable()
        out[f"{tag}: per-request, time reported by the helper (what a sample records)"] = q(hv)
        out[f"{tag}: per-request, coordinator round trip (IPC + Python, NOT in any sample)"] = q(rv)
        out[f"{tag}: coordinator overhead = round trip - helper time"] = q([r - x for r, x in zip(rv, hv)])
        h.quit()
    v = []
    gc.disable()
    for _ in range(n):
        t = time.perf_counter_ns()
        subprocess.run([true], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        v.append(time.perf_counter_ns() - t)
    gc.enable()
    out["round-1 method: Python subprocess.run from the coordinator (unsandboxed)"] = q(v)
    out["load_after"] = os.getloadavg()
    print(json.dumps(out, indent=1))
    p = os.path.join(root, "private", "results", f"overhead-{time.strftime('%Y%m%dT%H%M%S')}.json")
    json.dump(out, open(p, "w"), indent=1)
    return out


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    opt = {}
    pos = []
    i = 1
    while i < len(a):
        if a[i].startswith("--"):  # every option takes exactly one value
            opt[a[i]] = a[i + 1]
            i += 2
        else:
            pos.append(a[i])
            i += 1
    cmd = a[0]
    dl = int(opt.get("--deadline-ms", DEADLINE_MS))
    if cmd == "init":
        init(pos[0], opt["--bin"])
    elif cmd == "stage":
        stage(pos[0], pos[1:])
    elif cmd == "setup":
        sys.exit(1 if cmd_setup(pos[0], pos[1], opt.get("--entrants")) else 0)
    elif cmd == "validate":
        rows = cmd_validate(pos[0], pos[1], int(opt.get("--attempts", 5)), opt.get("--only"), opt.get("--entrants"), dl)
        sys.exit(0 if all(r["ok"] == r["attempts"] for r in rows) else 1)
    elif cmd == "session":
        cmd_session(pos[0], pos[1], int(opt["--seed"]), int(opt.get("--rounds", 300)), int(opt.get("--warmup", 20)),
                    int(opt.get("--slow-rounds", 60)), int(opt.get("--slow-warmup", 3)), opt.get("--only"), opt.get("--entrants"), dl,
                    opt.get("--label"), opt.get("--kind"))
    elif cmd == "overhead":
        cmd_overhead(pos[0], int(opt.get("--n", 1000)))
    elif cmd == "profile":
        print(sandbox_profile(realp(pos[0]), pos[1]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
