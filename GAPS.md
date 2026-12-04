# GAPS: what still stops a stranger, and what this repo cannot prove

Read this before quoting a number. Ordered by how much it limits a peer. "Verified" below means checked by
`verify.py` or by a command the packager ran; everything else is as recorded and unchecked.

## Blocks a rerun

1. **The measured build is not in the public product history.** The published runs used `fastsecrets` 0.3.1
   built from commit `15b0658` of the author's development repo. The public repo
   (https://github.com/abe238/fastsecrets) starts at the 0.4.0 release with a fresh history, so that commit is not
   public. `checks/v0.4.0-ab/` runs 0.4.0 against the exact measured 0.3.1 binary in the same harness: no
   difference above noise (about ±0.03 ms). The Macs ran sha256 `6563a1b9...` (default
   features) and `a5aa40a8...` (`--no-default-features`); the VPS ran `2e226e27...` (built inside its image); each is
   recorded per row as `artifact_sha256` in every `session.json`. RERUN.md gives the recorded Mac build recipe. The `secrets-bash` rows use the author's bash tool (round-1 lock: commit `b2d45801`). The kit
   takes the product repo URL and ref as arguments (`rerun/linux/build.sh`, `rerun/mac/fetch_rivals.py
   --product-git`) and has no default; pass https://github.com/abe238/fastsecrets and a release tag. A rebuild from any public commit will
   not match the recorded hashes unless the source and toolchain are byte-identical. The product binaries are
   not shipped in this repo.
2. **The Linux images were never built from this kit.** `rerun/linux/base` is the round-1 recipe (sanitized: names,
   a user-agent string, two provenance strings; and `/opt/ours` no longer holds a prebuilt fastsecrets 0.1.0,
   which no v0.3 row uses). `rerun/linux/r2/Dockerfile` replaces the private source archive and the vendored crate
   registry with `fetch_product.sh` and a networked `cargo fetch --locked`. Only `fetch_product.sh` was run
   (against a throwaway local git repo) and `build.sh` was syntax-checked (`sh -n`); `docker buildx build --check`
   could not run because no Docker daemon was running on the packaging machine. Expect at least one fix on first
   build. `base/runner.py` is byte-identical to the copy in the VPS bench archive. Images are x86_64 only.
   `base/entrypoint.sh` (inherited by the r2 image) still runs the round-1 `gen_adapters.py`, whose `ours-fast-*`
   rows point at the removed `/opt/ours/fastsecrets`: in a round-1 style run they fail and report version
   `unknown`, as far as reading the code shows. v0.3 rows come from `coord.py` and do not read that file. Not run,
   since no image was built.
3. **The Linux base image downloads its tools at build time** (17 recorded downloads, plus the crates for the r2 stage). Upstream may have
   moved or deleted assets. Since packaging, `install/lib.sh` compares every download with the sha256 recorded for
   its URL in `rerun/linux/base/tools.lock.json` (copied into the image) and stops on a mismatch or an unlisted URL;
   where the upstream also publishes a checksum file, that must match too. For age, rage, passage, fnox, fnox-lite,
   rbw, psst and bw the recorded sha256 is the only check. `bash rerun/linux/test_lib.sh` exercises this on the host
   with dummy files; it has not run inside a real image build. psst is installed with `bun install -g psst-cli@0.7.1`
   from the npm registry: the checked tarball is the same version, but bun fetches its own copy, so the recorded
   sha256 does not cover what is installed (nor its dependencies).
4. **macOS rival staging works, with unpinned npm dependencies.** `rerun/mac/fetch_rivals.py` downloaded all 17
   recorded artifacts on 2026-12-02 (508 MB), each matched its recorded sha256, and `harness/stage_rivals.sh` then
   staged them into a temp run root: `rerun/check_staged.py` found all 13 rival binaries byte-identical to the ones
   recorded in the published sessions. `--product-git` was exercised only against a throwaway repo. The npm
   tarballs are sha256-checked, but their dependencies (53 packages) are resolved by npm at install time and are
   NOT pinned. Upstream can still delete an asset at any time.
5. **Homebrew tools are used in place and are not pinned:** age 1.3.2, age-plugin-se 0.2.1, gnupg 2.5.24, bash,
   node (26.14.0 on the M5, 26.13.1 on the Air), python3. `fetch_rivals.py` compares the recorded sha256 of the
   ones it knows and prints MATCH, DIFFERS or MISSING; it installs nothing. The `se-tagv2` rows also need age 1.4.0 and
   age-plugin-se 0.3.0 staged in `RUNROOT/tools/age140`; that staging step was a manual one and is not scripted
   here.
6. **Chip rows need a Secure Enclave Mac** and the harness uses `sandbox-exec` (deprecated by Apple, still
   present on macOS 27.2.1). `coord.py init` refuses a run root under `$HOME`; use `/private/tmp`.
7. **Native helpers are not reproducible bit for bit.** `harness/native` builds and its 2 unit tests pass (checked
   on macOS with cargo 1.97.1), but the local build's sha256 differs from the `bin_sha256` recorded in every
   session. Use your own build and record its hash; do not expect a match.
8. **Linux setup flake (unfixed):** the `rbw` setup step times out when a stale `rbw-agent` from an earlier run root
   shares `/tmp/rbw-<uid>`. Use a fresh container per run, or kill the old agent first. The planned fix (a
   per-run `XDG_RUNTIME_DIR`) changes rbw's case env and was not made.
9. **drive-idle.sh version:** the shipped `harness/drive-idle.sh` (sha256 `21d0ef1a...`) is the version recorded for
   the VPS runs; the Mac runs were launched with the previous version (`e12290d9...`, differs only in what
   happens when the first par20 session is discarded). Neither hash is recorded inside `session.json`, so this
   rests on the run notes. No clock-gate override exists in this version: the driver waits for 23:00 to 08:00
   local time; edit gate 4 in the script if you need another window and say so.

## Limits what the published numbers mean

10. **Linux load-rule waiver** (PROTOCOL.md v0.3.1). 9 of 11 VPS main sessions broke the load rule; they are
    counted anyway. Strict results (2 sessions, unranked) are shipped beside the waived ones and both are
    recomputed by `verify.py`. The investigation found the flagged sessions were really slower.
11. **Pre/post container-recreate pooling (VPS) not separated.** Seeds 28 to 30 ran after a container recreate and
    are the slowest three main sessions; this matches rising host CPU steal as well as the recreate, and the data
    cannot separate the two. The published Linux tables pool all 11.
12. **One `session.json` text field was edited at packaging:** the `why` string of `load_rule_waived` in
    `data/v03/vps` (it named a person and a private path). No number or flag changed. Nothing in this repo can
    prove that `data/v03/vps-raw` is what the harness wrote; there is no signature from run time.
13. **Known product failure:** `fastsecrets.pwkey.get1` fails 0 of 5 on every machine (the product rejects
    `AGE_KEY=/dev/stdin`); it is unranked and excluded from claims.
    Edition v0.4 (M5, fastsecrets 0.4.1) measures it: 333.56 ms, 0 of 300 failed, unranked (composition).
14. **Paired comparisons missing by design:** a rival that runs in the slow pass (median over 250 ms) cannot be
    paired with a fast-pass row (`no paired comparison` in the claims files: dotenvx file and npm-node rows,
    pass gpg get5 and cold). README lists them with their medians.
15. **varlock redaction leaks 2 characters** of dummy values into harness logs (coord.py scrubber gap, unchanged).
    Fixture values are dummies.
16. **Cold rows of fnox daemon variants share a daemon with warm rows** (harness README item 6).
17. **Earlier v0.2 sessions are not shipped.** Before v0.3, 7 M5 and 12 Air sessions ran under v0.2 rules (most were
    discarded by the load rule, which led to the v0.3 par20 split). They are not part of any published table and
    are not in this repo.

## Packaging edits to copied files (no number changed)

- `data/v03/vps/*/session.json`: the `load_rule_waived.why` text (item 12).
- Prose and scripts: a personal name, the account path, host and container names, ssh aliases, image tags and one
  user-agent string were replaced or removed in `PROTOCOL.md` (title, two phrases, plus the v0.3.1 section),
  `harness/README.md` (placeholders `<bench-host-dir>`, `<round-1 image>`), `harness/stage_rivals.sh` (a comment),
  `analysis/FAIRNESS.md` and `analysis/vps-steal/FINDINGS.md` (a phrase, a path), `analysis/vps-steal/sar02.txt`
  (host name shown as `vps-host`), `rerun/linux/base/*` (item 2) and `rerun/mac/tools.lock.json` (one provenance
  string).
- Parameterized, logic unchanged: `analysis/claims.py`, `claims_report.py`, `recompute_m5.py`, `recompute_air.py`
  (paths became arguments; `verify.py` shows their outputs still match the published ones byte for byte).
  `claims.py` now requires the session directory (the shipped data is gzipped, so the old default could not work)
  and `claims_report.py` defaults to `expected/`, which holds the published claims files.
- Added after the first review: the download check in `rerun/linux/base/install/lib.sh` and the `COPY` of
  `tools.lock.json` in `rerun/linux/base/Dockerfile` (item 3); a second note at the top of `harness/README.md`.
- Byte-identical to what ran: `harness/stats.py`, `test_stats.py`, `drive-idle.sh` (VPS version), `native/`.
- `harness/gen_cases.py` says "the owner's" in four comments and one row note, meaning the benchmark author.

## Not published (referenced by PROTOCOL.md or the analysis docs)

- `harness/RIVALS.md` (per-row pilot notes) and `harness/SELFTEST.md` (self-test record) were left out: they are long
  development notes with machine-specific context that was not reviewed line by line. Versions and sha256 of every
  rival are in `rerun/mac/tools.lock.json` and `rerun/linux/base/tools.lock.json`.

18. The authoring workspace files `v03/REVIEW.md`, `v03/FIXES.md`, `v03/OLDNEW.md`, `v03/LAUNCH.md`,
    `v03/STAGING.md`, `helper/...`, `results/mac/...` (RUNLOG and diag logs), council reviews and round-1
    reports are cited in PROTOCOL.md, CLAIMS.md and FAIRNESS.md but not shipped: they hold private machine
    context. Their conclusions that matter are restated in PROTOCOL.md; the raw evidence behind the v0.3 par20
    rule (burner experiments) is therefore not independently checkable here.
19. The round-1 benchmark (different harness, different data) is not shipped.

## Edition v0.4 (M5 only)

20. **The v0.4 sessions ran in the daytime, with the owner using the Mac.** The driver's time gate (23:00 to 08:00)
    and user-idle gate (600 s) were overridden by the benchmark author (`ASB_ANY_HOUR=1`, `IDLE_MIN=0`, recorded in
    `editions/v0.4/run/drive-idle.log`). The load gate and the per-round load rule stayed on; 3 of 18 sessions were
    discarded by the load rule and replaced. Activity below the load limits may have slowed some rounds, for every
    entrant in the same rounds. A night rerun would show by how much; none has been done.
21. **Bypass runs with two sandbox exceptions** (PROTOCOL.md v0.4): writes under `/private/tmp/bypass-*` and runs
    setuid `/bin/ps` outside the sandbox. `ps -E` run that way did not show another process's environment in one
    test on the M5; that is not a proof.
22. **One Bypass pair has no paired verdict:** `bypass.session.get1` (25.37 ms) vs `fastsecrets.pwkey.get1`
    (333.56 ms) ran in different passes. Bypass has the lower median there.
23. **tmux (Homebrew 3.8) is used in place and not pinned** for the Bypass daemon start (never timed); its sha256 is
    recorded at prepare time in the run root, which is not shipped. The age 1.4.0 and age-plugin-se 0.3.0 staging
    of item 5 is scripted for v0.4 (`editions/v0.4/prepare.sh`).
24. **v0.4 has no claims set and no independent recompute.** `expected-v0.4/` holds stats.py tables and the Bypass
    vs fastsecrets comparisons; `editions/v0.4/verify_edition.py` re-derives them from the raw data with the same
    stats.py. The two independent recomputes and the claim checks of `verify.py` cover v0.3.1 only.
