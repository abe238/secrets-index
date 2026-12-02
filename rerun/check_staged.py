#!/usr/bin/env python3
"""Compare the tools staged in a run root with the artifacts that ran in a published session.

Usage: python3 rerun/check_staged.py RUNROOT SESSION_JSON
  e.g. python3 rerun/check_staged.py /private/tmp/si-run data/v03/m5/session-20261202T015834-seed20-m5-v03-main/session.json
Prints MATCH, DIFFER or MISSING for every recorded artifact under tools/. Exit 1 if any rival artifact differs or is
missing (author artifacts, secrets-fast*, secrets-bash and age140, are reported but do not fail: GAPS.md 1 and 5).
"""
import hashlib, json, os, sys

AUTHOR_OR_MANUAL = ("secrets-fast/", "secrets-fast-nd/", "secrets-bash/", "age140/")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    runroot, sj = sys.argv[1], sys.argv[2]
    cases = json.load(open(sj))["cases"]
    rec = {}
    for ci in cases.values():
        a, h = ci.get("artifact") or "", ci.get("artifact_sha256")
        if h and "/tools/" in a:
            rec[a.split("/tools/", 1)[1]] = h
    bad = 0
    for rel, h in sorted(rec.items()):
        p = os.path.join(runroot, "tools", rel)
        state = "MISSING" if not os.path.exists(p) else ("MATCH" if sha(p) == h else "DIFFER")
        soft = rel.startswith(AUTHOR_OR_MANUAL)
        bad += state != "MATCH" and not soft
        print(f"{state:8s} {rel}" + ("   (author or manual staging; not judged)" if soft and state != "MATCH" else ""))
    print(f"\n{len(rec)} recorded artifacts; rival mismatches: {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
