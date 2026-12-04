#!/usr/bin/env python3
"""readme_results.py   (secrets-index edition v0.5; standard library only)

Writes the edition v0.5 text of README.md and editions/v0.5/README.md from the published data only (never typed by
hand): expected-v0.5/flags.json, expected-v0.5/sessions.json, site/data/editions/v0.5.json and data/v05/m5/cases-mac.json.
Run it after scripts/build-index-data.py and scripts/readme-charts.py (scripts/publish-edition.sh does). It replaces:
  - README.md, between <!-- edition-v0.5:start --> and <!-- edition-v0.5:end -->: the edition v0.5 section, bad news first;
  - README.md: the "latest edition" badge, the banner's alt text counts, and the lines that called v0.4 the default view;
  - editions/v0.5/README.md, between <!-- results:start --> and <!-- results:end -->: the status and results.
Exits 1 if a marker or an expected sentence is missing, so a README that changed shape is never half-updated.
"""
import json, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = "https://secrets-index.abediaz.ai/"
LIST_MAX = 10


def f2(x):
    return "-" if x is None else f"{x:.2f}"


def replace_block(text, start, end, body, path):
    i, j = text.find(start), text.find(end)
    if i < 0 or j < i:
        sys.exit(f"readme_results: markers {start} / {end} missing in {path}")
    return text[:i + len(start)] + "\n" + body.rstrip("\n") + "\n" + text[j:]


def must_sub(pattern, repl, text, what):
    new, n = re.subn(pattern, repl, text, count=1)
    if n != 1:
        sys.exit(f"readme_results: {what} not found in README.md")
    return new


def main():
    J = lambda *p: json.load(open(os.path.join(REPO, *p)))
    flags, sess = J("expected-v0.5", "flags.json"), J("expected-v0.5", "sessions.json")["sessions"]
    ed5, spec = J("site", "data", "editions", "v0.5.json"), J("data", "v05", "m5", "cases-mac.json")
    idx = J("site", "data", "index.json")
    added = spec["edition_changes"]["added_entrants"]
    ents = {n: J("kit", "entrants", n + ".json") for n in added}
    rows = {r["id"]: r for r in ed5["rows"]}
    m = ed5["machines"][0]
    head = open(os.path.join(REPO, "expected-v0.5", "SUMMARY.md")).read().split("\n")[2]
    fsv = head.split(" fastsecrets ", 1)[1].split(" ", 1)[0] if " fastsecrets " in head else "?"
    starts, ends = sorted(s["pt_start"] for s in sess), sorted(s["pt_end"] for s in sess)
    outside = [s for s in sess if any(8 <= int(t[11:13]) < 23 for t in (s["pt_start"], s["pt_end"]))]
    kept = {k: [sum(1 for s in sess if s["kind"] == k and not s["discard"]), sum(1 for s in sess if s["kind"] == k)]
            for k in ("main", "par20", "cold")}
    date = starts[0][:10]
    g = flags["groups"]
    other_bad = [b for b in flags["bad_news"] if "discarded by the load rule" not in b and "sessions given" not in b]

    def pairs(lst):
        out = [f"`{a}` {f2(rows[a]['median_ms'])} ms vs `{b}` {f2(rows[b]['median_ms'])} ms" for a, b in lst[:LIST_MAX]]
        return "; ".join(out) + (f"; and {len(lst) - LIST_MAX} more (expected-v0.5/SUMMARY.md)" if len(lst) > LIST_MAX else "")

    def mode_of(n):
        e = ents[n]
        r = next(r for r in ed5["rows"] if r["tool"] == e["meta"]["tool"])
        s = r.get("setting")
        if not s or s.startswith("default"):
            return "default mode" + (" (" + (s[len("default: "):] if s.startswith("default: ") else s) + ")" if s else "")
        return "labeled non-default mode (" + s[len("non-default: "):] + ")"

    items = []
    items.append(
        f"**Run.** {len(sess)} sessions ran on the M5 from {starts[0]} to {ends[-1]} PT (main {kept['main'][0]} of "
        f"{kept['main'][1]} kept, par20 {kept['par20'][0]} of {kept['par20'][1]}, cold {kept['cold'][0]} of {kept['cold'][1]}). "
        + (f"{len(outside)} of them ran outside the protocol's 23:00 to 08:00 window: for this edition the owner turned "
           "the driver's night-window gate off (`ASB_ANY_HOUR=1`), so the set continued whenever the Mac was idle. "
           if outside else "Every session ran inside the protocol's 23:00 to 08:00 window. ")
        + "The user-idle gate (600 s), the load gate and the protocol's load rule stayed on"
        + (f"; the load rule discarded {len(flags['discarded'])} session(s), and they were replaced." if flags["discarded"]
           else "; no session was discarded."))
    best = g["best"]["faster"] + g["best"]["possibly"]
    items.append("**Faster than every fastsecrets configuration:** " + (
        f"on {len(g['best']['faster'])} pair(s) another entrant is faster than the fastest fastsecrets row of the same "
        f"operation and store shape, and on {len(g['best']['possibly'])} more it may be: {pairs(best)}."
        if best else "no other entrant is faster than the fastest fastsecrets row of any operation and store shape."))
    sk = g["same key"]["faster"] + g["same key"]["possibly"]
    items.append(f"**Same key storage:** on {len(g['same key']['faster'])} pair(s) another entrant is faster than a "
                 f"fastsecrets row with the same key at rest, and on {len(g['same key']['possibly'])} more it may be"
                 + (f": {pairs(sk)}." if sk else "."))
    items.append(f"**Different key storage:** on {len(g['other']['faster'])} pair(s) (and {len(g['other']['possibly'])} "
                 "possibly) another entrant is faster than a fastsecrets row that keeps its key differently, for example "
                 "a software-key row against a chip-key row. Listed in expected-v0.5/SUMMARY.md.")
    items.append(f"**Unresolved:** {len(flags['unresolved'])} of {flags['pairs']} pairs have no paired verdict (for "
                 "example rows that ran in different passes). They are never counted as a win, a loss or a tie.")
    if other_bad:
        items.append("**Failures:** " + "; ".join(other_bad[:LIST_MAX]) + ("; more in expected-v0.5/SUMMARY.md." if len(other_bad) > LIST_MAX else "."))
    items.append("**Modes.** " + "; ".join(f"{ents[n]['meta']['tool']} {ents[n]['meta']['version']}: {mode_of(n)}" for n in added)
                 + ". keypaste and kdbx read their password on stdin, so every one of their rows is a composition and none "
                 "is ranked. tene has no run rows (its run ignores --no-keychain). KeePassXC (macOS) was not run.")

    def row_line(tool, op):
        rs = [r for r in ed5["rows"] if r["tool"] == tool and r["op"] == op]
        if not rs:
            return None
        r = rs[0]
        return (f"`{r['id']}` {f2(r['median_ms'])} ms" + (f" (rank {r['rank']})" if r.get("rank") else
                                                           f" (not ranked: {'; '.join(r['not_ranked_because'])})"))

    fs1 = rows.get("fastsecrets.soft.get1")
    get1 = [x for x in (row_line(ents[n]["meta"]["tool"], "get1") for n in added) if x]
    run1 = [x for x in (row_line(ents[n]["meta"]["tool"], "run1") for n in added) if x]
    fsr = rows.get("fastsecrets.soft.run1")
    result = (f"**Result (get1 medians):** `fastsecrets.soft.get1` {f2(fs1 and fs1['median_ms'])} ms"
              + (f" (rank {fs1['rank']})" if fs1 and fs1.get("rank") else "") + "; " + "; ".join(get1) + ". "
              f"**run1:** `fastsecrets.soft.run1` {f2(fsr and fsr['median_ms'])} ms" + (f" (rank {fsr['rank']})" if fsr and fsr.get("rank") else "")
              + "; " + "; ".join(run1) + ". Paired verdicts: " + ", ".join(f"{k} {v}" for k, v in flags["verdicts"].items()) + ".")
    alt_rows = sorted((r for r in ed5["rows"] if r["op"] == "get1" and r["ranked"] and r["median_ms"] is not None
                       and r["tool"] in {ents[n]["meta"]["tool"] for n in added}), key=lambda r: r["median_ms"])
    chart_alt = "get1: " + "; ".join(f"{r['id']} {f2(r['median_ms'])} ms" for r in ([fs1] if fs1 and fs1.get("rank") else []) + alt_rows)
    names = ", ".join(f"[{ents[n]['meta']['tool']}]({ents[n]['meta']['homepage']}) {ents[n]['meta']['version']}" for n in added)
    sec = [f"## Edition v0.5 (M5 only, {date}): eight entrants join", "",
           f"Edition v0.5 adds {names}, each from a validated entrant file (`kit/entrants/`), to every v0.4 row, and "
           f"measures fastsecrets {fsv}. The edition number belongs to the benchmark and is unrelated to fastsecrets "
           "versions. It is its own session set: its rows are never ranked or pooled with v0.4 or v0.3.1. The "
           "leaderboard opens on it for the M5 (the edition switcher shows the others).", "",
           "Read these with the result:", ""]
    sec += [f"{i}. {t}" for i, t in enumerate(items, 1)]
    sec += ["", result, "",
            '<p align="center">',
            f'  <a href="{SITE}#machine=m5&op=get1&mode=all&ed=v0.5">',
            "    <picture>",
            '      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/charts/added-m5-v05-dark.svg">',
            '      <img src=".github/assets/charts/added-m5-v05-light.svg" width="880" alt="Edition v0.5 on the Apple M5 Pro: '
            'every ranked row of the eight added entrants beside the fastest ranked fastsecrets row, for get1 and run1. '
            + chart_alt + '.">',
            "    </picture>", "  </a>", "</p>", "",
            "Details, pins and modes: `editions/v0.5/README.md`. Every comparison: `expected-v0.5/SUMMARY.md`. Check it: "
            "`python3 editions/v0.5/verify_edition.py` re-derives `expected-v0.5/` from `data/v05/m5` and re-runs "
            "`verify.py` for v0.3.1.", ""]
    rp = os.path.join(REPO, "README.md")
    t = open(rp).read()
    t = replace_block(t, "<!-- edition-v0.5:start -->", "<!-- edition-v0.5:end -->", "\n".join(sec), rp)
    badge = (f'<a href="editions/v0.5/README.md"><img src="https://img.shields.io/badge/latest%20edition-v0.5%20(M5%2C%20'
             f'{date.replace("-", "--")})-1f5fbf" alt="Latest edition: v0.5, M5 only, {date}"></a>\n'
             '  <a href="editions/v0.4/README.md"><img src="https://img.shields.io/badge/edition-v0.4%20(M5%2C%202026--12--03)-5f5b53" '
             'alt="Edition v0.4: M5 only, 2026-12-03"></a>')
    if "latest%20edition-v0.5" not in t:
        t = must_sub(r'<a href="editions/v0\.4/README\.md"><img src="https://img\.shields\.io/badge/latest%20edition-v0\.4[^\n]*</a>',
                     lambda _: badge, t, "the v0.4 latest-edition badge")
    else:
        t = must_sub(r'<a href="editions/v0\.5/README\.md"><img src="https://img\.shields\.io/badge/latest%20edition-v0\.5[^\n]*</a>',
                     lambda _: badge.split("\n")[0], t, "the v0.5 latest-edition badge")
    tools = sorted({r["tool"] for r in idx["rows"] if r["bucket"] != "floor"})  # the same counts as the banner image
    ops = sorted({o["id"] for o in idx["ops"] if o["id"] != "floor"})
    t = must_sub(r'secrets-index: How fast can an agent read a secret\? \d+ tools, \d+ operations, 3 machines, editions [^"]*published\.',
                 f"secrets-index: How fast can an agent read a secret? {len(tools)} tools, {len(ops)} operations, 3 machines, "
                 "editions v0.5 and v0.4 (M5) and v0.3.1, every attempt published.", t, "the banner alt text")
    t = t.replace("The live leaderboard on its default view: newest edition of each machine, here edition v0.4 on the Apple M5 Pro",
                  "The live leaderboard on edition v0.4, Apple M5 Pro")
    t = t.replace('<a href="https://secrets-index.abediaz.ai/#machine=m5&op=get1&mode=software">',
                  '<a href="https://secrets-index.abediaz.ai/#machine=m5&op=get1&mode=software&ed=v0.4">')
    t = t.replace("The leaderboard opens on it for the M5 (the edition switcher shows v0.3.1).",
                  "The edition switcher shows it (the leaderboard opens on the newest edition, v0.5).")
    open(rp, "w").write(t)

    ep = os.path.join(REPO, "editions", "v0.5", "README.md")
    e = open(ep).read()
    status = [f"Status: **run, verified and published.** {len(sess)} sessions ran on the M5 from {starts[0]} to {ends[-1]} "
              f"PT; {sum(v[0] for v in kept.values())} were kept (main {kept['main'][0]} of {kept['main'][1]}, par20 "
              f"{kept['par20'][0]} of {kept['par20'][1]}, cold {kept['cold'][0]} of {kept['cold'][1]}). fastsecrets {fsv}. "
              "Results: `expected-v0.5/` (start with `expected-v0.5/SUMMARY.md`); raw sessions: `data/v05/m5/`. This text "
              "is written by `editions/v0.5/readme_results.py` from the data.", "", "### Read first (bad news)", ""]
    status += [f"{i}. {x}" for i, x in enumerate(items, 1)]
    status += ["", result]
    e = replace_block(e, "<!-- results:start -->", "<!-- results:end -->", "\n".join(status), ep)
    open(ep, "w").write(e)
    for p in (rp, ep):
        s = open(p).read()
        if "—" in s:
            sys.exit(f"readme_results: an em dash in {p}")
    print("readme_results: README.md and editions/v0.5/README.md updated")


if __name__ == "__main__":
    main()
