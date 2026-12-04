#!/usr/bin/env python3
"""verify_edition.py   (secrets-index edition v0.5; standard library only; read-only on the repo)

Checks, and prints one line per check (exit 1 if any fails):
  1. every session in data/v05/m5 ran the edition's coord.py (sha256 of editions/v0.5/harness/coord.py), one cases
     file (data/v05/m5/cases-mac.json, by sha256), edition "v0.5", kind main/par20/cold, and the M5 label;
  2. the cases file names the entrant files it was built from, and each one in kit/entrants/ still has that sha256;
  3. the published tables re-derive: summarize.py over data/v05/m5 (attempts decompressed into a temp dir) gives files
     byte-identical to expected-v0.5/ (stats_m5.txt, stats_m5.json, compare.json, flags.json, sessions.json, SUMMARY.md);
  4. the earlier editions are untouched: verify.py passes (v0.3.1), and git shows no change under expected/, data/v03/,
     harness/, verify.py, PROTOCOL.md (v0.3.1) or expected-v0.4/, data/v04/, editions/v0.4/ (v0.4).
"""
import glob, gzip, hashlib, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(REPO, "data", "v05", "m5")
EXP = os.path.join(REPO, "expected-v0.5")
FILES = ("stats_m5.txt", "stats_m5.json", "compare.json", "flags.json", "sessions.json", "SUMMARY.md")
ok_all = True


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check(name, ok, detail=""):
    global ok_all
    ok_all &= bool(ok)
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + (f": {detail}" if detail else ""))


def main():
    coord = sha(os.path.join(HERE, "harness", "coord.py"))
    cases = os.path.join(DATA, "cases-mac.json")
    dirs = sorted(glob.glob(os.path.join(DATA, "session-*-m5-v05-*")))
    check("sessions present", dirs, f"{len(dirs)} in {os.path.relpath(DATA, REPO)}")
    check("cases file present", os.path.isfile(cases))
    if not dirs or not os.path.isfile(cases):
        print("VERIFY FAILED")
        sys.exit(1)
    csha = sha(cases)
    probs = []
    for d in dirs:
        m = json.load(open(os.path.join(d, "session.json")))
        if m.get("harness_sha256", {}).get("coord.py") != coord:
            probs.append(f"{os.path.basename(d)}: coord.py {m.get('harness_sha256')}")
        if m.get("cases_sha256") != csha:
            probs.append(f"{os.path.basename(d)}: cases {m.get('cases_sha256', '')[:12]}")
        if m.get("edition") != "v0.5" or m.get("kind") not in ("main", "par20", "cold"):
            probs.append(f"{os.path.basename(d)}: edition {m.get('edition')} kind {m.get('kind')}")
        if not d.endswith(f"-m5-v05-{m.get('kind')}"):
            probs.append(f"{os.path.basename(d)}: label does not match kind")
    check("one coord.py, one cases file, edition v0.5, labels", not probs, "; ".join(probs[:5]) or f"coord {coord[:12]}, cases {csha[:12]}")

    spec = json.load(open(cases))
    ef = spec.get("edition_changes", {}).get("entrant_files", {})
    eprobs = [f"{n}: {x['file']}" for n, x in ef.items()
              if not os.path.isfile(os.path.join(REPO, x["file"])) or sha(os.path.join(REPO, x["file"])) != x["sha256"]]
    check("entrant files unchanged since the cases file was built", ef and not eprobs, "; ".join(eprobs) or f"{len(ef)} files")

    tmp = tempfile.mkdtemp(prefix="si-v05-verify-")
    try:
        sd = []
        for d in dirs:
            t = os.path.join(tmp, "s", os.path.basename(d))
            os.makedirs(t)
            shutil.copy(os.path.join(d, "session.json"), t)
            with gzip.open(os.path.join(d, "attempts.jsonl.gz"), "rb") as f, open(os.path.join(t, "attempts.jsonl"), "wb") as g:
                shutil.copyfileobj(f, g)
            sd.append(t)
        out = os.path.join(tmp, "out")
        n = json.load(open(os.path.join(EXP, "sessions.json")))["sessions"] if os.path.isfile(os.path.join(EXP, "sessions.json")) else []
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "summarize.py"), out] + sd, capture_output=True, text=True)
        check("summarize.py ran", r.returncode in (0, 10), f"rc {r.returncode} {r.stderr.strip()[-200:]}")
        for fn in FILES:
            a, b = os.path.join(out, fn), os.path.join(EXP, fn)
            same = os.path.isfile(a) and os.path.isfile(b) and open(a, "rb").read() == open(b, "rb").read()
            check(f"expected-v0.5/{fn} re-derives byte for byte", same)
        check("expected-v0.5/sessions.json lists every session dir", sorted(x["session"] for x in n) ==
              sorted(os.path.basename(d)[len("session-"):] for d in dirs))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    r = subprocess.run([sys.executable, "-I", os.path.join(REPO, "verify.py")], capture_output=True, text=True, cwd=REPO)
    check("v0.3.1: verify.py passes", r.returncode == 0, (r.stdout.strip().splitlines() or ["(no output)"])[-1])
    r = subprocess.run(["git", "-C", REPO, "status", "--porcelain", "--", "expected", "data/v03", "harness", "verify.py",
                        "PROTOCOL.md", "expected-v0.4", "data/v04", "editions/v0.4"], capture_output=True, text=True)
    check("v0.3.1 and v0.4: no change under expected/, data/v03/, harness/, verify.py, PROTOCOL.md, expected-v0.4/, "
          "data/v04/, editions/v0.4/", r.returncode == 0 and not r.stdout.strip(), r.stdout.strip()[:200])
    print("VERIFY " + ("OK" if ok_all else "FAILED"))
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
