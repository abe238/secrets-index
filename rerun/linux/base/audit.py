#!/usr/bin/env python3
"""Untimed security observation pass. For every case: run it once under strace and record connect() targets and files it
wrote. Then: which files on disk contain a dummy value in plaintext, and which processes are still alive. Dummy data only."""
import json, os, re, subprocess, sys, time

spec = json.load(open("/bench/adapters.json"))
fx = dict(l.rstrip("\n").split("=", 1) for l in open(spec["fixture"]) if "=" in l)
ROOTS = ["/bench/stores", "/bench/home", "/tmp", "/dev/shm", "/run"]
out = {"cases": {}}


def snapshot():
    s = {}
    for r in ROOTS:
        for d, _, fs in os.walk(r):
            for f in fs:
                p = os.path.join(d, f)
                try:
                    st = os.lstat(p)
                    s[p] = (st.st_mtime_ns, st.st_size)
                except OSError:
                    pass
    return s


for c in spec["cases"]:
    env = {**spec["base_env"], **c.get("env", {})}
    before = snapshot()
    st = "/tmp/audit.strace"
    p = subprocess.run(["/usr/bin/strace", "-f", "-qq", "-e", "trace=connect", "-o", st] + c["argv"], env=env, cwd=c.get("cwd"),
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    inet, unix = set(), set()
    for line in open(st, errors="replace"):
        m = re.search(r'sa_family=AF_INET6?, sin6?_port=htons\((\d+)\).*?(?:inet_addr\("([^"]+)"\)|inet_pton\(AF_INET6, "([^"]+)")', line)
        if m:
            res = line.rsplit("=", 1)[-1].strip()
            inet.add(f"{m.group(2) or m.group(3)}:{m.group(1)} -> {res}")
        m = re.search(r'sa_family=AF_UNIX, sun_path=@?"([^"]+)"', line)
        if m:
            unix.add(m.group(1) + " -> " + line.rsplit("=", 1)[-1].strip())
    after = snapshot()
    wrote = sorted(p_ for p_ in after if p_ != st and before.get(p_) != after[p_])
    out["cases"][c["id"]] = {"rc": p.returncode, "connect_inet": sorted(inet), "connect_unix": sorted(unix), "files_written": wrote[:15]}

needle = fx["BENCH_TOKEN_01"].encode()
plain = []
for r in ROOTS + ["/bench"]:
    for d, _, fs in os.walk(r):
        for f in fs:
            p = os.path.join(d, f)
            try:
                if os.path.getsize(p) < 50_000_000 and needle in open(p, "rb").read():
                    plain.append(p)
            except OSError:
                pass
out["files_with_plaintext_dummy_value"] = sorted(set(plain))
out["processes_alive"] = subprocess.run(["ps", "-eo", "pid,etimes,rss,args", "--no-headers"], capture_output=True, text=True).stdout.splitlines()
listen = []
for fam in ("tcp", "tcp6"):
    try:
        for line in open(f"/proc/net/{fam}").read().splitlines()[1:]:
            f = line.split()
            if f[3] == "0A":
                listen.append(f"{fam} {f[1]}")
    except OSError:
        pass
out["listening_sockets_hex"] = listen
json.dump(out, open(sys.argv[1], "w"), indent=1)
print("audit written", sys.argv[1])
