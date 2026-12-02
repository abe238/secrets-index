#!/usr/bin/env python3
"""stats.py: tables and paired comparisons for agent-secrets-bench v0.2 (PROTOCOL.md, Statistics section).

  stats.py table   SESSION_DIR... [--json OUT]
  stats.py compare CASE_A CASE_B SESSION_DIR... [--boot 2000] [--seed 20261201]

Per case (one table per operation, no blended score): median of session medians, min and max session median,
pooled p90 and p99 (nearest rank, successful timed attempts), failures / attempts. Sessions whose load rule
says "discard" (1-minute load over cores/2 in more than 5% of rounds) are left out and listed.

A case is RANKED only if: at least 5 non-discarded sessions, at least 99% of its timed attempts met the
contract, it is not a composition or a floor, and every session finished it ("complete").
Protocol v0.3: a session.json with "kind" par20 counts only for par20 rows, kind main or cold only for the other
rows; a session without "kind" (v0.2) counts for every row it holds, exactly as before. Sessions of different
generations (v0.2 vs v0.3, with vs without a kind) are refused when given together.

Comparison of two cases on ONE machine: per-round paired differences A - B inside each session (only rounds
where both attempts met the contract, same pass), block bootstrap over sessions and 10-round blocks, 95%
percentile interval on the median difference. Tie rule (fixed in advance): "A faster" or "B faster" only if
the interval excludes zero AND |median difference| exceeds both 0.5 ms and 5% of the faster case's median of
session medians. Otherwise "tied" when the whole interval lies inside +/- that margin, else "inconclusive".
"""
import json, math, os, random, statistics, sys

MIN_SESSIONS = 5
OK_RATE = 0.99
ABS_MARGIN_MS = 0.5
REL_MARGIN = 0.05
BLOCK = 10


def counts(meta, cid):
    """Protocol v0.3: par20 rows rank only from par20 sessions, every other row only from non-par20 sessions.
    A session without a "kind" (v0.2, or no --kind given) counts for every row it holds, as in v0.2."""
    kind = meta.get("kind")
    if kind is None:
        return True
    is_par20 = meta.get("cases", {}).get(cid, {}).get("op") == "par20"
    return is_par20 == (kind == "par20")


def load_sessions(dirs):
    out = []
    for d in dirs:
        with open(os.path.join(d, "session.json")) as f:
            meta = json.load(f)
        with open(os.path.join(d, "attempts.jsonl")) as f:
            att = [json.loads(l) for l in f]
        out.append((meta, att))
    # v0.3: never pool protocol generations. A v0.2 session (no kind, no spawn_env_added) would count for every row
    # and toward the 5-session minimum of v0.3 rows, with pre-fairness-fix timings (REVIEW finding 2).
    gens = {("v0.3" if "spawn_env_added" in m else "v0.2", "kind" if m.get("kind") else "no kind"): m["session"]
            for m, _ in out}
    if len(gens) > 1:
        raise ValueError("sessions of different protocol generations given together, e.g. "
                         + "; ".join(f"{s} ({g[0]}, {g[1]})" for g, s in gens.items()) + ": pass one generation only")
    return out


def timed(att):
    return [a for a in att if a["p"].endswith("-timed")]


def nearest_rank(v, q):
    v = sorted(v)
    return v[max(0, math.ceil(q * len(v)) - 1)]


def case_table(sessions):
    kept = [(m, a) for m, a in sessions if not m.get("load_rule", {}).get("discard")]
    dropped = [m["session"] for m, a in sessions if m.get("load_rule", {}).get("discard")]
    info, per = {}, {}
    for m, att in kept:
        for cid, ci in m["cases"].items():
            if not counts(m, cid):
                continue
            info.setdefault(cid, ci)
            p = per.setdefault(cid, {"sess_medians": [], "pooled": [], "attempts": 0, "fail": 0, "why": {}, "status": [], "pass": set()})
            p["status"].append(m.get("status", {}).get(cid, "?"))
            p["pass"].add(m.get("pass_of", {}).get(cid, "-"))
        by = {}
        for a in timed(att):
            by.setdefault(a["c"], []).append(a)
        for cid, xs in by.items():
            if cid not in per or not counts(m, cid):
                continue
            p = per[cid]
            ok = [a["ns"] / 1e6 for a in xs if a["ok"]]
            p["attempts"] += len(xs)
            p["fail"] += len(xs) - len(ok)
            for a in xs:
                if not a["ok"]:
                    p["why"][a["why"]] = p["why"].get(a["why"], 0) + 1
            if ok:
                p["sess_medians"].append(statistics.median(ok))
                p["pooled"] += ok
    rows = []
    for cid, p in per.items():
        ci = info[cid]
        sm = p["sess_medians"]
        reasons = []
        if len(sm) < MIN_SESSIONS:
            reasons.append(f"{len(sm)} sessions (< {MIN_SESSIONS})")
        if p["attempts"] == 0 or (p["attempts"] - p["fail"]) < OK_RATE * p["attempts"]:
            reasons.append(f"{p['fail']}/{p['attempts']} failed (> 1%)")
        if ci.get("composition"):
            reasons.append("composition")
        if ci.get("op") == "floor":
            reasons.append("floor (reference)")
        if any(s != "complete" for s in p["status"]):
            reasons.append("not complete in every session: " + "; ".join(sorted({s for s in p["status"] if s != "complete"})))
        rows.append({"id": cid, "op": ci.get("op"), "tool": ci.get("tool"), "author": bool(ci.get("author")),
                     "key_at_rest": ci.get("key_at_rest"), "resident": ci.get("resident"), "mode": ci.get("mode"),
                     "version": ci.get("version"), "artifact_sha256": ci.get("artifact_sha256"),
                     "sessions": len(sm), "median_ms": statistics.median(sm) if sm else None,
                     "min_session_median_ms": min(sm) if sm else None, "max_session_median_ms": max(sm) if sm else None,
                     "p90_ms": nearest_rank(p["pooled"], 0.90) if p["pooled"] else None,
                     "p99_ms": nearest_rank(p["pooled"], 0.99) if p["pooled"] else None,
                     "failures": p["fail"], "attempts": p["attempts"], "fail_reasons": p["why"],
                     "ranked": not reasons, "not_ranked_because": reasons, "pass": sorted(p["pass"])})
    return rows, dropped


def paired(sessions, a, b):
    """{session: {block: [diff_ms, ...]}} for rounds where both met the contract in the same timed pass."""
    out = {}
    for m, att in sessions:
        if m.get("load_rule", {}).get("discard") or not (counts(m, a) and counts(m, b)):
            continue
        pa, pb = m.get("pass_of", {}).get(a), m.get("pass_of", {}).get(b)
        if pa is None or pb is None:
            continue
        if pa != pb:
            raise ValueError(f"{a} and {b} ran in different passes ({pa} vs {pb}); no paired comparison")
        ta, tb = {}, {}
        for x in timed(att):
            if x["c"] == a and x["ok"]:
                ta[x["r"]] = x["ns"] / 1e6
            elif x["c"] == b and x["ok"]:
                tb[x["r"]] = x["ns"] / 1e6
        blocks = {}
        for r in sorted(set(ta) & set(tb)):
            blocks.setdefault(r // BLOCK, []).append(ta[r] - tb[r])
        if blocks:
            out[m["session"]] = blocks
    return out


def bootstrap(pairs, boot=2000, seed=20261201):
    rng = random.Random(seed)
    sess = list(pairs)
    allv = [d for s in sess for bl in pairs[s].values() for d in bl]
    point = statistics.median(allv)
    stats = []
    for _ in range(boot):
        pool = []
        for s in (rng.choice(sess) for _ in sess):
            bl = list(pairs[s].values())
            for _ in bl:
                pool.extend(rng.choice(bl))
        stats.append(statistics.median(pool))
    stats.sort()
    lo = stats[int(0.025 * boot)]
    hi = stats[min(boot - 1, int(math.ceil(0.975 * boot)) - 1)]
    return point, lo, hi, len(allv)


def verdict(point, lo, hi, faster_median_ms):
    margin = max(ABS_MARGIN_MS, REL_MARGIN * faster_median_ms)
    if (lo > 0 or hi < 0) and abs(point) > margin:
        return ("A faster" if point < 0 else "B faster"), margin
    if -margin <= lo and hi <= margin:
        return "tied", margin
    return "inconclusive", margin


def compare(sessions, a, b, boot=2000, seed=20261201):
    rows, _ = case_table(sessions)
    r = {x["id"]: x for x in rows}
    pairs = paired(sessions, a, b)
    if not pairs:
        return {"a": a, "b": b, "verdict": "no paired rounds"}
    point, lo, hi, n = bootstrap(pairs, boot, seed)
    fm = min(r[a]["median_ms"], r[b]["median_ms"])
    v, margin = verdict(point, lo, hi, fm)
    caveats = [f"{c} not ranked: {', '.join(r[c]['not_ranked_because'])}" for c in (a, b) if not r[c]["ranked"]]
    return {"a": a, "b": b, "median_diff_ms_a_minus_b": round(point, 4), "ci95": [round(lo, 4), round(hi, 4)], "pairs": n,
            "sessions": len(pairs), "margin_ms": round(margin, 4), "verdict": v, "caveats": caveats}


def fmt(x):
    return "-" if x is None else f"{x:.2f}"


def print_table(rows, dropped):
    if dropped:
        print("DISCARDED sessions (load rule):", ", ".join(dropped))
    for op in sorted({r["op"] for r in rows}):
        print(f"\n== {op}")
        print(f"{'case':44s} {'med':>8s} {'min..max sess':>15s} {'p90':>8s} {'p99':>8s} {'fail':>9s} {'key at rest':26s} {'resident':8s} rank")
        for r in sorted((r for r in rows if r["op"] == op), key=lambda r: (r["median_ms"] is None, r["median_ms"] or 0)):
            tag = " [author]" if r["author"] else ""
            print(f"{r['id'] + tag:44s} {fmt(r['median_ms']):>8s} {fmt(r['min_session_median_ms']) + '..' + fmt(r['max_session_median_ms']):>15s} "
                  f"{fmt(r['p90_ms']):>8s} {fmt(r['p99_ms']):>8s} {str(r['failures']) + '/' + str(r['attempts']):>9s} "
                  f"{(r['key_at_rest'] or '')[:26]:26s} {(r['resident'] or '')[:8]:8s} {'yes' if r['ranked'] else 'no: ' + '; '.join(r['not_ranked_because'])}")


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    opts = {}
    for k in ("--json", "--boot", "--seed"):
        if k in a:
            i = a.index(k)
            opts[k] = a[i + 1]
            del a[i:i + 2]
    if a[0] == "table":
        rows, dropped = case_table(load_sessions(a[1:]))
        print_table(rows, dropped)
        if "--json" in opts:
            json.dump({"rows": rows, "discarded": dropped}, open(opts["--json"], "w"), indent=1)
    elif a[0] == "compare":
        res = compare(load_sessions(a[3:]), a[1], a[2], int(opts.get("--boot", 2000)), int(opts.get("--seed", 20261201)))
        print(json.dumps(res, indent=1))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
