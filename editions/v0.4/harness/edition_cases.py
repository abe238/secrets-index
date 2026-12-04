#!/usr/bin/env python3
"""edition_cases.py V031_CASES.json OUT.json FASTSECRETS_BIN   (secrets-index protocol v0.4, edition "v0.4"; M5 only)

Builds the v0.4 cases file from the cases file the published v0.3.1 M5 sessions ran (data/v03/m5/cases-mac.json,
sha256 54097ef1..., recorded as cases_sha256 in every M5 session.json). Nothing in harness/ is edited. Besides the
top-level record of which fastsecrets binary is staged (fastsecrets_source, fastsecrets_sha256), exactly three things
change, and the script asserts each:

  1. ADD the Bypass entrant (https://github.com/yaroshevych/bypass, 0.5.0) and its rows (BYPASS_OPS below), in the mode
     "session approval": the Bypass TUI runs as the entrant's daemon with the vault unlocked, and the bench identity
     holds a session grant for the fields the rows read. Bypass's default mode (a person approves every request in the
     TUI) cannot be timed and is listed under "skipped".
  2. DROP the 8 fastsecrets.soft-nodefault.* rows: they ran a --no-default-features build, and the 0.4.1 release
     publishes only the default build. (The fastsecrets rows themselves are unchanged: same argv and store; only the
     artifact staged at {tools}/fastsecrets/fastsecrets is now the 0.4.1 release binary.)
  3. Mark the file: "edition": "v0.4", "protocol": "v0.4".

Every other entrant and row is copied unchanged (checked at the end against the input).
"""
import copy, hashlib, json, os, sys

V031_CASES_SHA = "54097ef109c27bd71b19050d73e746df50d89c5c8132bbb79503f865bc1996f6"
N5 =[f"BENCH_TOKEN_{i:02d}" for i in range(1, 6)]
N1, BIG = N5[0], "BENCH_BIG_4K"
UB = "/usr/bin:/bin"
DUMMY_PASS = "bench-dummy-passphrase"  # same dummy as gen_cases.py; passed by environment only
# Bench identity for Bypass session grants: a readable name, "-", 32 hex characters (Bypass CLI.md "identity").
# A dummy bearer for a dummy vault; fixed so every run root uses the same identity.
BYPASS_ID = "secrets-index-bench-e46d70c2ed1c41bd690366d25d2e679f"
BYP = "{tools}/bypass/bypass"
BYPASS_VERSION = "0.5.0"
BYPASS_SHA = "6b6dfaa15811df0f27494c8bc004ff00681883f88f5641472a88adc9d7d00dee"  # bypass binary inside the release tarball
SOCK_RE = "^/private/tmp/bypass-[0-9]+-[0-9a-f]+(/|$)"
REFS = {"one": [N1], "five": N5, "big": [BIG], "grant": N5 + [BIG]}
CHILD = ["{child}", "{nonce}"]


def refs_file(name):
    lines = "".join(f"{n}=bypass://{n}\\n" for n in REFS[name])
    return f"printf '{lines}' > {{entrant}}/refs/{name}.env"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    src_p, out_p, sf = sys.argv[1], sys.argv[2], sys.argv[3]
    base = json.load(open(src_p))
    assert sha(src_p) == V031_CASES_SHA, "not the cases file the published v0.3.1 M5 sessions ran"
    assert base["machine"] == "mac", "the v0.4 edition is M5 only"
    out = copy.deepcopy(base)
    out["fastsecrets_source"], out["fastsecrets_sha256"] = os.path.realpath(sf), sha(sf)

    # ---- 2. drop the --no-default-features rows (no released artifact for that build)
    dropped = [c["id"] for c in base["cases"] if c["config"] == "soft-nodefault"]
    assert len(dropped) == 8, dropped
    out["cases"] = [c for c in base["cases"] if c["config"] != "soft-nodefault"]

    # ---- 1. the Bypass entrant
    setup = [
        {"argv": ["/bin/sh", "-c", "/bin/rm -rf {entrant}/vault && mkdir -p {entrant}/vault && "
                                   "{tools}/bypass/mkvault {entrant}/vault/bench.kdbx >/dev/null"],
         "env": {"BYPASS_BENCH_PASSWORD": DUMMY_PASS, "HOME": "{home}", "TMPDIR": "{tmp}", "PATH": UB},
         "stdin": "fixture:main", "label": "vault"},
        {"argv": ["/bin/sh", "-c", "mkdir -p {entrant}/refs && " + " && ".join(refs_file(k) for k in REFS)],
         "env": {"HOME": "{home}", "PATH": UB}, "stdin": "", "label": "reference files (names only, no values)"},
    ]
    daemon = {"argv": ["/bin/sh", "{tools}/bypass/bench-tui.sh", BYP, "/opt/homebrew/bin/tmux", "{entrant}/vault/bench.kdbx",
                       "{entrant}/refs/grant.env", "{entrant}/tui.ready", "{entrant}/tui.log"],
              "env": {"BYPASS_BENCH_PASSWORD": DUMMY_PASS, "BYPASS_IDENTITY_TOKEN": BYPASS_ID, "HOME": "{home}", "TMPDIR": "{tmp}",
                      "TMUX_TMPDIR": "{tmp}", "SHELL": "/bin/sh", "LANG": "en_US.UTF-8", "PATH": UB},
              "ready": ["/bin/test", "-f", "{entrant}/tui.ready"]}
    assert "bypass" not in out["entrants"]
    out["entrants"]["bypass"] = {"tool": "bypass", "author": False, "setup_status": "written", "setup": setup, "daemons": [daemon],
                                 "sandbox_write_regex": [SOCK_RE], "sandbox_exec_no_sandbox": ["/bin/ps"]}

    renv = {"BYPASS_IDENTITY_TOKEN": BYPASS_ID, "HOME": "{home}", "TMPDIR": "{tmp}", "PATH": UB}
    mode = ("non-default: session approval (\"Approve for this session\", granted once per bench identity by tmux at daemon "
            "start; Bypass's default is a person approving each request), TUI started with --idle-timeout 24h")
    common = {"machine": "mac", "entrant": "bypass", "tool": "bypass", "shape": None, "version": BYPASS_VERSION, "artifact": BYP,
              "artifact_sha256": BYPASS_SHA, "key_at_rest": "passphrase-wrapped", "resident": "daemon", "store_encrypted": True,
              "mode": mode, "env": renv, "cwd": "", "fixture": "main", "mark": None, "pre": None, "author": False,
              "provenance": "new, v0.4 (edition_cases.py)"}
    how = ("KDBX 4 vault (ChaCha20, Argon2d, gokeepasslib 3.6.0 defaults) with 51 entries, Title = name, Password = value; "
           "dummy master password; the Bypass TUI (daemon) holds the unlocked vault in memory and answers `bypass run` over "
           "its socket; the bench identity has a session grant for the 6 entries the rows read")
    rows = [
        ("get1", [N1], "one", ["/usr/bin/printenv", N1], True,
         "COMPOSITION: Bypass has no read command; `bypass run` launches /usr/bin/printenv, which prints the value"),
        ("get5", N5, "five", ["/usr/bin/env"], True,
         "COMPOSITION: one `bypass run` for five references; /usr/bin/env prints the child's whole environment (the five "
         "values and the row's non-secret variables; macOS printenv takes one name only)"),
        ("get1big", [BIG], "big", ["/usr/bin/printenv", BIG], True, "COMPOSITION: as get1, the 4 KB value"),
        ("par20", [N1], "one", ["/usr/bin/printenv", N1], True, "COMPOSITION: as get1, 20 concurrent requests"),
        ("run1", [N1], "one", CHILD + [N1], False, "`bypass run --env-file` launching the shared child"),
        ("run5", N5, "five", CHILD + N5, False, "`bypass run --env-file` with five references, launching the shared child"),
    ]
    for op, names, refs, cmd, comp, note in rows:
        out["cases"].append({**copy.deepcopy(common), "id": f"bypass.session.{op}", "config": "session", "op": op,
                             "argv": [BYP, "run", "--env-file", f"{{entrant}}/refs/{refs}.env", "--"] + cmd, "names": names,
                             "composition": comp, "notes": note + "; " + how})
    out["skipped"] = out.get("skipped", []) + [
        {"tool": "bypass default mode (approve each request)", "why": "every request waits for a person to press a key in the TUI; not timeable"},
        {"tool": "bypass miss", "why": "a reference to a missing entry opens a review dialog and waits for a person until --timeout (seen in the 2026-12-03 spike); timing it would time the timeout"},
        {"tool": "bypass wrongkey, cold", "why": "both need the TUI restarted and the vault unlocked, and a restart drops the session grant, so the first read needs a person"},
        {"tool": "bypass run1-masked", "why": "Bypass does not mask the command's output (CLI.md)"},
        {"tool": "bypass dump", "why": "no export or list-values command; only references named one by one"},
        {"tool": "bypass scale shapes (s500, s5000, scope5)", "why": "possible (one vault per shape, opened in the same TUI) but not built in this edition"},
    ]

    # ---- 3. mark the edition
    out["edition"] = "v0.4"
    out["protocol"] = "v0.4"
    out["edition_changes"] = {"script": "editions/v0.4/harness/edition_cases.py", "dropped_rows": dropped,
                              "added_rows": [f"bypass.session.{r[0]}" for r in rows], "added_entrants": ["bypass"]}

    # ---- proof that nothing else changed
    keep = [c for c in base["cases"] if c["config"] != "soft-nodefault"]
    assert out["cases"][:len(keep)] == keep
    for k, v in base["entrants"].items():
        assert out["entrants"][k] == v, k
    ids = [c["id"] for c in out["cases"]]
    assert len(ids) == len(set(ids))
    json.dump(out, open(out_p, "w"), indent=1)
    print(f"wrote {out_p}: {len(keep)} v0.3.1 rows unchanged, {len(dropped)} dropped (soft-nodefault), {len(rows)} Bypass rows added; "
          f"{len(out['cases'])} rows")


if __name__ == "__main__":
    main()
