#!/usr/bin/env python3
"""Benchmark runner for secret-read tools. DUMMY DATA ONLY.

  runner.py mkfixture FIXTURE.env            # 50 dummy NAME=value lines + one 4 KB value
  runner.py run ADAPTERS.json OUT_DIR [--n 300] [--warmup 20]

ADAPTERS.json:
  {"fixture": "path/to/fixture.env",
   "base_env": {"PATH": "...", "HOME": "..."},          # the ONLY environment a case gets, plus its own "env"
   "cases": [{"id": "sops-age-get1", "tool": "sops", "version": "3.13.3",
              "backend": "soft|se|keychain|server|daemon", "op": "get1|get5|get1big|run1",
              "argv": ["/abs/tool", "..."], "env": {}, "cwd": "/abs/dir",
              "expect": ["BENCH_TOKEN_01"],              # names whose fixture values must be in stdout
              "masked": false,                           # true: the value must NOT be in stdout (a redaction mark is)
              "notes": "how it was configured"}]}

What one sample is: a fresh process per call (no shell), stdout captured, wall time from just before spawn until the
process has exited and its stdout is read. Every sample is checked: exit code 0 and the expected dummy values present
(get1/get1big: stdout minus one trailing newline must EQUAL the value). A case that fails validation is not timed.
Cases are interleaved in a new random order every round, so load drift hits all of them alike. A built-in case
"floor" (/usr/bin/true) shows the cost of starting any process on this machine. Values are never printed.
"""
import json, os, platform, random, statistics, subprocess, sys, time

OPS = ("get1", "get5", "get1big", "run1")


def mkfixture(path):
    lines = [f"BENCH_TOKEN_{i:02d}={os.urandom(20).hex()}" for i in range(1, 51)]
    lines.append("BENCH_BIG_4K=" + os.urandom(2048).hex())
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {path}: {len(lines)} dummy names")


def load_fixture(path):
    out = {}
    for line in open(path):
        k, _, v = line.rstrip("\n").partition("=")
        if k:
            out[k] = v
    return out


def check(case, fx, rc, stdout):
    if rc != 0:
        return f"exit {rc}"
    text = stdout.decode("utf-8", "replace")
    names = case.get("expect", [])
    if case.get("masked"):
        return "value present although masked" if any(fx[n] in text for n in names) else None
    if case["op"] in ("get1", "get1big"):
        got = text[:-1] if text.endswith("\n") else text
        return None if got == fx[names[0]] else "stdout is not exactly the value"
    return None if all(fx[n] in text for n in names) else "an expected value is missing"


def once(case, env):
    t = time.perf_counter_ns()
    p = subprocess.run(case["argv"], env=env, cwd=case.get("cwd"), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return time.perf_counter_ns() - t, p.returncode, p.stdout


def pct(v, q):
    return v[min(len(v) - 1, max(0, int(round(q * len(v))) - 1))]


def machine():
    m = {"platform": platform.platform(), "machine": platform.machine(), "cpus": os.cpu_count(),
         "python": platform.python_version()}
    try:
        if sys.platform == "darwin":
            m["model"] = subprocess.run(["/usr/sbin/sysctl", "-n", "machdep.cpu.brand_string"],
                                        capture_output=True, text=True).stdout.strip()
        else:
            for line in open("/proc/cpuinfo"):
                if line.startswith("model name"):
                    m["model"] = line.split(":", 1)[1].strip()
                    break
    except OSError:
        pass
    return m


def run(adapters_path, out_dir, n, warmup):
    spec = json.load(open(adapters_path))
    fx = load_fixture(spec["fixture"])
    base = dict(spec.get("base_env", {}))
    cases = [{"id": "floor", "tool": "(process start)", "version": "-", "backend": "-", "op": "floor",
              "argv": ["/usr/bin/true"], "expect": [], "notes": "cost of starting any process"}] + spec["cases"]
    envs, live, failed = {}, [], []
    for c in cases:
        assert c["op"] in OPS + ("floor",), c["id"]
        envs[c["id"]] = {**base, **c.get("env", {})}
        try:
            _, rc, so = once(c, envs[c["id"]])
            err = None if c["op"] == "floor" and rc == 0 else check(c, fx, rc, so) if c["op"] != "floor" else f"exit {rc}"
        except OSError as e:
            err = f"spawn failed: {e.strerror}"
        print(f"validate {c['id']:40s} {'PASS' if err is None else 'FAIL: ' + err}")
        (live if err is None else failed).append(c if err is None else {"id": c["id"], "why": err})
    os.makedirs(out_dir, exist_ok=True)
    load0 = os.getloadavg()
    for _ in range(warmup):
        for c in live:
            once(c, envs[c["id"]])
    ns = {c["id"]: [] for c in live}
    bad = {c["id"]: 0 for c in live}
    with open(os.path.join(out_dir, "samples.jsonl"), "w") as f:
        for i in range(n):
            order = live[:]
            random.shuffle(order)
            for c in order:
                t, rc, so = once(c, envs[c["id"]])
                ok = (rc == 0) if c["op"] == "floor" else check(c, fx, rc, so) is None
                bad[c["id"]] += not ok
                if ok:
                    ns[c["id"]].append(t)
                f.write(json.dumps({"id": c["id"], "i": i, "ns": t, "ok": ok}) + "\n")
    rows = []
    for c in live:
        v = sorted(x / 1e6 for x in ns[c["id"]])
        if not v:
            failed.append({"id": c["id"], "why": "every timed sample failed"})
            continue
        rows.append({k: c.get(k) for k in ("id", "tool", "version", "backend", "op", "masked", "notes")} | {
            "n": len(v), "failed_samples": bad[c["id"]], "min_ms": round(v[0], 3), "p50_ms": round(statistics.median(v), 3),
            "p95_ms": round(pct(v, 0.95), 3), "p99_ms": round(pct(v, 0.99), 3), "max_ms": round(v[-1], 3),
            "mean_ms": round(statistics.fmean(v), 3)})
    summary = {"machine": machine(), "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "n": n, "warmup": warmup,
               "load_before": load0, "load_after": os.getloadavg(), "rows": rows, "not_timed": failed}
    json.dump(summary, open(os.path.join(out_dir, "summary.json"), "w"), indent=1)
    print(f"\n{'case':40s} {'op':8s} {'p50':>9s} {'p99':>9s}  n   (ms)")
    for r in sorted(rows, key=lambda r: (r["op"], r["p50_ms"])):
        print(f"{r['id']:40s} {r['op']:8s} {r['p50_ms']:9.2f} {r['p99_ms']:9.2f}  {r['n']}")
    for x in failed:
        print(f"NOT TIMED {x['id']}: {x['why']}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "mkfixture":
        mkfixture(a[1])
    elif len(a) >= 3 and a[0] == "run":
        opt = dict(zip(a[3::2], a[4::2]))
        run(a[1], a[2], int(opt.get("--n", 300)), int(opt.get("--warmup", 20)))
    else:
        sys.exit(__doc__)
