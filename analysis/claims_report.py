#!/usr/bin/env python3
"""Turn claims_m5.json and claims_air.json into markdown tables (printed to stdout). Run with python3 -I -B.
secrets-index packaging change: optional arguments  claims_report.py [DIR [MACHINE ...]]  (default: the repo's
expected/ directory, which holds the published claims files, machines m5 air, exactly as published). The session
count in each header now comes from the claims file (it was a literal 15, which is the m5 and air count, so their
output is unchanged)."""
import json, os, sys

HERE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "expected")
MACHINES = sys.argv[2:] or ["m5", "air"]
RANK = {"LOSS": 0, "UNRESOLVED": 1, "unresolved": 1, "tie": 2, "no paired comparison": 3, "win": 4}


def rk(f):
    return RANK.get(f.split(":")[0], 1)


def fmt(x, n=2):
    return "-" if x is None else f"{x:.{n}f}"


def diff(r):
    s = r["stats"]
    if "median_diff_ms_a_minus_b" not in s:
        return "no pairing (" + (s.get("error") or s.get("verdict")) + ")"
    lo, hi = s["ci95"]
    return f"{s['median_diff_ms_a_minus_b']:+.2f} [{lo:+.2f}, {hi:+.2f}]"


def label(r):
    b = r["b"]
    tags = []
    if r["b_resident"] != "none":
        tags.append(r["b_resident"])
    if not r["b_ranked"]:
        tags.append("unranked: " + "; ".join(r["b_reasons"]))
    return b + (f" ({', '.join(tags)})" if tags else "")


def worst(rs):
    return min(rs, key=lambda r: (rk(r["final"]), r["b_med"] if r["b_med"] is not None else 1e9))


def best(rs):
    return min(rs, key=lambda r: r["b_med"] if r["b_med"] is not None else 1e9)


def table(rs_by_key, head):
    out = [f"| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all {head} rivals |",
           "|---|---|---|---|---|---|"]
    for (sh, a), rs in sorted(rs_by_key.items()):
        b, w = best(rs), worst(rs)
        wtxt = w["final"] if w is b else f"{w['final']} vs {label(w)} {diff(w)}"
        if all(r["final"] == "win" for r in rs):
            wtxt = f"win vs all {len(rs)}"
        out.append(f"| {sh} | {a} ({fmt(rs[0]['a_med'])}) | {label(b)} ({fmt(b['b_med'])}) | {diff(b)} | {b['final']} | {wtxt} |")
    return "\n".join(out)


def group(results, sec, same_type=False):
    g = {}
    for r in results:
        if r["section"] != sec:
            continue
        g.setdefault((r["shape"], r["a"]), []).append(r)
    if same_type:
        for k, rs in list(g.items()):
            st = [r for r in rs if r["a_rtype"] == r["b_rtype"]]
            g[k] = st if st else [dict(r, b=r["b"] + f" [cross-type {r['a_rtype']} vs {r['b_rtype']}]") for r in rs]
    return g


def nonwins(results, secs):
    return [r for r in results if r["section"] in secs and r["final"] != "win"]


for mach in MACHINES:
    J = json.load(open(f"{HERE}/claims_{mach}.json"))
    res = J["results"]
    print(f"\n## {mach.upper()}  (sessions kept: {len(J['sessions']) - len(J['dropped'])} of {len(J['sessions'])}; buckets {J['bucket_counts']})\n")
    print("### Software mode (plaintext key file), every rival in that key mode incl. resident ones\n")
    print(table(group(res, "soft"), "software-mode"))
    print("\n### Software mode vs OS keychain rows (shown separately)\n")
    print(table(group(res, "soft-vs-keychain"), "keychain"))
    print("\n### Software mode vs passphrase and server rows (informational, outside the claim)\n")
    print(table(group(res, "soft-vs-other"), "passphrase/server"))
    print("\n### Chip mode, cache-free field (same recipient type where one exists)\n")
    print(table(group(res, "chip", same_type=True), "cache-free chip (same type)"))
    print("\n### Chip mode vs the cache row fnox.se-tag-daemon (shown separately)\n")
    print(table(group(res, "chip-vs-cache"), "cache"))
    print("\n### Every non-win (all sections)\n")
    for r in sorted(nonwins(res, {"soft", "soft-vs-keychain", "soft-vs-other", "chip", "chip-vs-cache", "anchor"}),
                    key=lambda r: (rk(r["final"]), r["section"], r["a"])):
        ind = r["indep"]
        it = f"cross-check {ind['point']:+.3f} [{ind['ci'][0]:+.3f}, {ind['ci'][1]:+.3f}] {ind['verdict']}, margin {ind['margin']:.3f}" if "point" in ind else f"cross-check: {ind.get('error')}"
        print(f"- {r['final']} [{r['section']}] {r['a']} ({fmt(r['a_med'])}) vs {label(r)} ({fmt(r['b_med'])}): {diff(r)}, "
              f"margin {r['stats'].get('margin_ms', '-')}; {it}")
    # cross-check summary
    paired = [r for r in res if "point" in r["indep"] and "median_diff_ms_a_minus_b" in r["stats"]]
    dpt = max(abs(r["indep"]["point"] - r["stats"]["median_diff_ms_a_minus_b"]) for r in paired)
    dci = max(max(abs(r["indep"]["ci"][i] - r["stats"]["ci95"][i]) for i in (0, 1)) for r in paired)
    npair = sum(r["indep"]["pairs"] != r["stats"]["pairs"] for r in paired)
    disag = [r for r in paired if r["indep"]["verdict"] != r["stats"]["verdict"]]
    print(f"\nCross-check ({mach}): {len(paired)} paired comparisons; max point delta {dpt:.4f} ms (stats.py rounds to 4 dp); "
          f"max CI-end delta {dci:.4f} ms; pair-count mismatches {npair}; verdict disagreements {len(disag)}"
          + ("".join(f"\n  - DISAGREE {r['a']} vs {r['b']}: stats {r['stats']['verdict']} vs indep {r['indep']['verdict']}" for r in disag)))
