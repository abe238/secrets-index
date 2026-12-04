#!/usr/bin/env python3
"""Package the benchmark as a Hugging Face Dataset (huggingface.co/datasets/abe238/secrets-index).

    python3 scripts/export-hf-dataset.py OUT_DIR          write the dataset into an empty OUT_DIR
    python3 scripts/export-hf-dataset.py OUT_DIR --check  rebuild into a temp dir and diff it with OUT_DIR

Standard library only. The output is deterministic: the same repository state gives byte-identical files
(sorted rows, gzip with mtime 0), so a published copy can be checked against a fresh export.

Inputs (all already in the repository, nothing is recomputed here):
  data/v03/{m5,air,vps,vps-raw}/  and  data/v04/m5/       raw sessions: session.json, attempts.jsonl.gz, cases file
  site/data/editions/<edition>.json                       the leaderboard's computed rows and paired verdicts
  scripts/hf-dataset-card.md                              the dataset card (README.md), with {placeholders}

Configs written (one split per edition, v0_4 and v0_3_1):
  leaderboard   one row per (machine, case): medians, p90, p99, failures, rank      data/leaderboard/<split>.jsonl
  comparisons   one row per paired verdict (A vs B, median diff, 95% CI, result)   data/comparisons/<split>.jsonl
  sessions      one row per recorded session, with whether the leaderboard used it  data/sessions/<split>.jsonl
  cases         one row per (machine, case): tool, config, op, mode, argv, notes     data/cases/<split>.jsonl
  attempts      one row per attempt (pilot, warmup and timed), joined with its case  data/attempts/<split>/<machine>.jsonl.gz
"""
import gzip
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HF_REPO = "abe238/secrets-index"

# Edition -> (split name, leaderboard JSON, {leaderboard machine id: (data dir, raw sessions of that board)}).
# vps and vps-strict are the same 21 Linux sessions: vps is "as published" (load rule waived, session.json
# carries the waiver), vps-strict is the raw recording with the load rule applied (data/v03/vps-raw).
# Their attempts are byte-identical, so attempts are exported once, under machine "vps".
EDITIONS = [
    ("v0.4", "v0_4", "site/data/editions/v0.4.json", {
        "m5": "data/v04/m5",
    }),
    ("v0.3.1", "v0_3_1", "site/data/editions/v0.3.1.json", {
        "m5": "data/v03/m5",
        "air": "data/v03/air",
        "vps": "data/v03/vps",
        "vps-strict": "data/v03/vps-raw",
    }),
]
ATTEMPT_MACHINES = {"m5", "air", "vps"}  # vps-strict shares vps's attempts

S, B, I, F, L = "string", "bool", "int64", "float64", "list"
# Column order and type of every config. The types go into the card's dataset_info, so a column that is null in
# the first rows (load_1min in pilot rounds, copies_ok outside par20) still loads with the right type.
LEADERBOARD_COLS = [("edition", S), ("machine", S), ("id", S), ("tool", S), ("config", S), ("op", S), ("table", S),
                    ("mode", S), ("key_at_rest", S), ("resident", S), ("author", B), ("version", S), ("bucket", S),
                    ("ranked", B), ("rank", I), ("not_ranked_because", L), ("median_ms", F),
                    ("min_session_median_ms", F), ("max_session_median_ms", F), ("p90_ms", F), ("p99_ms", F),
                    ("failures", I), ("attempts", I), ("source_path", S), ("source_line", I)]
COMPARISON_COLS = [("edition", S), ("machine", S), ("section", S), ("op", S), ("a", S), ("b", S),
                   ("a_median_ms", F), ("b_median_ms", F), ("diff_ms", F), ("ci95_low_ms", F), ("ci95_high_ms", F),
                   ("result", S), ("final", S), ("source_path", S), ("source_line", I)]
SESSION_COLS = [("edition", S), ("machine", S), ("session", S), ("kind", S), ("seed", I), ("used", B),
                ("utc_start", S), ("utc_end", S), ("cpu", S), ("cores", I), ("platform", S), ("python", S),
                ("harness", S), ("isolation", S), ("rounds", I), ("warmup", I), ("slow_rounds", I),
                ("slow_warmup", I), ("deadline_ms", I), ("cases", I), ("load_threshold", F),
                ("load_rounds_over", I), ("load_rule_discard", B), ("load_rule_waived", B), ("cases_sha256", S),
                ("source_path", S)]
CASE_COLS = [("edition", S), ("machine", S), ("id", S), ("entrant", S), ("tool", S), ("config", S), ("op", S),
             ("mode", S), ("key_at_rest", S), ("resident", S), ("store_encrypted", B), ("composition", B),
             ("author", B), ("version", S), ("artifact_sha256", S), ("argv", L), ("provenance", S), ("notes", S)]
ATTEMPT_COLS = [("edition", S), ("machine", S), ("session", S), ("session_kind", S), ("session_used", B),
                ("case_id", S), ("tool", S), ("config", S), ("op", S), ("mode", S), ("key_at_rest", S),
                ("resident", S), ("composition", B), ("author", B), ("phase", S), ("round", I), ("wall_ns", I),
                ("wall_ms", F), ("round_trip_ns", I), ("ok", B), ("fail_reason", S), ("exit_status", S),
                ("exit_code", I), ("stdout_bytes", I), ("stderr_bytes", I), ("stderr_first_line", S),
                ("pipes_held", B), ("load_1min", F), ("copies_ok", I)]
CONFIG_COLS = [("leaderboard", LEADERBOARD_COLS), ("comparisons", COMPARISON_COLS), ("attempts", ATTEMPT_COLS),
               ("sessions", SESSION_COLS), ("cases", CASE_COLS)]


def typed(row, cols):
    """The row in column order, with each value checked against its column's type (floats written as floats)."""
    out = {}
    for c, t in cols:
        v = row.get(c)
        if v is not None:
            if t == F and isinstance(v, int) and not isinstance(v, bool):
                v = float(v)
            ok = {S: str, B: bool, F: float, L: list}.get(t)
            if t == I:
                good = isinstance(v, int) and not isinstance(v, bool)
            else:
                good = isinstance(v, ok) and (t == B or not isinstance(v, bool))
            if not good or (t == L and not all(isinstance(x, str) for x in v)):
                sys.exit("column %s: %r is not %s" % (c, v, t))
        out[c] = v
    return out


def dataset_info_yaml():
    lines = ["dataset_info:"]
    for name, cols in CONFIG_COLS:
        lines += ["- config_name: %s" % name, "  features:"]
        for c, t in cols:
            lines.append("  - name: %s" % c)
            lines.append("    sequence: string" if t == L else "    dtype: %s" % t)
    return "\n".join(lines)


def jdump(row):
    return json.dumps(row, ensure_ascii=False, sort_keys=False, separators=(",", ":"))


def write_jsonl(path, rows, cols):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(jdump(typed(r, cols)) + "\n")
    return len(rows)


def write_jsonl_gz(path, rows, cols):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    n = 0
    with open(path, "wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=9) as gz:
            w = io.TextIOWrapper(gz, encoding="utf-8", newline="\n")
            for r in rows:
                w.write(jdump(typed(r, cols)) + "\n")
                n += 1
            w.flush()
            w.detach()
    return n


def sessions_in(d):
    return sorted(x for x in os.listdir(os.path.join(REPO, d)) if x.startswith("session-"))


def cases_file(d):
    names = [x for x in os.listdir(os.path.join(REPO, d)) if x.startswith("cases-") and x.endswith(".json")]
    if len(names) != 1:
        sys.exit("expected one cases file in %s, found %s" % (d, names))
    return os.path.join(d, names[0])


def load(path):
    with open(os.path.join(REPO, path), encoding="utf-8") as f:
        return json.load(f)


def glance(board, machine, op):
    """A markdown table of the ranked rows of one leaderboard table, fastest first."""
    rows = [r for r in board["rows"] if (r.get("machine") or machine) == machine and r["op"] == op and r["ranked"]]
    order = {"software": 0, "chip": 1, "keychain": 2, "other": 3}
    rows.sort(key=lambda r: (order.get(r["mode"], 9), r["median_ms"]))
    out = ["| mode | row | median ms | session medians | p90 ms | p99 ms | failures |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        name = "`%s.%s`" % (r["tool"], r["config"]) + (" [author]" if r["author"] else "")
        out.append("| %s | %s | %.2f | %.2f to %.2f | %.2f | %.2f | %d / %d |" % (
            r["mode"], name, r["median_ms"], r["min_session_median_ms"], r["max_session_median_ms"], r["p90_ms"],
            r["p99_ms"], r["failures"], r["attempts"]))
    return "\n".join(out)


def export(out):
    counts = {}
    for edition, split, board_path, boards in EDITIONS:
        board = load(board_path)
        if board.get("edition") != edition:
            sys.exit("%s: edition %r, expected %r" % (board_path, board.get("edition"), edition))
        machines = {m["id"]: m for m in board["machines"]}
        if set(machines) != set(boards):
            sys.exit("%s: machines %s, expected %s" % (board_path, sorted(machines), sorted(boards)))
        single = board["machines"][0]["id"] if len(board["machines"]) == 1 else None

        # leaderboard
        rows = []
        for r in board["rows"]:
            src = r.get("source") or {}
            rows.append(dict(r, edition=edition, machine=r.get("machine") or single,
                             source_path=src.get("path"), source_line=src.get("line")))
        rows.sort(key=lambda r: (r["machine"], r["op"], r["id"]))
        counts[("leaderboard", split)] = write_jsonl(os.path.join(out, "data/leaderboard/%s.jsonl" % split), rows,
                                                     LEADERBOARD_COLS)

        # comparisons
        rows = []
        for c in board["comparisons"]:
            src = c.get("source") or {}
            ci = c.get("ci95_ms") or [None, None]
            rows.append(dict(c, edition=edition, machine=c.get("machine") or single, ci95_low_ms=ci[0],
                             ci95_high_ms=ci[1], source_path=src.get("path"), source_line=src.get("line")))
        rows.sort(key=lambda r: (r["machine"], r["section"], r["op"], r["a"], r["b"]))
        counts[("comparisons", split)] = write_jsonl(os.path.join(out, "data/comparisons/%s.jsonl" % split), rows,
                                                     COMPARISON_COLS)

        # sessions and cases, per leaderboard machine
        srows, crows, kept = [], [], {}
        for mid in sorted(boards):
            d = boards[mid]
            discarded = set(machines[mid].get("discarded_sessions") or [])
            names = sessions_in(d)
            if len(names) != machines[mid]["sessions_recorded"]:
                sys.exit("%s: %d sessions on disk, the leaderboard says %d recorded"
                         % (d, len(names), machines[mid]["sessions_recorded"]))
            used = 0
            for name in names:
                s = load(os.path.join(d, name, "session.json"))
                m = s.get("machine") or {}
                lr = s.get("load_rule") or {}
                is_used = s["session"] not in discarded
                used += is_used
                kept.setdefault(mid, {})[s["session"]] = (s["kind"], is_used)
                srows.append({"edition": edition, "machine": mid, "session": s["session"], "kind": s["kind"],
                              "seed": s.get("seed"), "used": is_used, "utc_start": s.get("utc_start"),
                              "utc_end": s.get("utc_end"), "cpu": m.get("model"), "cores": m.get("cores"),
                              "platform": m.get("platform"), "python": m.get("python"), "harness": m.get("harness"),
                              "isolation": s.get("isolation"), "rounds": s.get("rounds"), "warmup": s.get("warmup"),
                              "slow_rounds": s.get("slow_rounds"), "slow_warmup": s.get("slow_warmup"),
                              "deadline_ms": s.get("deadline_ms"), "cases": len(s.get("cases") or {}),
                              "load_threshold": lr.get("threshold"), "load_rounds_over": lr.get("rounds_over"),
                              "load_rule_discard": lr.get("discard"),
                              "load_rule_waived": s.get("load_rule_waived") is not None,
                              "cases_sha256": s.get("cases_sha256"),
                              "source_path": os.path.join(d, name, "session.json")})
            if used != machines[mid]["sessions_used"]:
                sys.exit("%s: %d sessions used, the leaderboard says %d" % (mid, used, machines[mid]["sessions_used"]))
            if mid in ATTEMPT_MACHINES:
                for c in load(cases_file(d))["cases"]:
                    crows.append(dict(c, edition=edition, machine=mid))
        srows.sort(key=lambda r: (r["machine"], r["session"]))
        crows.sort(key=lambda r: (r["machine"], r["id"]))
        counts[("sessions", split)] = write_jsonl(os.path.join(out, "data/sessions/%s.jsonl" % split), srows,
                                                  SESSION_COLS)
        counts[("cases", split)] = write_jsonl(os.path.join(out, "data/cases/%s.jsonl" % split), crows, CASE_COLS)

        # attempts, per physical machine
        n_att = 0
        for mid in sorted(set(boards) & ATTEMPT_MACHINES):
            d = boards[mid]
            cases = {c["id"]: c for c in load(cases_file(d))["cases"]}

            def gen(d=d, mid=mid, cases=cases):
                for name in sessions_in(d):
                    sess = name[len("session-"):]
                    kind, is_used = kept[mid][sess]
                    with gzip.open(os.path.join(REPO, d, name, "attempts.jsonl.gz"), "rt", encoding="utf-8") as f:
                        for line in f:
                            a = json.loads(line)
                            if a["s"] != sess:
                                sys.exit("%s: attempt from session %s" % (name, a["s"]))
                            c = cases.get(a["c"])
                            if c is None:
                                sys.exit("%s: case %s not in the cases file" % (name, a["c"]))
                            yield {"edition": edition, "machine": mid, "session": sess, "session_kind": kind,
                                   "session_used": is_used, "case_id": a["c"], "tool": c["tool"],
                                   "config": c["config"], "op": c["op"], "mode": c["mode"],
                                   "key_at_rest": c["key_at_rest"], "resident": c["resident"],
                                   "composition": c["composition"], "author": c["author"], "phase": a["p"],
                                   "round": a["r"], "wall_ns": a["ns"], "wall_ms": a["ns"] / 1e6,
                                   "round_trip_ns": a.get("rt"), "ok": a["ok"], "fail_reason": a["why"],
                                   "exit_status": a.get("st"), "exit_code": a.get("rc"),
                                   "stdout_bytes": a.get("ol"), "stderr_bytes": a.get("el"),
                                   "stderr_first_line": a.get("e1"), "pipes_held": a.get("held"),
                                   "load_1min": a.get("load"), "copies_ok": a.get("copies_ok")}
            n_att += write_jsonl_gz(os.path.join(out, "data/attempts/%s/%s.jsonl.gz" % (split, mid)), gen(),
                                    ATTEMPT_COLS)
        counts[("attempts", split)] = n_att

    # dataset card
    with open(os.path.join(REPO, "scripts/hf-dataset-card.md"), encoding="utf-8") as f:
        card = f.read()
    try:
        commit = subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True, text=True,
                                check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        commit = "unknown"
    fills = {"commit": commit, "dataset_info": dataset_info_yaml(), "glance_v0_4": glance(load("site/data/editions/v0.4.json"), "m5", "get1")}
    for (cfg, split), n in counts.items():
        fills["n_%s_%s" % (cfg, split)] = "{:,}".format(n)
    for k, v in fills.items():
        card = card.replace("{%s}" % k, v)
    with open(os.path.join(out, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(card)

    # manifest of what was written (the card names the commit, so it is left out of the checksums)
    files = {}
    for root, _, names in os.walk(out):
        for n in names:
            p = os.path.join(root, n)
            rel = os.path.relpath(p, out).replace(os.sep, "/")
            if rel in ("README.md", "MANIFEST.json"):
                continue
            with open(p, "rb") as f:
                files[rel] = hashlib.sha256(f.read()).hexdigest()
    with open(os.path.join(out, "MANIFEST.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"source": "https://github.com/abe238/secrets-index", "commit": commit,
                   "exporter": "scripts/export-hf-dataset.py",
                   "rows": {"%s/%s" % k: v for k, v in sorted(counts.items())},
                   "sha256": dict(sorted(files.items()))}, f, indent=1)
        f.write("\n")
    return counts


def main():
    args = sys.argv[1:]
    if not args or len(args) > 2 or (len(args) == 2 and args[1] != "--check"):
        sys.exit(__doc__.split("\n\n")[1])
    out = os.path.abspath(args[0])
    if len(args) == 2:
        tmp = tempfile.mkdtemp(prefix="hf-dataset-check-")
        try:
            export(tmp)
            want = json.load(open(os.path.join(tmp, "MANIFEST.json")))["sha256"]
            have = json.load(open(os.path.join(out, "MANIFEST.json")))["sha256"]
            bad = sorted(k for k in set(want) | set(have) if want.get(k) != have.get(k))
            for k in want:
                p = os.path.join(out, k)
                if not os.path.exists(p) or hashlib.sha256(open(p, "rb").read()).hexdigest() != want[k]:
                    bad.append(k)
            if bad:
                sys.exit("differs from a fresh export: %s" % ", ".join(sorted(set(bad))))
            print("%s matches a fresh export (%d files)" % (out, len(want)))
        finally:
            shutil.rmtree(tmp)
        return
    if os.path.exists(out) and os.listdir(out):
        sys.exit("refusing to write into a non-empty directory: %s" % out)
    os.makedirs(out, exist_ok=True)
    counts = export(out)
    for (cfg, split), n in sorted(counts.items()):
        print("%-12s %-7s %9d rows" % (cfg, split, n))
    print("dataset written to %s" % out)


if __name__ == "__main__":
    main()
