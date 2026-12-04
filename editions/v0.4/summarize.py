#!/usr/bin/env python3
"""summarize.py OUT_DIR SESSION_DIR... [--rival TOOL] [--author fastsecrets] [--expect-sessions 15]

Writes, from one machine's sessions of ONE edition (stats.py refuses mixed generations; this also refuses mixed
coord.py or cases hashes and mixed editions):
  OUT_DIR/stats_m5.txt        harness stats.py table (the same function and printout as the published tables)
  OUT_DIR/stats_m5.json       the same rows as JSON
  OUT_DIR/compare_<rival>.json  stats.py compare for EVERY rival row against EVERY author row of the same op
  OUT_DIR/sessions.json       session ids, kind, kept/discarded, coord.py and cases sha256, edition
  OUT_DIR/SUMMARY.md          bad news first, then whether the rival beats the author on any row
and prints SUMMARY.md. Exit status: 0 if the summary could be made and the rival beats the author on no compared
row; 10 if the rival beats the author (or might: a pair with no verdict where the rival's median is lower), so the owner
must be asked before publishing; 1 on a broken input.
"Beats" = stats.py verdict "A faster" with A = the rival row (the protocol's tie rule), ranked or not; an unranked
row's caveats are printed next to it. A pair that cannot be compared is never printed as "no".
"""
import io, json, os, sys
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "harness"))
import stats  # noqa: E402  (editions/v0.4/harness/stats.py, byte-identical to harness/stats.py)


def main():
    a = sys.argv[1:]
    opt = {"--rival": "bypass", "--author": "fastsecrets", "--expect-sessions": "15"}
    for k in list(opt):
        if k in a:
            i = a.index(k)
            opt[k] = a[i + 1]
            del a[i:i + 2]
    if len(a) < 2:
        sys.exit(__doc__)
    out, dirs = a[0], sorted(a[1:])
    rival, author = opt["--rival"], opt["--author"]
    os.makedirs(out, exist_ok=True)
    sessions = stats.load_sessions(dirs)
    bad = []
    hs = {(m.get("harness_sha256", {}).get("coord.py"), m.get("cases_sha256"), m.get("edition")) for m, _ in sessions}
    if len(hs) != 1:
        sys.exit(f"summarize: sessions mix coord.py / cases / edition: {sorted(map(str, hs))}")
    coord_sha, cases_sha, edition = hs.pop()
    man = [{"session": m["session"], "kind": m.get("kind"), "discard": m["load_rule"]["discard"],
            "rounds_over": m["load_rule"]["rounds_over"], "rounds": m["load_rule"]["rounds"]} for m, _ in sessions]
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

    rows, dropped = stats.case_table(sessions)
    buf = io.StringIO()
    with redirect_stdout(buf):
        stats.print_table(rows, dropped)
    open(os.path.join(out, "stats_m5.txt"), "w").write(buf.getvalue())
    json.dump({"rows": rows, "discarded": dropped}, open(os.path.join(out, "stats_m5.json"), "w"), indent=1)

    byid = {r["id"]: r for r in rows}
    for r in rows:
        if r["op"] == "floor":
            continue
        if r["failures"]:
            bad.append(f"{r['id']}: {r['failures']}/{r['attempts']} timed attempts failed ({r['fail_reasons']})")
        incomplete = [x for x in r["not_ranked_because"] if x.startswith("not complete")]
        if incomplete:
            bad.append(f"{r['id']}: {incomplete[0]}")
    riv = [r for r in rows if r["tool"] == rival and r["op"] != "floor"]
    if not riv:
        bad.append(f"no {rival} rows in these sessions")
    comps, beats, maybe = [], [], []
    for rr in riv:
        for ar in (r for r in rows if r["tool"] == author and r["op"] == rr["op"]):
            try:
                c = stats.compare(sessions, rr["id"], ar["id"])
            except ValueError as e:  # different passes: the protocol gives no paired comparison
                c = {"a": rr["id"], "b": ar["id"], "verdict": "no paired comparison", "why": str(e)}
            c["a_median_ms"], c["b_median_ms"] = rr["median_ms"], ar["median_ms"]
            comps.append(c)
            if c["verdict"] == "A faster":
                beats.append(c)
            elif c["verdict"] not in ("B faster", "tied") and None not in (rr["median_ms"], ar["median_ms"]) \
                    and rr["median_ms"] < ar["median_ms"]:
                maybe.append(c)
            elif c["verdict"] not in ("B faster", "tied", "A faster") and None in (rr["median_ms"], ar["median_ms"]):
                maybe.append(c)
    json.dump(comps, open(os.path.join(out, f"compare_{rival}.json"), "w"), indent=1)

    L = [f"# Edition {edition}, M5: summary", "",
         f"coord.py sha256 `{coord_sha}`; cases sha256 `{cases_sha}`; {len(dirs)} sessions "
         f"(main {kept.get('main', [0, 0])[0]}/{kept.get('main', [0, 0])[1]} kept, par20 {kept.get('par20', [0, 0])[0]}/"
         f"{kept.get('par20', [0, 0])[1]}, cold {kept.get('cold', [0, 0])[0]}/{kept.get('cold', [0, 0])[1]}).", "",
         "## Bad news first", ""]
    L += [f"- {x}" for x in bad] or ["- none found by this script"]
    L += ["", f"## Does {rival} beat {author} on any row?", "",
          "Every edition needs the owner's go before publishing, whatever the result. This section only says whether "
          f"the {author} site headline would need changing.", ""]
    counts = {}
    for c in comps:
        counts[c["verdict"]] = counts.get(c["verdict"], 0) + 1
    L.append("Verdict counts: " + (", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "none") + ".")
    words = {"B faster": f"{author} faster", "A faster": f"{rival} faster", "tied": "too close to call"}
    L.append(f"In words (A is {rival}, B is {author}): " + (", ".join(f"{words.get(k, 'no verdict (' + k + ')')} in {v}"
                                                                  for k, v in sorted(counts.items())) or "none") + ".")
    L.append("")
    unresolved = [c for c in comps if c["verdict"] not in ("A faster", "B faster", "tied")]
    if beats or maybe:
        L.append(f"**YES or POSSIBLY: ask the owner before publishing.**")
        for c in beats:
            L.append(f"- {c['a']} ({c['a_median_ms']:.2f} ms) vs {c['b']} ({c['b_median_ms']:.2f} ms): {c['verdict']} by "
                     f"{-c['median_diff_ms_a_minus_b']:.2f} ms, 95% CI {c['ci95']}" + (f"; caveats: {'; '.join(c['caveats'])}" if c.get("caveats") else ""))
        for c in maybe:
            am, bm = c.get("a_median_ms"), c.get("b_median_ms")
            L.append(f"- POSSIBLY: {c['a']} ({am if am is None else f'{am:.2f}'} ms) vs {c['b']} ({bm if bm is None else f'{bm:.2f}'} ms): "
                     f"{c['verdict']}{' (' + c['why'] + ')' if c.get('why') else ''}")
    elif not comps:
        L.append("**UNKNOWN: no comparison ran. Ask the owner.**")
    elif unresolved:
        # A pair the protocol cannot compare (e.g. rows in different passes) is never counted as a win or a tie.
        L.append(f"**NOT SETTLED: no compared row has {rival} faster, but {len(unresolved)} of {len(comps)} pairs have no "
                 "paired verdict:**")
        for c in unresolved:
            L.append(f"- {c['a']} vs {c['b']}: {c['verdict']}{' (' + c['why'] + ')' if c.get('why') else ''}")
    else:
        L.append(f"No: in all {len(comps)} same-op comparisons the verdict is '{author} faster' or 'tied' (stats.py tie rule).")
    L += ["", "## Every comparison (A = rival row, B = author row)", "",
          f"A positive A-B means {rival} took longer, so {author} was faster. The last column says it in words.", "",
          "| A | B | A med | B med | A-B ms | 95% CI | verdict | in words |", "|---|---|---|---|---|---|---|---|"]

    def in_words(c):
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
    L += ["", f"## {rival} rows", ""]
    for r in riv:
        L.append(f"- {r['id']}: median {r['median_ms'] if r['median_ms'] is None else round(r['median_ms'], 2)} ms, "
                 f"{r['failures']}/{r['attempts']} failed, {'ranked' if r['ranked'] else 'not ranked: ' + '; '.join(r['not_ranked_because'])}")
    text = "\n".join(L) + "\n"
    open(os.path.join(out, "SUMMARY.md"), "w").write(text)
    print(text)
    sys.exit(10 if (beats or maybe or unresolved or not comps) else 0)


if __name__ == "__main__":
    main()
