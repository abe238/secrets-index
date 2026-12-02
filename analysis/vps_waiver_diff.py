#!/usr/bin/env python3
"""Show that data/v03/vps (load rule waived) differs from data/v03/vps-raw (as recorded) ONLY in
session.json load_rule.discard and the added load_rule_waived note. Exit 1 on any other difference.

Usage: python3 -I -B analysis/vps_waiver_diff.py [RAW_DIR WAIVED_DIR]
Defaults: data/v03/vps-raw data/v03/vps. Works on the shipped .gz files or on plain attempts.jsonl.
"""
import glob, gzip, hashlib, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def attempts_sha(d):
    for name, op in (("attempts.jsonl.gz", gzip.open), ("attempts.jsonl", open)):
        p = os.path.join(d, name)
        if os.path.exists(p):
            with op(p, "rb") as f:
                return hashlib.sha256(f.read()).hexdigest()
    return None


def diff(a, b, path=""):
    """Every path where two parsed JSON values differ (missing keys included)."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            p = f"{path}.{k}" if path else k
            if k not in a:
                out.append((p, "<absent>", b[k]))
            elif k not in b:
                out.append((p, a[k], "<absent>"))
            else:
                out += diff(a[k], b[k], p)
        return out
    return [] if a == b else [(path, a, b)]


def main():
    raw_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "data/v03/vps-raw")
    wai_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "data/v03/vps")
    bad = []
    raw = {os.path.basename(d): d for d in glob.glob(raw_dir + "/session-*")}
    wai = {os.path.basename(d): d for d in glob.glob(wai_dir + "/session-*")}
    if set(raw) != set(wai) or not raw:
        bad.append(f"session sets differ or are empty: only raw {sorted(set(raw) - set(wai))}, only waived {sorted(set(wai) - set(raw))}")
    for cf in sorted(glob.glob(raw_dir + "/cases-*.json")):
        other = os.path.join(wai_dir, os.path.basename(cf))
        if not os.path.exists(other) or open(cf, "rb").read() != open(other, "rb").read():
            bad.append(f"cases file differs: {os.path.basename(cf)}")
    print(f"{'session':46s} {'kind':5s} {'over/rounds':>11s} {'raw discard':>11s} {'waived discard':>14s}")
    kept = {"raw": 0, "waived": 0}
    mains = 0
    for name in sorted(set(raw) & set(wai)):
        r, w = raw[name], wai[name]
        if attempts_sha(r) is None or attempts_sha(r) != attempts_sha(w):
            bad.append(f"{name}: attempts differ or are missing")
        jr, jw = json.load(open(r + "/session.json")), json.load(open(w + "/session.json"))
        for path, va, vb in diff(jr, jw):
            if path == "load_rule.discard" and va is True and vb is False:
                continue
            if path == "load_rule_waived" and va == "<absent>":
                note = vb
                lr = jr["load_rule"]
                if not (isinstance(note, dict) and note.get("original_discard") == lr["discard"]
                        and note.get("rounds_over") == lr["rounds_over"] and note.get("rounds") == lr["rounds"]):
                    bad.append(f"{name}: load_rule_waived does not restate the recorded load rule: {note}")
                continue
            bad.append(f"{name}: unexpected difference at {path}: raw {va!r} vs waived {vb!r}")
        lr = jr["load_rule"]
        if jr.get("kind") == "main":
            mains += 1
            kept["raw"] += not lr["discard"]
            kept["waived"] += not jw["load_rule"]["discard"]
        print(f"{name:46s} {str(jr.get('kind')):5s} {str(lr['rounds_over']) + '/' + str(lr['rounds']):>11s} "
              f"{str(lr['discard']):>11s} {str(jw['load_rule']['discard']):>14s}")
    print(f"\nmain sessions: {mains}; kept under the protocol's load rule (strict): {kept['raw']}; kept as published (waived): {kept['waived']}")
    if bad:
        print("\nFAIL: differences beyond the waiver:")
        for b in bad:
            print("  -", b)
        sys.exit(1)
    print("OK: the only differences are load_rule.discard (true -> false) and the added load_rule_waived note; "
          "attempts and cases files are byte-identical.")


if __name__ == "__main__":
    main()
