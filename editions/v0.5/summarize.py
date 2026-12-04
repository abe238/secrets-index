#!/usr/bin/env python3
"""summarize.py OUT_DIR SESSION_DIR... [--author fastsecrets] [--expect-sessions 15] [--jobs N]

Writes, from one machine's sessions of ONE edition (stats.py refuses mixed generations; this also refuses mixed
coord.py or cases hashes and mixed editions):
  OUT_DIR/stats_m5.txt     harness stats.py table (the same function and printout as the published tables)
  OUT_DIR/stats_m5.json    the same rows as JSON
  OUT_DIR/compare.json     stats.py compare for EVERY row of every other entrant (A) against EVERY row of the author's
                           tool (B) with the same operation and the same store shape
  OUT_DIR/sessions.json    session ids, kind, kept/discarded, start and end (UTC and Pacific), coord.py and cases sha256
  OUT_DIR/flags.json       the same bad news as data (for the publish report): discards, deviations, unresolved pairs,
                           and the pairs where another entrant is or may be faster, in three groups (SUMMARY.md)
  OUT_DIR/SUMMARY.md       bad news first (discards, protocol deviations, failures, unresolved pairs, every row where
                           another entrant beats or may beat the author's tool), then every comparison
and prints SUMMARY.md. Exit status: 0 if no other entrant beats the author's tool on a compared row and every pair has
a verdict; 10 if one does, might (a pair with no verdict while its median is lower), or a pair is unresolved; 1 on a
broken input. 10 is a result to report, not a failure.
"Beats" = stats.py verdict "A faster" with A = the other entrant's row (the protocol's tie rule), ranked or not; an
unranked row's caveats are printed next to it. A pair that cannot be compared is never printed as a win, a loss or a tie.
The comparisons are independent (each stats.compare call seeds its own bootstrap), so they run in --jobs processes
(default 8) and are written in a fixed order; the output does not depend on --jobs.
"""
import datetime, io, json, multiprocessing, os, sys
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "harness"))
import stats  # noqa: E402  (editions/v0.5/harness/stats.py, byte-identical to harness/stats.py)

try:
    from zoneinfo import ZoneInfo
    PT = ZoneInfo("America/Los_Angeles")
except Exception:  # noqa: BLE001
    PT = None
SESSIONS = None
_TABLE = {}


def _case_table(sessions):
    """stats.case_table, computed once per session list (stats.compare calls it for every pair; same result)."""
    k = id(sessions)
    if k not in _TABLE:
        _TABLE[k] = _orig_case_table(sessions)
    return _TABLE[k]


_orig_case_table = stats.case_table
stats.case_table = _case_table


def _cmp(pair):
    a, b = pair
    try:
        return stats.compare(SESSIONS, a, b)
    except ValueError as e:  # different passes: the protocol gives no paired comparison
        return {"a": a, "b": b, "verdict": "no paired comparison", "why": str(e)}


def pt(utc):
    t = datetime.datetime.strptime(utc, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    return t.astimezone(PT) if PT else None


def fastsecrets_version(sha):
    try:
        lock = json.load(open(os.path.join(HERE, "tools.lock.json")))
    except OSError:
        return None
    for a in lock["artifacts"]:
        if a["name"] == "fastsecrets" and any(s["sha256"] == sha for s in a["stage"].values()):
            return a["version"]
    return None


def f2(x):
    return "-" if x is None else f"{x:.2f}"


def main():
    global SESSIONS
    a = sys.argv[1:]
    opt = {"--author": "fastsecrets", "--expect-sessions": "15", "--jobs": "8"}
    for k in list(opt):
        if k in a:
            i = a.index(k)
            opt[k] = a[i + 1]
            del a[i:i + 2]
    if len(a) < 2:
        sys.exit(__doc__)
    out, dirs = a[0], sorted(a[1:])
    author = opt["--author"]
    os.makedirs(out, exist_ok=True)
    sessions = stats.load_sessions(dirs)
    SESSIONS = sessions
    bad, deviations = [], []
    hs = {(m.get("harness_sha256", {}).get("coord.py"), m.get("cases_sha256"), m.get("edition")) for m, _ in sessions}
    if len(hs) != 1:
        sys.exit(f"summarize: sessions mix coord.py / cases / edition: {sorted(map(str, hs))}")
    coord_sha, cases_sha, edition = hs.pop()
    man = []
    for m, _ in sessions:
        s, e = pt(m["utc_start"]), pt(m["utc_end"])
        man.append({"session": m["session"], "kind": m.get("kind"), "discard": m["load_rule"]["discard"],
                    "rounds_over": m["load_rule"]["rounds_over"], "rounds": m["load_rule"]["rounds"],
                    "utc_start": m["utc_start"], "utc_end": m["utc_end"],
                    "pt_start": s.strftime("%Y-%m-%d %H:%M") if s else None, "pt_end": e.strftime("%Y-%m-%d %H:%M") if e else None})
    json.dump({"edition": edition, "coord_sha256": coord_sha, "cases_sha256": cases_sha, "sessions": man},
              open(os.path.join(out, "sessions.json"), "w"), indent=1)
    kept = {}
    for s in man:
        kept.setdefault(s["kind"], [0, 0])
        kept[s["kind"]][1] += 1
        kept[s["kind"]][0] += not s["discard"]
    for k in ("main", "par20", "cold"):
        got = kept.get(k, [0, 0])
        if got[0] < 5:
            bad.append(f"only {got[0]} kept {k} session(s) of {got[1]} started (5 needed to rank {k} rows)")
    disc = [s["session"] for s in man if s["discard"]]
    if disc:
        bad.append(f"{len(disc)} session(s) discarded by the load rule: {', '.join(disc)}")
    if len(dirs) != int(opt["--expect-sessions"]):
        bad.append(f"{len(dirs)} sessions given, {opt['--expect-sessions']} expected")
    # The documented driver window is 23:00 to 08:00 local time (RERUN.md). Any session that started or ended
    # outside it is a protocol deviation and is printed by name.
    if PT:
        out_win = [s for s in man if any(8 <= int(t[11:13]) < 23 for t in (s["pt_start"], s["pt_end"]))]
        if out_win:
            deviations.append(f"{len(out_win)} of {len(man)} sessions ran outside the protocol's 23:00-08:00 window "
                              "(the driver ran with ASB_ANY_HOUR=1, the owner's choice for this edition): "
                              + ", ".join(f"{s['session']} ({s['pt_start'][11:]} to {s['pt_end'][11:]} PT)" for s in out_win))
    else:
        deviations.append("time zone data missing: could not check the 23:00-08:00 window")

    rows, dropped = stats.case_table(sessions)
    buf = io.StringIO()
    with redirect_stdout(buf):
        stats.print_table(rows, dropped)
    open(os.path.join(out, "stats_m5.txt"), "w").write(buf.getvalue())
    json.dump({"rows": rows, "discarded": dropped}, open(os.path.join(out, "stats_m5.json"), "w"), indent=1)

    for r in rows:
        if r["op"] == "floor":
            continue
        if r["failures"]:
            bad.append(f"{r['id']}: {r['failures']}/{r['attempts']} timed attempts failed ({r['fail_reasons']})")
        incomplete = [x for x in r["not_ranked_because"] if x.startswith("not complete")]
        if incomplete:
            bad.append(f"{r['id']}: {incomplete[0]}")
    table = lambda cid: cid.split(".", 2)[2]  # the stats table a row is printed under: op, or op.shape (get1.s500)
    auth = [r for r in rows if r["tool"] == author and r["op"] != "floor"]
    riv = [r for r in rows if r["tool"] != author and r["op"] != "floor"]
    if not auth:
        bad.append(f"no {author} rows in these sessions")
    shas = sorted({r["artifact_sha256"] for r in auth if r.get("artifact_sha256")})
    vers = [fastsecrets_version(s) for s in shas]
    if len(shas) != 1 or None in vers:
        bad.append(f"{author} binary: {len(shas)} distinct sha256 {[s[:12] for s in shas]}, versions {vers} (one pinned binary expected)")
    pairs = [(rr["id"], ar["id"]) for rr in riv for ar in auth
             if table(ar["id"]) == table(rr["id"])]
    byid = {r["id"]: r for r in rows}
    jobs = max(1, int(opt["--jobs"]))
    if jobs > 1 and len(pairs) > 1:
        with multiprocessing.get_context("fork").Pool(jobs) as pool:
            comps = pool.map(_cmp, pairs, chunksize=4)
    else:
        comps = [_cmp(p) for p in pairs]
    beats, maybe = [], []
    for c in comps:
        rr, ar = byid[c["a"]], byid[c["b"]]
        c["a_median_ms"], c["b_median_ms"] = rr["median_ms"], ar["median_ms"]
        if c["verdict"] == "A faster":
            beats.append(c)
        elif c["verdict"] not in ("B faster", "tied") and None not in (rr["median_ms"], ar["median_ms"]) \
                and rr["median_ms"] < ar["median_ms"]:
            maybe.append(c)
        elif c["verdict"] not in ("B faster", "tied", "A faster") and None in (rr["median_ms"], ar["median_ms"]):
            maybe.append(c)
    json.dump(comps, open(os.path.join(out, "compare.json"), "w"), indent=1)
    unresolved = [c for c in comps if c["verdict"] not in ("A faster", "B faster", "tied")]

    k3 = lambda k: f"{kept.get(k, [0, 0])[0]}/{kept.get(k, [0, 0])[1]}"
    L = [f"# Edition {edition}, M5: summary", "",
         f"coord.py sha256 `{coord_sha}`; cases sha256 `{cases_sha}`; {len(dirs)} sessions "
         f"(main {k3('main')} kept, par20 {k3('par20')}, cold {k3('cold')}). {author} "
         f"{', '.join(v or '?' for v in vers)} (staged sha256 {', '.join(s[:16] + '...' for s in shas)}).", "",
         "## Bad news first", ""]
    L += [f"- {x}" for x in bad] or ["- none found by this script"]
    L += ["", "### Protocol deviations", ""]
    L += [f"- {x}" for x in deviations] or ["- none found by this script"]
    L += ["", f"## Does another entrant beat {author} on any row?", "",
          f"Every row of every other entrant (A) is compared with every {author} row (B) of the same operation and "
          "store shape, with stats.py's paired test and tie rule. A pair with no paired verdict is never counted as a "
          "win, a loss or a tie.", ""]
    counts = {}
    for c in comps:
        counts[c["verdict"]] = counts.get(c["verdict"], 0) + 1
    L.append(f"{len(comps)} pairs. Verdict counts: " + (", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "none") + ".")
    words = {"B faster": f"{author} faster", "A faster": "the other entrant faster", "tied": "too close to call"}
    L.append(f"In words (A is the other entrant, B is {author}): " + (", ".join(f"{words.get(k, 'no verdict (' + k + ')')} in {v}"
                                                                         for k, v in sorted(counts.items())) or "none") + ".")
    L.append("")
    # Groups, so a reader can tell a headline loss from a different-key-storage pair:
    #   best: A beats (or may beat) the fastest fastsecrets row of the same table (every configuration of the author's
    #         tool is slower there, or may be);
    #   same key: A beats a fastsecrets row with the same key at rest;
    #   other: A beats a fastsecrets row with a different key at rest (e.g. a software-key rival vs a chip-key row).
    best = {}
    for ar in auth:
        t = table(ar["id"])
        if ar["median_ms"] is not None and (t not in best or ar["median_ms"] < byid[best[t]]["median_ms"]):
            best[t] = ar["id"]

    def group(c):
        if best.get(table(c["b"])) == c["b"]:
            return "best"
        return "same key" if byid[c["a"]]["key_at_rest"] == byid[c["b"]]["key_at_rest"] else "other"

    def line(c, maybe_=False):
        if maybe_:
            return (f"- POSSIBLY: {c['a']} ({f2(c.get('a_median_ms'))} ms) vs {c['b']} ({f2(c.get('b_median_ms'))} ms): "
                    f"{c['verdict']}{' (' + c['why'] + ')' if c.get('why') else ''}")
        return (f"- {c['a']} ({c['a_median_ms']:.2f} ms) vs {c['b']} ({c['b_median_ms']:.2f} ms): {c['verdict']} by "
                f"{-c['median_diff_ms_a_minus_b']:.2f} ms, 95% CI {c['ci95']}" + (f"; caveats: {'; '.join(c['caveats'])}" if c.get("caveats") else ""))

    flags = {"edition": edition, "pairs": len(comps), "verdicts": dict(sorted(counts.items())), "groups": {}}
    titles = {"best": f"faster than the fastest {author} row of the same operation and store shape",
              "same key": f"faster than a {author} row with the same key at rest",
              "other": f"faster than a {author} row with a different key at rest (for example a software-key row vs a chip-key row)"}
    for g in ("best", "same key", "other"):
        gb = [c for c in beats if group(c) == g]
        gm = [c for c in maybe if group(c) == g]
        flags["groups"][g] = {"faster": [[c["a"], c["b"]] for c in gb], "possibly": [[c["a"], c["b"]] for c in gm]}
        L.append(f"### Another entrant {titles[g]}: {len(gb)} pair(s), {len(gm)} more possibly")
        L.append("")
        L += [line(c) for c in gb] + [line(c, True) for c in gm] or ["- none"]
        L.append("")
    if not comps:
        L.append("**UNKNOWN: no comparison ran.**")
    flags["unresolved"] = [[c["a"], c["b"], c["verdict"]] for c in unresolved]
    flags["bad_news"], flags["deviations"] = bad, deviations
    flags["discarded"] = disc
    json.dump(flags, open(os.path.join(out, "flags.json"), "w"), indent=1)
    if unresolved:
        L += ["", f"**{len(unresolved)} of {len(comps)} pairs have no paired verdict:**"]
        for c in unresolved:
            L.append(f"- {c['a']} vs {c['b']}: {c['verdict']}{' (' + c['why'] + ')' if c.get('why') else ''}")
    L += ["", f"## Every comparison (A = the other entrant's row, B = the {author} row)", "",
          f"A positive A-B means the other entrant took longer, so {author} was faster. The last column says it in words.", "",
          "| A | B | A med | B med | A-B ms | 95% CI | verdict | in words |", "|---|---|---|---|---|---|---|---|"]

    def in_words(c):
        rival = c["a"].split(".")[0]
        am, bm, d = c.get("a_median_ms"), c.get("b_median_ms"), c.get("median_diff_ms_a_minus_b")
        if c["verdict"] in ("A faster", "B faster") and d is not None:
            win, fast, slow = (rival, am, bm) if c["verdict"] == "A faster" else (author, bm, am)
            return f"{win} faster by {abs(d):.2f} ms" + (f" ({slow / fast:.1f}x as fast)" if fast and slow else "")
        if c["verdict"] == "tied":
            return "too close to call"
        if None not in (am, bm):
            return f"no verdict; on medians alone {rival if am < bm else author} is lower ({min(am, bm):.2f} vs {max(am, bm):.2f} ms)"
        return "no verdict"
    for c in comps:
        L.append(f"| {c['a']} | {c['b']} | {c['a_median_ms'] if c['a_median_ms'] is None else round(c['a_median_ms'], 2)} | "
                 f"{c['b_median_ms'] if c['b_median_ms'] is None else round(c['b_median_ms'], 2)} | {c.get('median_diff_ms_a_minus_b', '-')} | "
                 f"{c.get('ci95', '-')} | {c['verdict']} | {in_words(c)} |")
    L += ["", "## Rows of the other entrants", ""]
    for r in riv:
        L.append(f"- {r['id']}: median {r['median_ms'] if r['median_ms'] is None else round(r['median_ms'], 2)} ms, "
                 f"{r['failures']}/{r['attempts']} failed, {'ranked' if r['ranked'] else 'not ranked: ' + '; '.join(r['not_ranked_because'])}")
    text = "\n".join(L) + "\n"
    open(os.path.join(out, "SUMMARY.md"), "w").write(text)
    print(text)
    sys.exit(10 if (beats or maybe or unresolved or not comps) else 0)


if __name__ == "__main__":
    main()
