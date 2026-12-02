#!/usr/bin/env python3
"""secretsindex verify: recompute every published table and claim verdict from the shipped raw data and diff
them against the shipped outputs. Python 3 standard library only. Exit 0 only if everything matches.

  python3 verify.py                 everything (4 to 7 minutes on an Apple M5 Pro, most of it the claim bootstraps)
  python3 verify.py --quick         skip the claim bootstraps (tables, recomputes, waiver diff, pins only)
  python3 verify.py --only m5,vps   limit the per-machine checks (m5, air, vps, vps-strict)
  python3 verify.py --keep DIR      keep the decompressed data and regenerated outputs in DIR

What it checks, in order:
  1. data integrity: every file in data/v03/MANIFEST.json exists and its sha256 (attempts after gunzip) matches
  2. pins: harness/stats.py and harness/coord.py hashes; every session's harness_sha256 (coord.py) and
     cases_sha256 equal the shipped harness and cases files; session counts and kinds per machine
  3. stats tables: harness/stats.py (byte-identical to the one that made the published tables) on the data,
     compared byte for byte with expected/stats_*.txt (and stats_vps.json)
  4. independent recomputes (analysis/recompute_m5.py, recompute_air.py; they do not import stats.py)
  5. VPS waiver: analysis/vps_waiver_diff.py (only load_rule.discard and the waiver note differ), and
     analysis/vps-steal/loadcheck.py and paired.py on data/v03/vps-raw against loadcheck_11main.out and
     paired_11main.txt (the numbers in PROTOCOL.md v0.3.1)
  6. harness/test_stats.py
  7. claims: analysis/claims.py per machine (stats.compare plus an independent bootstrap), compared byte for
     byte with expected/claims_*.json, then analysis/claims_report.py and analysis/headline.py outputs
     (expected/claims_tables*.md, expected/headline.md, and the copy of headline.md inside README.md)
Nothing is written inside the repository; all output goes to a temporary directory.
"""
import argparse, contextlib, glob, gzip, hashlib, importlib, io, json, os, shutil, subprocess, sys, tempfile, time

REPO = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(REPO, "data", "v03")
EXP = os.path.join(REPO, "expected")
PY = [sys.executable, "-I", "-B"]
PINS = {  # the files that produced the published data and tables (also recorded in RERUN.md)
    "harness/stats.py": "c1fb7df20cc538998ea4bce8dcc9cd8db5f5476a35dd825278d79b14416ed24c",
    "harness/coord.py": "2c71a0d1eea92bf9519b9fce280af8d9afbf34f1df83381a1d3c118f318c51ae",
    "harness/gen_cases.py": "ce389bdbf9d39320156a153b7915d419e0dec08d73c12df68a5ea9e3f2fbe665",
}
# check name -> (data dir, machine label in session names, sessions, kinds, cases file)
MACH = {
    "m5": ("m5", "m5", 15, {"main": 5, "par20": 5, "cold": 5}, "cases-mac.json"),
    "air": ("air", "air", 15, {"main": 5, "par20": 5, "cold": 5}, "cases-mac.json"),
    "vps": ("vps", "vps", 21, {"main": 11, "par20": 5, "cold": 5}, "cases-linux.json"),
    "vps-strict": ("vps-raw", "vps", 21, {"main": 11, "par20": 5, "cold": 5}, "cases-linux.json"),
}
RESULTS = []


def sha(b):
    return hashlib.sha256(b).hexdigest()


def check(name, ok, detail=""):
    RESULTS.append((name, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""), flush=True)
    return ok


def first_diff(a, b):
    al, bl = a.splitlines(), b.splitlines()
    for i, (x, y) in enumerate(zip(al, bl)):
        if x != y:
            return f"first difference at line {i + 1}: got {x[:120]!r} expected {y[:120]!r}"
    return f"line counts differ: got {len(al)}, expected {len(bl)}"


def same_file(name, got_bytes, exp_path):
    if not os.path.exists(exp_path):
        return check(name, False, f"missing expected file {os.path.relpath(exp_path, REPO)}")
    exp = open(exp_path, "rb").read()
    if got_bytes == exp:
        return check(name, True, f"byte-identical to {os.path.relpath(exp_path, REPO)}")
    return check(name, False, first_diff(got_bytes.decode("utf-8", "replace"), exp.decode("utf-8", "replace")))


def run(args, cwd=None):
    r = subprocess.run(PY + args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return r.returncode, r.stdout, r.stderr


def integrity(tmp):
    """Check the manifest and decompress every session into tmp/<data dir>/session-*/attempts.jsonl."""
    man_p = os.path.join(DATA, "MANIFEST.json")
    if not os.path.exists(man_p):
        check("data present", False, "data/v03/MANIFEST.json missing: is this a full clone?")
        return False
    man = json.load(open(man_p))
    bad, n = [], 0
    for rel, h in sorted(man.items()):
        src = os.path.join(DATA, rel)
        if rel.endswith("attempts.jsonl"):
            src += ".gz"
            if not os.path.exists(src):
                bad.append(f"missing {rel}.gz")
                continue
            with gzip.open(src, "rb") as f:
                b = f.read()
        else:
            if not os.path.exists(src):
                bad.append(f"missing {rel}")
                continue
            b = open(src, "rb").read()
        if sha(b) != h:
            bad.append(f"sha256 mismatch {rel}")
            continue
        dst = os.path.join(tmp, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "wb").write(b)
        n += 1
    on_disk = {os.path.relpath(p, DATA) for p in glob.glob(DATA + "/*/session-*/*")}
    listed = {r + ".gz" if r.endswith("attempts.jsonl") else r for r in man}
    extra = sorted(on_disk - listed)
    if extra:
        bad.append(f"files not in the manifest: {extra[:5]}")
    return check("data integrity (manifest sha256, gunzip)", not bad, "; ".join(bad[:5]) if bad else f"{n} files")


def pins(tmp, which):
    ok = True
    for rel, h in PINS.items():
        got = sha(open(os.path.join(REPO, rel), "rb").read())
        ok &= check(f"pin {rel}", got == h, got[:12] + " (expected " + h[:12] + ")" if got != h else h[:12])
    coord = sha(open(os.path.join(REPO, "harness/coord.py"), "rb").read())
    for key in which:
        ddir, label, n, kinds, cases = MACH[key]
        dirs = sorted(glob.glob(f"{tmp}/{ddir}/session-*-{label}-v03-*"))
        cs = sha(open(os.path.join(DATA, ddir, cases), "rb").read())
        metas = [json.load(open(d + "/session.json")) for d in dirs]
        got_k = {}
        for m in metas:
            got_k[m.get("kind")] = got_k.get(m.get("kind"), 0) + 1
        probs = []
        if len(dirs) != n:
            probs.append(f"{len(dirs)} sessions, expected {n}")
        if got_k != kinds:
            probs.append(f"kinds {got_k}, expected {kinds}")
        probs += [f"{m['session']}: coord.py hash differs" for m in metas if m.get("harness_sha256", {}).get("coord.py") != coord]
        probs += [f"{m['session']}: cases_sha256 differs from {cases}" for m in metas if m.get("cases_sha256") != cs]
        ok &= check(f"{key}: sessions, kinds, harness and cases pins", not probs, "; ".join(probs[:3]) if probs else
                    f"{len(dirs)} sessions {kinds}")
    return ok


def session_dirs(tmp, key):
    ddir, label = MACH[key][:2]
    return sorted(glob.glob(f"{tmp}/{ddir}/session-*-{label}-v03-*"))


def stats_tables(tmp, out, which):
    for key in which:
        dirs = session_dirs(tmp, key)
        name = {"vps-strict": "vps_strict"}.get(key, key)
        extra = ["--json", os.path.join(out, f"stats_{name}.json")] if key.startswith("vps") else []
        rc, so, se = run([os.path.join(REPO, "harness/stats.py"), "table"] + dirs + extra)
        if rc != 0:
            check(f"{key}: stats.py table", False, se.decode()[-300:])
            continue
        same_file(f"{key}: stats.py table", so, os.path.join(EXP, f"stats_{name}.txt"))
        if extra:
            same_file(f"{key}: stats.py table --json", open(extra[1], "rb").read(), os.path.join(EXP, f"stats_{name}.json"))


def recomputes(tmp, out, which):
    for key in ("m5", "air"):
        if key not in which:
            continue
        o = os.path.join(out, f"recompute_{key}.md")
        rc, so, se = run([os.path.join(REPO, f"analysis/recompute_{key}.py"), os.path.join(tmp, key),
                          os.path.join(EXP, f"stats_{key}.txt"), o])
        if rc != 0 or not os.path.exists(o):
            check(f"{key}: independent recompute", False, se.decode()[-300:])
            continue
        same_file(f"{key}: independent recompute (no stats.py import)", open(o, "rb").read(),
                  os.path.join(EXP, f"recompute_{key}.md"))


def waiver(tmp):
    rc, so, se = run([os.path.join(REPO, "analysis/vps_waiver_diff.py"), os.path.join(tmp, "vps-raw"), os.path.join(tmp, "vps")])
    last = so.decode().strip().splitlines()[-1] if so.strip() else se.decode()[-200:]
    check("vps vs vps-raw: only the load-rule waiver differs", rc == 0, last[:160])


def vps_steal(tmp):
    """The two v0.3.1 waiver inputs in analysis/vps-steal, regenerated from data/v03/vps-raw (the unwaived data)."""
    for script, exp in (("loadcheck.py", "loadcheck_11main.out"), ("paired.py", "paired_11main.txt")):
        rc, so, se = run([os.path.join(REPO, "analysis/vps-steal", script), os.path.join(tmp, "vps-raw")])
        if rc != 0:
            check(f"vps-strict: vps-steal/{script}", False, se.decode()[-300:])
            continue
        same_file(f"vps-strict: vps-steal/{script} -> {exp}", so, os.path.join(REPO, "analysis/vps-steal", exp))


def test_stats():
    rc, so, se = run([os.path.join(REPO, "harness/test_stats.py")], cwd=os.path.join(REPO, "harness"))
    check("harness/test_stats.py", rc == 0, (so + se).decode().strip().splitlines()[-1][:120] if (so + se).strip() else "")


def claims(tmp, out, which):
    """Run analysis/claims.py in-process. stats.case_table is memoized per session list: claims.py calls
    stats.compare once per pair and compare rebuilds the same table every time, which only costs time. The
    byte comparison with the published claims files is what shows the memo changes nothing."""
    sys.path.insert(0, os.path.join(REPO, "harness"))
    sys.path.insert(0, os.path.join(REPO, "analysis"))
    sys.dont_write_bytecode = True
    stats = importlib.import_module("stats")
    orig = stats.case_table
    memo = {}

    def case_table(sessions):
        hit = memo.get(id(sessions))
        if hit is None or hit[0] is not sessions:
            hit = memo[id(sessions)] = (sessions, orig(sessions))
        return hit[1]

    stats.case_table = case_table
    cl = importlib.import_module("claims")
    for key in which:
        ddir, label = MACH[key][:2]
        name = {"vps-strict": "vps_strict"}.get(key, key)
        dst = os.path.join(out, f"claims_{name}.json")
        t0 = time.time()
        argv, sys.argv = sys.argv, ["claims.py", label, os.path.join(tmp, ddir), dst]
        log = io.StringIO()
        try:
            with contextlib.redirect_stdout(log):
                cl.main()
        except Exception as e:  # report and continue with the other machines
            check(f"{key}: claims.py", False, repr(e)[:200])
            continue
        finally:
            sys.argv = argv
            memo.clear()
        open(os.path.join(out, f"claims_{name}.log"), "w").write(log.getvalue())
        same_file(f"{key}: claims.py verdicts ({time.time() - t0:.0f} s)", open(dst, "rb").read(),
                  os.path.join(EXP, f"claims_{name}.json"))
    stats.case_table = orig
    # markdown tables: the published m5+air file, plus the packaging-time vps files
    reports = [("claims_tables.md", ["m5", "air"]), ("claims_tables_vps.md", ["vps"]),
               ("claims_tables_vps_strict.md", ["vps_strict"])]
    have = {{"vps-strict": "vps_strict"}.get(k, k) for k in which}
    for fname, machs in reports:
        if not set(machs) <= have:
            continue
        rc, so, se = run([os.path.join(REPO, "analysis/claims_report.py"), out] + machs)
        if rc != 0:
            check(f"claims_report.py {fname}", False, se.decode()[-300:])
            continue
        same_file(f"claims_report.py -> {fname}", so, os.path.join(EXP, fname))
    if {"m5", "air", "vps", "vps_strict"} <= have:
        rc, so, se = run([os.path.join(REPO, "analysis/headline.py"), out])
        if rc != 0:
            check("headline.py", False, se.decode()[-300:])
            return
        same_file("headline.py -> expected/headline.md", so, os.path.join(EXP, "headline.md"))
        readme = open(os.path.join(REPO, "README.md"), "rb").read()
        check("README.md carries expected/headline.md verbatim", so.strip() in readme)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--quick", action="store_true", help="skip the claim bootstraps")
    ap.add_argument("--only", default="m5,air,vps,vps-strict", help="comma list of m5, air, vps, vps-strict")
    ap.add_argument("--keep", help="directory to keep decompressed data and regenerated outputs in")
    a = ap.parse_args()
    which = [w for w in a.only.split(",") if w]
    unknown = [w for w in which if w not in MACH]
    if unknown:
        sys.exit(f"unknown machine(s) {unknown}; choose from {sorted(MACH)}")
    if "vps" in which and "vps-strict" not in which or "vps-strict" in which and "vps" not in which:
        print("note: the waiver diff runs only when both vps and vps-strict are selected")
    print(f"secretsindex verify: Python {sys.version.split()[0]}, machines {which}", flush=True)
    base = a.keep or tempfile.mkdtemp(prefix="secretsindex-verify-")
    tmp, out = os.path.join(base, "data"), os.path.join(base, "out")
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    try:
        if integrity(tmp):
            pins(tmp, which)
            stats_tables(tmp, out, which)
            recomputes(tmp, out, which)
            if "vps" in which and "vps-strict" in which:
                waiver(tmp)
            if "vps-strict" in which:
                vps_steal(tmp)
            test_stats()
            if not a.quick:
                claims(tmp, out, which)
    finally:
        if not a.keep:
            shutil.rmtree(base, ignore_errors=True)
    failed = [n for n, ok in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(failed)} of {len(RESULTS)} checks passed in {time.time() - t0:.0f} s"
          + (" (claims skipped: --quick)" if a.quick else ""))
    if failed:
        print("FAILED: " + "; ".join(failed))
        sys.exit(1)
    if a.quick or set(which) != set(MACH):
        print("OK: every check that ran matches. Not a full verify: run python3 verify.py with no options for that.")
    else:
        print("OK: every published number recomputed from the raw data matches.")


if __name__ == "__main__":
    main()
