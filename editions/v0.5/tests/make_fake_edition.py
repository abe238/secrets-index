#!/usr/bin/env python3
"""make_fake_edition.py V05_CASES.json OUT_RESULTS_DIR   (TEST ONLY: never publish what this writes)

Writes FAKE v0.5 sessions for the publish dry run (editions/v0.5/tests/publish_dryrun.sh): it takes the published v0.4
sessions (data/v04/m5, all 18 with their discards), relabels them m5-v05-<kind>, points them at the given v0.5 cases
file (edition v0.5, its sha256), and gives every row the v0.4 sessions do not have (the entrants added in v0.5) the
timed attempts of a donor row of the same operation, scaled. One added row (kyvault.file.get1) is scaled to half of
fastsecrets.soft.get1, so the "faster than the fastest fastsecrets row" bad-news path is exercised. Every session.json
carries "FAKE_TEST_DATA": true; scripts/publish-edition.sh refuses to publish for real if it finds that key.
"""
import glob, gzip, hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DONOR = {"get1": "fnox.soft.get1", "get1big": "fnox.soft.get1big", "dump": "sops.soft.dump", "miss": "fnox.soft.miss",
         "wrongkey": "fnox.soft.wrongkey", "run1": "fnox.soft.run1", "run5": "fnox.soft.run5", "par20": "fnox.soft.par20",
         "get5": "fnox.soft.get5"}
SCALE = {"kyvault.file.get1": None}  # None: half of fastsecrets.soft.get1 (set below)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    cases_p, out = sys.argv[1], sys.argv[2]
    spec = json.load(open(cases_p))
    assert spec["edition"] == "v0.5"
    csha = sha(cases_p)
    rows = {r["id"]: r for r in spec["cases"]}
    for d in sorted(glob.glob(os.path.join(REPO, "data", "v04", "m5", "session-*"))):
        m = json.load(open(os.path.join(d, "session.json")))
        with gzip.open(os.path.join(d, "attempts.jsonl.gz"), "rt") as f:
            att = [json.loads(l) for l in f]
        old = m["session"]
        new = old.replace("-m5-v04-", "-m5-v05-")
        m["session"], m["edition"], m["cases_sha256"], m["cases_file"] = new, "v0.5", csha, cases_p
        m["FAKE_TEST_DATA"] = True
        by = {}
        for a in att:
            by.setdefault(a["c"], []).append(a)
        fs = sorted(a["ns"] for a in by.get("fastsecrets.soft.get1", []) if a["p"].endswith("-timed"))
        fs_med = fs[len(fs) // 2] if fs else 3_000_000
        added = []
        for cid, r in rows.items():
            if cid in m["cases"] or r["entrant"] not in spec["edition_changes"]["added_entrants"]:
                continue
            is_par20 = r["op"] == "par20"
            if is_par20 != (m["kind"] == "par20") or m["kind"] == "cold":
                continue
            donor = DONOR[r["op"]]
            if donor not in by:
                continue
            ci = dict(m["cases"][donor])
            ci.update({k: r.get(k) for k in ("entrant", "tool", "config", "op", "version", "key_at_rest", "resident", "mode",
                                              "composition", "author", "argv", "notes", "provenance", "artifact")})
            ci["artifact_sha256"] = "0" * 64
            m["cases"][cid] = ci
            m["status"][cid] = m["status"][donor]
            m["pass_of"][cid] = m["pass_of"][donor]
            dm = sorted(a["ns"] for a in by[donor] if a["p"].endswith("-timed")) or [1]
            f = (fs_med * 0.5 / dm[len(dm) // 2]) if cid in SCALE else 1.0 + (sum(map(ord, cid)) % 17) / 10.0
            for a in by[donor]:
                b = dict(a, c=cid, s=new, ns=int(a["ns"] * f))
                added.append(b)
        for a in att:
            a["s"] = new
        nd = os.path.join(out, "session-" + new)
        os.makedirs(nd, exist_ok=True)
        json.dump(m, open(os.path.join(nd, "session.json"), "w"), indent=1)
        with open(os.path.join(nd, "attempts.jsonl"), "w") as f:
            for a in att + added:
                f.write(json.dumps(a, separators=(",", ":")) + "\n")
    print(f"FAKE sessions written to {out}")


if __name__ == "__main__":
    main()
