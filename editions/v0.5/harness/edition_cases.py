#!/usr/bin/env python3
"""edition_cases.py V04_CASES.json OUT.json FASTSECRETS_BIN ENTRANT.json...   (secrets-index edition v0.5; M5 only)

Builds the v0.5 cases file from the cases file the published v0.4 M5 sessions ran (data/v04/m5/cases-mac.json,
sha256 71373b85..., recorded as cases_sha256 in every v0.4 session.json). Nothing in harness/ is edited.

  1. KEEP every v0.4 entrant and all 179 v0.4 rows byte for byte (asserted at the end). Only the top-level record of
     which fastsecrets binary is staged (fastsecrets_source, fastsecrets_sha256) is rewritten: the fastsecrets rows
     read their version from `--version` at session start, so a new pin changes no row.
  2. ADD one entrant and its rows per entrant file given (kit/entrants/<tool>.json, format sik-entrant/1). Each file
     must say "status": "validated". Rows are filled exactly as kit/sik fills them (rows_of, entrant_entry below are
     the same rules: built-in base values, then meta, then the file's defaults, then the row), so the rows here are the
     rows that passed `sik validate` 5/5 on 2026-12-03. Each file's "skipped" list is appended to the cases file's.
  3. Mark the file: "edition": "v0.5", "protocol": "v0.4" (no protocol change: the new entrants declare no sandbox
     exception).
"""
import copy, hashlib, json, os, re, sys

V04_CASES_SHA = "71373b85598a70258b2d3939f61d3540c462831602d177914e40418dd5d77c0e"
N1, N5, BIG = "BENCH_TOKEN_01", [f"BENCH_TOKEN_{i:02d}" for i in range(1, 6)], "BENCH_BIG_4K"
# kit/sik DEFAULT_NAMES and ROW_BASE (sik-entrant/1)
DEFAULT_NAMES = {"get1": [N1], "get5": N5, "get1big": [BIG], "run1": [N1], "run5": N5, "run1-masked": [N1], "par20": [N1],
                 "cold": [N1], "wrongkey": [N1], "miss": ["BENCH_MISSING_99"], "dump": [], "floor": []}
ROW_BASE = {"machine": "mac", "shape": None, "fixture": "main", "mark": None, "pre": None, "cwd": "", "env": {},
            "composition": False, "artifact_sha256": None, "provenance": "kit entrant file"}
ENTRANT_KEYS = {"tool", "author", "setup_status", "setup", "daemons", "sandbox_write_regex", "sandbox_exec_no_sandbox"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def rows_of(e):
    out = []
    d = e.get("defaults", {})
    for r in e["rows"]:
        row = dict(ROW_BASE)
        row.update({"entrant": e["name"], "tool": e["meta"]["tool"], "author": bool(e["meta"].get("author", False)),
                    "version": e["meta"]["version"], "key_at_rest": e["meta"]["key_at_rest"], "resident": e["meta"]["resident"]})
        row.update(json.loads(json.dumps(d)))
        row.update(json.loads(json.dumps(r)))
        if "names" not in row:
            row["names"] = list(DEFAULT_NAMES.get(row.get("op"), []))
        if "id" not in row:
            row["id"] = f"{row['entrant']}.{row.get('config')}.{row.get('op')}"
        out.append(row)
    return out


def entrant_entry(e):
    ent = json.loads(json.dumps(e["entrant"]))
    ent.setdefault("tool", e["meta"]["tool"])
    ent.setdefault("author", bool(e["meta"].get("author", False)))
    ent.setdefault("setup_status", "written")
    ent.setdefault("setup", [])
    ent.setdefault("daemons", [])
    return ent


def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    src_p, out_p, sf, ents = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    base = json.load(open(src_p))
    assert sha(src_p) == V04_CASES_SHA, "not the cases file the published v0.4 M5 sessions ran"
    assert base["edition"] == "v0.4" and base["machine"] == "mac" and len(base["cases"]) == 179
    out = copy.deepcopy(base)
    out["fastsecrets_source"], out["fastsecrets_sha256"] = os.path.realpath(sf), sha(sf)
    added_rows, added_ents, files = [], [], {}
    for p in ents:
        e = json.load(open(p))
        name = e["name"]
        assert e.get("format") == "sik-entrant/1", (p, e.get("format"))
        assert e.get("status") == "validated", f"{p}: status {e.get('status')!r}; only validated entrant files run"
        assert not e["meta"].get("author"), f"{p}: an outside entrant cannot be tagged author"
        assert name not in out["entrants"], f"{name} is already a v0.4 entrant"
        ent = entrant_entry(e)
        assert set(ent) <= ENTRANT_KEYS, (name, set(ent) - ENTRANT_KEYS)
        assert not ent.get("sandbox_write_regex") and not ent.get("sandbox_exec_no_sandbox"), \
            f"{name} declares a sandbox exception; v0.5 adds none"
        rows = rows_of(e)
        assert not re.search(r"/opt/homebrew/bin/age", json.dumps([ent, rows])), f"{name} calls Homebrew age"
        out["entrants"][name] = ent
        out["cases"] += rows
        out["skipped"] = out.get("skipped", []) + e.get("skipped", [])
        added_rows += [r["id"] for r in rows]
        added_ents.append(name)
        files[name] = {"file": "kit/entrants/" + os.path.basename(p), "sha256": sha(p),
                       "version": e["meta"]["version"], "status": e["status"]}
    out["edition"] = "v0.5"
    out["protocol"] = "v0.4"
    out["edition_changes"] = {"script": "editions/v0.5/harness/edition_cases.py", "base": "data/v04/m5/cases-mac.json",
                              "base_sha256": V04_CASES_SHA, "added_entrants": added_ents, "added_rows": added_rows,
                              "dropped_rows": [], "entrant_files": files}

    # ---- proof that nothing else changed
    assert out["cases"][:179] == base["cases"]
    for k, v in base["entrants"].items():
        assert out["entrants"][k] == v, k
    ids = [c["id"] for c in out["cases"]]
    assert len(ids) == len(set(ids)), "duplicate case id"
    json.dump(out, open(out_p, "w"), indent=1)
    print(f"wrote {out_p}: 179 v0.4 rows unchanged, {len(added_rows)} rows added from {len(added_ents)} entrant files "
          f"({', '.join(added_ents)}); {len(out['cases'])} rows")


if __name__ == "__main__":
    main()
