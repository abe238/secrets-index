#!/usr/bin/env python3
"""Build the leaderboard data (site/data/*.json) from the published outputs in expected/ and expected-v0.4/.

Standard library only. Edition v0.3.1 (M5, Air, Linux): reads expected/stats_<machine>.txt (every row),
expected/claims_<machine>.json (paired verdicts and full-precision medians), expected/stats_vps*.json and
expected/headline.md (machine labels). Edition v0.4 (M5 only): reads expected-v0.4/stats_m5.txt (every row),
expected-v0.4/stats_m5.json (second source for every column), expected-v0.4/compare_bypass.json (the Bypass vs
fastsecrets comparisons, checked against expected-v0.4/SUMMARY.md), expected-v0.4/sessions.json and the
sandbox_exceptions recorded in data/v04/m5/*/session.json.
Writes site/data/index.json (every edition; rows, machines and comparisons carry "edition"),
site/data/methodology.json and site/data/editions/<edition>.json (one edition each, in the v0.3.1 shape).
site/data/editions/v0.3.1.json must stay byte-identical to the file published with v0.3.1 (--check enforces it).

  python3 scripts/build-index-data.py           write the files
  python3 scripts/build-index-data.py --check   write nothing; exit 1 if the committed files differ

Every number shown on the site comes from a stats_*.txt line, and the build asserts it against a second source:
the median of the same row in claims_<machine>.json (all machines), every column of stats_<machine>.json (Linux)
and every column of the independent recompute table in recompute_<machine>.md (Macs). After writing, it reads index.json back from disk and re-derives every number again.
"""
import glob, json, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.join(REPO, "expected")
OUT = os.path.join(REPO, "site", "data")
GH = "https://github.com/abe238/secrets-index/blob/main/"
EDITION = "v0.3.1"
DATA_DATE = "2026-12-02"
# Newer editions, newest first. Each is its own session set; rows of two editions are never ranked together.
V04 = {"id": "v0.4", "protocol": "v0.4", "date": "2026-12-03", "dir": "expected-v0.4", "data": "data/v04/m5",
       "machine": "m5", "label": "M5 Pro", "comparisons_section": "bypass"}

# (view id, stats txt, claims json, stats json or None, claims tables md, short label)
MACHINES = [
    ("m5", "stats_m5.txt", "claims_m5.json", None, "claims_tables.md", "M5 Pro"),
    ("air", "stats_air.txt", "claims_air.json", None, "claims_tables.md", "MacBook Air M4"),
    ("vps", "stats_vps.txt", "claims_vps.json", "stats_vps.json", "claims_tables_vps.md", "Linux server (as published)"),
    ("vps-strict", "stats_vps_strict.txt", "claims_vps_strict.json", "stats_vps_strict.json",
     "claims_tables_vps_strict.md", "Linux server (strict)"),
]

MODES = [
    ("software", "Software key", "The key is an unencrypted file on disk (plaintext file at rest). Anyone who can read "
     "the key file can read every secret."),
    ("chip", "Chip key", "The key lives in the Secure Enclave and is used with no prompt (macOS only). Rows with a "
     "resident daemon keep resolved values in memory and are compared separately."),
    ("keychain", "OS keychain", "Reference rows: a throwaway macOS keychain file read through /usr/bin/security "
     "(served by the resident securityd). Shown outside the headline claim."),
    ("other", "Other key storage", "Passphrase-wrapped keys and local servers (Vault, OpenBao). Informational, outside "
     "the claim."),
    ("floor", "Floors", "Reference rows: true, sh -c true, bash -c true and the shared child program alone. Never "
     "ranked."),
]

OPS = {
    "get1": "Print one named value.",
    "get1.s500": "Print one value from a 500-value store.",
    "get1.s5000": "Print one value from a 5000-value store.",
    "get1.scope5": "Print one value from a 5-scope store where 2 scopes cannot be decrypted on this machine.",
    "get5": "Print five named values, and nothing else.",
    "get1big": "Print the 4 KB value.",
    "dump": "Print the whole store (its own table, never mixed with get5).",
    "miss": "Ask for a name that does not exist: non-zero exit, empty output.",
    "wrongkey": "Read a store this machine's key cannot decrypt: non-zero exit, empty output.",
    "run1": "Start a child program with exactly one secret in its environment.",
    "run1-masked": "As run1, and the tool must redact the value when the child prints it.",
    "run5": "Start a child program with five secrets in its environment.",
    "par20": "20 concurrent get1 from one parent; wall time until all exit.",
    "cold": "First read after the tool's daemon or agent is stopped and its caches are deleted.",
    "floor": "Reference floors (process start, shells, the shared child).",
}
OP_ORDER = list(OPS)

SECTIONS = {
    "soft": "Software key vs every plaintext-key rival",
    "soft-vs-keychain": "Software key vs OS keychain rows (reference)",
    "soft-vs-other": "Software key vs passphrase and server rows (informational)",
    "chip": "Chip key vs the cache-free chip field",
    "chip-vs-cache": "Chip key vs the cache row fnox.se-tag-daemon",
    "anchor": "Internal check: two recipient types of the author's chip rows",
}
SECTIONS_V04 = {"bypass": "Bypass vs fastsecrets (edition v0.4: A is Bypass, B the author's row)"}
FINAL = {"win": "A faster", "LOSS": "B faster", "tie": "tie"}
# Independent recomputes (full per-row table) used as the second source for every column on the Macs.
RECOMPUTE = {"m5": "recompute_m5.md", "air": "recompute_air.md"}

ROW_RE = re.compile(
    r"^(?P<id>\S+)(?P<author> \[author\])?\s+(?P<med>[\d.]+|-)\s+(?P<min>[\d.]+|-)\.\.(?P<max>[\d.]+|-)\s+"
    r"(?P<p90>[\d.]+|-)\s+(?P<p99>[\d.]+|-)\s+(?P<fail>\d+)/(?P<att>\d+)\s+(?P<key>\S+(?: \S+)*)\s{2,}"
    r"(?P<res>\S+)\s+(?P<rank>yes|no: .*)$")


def num(s):
    return None if s == "-" else float(s)


def mode_of(op, key):
    if op == "floor":
        return "floor"
    if key == "plaintext file":
        return "software"
    if key.startswith("Secure Enclave"):
        return "chip"
    if key == "OS keychain":
        return "keychain"
    return "other"


def parse_stats_txt(path):
    rows, section, discarded = [], None, []
    with open(path) as f:
        lines = f.read().split("\n")
    for i, line in enumerate(lines, 1):
        if not line.strip() or line.startswith("case "):
            continue
        if line.startswith("DISCARDED sessions"):
            discarded = [s.strip() for s in line.split(":", 1)[1].split(",")]
            continue
        if line.startswith("== "):
            section = line[3:].strip()
            continue
        m = ROW_RE.match(line)
        assert m and section, f"{path}:{i}: unparsed line: {line!r}"
        rid = m["id"]
        shape = rid.split(".", 2)[2]
        assert shape == section or shape.startswith(section + "."), f"{path}:{i}: {rid} under == {section}"
        rank = m["rank"]
        rows.append({
            "id": rid, "tool": rid.split(".")[0], "config": rid.split(".")[1], "op": shape, "table": section,
            "author": bool(m["author"]), "key_at_rest": m["key"], "resident": m["res"],
            "mode": mode_of(section, m["key"]),
            "median_ms": num(m["med"]), "min_session_median_ms": num(m["min"]),
            "max_session_median_ms": num(m["max"]), "p90_ms": num(m["p90"]), "p99_ms": num(m["p99"]),
            "failures": int(m["fail"]), "attempts": int(m["att"]),
            "ranked": rank == "yes", "not_ranked_because": [] if rank == "yes" else rank[4:].split("; "),
            "source": {"path": os.path.relpath(path, REPO), "line": i},
        })
    return rows, discarded


def f2(x):
    return "-" if x is None else f"{x:.2f}"


def bucket_mode_ok(bucket, mode):
    return {"floor": ("floor",), "ours-soft": ("software",), "ours-chip": ("chip",), "rival-soft": ("software",),
            "rival-chip": ("chip",), "rival-chip-cache": ("chip",), "rival-keychain": ("keychain",),
            "rival-other": ("other",), "author-other": ("software", "keychain", "other")}[bucket]


def result_lines(path, results):
    """Line in claims_<m>.json where each results[] entry starts (its "section" key), matched in order."""
    lines = open(path).read().split("\n")
    out, j = [], 0
    for r in results:
        while not (lines[j].strip() == f'"section": "{r["section"]}",' and lines[j + 1].strip() == f'"a": "{r["a"]}",'
                   and lines[j + 2].strip() == f'"b": "{r["b"]}",'):
            j += 1
        out.append(j + 1)
        j += 1
    return out


def recompute_rows(path):
    """{row id: (median, min, max, p90, p99, "fail/attempts")} from the full table in expected/recompute_<m>.md."""
    lines = open(path).read().split("\n")
    i = next(i for i, l in enumerate(lines) if l.startswith("| row |"))
    head = [c.strip() for c in lines[i].strip().strip("|").split("|")]
    out = {}
    for l in lines[i + 2:]:
        if not l.startswith("| "):
            break
        c = dict(zip(head, [x.strip() for x in l.strip().strip("|").split("|")]))
        if "min..max" in c:  # m5 layout
            mn, mx = c["min..max"].split("..") if c["min..max"] != "-" else ("-", "-")
            v = (c["med"], mn, mx, c["p90"], c["p99"], c["fail"])
        else:  # air layout
            v = (c["med of sess med"], c["min sess"], c["max sess"], c["p90"], c["p99"], c["fail/total"])
        assert c["row"] not in out, (path, c["row"])
        out[c["row"]] = v
    return out


def headline_labels():
    heads = [l[4:].strip() for l in open(os.path.join(EXP, "headline.md")) if l.startswith("### ")]
    assert len(heads) == 4, heads
    return dict(zip([m[0] for m in MACHINES], heads))


def build():
    labels = headline_labels()
    machines, rows, comps = [], [], []
    for mid, txt, cj, sj, tables, short in MACHINES:
        parsed, discarded = parse_stats_txt(os.path.join(EXP, txt))
        claims = json.load(open(os.path.join(EXP, cj)))
        crow = claims["rows"]
        # completeness: the txt and the claims json list exactly the same rows, each once
        ids = [r["id"] for r in parsed]
        assert len(ids) == len(set(ids)) == len(crow) and set(ids) == set(crow), f"{mid}: row sets differ"
        bucket = {cid: b for b, cids in claims["buckets"].items() for cid in cids}
        assert set(bucket) == set(ids), f"{mid}: buckets do not cover every row"
        sjrows = None
        if sj:
            sjrows = {r["id"]: r for r in json.load(open(os.path.join(EXP, sj)))["rows"]}
            assert set(sjrows) == set(ids), f"{mid}: stats json rows differ"
        rcrows = None
        if mid in RECOMPUTE:
            rcrows = recompute_rows(os.path.join(EXP, RECOMPUTE[mid]))
            assert set(rcrows) == set(ids), f"{mid}: recompute table rows differ"
        for r in parsed:
            c = crow[r["id"]]
            # second source: claims json median and ranked flag
            assert f2(c["median_ms"]) == f2(r["median_ms"]), (mid, r["id"], c["median_ms"], r["median_ms"])
            assert c["ranked"] == r["ranked"] and c["op"] == r["table"], (mid, r["id"])
            if sjrows:
                s = sjrows[r["id"]]
                for k in ("median_ms", "min_session_median_ms", "max_session_median_ms", "p90_ms", "p99_ms"):
                    assert f2(s[k]) == f2(r[k]), (mid, r["id"], k, s[k], r[k])
                assert (s["failures"], s["attempts"], s["key_at_rest"], s["resident"], s["author"]) == (
                    r["failures"], r["attempts"], r["key_at_rest"], r["resident"], r["author"]), (mid, r["id"])
            if rcrows:
                want = tuple(f2(r[k]) for k in ("median_ms", "min_session_median_ms", "max_session_median_ms", "p90_ms",
                                                "p99_ms")) + (f"{r['failures']}/{r['attempts']}",)
                assert rcrows[r["id"]] == want, (mid, r["id"], rcrows[r["id"]], want)
            r["bucket"] = bucket[r["id"]]
            assert r["mode"] in bucket_mode_ok(r["bucket"], r["mode"]), (mid, r["id"], r["bucket"], r["mode"])
            r["machine"] = mid
            rows.append(r)
        # rank within (machine, op) among ranked rows, by median; equal medians share a rank
        for op in {r["op"] for r in parsed}:
            ranked = sorted((r for r in parsed if r["op"] == op and r["ranked"]), key=lambda r: r["median_ms"])
            for r in parsed:
                if r["op"] == op:
                    r["rank"] = None
            prev, prank = None, 0
            for n, r in enumerate(ranked, 1):
                if r["median_ms"] != prev:
                    prank, prev = n, r["median_ms"]
                r["rank"] = prank
        clines = result_lines(os.path.join(EXP, cj), claims["results"])
        for res, line in zip(claims["results"], clines):
            st = res["stats"]
            final = res["final"]
            comps.append({
                "machine": mid, "section": res["section"], "op": res["shape"], "a": res["a"], "b": res["b"],
                "a_median_ms": res["a_med"], "b_median_ms": res["b_med"],
                "diff_ms": st.get("median_diff_ms_a_minus_b"), "ci95_ms": st.get("ci95"),
                "result": FINAL.get(final, final), "final": final,
                "source": {"path": "expected/" + cj, "line": line},
            })
        kept = len(claims["sessions"]) - len(claims["dropped"])
        machines.append({
            "id": mid, "label": short, "heading": labels[mid], "sessions_used": kept,
            "sessions_recorded": len(claims["sessions"]), "discarded_sessions": discarded,
            "stats_file": "expected/" + txt, "claims_file": "expected/" + cj, "claims_tables": "expected/" + tables,
            "has_chip": any(r["mode"] == "chip" for r in parsed),
        })
    ops_present = {r["op"] for r in rows}
    assert ops_present <= set(OPS), ops_present - set(OPS)
    index = {
        "name": "secrets-index",
        "edition": EDITION,
        "protocol": "v0.3.1",
        "data_date": DATA_DATE,
        "repo": "https://github.com/abe238/secrets-index",
        "source_base": GH,
        "units": "milliseconds; median of session medians (min and max session median shown); p90 and p99 pooled, "
                 "nearest rank",
        "author_entrant": "fastsecrets",
        "conflict_of_interest": "The benchmark's author also wrote fastsecrets and the bash tool in the secrets-bash "
                                "rows. Both are tagged author in every table.",
        "machines": machines,
        "modes": [{"id": i, "label": l, "description": d} for i, l, d in MODES],
        "ops": [{"id": o, "description": OPS[o]} for o in OP_ORDER if o in ops_present],
        "sections": [{"id": k, "label": v} for k, v in SECTIONS.items()],
        "editions": [{"id": EDITION, "date": DATA_DATE, "file": f"data/editions/{EDITION}.json"}],
        "rows": rows,
        "comparisons": comps,
    }
    return index


def summary_table(path):
    """[(a, b, verdict, diff or None)] from the "Every comparison" table of expected-v0.4/SUMMARY.md."""
    lines = open(path).read().split("\n")
    i = next(i for i, l in enumerate(lines) if l.startswith("| A | B |"))
    out = []
    for l in lines[i + 2:]:
        if not l.startswith("| "):
            break
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        out.append((c[0], c[1], c[6], None if c[4] == "-" else c[4]))
    return out


def build_v04(v031):
    """Edition v0.4 (M5 only), in the same shape as the v0.3.1 index. Every row is checked against stats_m5.json."""
    E = V04
    d = os.path.join(REPO, E["dir"])
    mid = E["machine"]
    parsed, discarded = parse_stats_txt(os.path.join(d, "stats_m5.txt"))
    sj = json.load(open(os.path.join(d, "stats_m5.json")))
    sjrows = {r["id"]: r for r in sj["rows"]}
    ids = [r["id"] for r in parsed]
    assert len(ids) == len(set(ids)) == len(sjrows) and set(ids) == set(sjrows), "v0.4: row sets differ"
    assert discarded == sj["discarded"], (discarded, sj["discarded"])
    sess = json.load(open(os.path.join(d, "sessions.json")))
    assert sess["edition"] == E["id"], sess["edition"]
    assert sorted(x["session"] for x in sess["sessions"] if x["discard"]) == sorted(discarded)
    # Buckets: v0.4 has no claims set. Every row id it shares with v0.3.1 M5 keeps that bucket; Bypass is a rival
    # with a passphrase-wrapped key ("rival-other"). Only used to color charts and to check the key mode.
    b31 = {r["id"]: r["bucket"] for r in v031["rows"] if r["machine"] == mid}
    for r in parsed:
        s = sjrows[r["id"]]
        for k in ("median_ms", "min_session_median_ms", "max_session_median_ms", "p90_ms", "p99_ms"):
            assert f2(s[k]) == f2(r[k]), ("v0.4", r["id"], k, s[k], r[k])
        assert (s["failures"], s["attempts"], s["key_at_rest"], s["resident"], s["author"], s["ranked"],
                s["not_ranked_because"], s["op"]) == (r["failures"], r["attempts"], r["key_at_rest"], r["resident"],
                                                     r["author"], r["ranked"], r["not_ranked_because"], r["table"]), r["id"]
        if r["tool"] == "bypass":
            r["bucket"] = "rival-other"
        else:
            assert r["id"] in b31, ("v0.4 row not in v0.3.1 M5 and not Bypass", r["id"])
            r["bucket"] = b31[r["id"]]
        assert r["mode"] in bucket_mode_ok(r["bucket"], r["mode"]), ("v0.4", r["id"], r["bucket"], r["mode"])
        if s["mode"] != "default":
            r["setting"] = s["mode"]
        r["version"] = s["version"]
        r["machine"] = mid
    for op in {r["op"] for r in parsed}:
        ranked = sorted((r for r in parsed if r["op"] == op and r["ranked"]), key=lambda r: r["median_ms"])
        for r in parsed:
            if r["op"] == op:
                r["rank"] = None
        prev, prank = None, 0
        for n, r in enumerate(ranked, 1):
            if r["median_ms"] != prev:
                prank, prev = n, r["median_ms"]
            r["rank"] = prank
    # Comparisons, as published (A = Bypass, B = the author's row). No sign is flipped.
    cpath = os.path.join(d, "compare_bypass.json")
    cres = json.load(open(cpath))
    clines = open(cpath).read().split("\n")
    med = {r["id"]: r["median_ms"] for r in parsed}
    comps, j = [], 0
    for c in cres:
        while not (clines[j].strip() == f'"a": "{c["a"]}",' and clines[j + 1].strip() == f'"b": "{c["b"]}",'):
            j += 1
        assert f2(c["a_median_ms"]) == f2(med[c["a"]]) and f2(c["b_median_ms"]) == f2(med[c["b"]]), (c["a"], c["b"])
        op = next(r["op"] for r in parsed if r["id"] == c["a"])
        bop = next(r["op"] for r in parsed if r["id"] == c["b"])  # B may be a store-size variant of A's op
        assert bop == op or bop.startswith(op + "."), (c["a"], c["b"])
        comps.append({
            "machine": mid, "section": E["comparisons_section"], "op": op, "a": c["a"], "b": c["b"],
            "a_median_ms": c["a_median_ms"], "b_median_ms": c["b_median_ms"],
            "diff_ms": c.get("median_diff_ms_a_minus_b"), "ci95_ms": c.get("ci95"),
            "result": c["verdict"], "final": c["verdict"],
            "source": {"path": os.path.relpath(cpath, REPO), "line": j + 1},
        })
        j += 1
    # Second source for the comparisons: the table in SUMMARY.md, same order, same verdicts and differences.
    st = summary_table(os.path.join(d, "SUMMARY.md"))
    assert len(st) == len(comps), (len(st), len(comps))
    for (a, b, verdict, diff), c in zip(st, comps):
        assert (a, b, verdict) == (c["a"], c["b"], c["result"]), (a, b, verdict, c)
        assert (diff is None) == (c["diff_ms"] is None) and (diff is None or float(diff) == c["diff_ms"]), (a, b, diff)
    # Sandbox exceptions as recorded in every session: one value across the sessions that run Bypass, none elsewhere.
    exc = {}
    for sp in sorted(glob.glob(os.path.join(REPO, E["data"], "session-*", "session.json"))):
        sd = json.load(open(sp))
        exc.setdefault(sd["kind"], set()).add(json.dumps(sd["sandbox_exceptions"], sort_keys=True))
    assert set(exc) == {"main", "par20", "cold"} and exc["main"] == exc["par20"] and len(exc["main"]) == 1, exc
    assert exc["cold"] == {"{}"}, exc["cold"]
    bypass_exc = json.loads(next(iter(exc["main"])))
    assert set(bypass_exc) == {"bypass"}, bypass_exc
    kept = len(sess["sessions"]) - len(discarded)
    heading = next(m["heading"] for m in v031["machines"] if m["id"] == mid)
    machines = [{
        "id": mid, "label": E["label"], "heading": heading, "sessions_used": kept,
        "sessions_recorded": len(sess["sessions"]), "discarded_sessions": discarded,
        "stats_file": E["dir"] + "/stats_m5.txt", "comparisons_file": E["dir"] + "/compare_bypass.json",
        "summary_file": E["dir"] + "/SUMMARY.md", "has_chip": any(r["mode"] == "chip" for r in parsed),
        "run_note": "Ran in the daytime (2026-12-03, 11:51 to 15:59 PT) with the owner using the Mac: the driver's "
                    "night-window and user-idle gates were overridden by the benchmark author. The load gate and the "
                    "load rule stayed on; 3 sessions were discarded by the load rule and replaced.",
    }]
    ops_present = {r["op"] for r in parsed}
    assert ops_present <= set(OPS), ops_present - set(OPS)
    return {
        "name": "secrets-index",
        "edition": E["id"],
        "protocol": E["protocol"],
        "data_date": E["date"],
        "repo": "https://github.com/abe238/secrets-index",
        "source_base": GH,
        "units": v031["units"],
        "author_entrant": "fastsecrets",
        "conflict_of_interest": v031["conflict_of_interest"],
        "machines": machines,
        "modes": v031["modes"],
        "ops": [{"id": o, "description": OPS[o]} for o in OP_ORDER if o in ops_present],
        "sections": [{"id": k, "label": v} for k, v in SECTIONS_V04.items()],
        "entrant_notes": {
            "bypass": {
                "label": "sandbox exceptions",
                "text": "Runs with two per-entrant sandbox exceptions (PROTOCOL.md, v0.4 amendment): it may write "
                        "under /private/tmp/bypass-* (its IPC socket directory) and run the setuid /bin/ps outside "
                        "the sandbox (it checks its IPC peer with ps). Measured in its non-default \"approve for this "
                        "session\" mode: its default asks a person to approve every request, which cannot be timed.",
                "sandbox_exceptions": bypass_exc["bypass"],
                "link": GH + "PROTOCOL.md#v04-approved-2026-12-03-by-the-benchmark-author-edition-v04-m5-only",
            },
        },
        "rows": parsed,
        "comparisons": comps,
    }


def combine(v031, v04):
    """index.json: every edition, newest first. v0.3.1 rows keep every field; "edition" is added to each record."""
    tag = lambda xs, e: [dict(x, edition=e) for x in xs]
    ops_present = {o["id"] for o in v031["ops"]} | {o["id"] for o in v04["ops"]}
    return {
        "name": "secrets-index",
        "edition": v04["edition"],
        "protocol": v04["protocol"],
        "data_date": v04["data_date"],
        "repo": v031["repo"],
        "source_base": GH,
        "units": v031["units"],
        "author_entrant": "fastsecrets",
        "conflict_of_interest": v031["conflict_of_interest"],
        "editions": [
            {"id": e["edition"], "protocol": e["protocol"], "date": e["data_date"],
             "machines": [m["id"] for m in e["machines"]], "file": f"data/editions/{e['edition']}.json"}
            for e in (v04, v031)],
        "machines": tag(v04["machines"], v04["edition"]) + tag(v031["machines"], v031["edition"]),
        "modes": v031["modes"],
        "ops": [{"id": o, "description": OPS[o]} for o in OP_ORDER if o in ops_present],
        "sections": v031["sections"] + v04["sections"],
        "entrant_notes": v04["entrant_notes"],
        "rows": tag(v04["rows"], v04["edition"]) + tag(v031["rows"], v031["edition"]),
        "comparisons": tag(v04["comparisons"], v04["edition"]) + tag(v031["comparisons"], v031["edition"]),
    }


METHODOLOGY = {
    "edition": "v0.4 (M5), v0.3.1 (M5, Air, Linux)",
    "protocol_file": GH + "PROTOCOL.md",
    "summary": [
        ["What is measured", "How fast a command-line agent can read secrets with tools that keep the key on the "
         "same machine: one secret, five secrets, a 4 KB secret, a missing name, a store it cannot decrypt, and "
         "starting a child process with secrets in its environment. Cloud services are not measured."],
        ["One table per operation", "Every operation has its own table on each machine. There is no blended score "
         "and no comparison across machines."],
        ["Default mode first", "Every tool runs in its documented default mode for the platform. Any other mode is an "
         "extra row labeled with its exact setting. Each row records key at rest, resident process, version, the "
         "sha256 of the binary and the exact command."],
        ["Timing", "A fresh process per sample, wall time from spawn to exit with output captured, a 10 s deadline. "
         "A session is 20 warmup rounds and 300 timed rounds in a seeded random order; at least 5 independently "
         "started sessions per machine. Slow rows (median over 250 ms) run in their own pass of 60 rounds."],
        ["Every attempt counts", "Every attempt is recorded with its outcome. A row is ranked only if at least 99% of "
         "its attempts met the contract and it has at least 5 kept sessions; failures are printed."],
        ["Load rule", "A session is discarded if the 1-minute load exceeds half the cores in more than 5% of rounds. "
         "par20 sessions are judged on load from outside the benchmark, read in quiet pauses."],
        ["Statistics", "Medians are the median of session medians. Two rows on one machine are compared with paired "
         "per-round differences and a block bootstrap; a win needs the 95% interval to exclude zero and the "
         "difference to exceed both 0.5 ms and 5% of the faster row. Otherwise it is a tie."],
        ["Linux", "On the shared Linux server, 9 of 11 main sessions broke the load rule because of CPU steal from "
         "other tenants. The protocol requires both views: as published (rule waived) and strict (rule applied, "
         "so main-session rows cannot be ranked)."],
        ["Editions", "Each edition is its own session set with its own harness hash; editions are never pooled or "
         "ranked together. v0.3.1 (data 2026-12-02) covers the M5, the Air and Linux. v0.4 (data 2026-12-03, M5 "
         "only) adds Bypass 0.5.0 and measures fastsecrets 0.4.1. The leaderboard opens on the newest edition of "
         "each machine; the edition switcher shows either one."],
        ["Edition v0.4 run", "The v0.4 sessions ran in the daytime with the owner using the Mac: the benchmark "
         "author overrode the driver's night-window and user-idle gates. The load gate and the load rule stayed "
         "on; 3 of 18 sessions were discarded by the load rule and replaced. Bypass runs with two per-entrant "
         "sandbox exceptions (PROTOCOL.md, v0.4 amendment), in its non-default \"approve for this session\" mode."],
        ["Author's entrant", "The benchmark's author also wrote fastsecrets and the bash tool in the secrets-bash "
         "rows. Both are tagged author everywhere and measured by the same harness and rules as every other row."],
        ["Check it yourself", "Every timed attempt is in the repository. python3 verify.py recomputes every table "
         "and verdict of v0.3.1 with Python 3 and checks them byte for byte; python3 editions/v0.4/verify_edition.py "
         "re-derives edition v0.4."],
    ],
    "links": {
        "protocol": GH + "PROTOCOL.md",
        "fairness": GH + "analysis/FAIRNESS.md",
        "claims": GH + "analysis/CLAIMS.md",
        "gaps": GH + "GAPS.md",
        "rerun": GH + "RERUN.md",
        "verify": GH + "verify.py",
    },
}


def render(obj):
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


def recheck(index_text):
    """Independent pass: read the written index.json and compare every number with expected/ again."""
    idx = json.loads(index_text)
    n = 0
    for r in idx["rows"]:
        src = r["source"]
        line = open(os.path.join(REPO, src["path"])).read().split("\n")[src["line"] - 1]
        cols = line.split()
        assert cols[0] == r["id"], (src, cols[0], r["id"])
        if r["author"]:
            cols.pop(1)
        mn, mx = cols[2].split("..")
        fail, att = cols[5].split("/")
        assert [cols[1], mn, mx, cols[3], cols[4]] == [f2(r[k]) for k in (
            "median_ms", "min_session_median_ms", "max_session_median_ms", "p90_ms", "p99_ms")], (src, line)
        assert (int(fail), int(att)) == (r["failures"], r["attempts"]), (src, line)
        n += 1
    med = {(r.get("edition", EDITION), r["machine"], r["id"]): f2(r["median_ms"]) for r in idx["rows"]}
    claims = {}
    for c in idx["comparisons"]:
        path = c["source"]["path"]
        if path not in claims:
            j = json.load(open(os.path.join(REPO, path)))
            claims[path] = (j["results"] if isinstance(j, dict) else j, iter(range(10 ** 6)))
        results, counter = claims[path]
        res = results[next(counter)]  # comparisons are written in the file's order
        lines = open(os.path.join(REPO, path)).read().split("\n")
        ln = c["source"]["line"]
        ek = (c.get("edition", EDITION), c["machine"])
        if "verdict" in res:  # edition v0.4 compare file: A is the rival row, verdicts as published
            assert lines[ln - 1].strip() == f'"a": "{c["a"]}",' and lines[ln].strip() == f'"b": "{c["b"]}",', (path, ln)
            assert (res["a"], res["b"], res["verdict"]) == (c["a"], c["b"], c["result"]) == (c["a"], c["b"], c["final"])
            assert c["diff_ms"] == res.get("median_diff_ms_a_minus_b") and c["ci95_ms"] == res.get("ci95"), (path, ln)
            assert f2(c["a_median_ms"]) == med[ek + (c["a"],)] and f2(c["b_median_ms"]) == med[ek + (c["b"],)], (path, ln)
            n += 1
            continue
        assert lines[ln - 1].strip() == f'"section": "{c["section"]}",' and c["a"] in lines[ln] and c["b"] in lines[ln + 1]
        st = res["stats"]
        assert (res["section"], res["a"], res["b"], res["shape"], res["final"]) == (
            c["section"], c["a"], c["b"], c["op"], c["final"]), (path, ln)
        assert c["result"] == FINAL.get(res["final"], res["final"]), (path, ln)
        assert c["a_median_ms"] == res["a_med"] and c["b_median_ms"] == res["b_med"], (path, ln)
        assert c["diff_ms"] == st.get("median_diff_ms_a_minus_b") and c["ci95_ms"] == st.get("ci95"), (path, ln)
        # the medians shown beside each pair equal the leaderboard's medians for the same rows
        assert f2(c["a_median_ms"]) == med[ek + (c["a"],)], (path, ln, c["a"])
        assert f2(c["b_median_ms"]) == med[ek + (c["b"],)], (path, ln, c["b"])
        n += 1
    for path, (results, counter) in claims.items():
        assert next(counter) == len(results), f"{path}: not every result was published"
    return n


def main():
    check = "--check" in sys.argv[1:]
    v031 = build()
    edition = dict(v031)
    edition.pop("editions")
    v04 = build_v04(v031)
    index = combine(v031, v04)
    # (machine, edition) pairs are unique; every row and comparison belongs to one of them
    views = {(m["id"], m["edition"]) for m in index["machines"]}
    assert len(views) == len(index["machines"]), "duplicate machine view"
    assert all((r["machine"], r["edition"]) in views for r in index["rows"] + index["comparisons"])
    assert len({(r["edition"], r["machine"], r["id"]) for r in index["rows"]}) == len(index["rows"]), "duplicate row"
    files = {
        "index.json": render(index),
        "methodology.json": render(METHODOLOGY),
        f"editions/{EDITION}.json": render(edition),
        f"editions/{V04['id']}.json": render(v04),
    }
    n = recheck(files["index.json"])
    # The v0.3.1 records inside index.json are the frozen edition file's records plus their "edition" tag.
    frozen = json.loads(files[f"editions/{EDITION}.json"])
    assert [dict(r, edition=EDITION) for r in frozen["rows"]] == [r for r in index["rows"] if r["edition"] == EDITION]
    assert [dict(c, edition=EDITION) for c in frozen["comparisons"]] == [
        c for c in index["comparisons"] if c["edition"] == EDITION]
    stale = []
    for rel, text in files.items():
        p = os.path.join(OUT, rel)
        if check:
            if not os.path.exists(p) or open(p).read() != text:
                stale.append(rel)
        else:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as f:
                f.write(text)
    if check:
        if stale:
            print("site data is stale: " + ", ".join(stale) + " (run python3 scripts/build-index-data.py)")
            sys.exit(1)
        print(f"site data up to date; {n} rows and comparisons re-checked field by field against expected/")
    else:
        print(f"wrote {len(files)} files to site/data; {len(index['rows'])} rows, {len(index['comparisons'])} "
              f"comparisons; {n} rows and comparisons re-checked field by field against expected/")


if __name__ == "__main__":
    main()
