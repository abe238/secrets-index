#!/usr/bin/env python3
"""Mode-for-mode claim table (protocol v0.3). Read-only on results/. Writes only claims_<machine>.json next to this file.

Primary numbers: harness/stats.py compare() (imported, sessions loaded once).
Cross-check: an independent pairing + block bootstrap written here (different seed), never importing stats.py internals.
Run: python3 -I -B claims.py MACHINE SESSION_PARENT_DIR [OUT_JSON]
  MACHINE is m5, air or vps (the label inside the session dir names). SESSION_PARENT_DIR holds the session-* dirs
  with plain attempts.jsonl files (verify.py decompresses the shipped .gz into a temp dir and passes it).
  Default OUT_JSON: claims_<MACHINE>.json next to this file.
secretsindex packaging change: only ROOT, the session dir and the output path became parameters (the original
hardcoded one machine's absolute path). verify.py proves the outputs still match the published claims_*.json.
"""
import glob, json, math, os, random, statistics, sys

sys.dont_write_bytecode = True
ROOT = os.environ.get("SECRETSINDEX_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT + "/harness")
import stats  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))

# recipient type per (tool, config) for chip rows (from session.json notes and FAIRNESS.md M2)
RTYPE = {("secrets-fast", "se-tag"): "piv-p256", ("secrets-fast", "se-p256tag"): "p256tag",
         ("secrets-fast", "se-tagv2"): "p256tagv2", ("fnox", "se-tag"): "p256tag", ("fnox", "se-tagv2"): "p256tagv2",
         ("fnox", "se-tag-daemon"): "p256tag", ("sops", "se-tag"): "p256tag", ("sops", "se-tagv2"): "p256tagv2",
         ("age", "se-tag"): "piv-p256", ("age", "se-p256tag"): "p256tag", ("age", "se-tagv2"): "p256tagv2",
         ("rage", "se-p256tag"): "p256tag", ("rage", "se-tagv2"): "p256tagv2"}


def shape(cid):
    return cid.split(".", 2)[2]


def bucket(c):
    t, cfg, k, res = c["tool"], c["config"], c["key_at_rest"], c["resident"]
    if c["op"] == "floor":
        return "floor"
    if c["author"]:
        if t == "secrets-fast" and cfg in ("soft", "soft-nodefault", "soft-shcomp"):
            return "ours-soft"
        if t == "secrets-fast" and cfg.startswith("se-"):
            return "ours-chip"
        return "author-other"  # secrets-bash.*, secrets-fast.pwkey
    if k == "plaintext file":
        return "rival-soft"
    if k.startswith("Secure Enclave"):
        return "rival-chip-cache" if res != "none" else "rival-chip"
    if k == "OS keychain":
        return "rival-keychain"
    return "rival-other"  # passphrase-wrapped, server


# ---------------- independent cross-check (no stats.py code) ----------------
def indep_prepare(sessions):
    """sessions: list of (meta, attempts). Returns per-case per-session {(phase, round): ms} for ok timed attempts,
    session medians, plus pass/kind metadata."""
    data = []
    for m, att in sessions:
        if m.get("load_rule", {}).get("discard"):
            continue
        ok = {}
        for x in att:
            if x["p"].endswith("-timed") and x["ok"]:
                ok.setdefault(x["c"], {})[(x["p"], x["r"])] = x["ns"] / 1e6
        data.append((m, ok))
    return data


def kind_ok(m, cid):
    k = m.get("kind")
    if k is None:
        return True
    return (m["cases"].get(cid, {}).get("op") == "par20") == (k == "par20")


def indep_median_of_medians(data, cid):
    sm = [statistics.median(ok[cid].values()) for m, ok in data if kind_ok(m, cid) and ok.get(cid)]
    return statistics.median(sm) if sm else None, len(sm)


def indep_compare(data, a, b, boot=2000, seed=777):
    per = []
    for m, ok in data:
        if not (kind_ok(m, a) and kind_ok(m, b)):
            continue
        if a not in m["cases"] or b not in m["cases"]:
            continue
        pa, pb = m["pass_of"].get(a), m["pass_of"].get(b)
        if pa is None or pb is None:
            continue
        if pa != pb:
            return {"error": "different passes"}
        A, B = ok.get(a, {}), ok.get(b, {})
        blocks = {}
        for key in sorted(set(A) & set(B)):
            blocks.setdefault(key[1] // 10, []).append(A[key] - B[key])
        if blocks:
            per.append(list(blocks.values()))
    if not per:
        return {"error": "no paired rounds"}
    flat = [d for s in per for bl in s for d in bl]
    point = statistics.median(flat)
    rng = random.Random(seed)
    meds = []
    for _ in range(boot):
        pool = []
        for _ in range(len(per)):
            s = per[rng.randrange(len(per))]
            for _ in range(len(s)):
                pool.extend(s[rng.randrange(len(s))])
        meds.append(statistics.median(pool))
    meds.sort()
    lo, hi = meds[int(0.025 * boot)], meds[int(math.ceil(0.975 * boot)) - 1]
    ma, na = indep_median_of_medians(data, a)
    mb, nb = indep_median_of_medians(data, b)
    margin = max(0.5, 0.05 * min(ma, mb))
    if (lo > 0 or hi < 0) and abs(point) > margin:
        v = "A faster" if point < 0 else "B faster"
    elif -margin <= lo and hi <= margin:
        v = "tied"
    else:
        v = "inconclusive"
    return {"point": point, "ci": [lo, hi], "pairs": len(flat), "sessions": len(per), "margin": margin,
            "verdict": v, "med_a": ma, "med_b": mb, "n_sess_a": na, "n_sess_b": nb}


def to_wtl(v):
    return {"A faster": "win", "B faster": "LOSS", "tied": "tie", "inconclusive": "tie"}.get(v, v)


def main():
    if len(sys.argv) < 3:  # data/v03 ships only attempts.jsonl.gz, so there is no usable default
        sys.exit("usage: python3 -I -B claims.py MACHINE SESSION_PARENT_DIR [OUT_JSON]\n"
                 "SESSION_PARENT_DIR needs plain attempts.jsonl files: python3 verify.py --quick --keep DIR, then use DIR/data/<machine dir>")
    mach = sys.argv[1]
    parent = sys.argv[2]
    out_json = sys.argv[3] if len(sys.argv) > 3 else f"{OUT}/claims_{mach}.json"
    dirs = sorted(glob.glob(f"{parent}/session-*-{mach}-v03-*"))
    assert len(dirs) == {"vps": 21}.get(mach, 15), dirs  # vps: 11 main (load rule waived), 5 par20, 5 cold
    sessions = stats.load_sessions(dirs)
    rows, dropped = stats.case_table(sessions)
    R = {r["id"]: r for r in rows}
    cases = {}
    for m, _ in sessions:
        cases.update(m["cases"])
    buckets = {}
    for cid, c in cases.items():
        buckets.setdefault(bucket(c), []).append(cid)
    assert sum(len(v) for v in buckets.values()) == len(cases) == len(rows), (len(cases), len(rows))
    data = indep_prepare(sessions)

    def by_shape(b):
        out = {}
        for cid in buckets.get(b, []):
            out.setdefault(shape(cid), []).append(cid)
        return out

    jobs = []  # (section, ours, rival)
    os_ = by_shape("ours-soft")
    oc = by_shape("ours-chip")
    for sec, b in (("soft", "rival-soft"), ("soft-vs-keychain", "rival-keychain"), ("soft-vs-other", "rival-other")):
        for sh, rivals in by_shape(b).items():
            for ours in os_.get(sh, []):
                if cases[ours]["composition"]:
                    continue
                for rv in rivals:
                    jobs.append((sec, ours, rv))
    for sec, b in (("chip", "rival-chip"), ("chip-vs-cache", "rival-chip-cache")):
        for sh, rivals in by_shape(b).items():
            for ours in oc.get(sh, []):
                if cases[ours]["composition"]:
                    continue
                for rv in rivals:
                    jobs.append((sec, ours, rv))
    # anchors from FAIRNESS.md
    if "secrets-fast.se-tag.get1" in R:  # chip rows exist on macOS only
        jobs.append(("anchor", "secrets-fast.se-tag.get1", "secrets-fast.se-p256tag.get1"))

    results = []
    for sec, a, b in jobs:
        rec = {"section": sec, "a": a, "b": b, "shape": shape(a), "a_med": R[a]["median_ms"], "b_med": R[b]["median_ms"],
               "b_ranked": R[b]["ranked"], "b_reasons": R[b]["not_ranked_because"], "b_resident": cases[b]["resident"],
               "b_key": cases[b]["key_at_rest"], "a_rtype": RTYPE.get((cases[a]["tool"], cases[a]["config"])),
               "b_rtype": RTYPE.get((cases[b]["tool"], cases[b]["config"]))}
        try:
            s = stats.compare(sessions, a, b)
        except (ValueError, TypeError) as e:
            s = {"verdict": "no paired comparison", "error": str(e)}
        rec["stats"] = s
        ind = indep_compare(data, a, b)
        rec["indep"] = ind
        sv = s.get("verdict")
        if "error" in s or sv == "no paired rounds":
            rec["final"] = "no paired comparison"
        elif s.get("sessions", 0) < 5:
            rec["final"] = "unresolved: fewer than 5 sessions"
        elif "error" in ind:
            rec["final"] = "unresolved: cross-check could not pair"
        elif abs(ind["point"] - s["median_diff_ms_a_minus_b"]) > 1e-3 or ind["pairs"] != s["pairs"] or ind["verdict"] != sv:
            rec["final"] = f"UNRESOLVED: stats.py {sv} vs cross-check {ind['verdict']}"
        else:
            rec["final"] = to_wtl(sv)
        results.append(rec)
        print(f"{sec:16s} {a:42s} {b:34s} {s.get('median_diff_ms_a_minus_b', '-')!s:>9s} {s.get('ci95', '-')!s:22s} "
              f"{sv!s:14s} indep={ind.get('verdict', ind.get('error'))} -> {rec['final']}", flush=True)
    json.dump({"machine": mach, "sessions": [os.path.basename(d) for d in dirs], "dropped": dropped,
               "bucket_counts": {k: len(v) for k, v in buckets.items()}, "buckets": buckets,
               "rows": {r["id"]: {k: r[k] for k in ("median_ms", "ranked", "not_ranked_because", "sessions", "op")} for r in rows},
               "results": results}, open(out_json, "w"), indent=1)
    print("buckets:", {k: len(v) for k, v in buckets.items()}, "total", len(cases))


if __name__ == "__main__":
    main()
