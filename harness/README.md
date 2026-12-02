# agent-secrets-bench harness v0.2 (with the v0.3 notes below)

> secretsindex note: this is the harness README as written during development, lightly sanitized. Links to `../v03/*`,
> `RIVALS.md` and `SELFTEST.md` point to workspace notes that are not published (GAPS.md). For running it today use
> RERUN.md; `<bench-host-dir>` and `<round-1 image>` below stand for a host directory and the base image of that time.
> The sentence below saying nothing here ran the real benchmark predates the v0.3 runs: `coord.py`, `stats.py` and
> `gen_cases.py` in this directory are the files that produced the published sessions (pinned in `verify.py`).

Implements `../PROTOCOL.md` (v0.2, frozen 2026-12-01). Dummy data only. Nothing here was used to run the
real benchmark; the only runs so far are the self-tests in `SELFTEST.md`.

## v0.3 (2026-12-02)

`coord.py session --kind main|par20|cold` (PROTOCOL.md v0.3): main drops par20 rows, and par20 keeps only par20 rows.
The kind and an end-of-round load (reporting only) are written to session.json. par20 sessions are judged on outside
load (busy cores used outside coord.py's process tree, read in quiet probes before the first timed round, after every
10 and after the last; each round takes the larger neighboring probe), not on the 1-minute load. The probes pause the
bench about every 10 rounds, and that pacing changes par20 numbers (PROTOCOL.md v0.3 "Pacing"). `stats.py` refuses to
mix sessions of different generations (v0.2 vs v0.3, with vs without a kind): table v0.3 sessions with the glob
`session-*-<machine>-v03-*` (drive-idle.sh labels). Launch commands: `../v03/LAUNCH.md` (supersedes STAGING.md). On macOS every
entrant env gets `__CF_USER_TEXT_ENCODING` as a login session has it (`spawn_env_added` in session.json). `stats.py` ranks par20 rows only from
par20 sessions and other rows only from non-par20 sessions. A session without a kind counts as in v0.2. Row fixes:
`../v03/FIXES.md`. Unattended driver: `../v03/drive-idle.sh`. Copy commands: `../v03/LAUNCH.md`. Every file changed
in v0.3 has its v0.2 copy beside it as `<file>.v02`. Items 2 and 4 below, and the failing-row notes in `RIVALS.md`, are
superseded: dotenvx run1/run1-masked, secretspec run1 and the Linux pwkey rows now pass. `secrets-fast.pwkey.get1` still
fails, because of the product's `is_file()` check.

## What is still missing (read first)

1. **Rival setup is now written for every entrant (harness-next, 2026-12-02), but piloted only on the M5 and
   the VPS, 3 attempts per row: not a benchmark.** See `RIVALS.md` for per-row results, argv, versions and
   sha256. On the Mac, stage the rivals with `sh stage_rivals.sh RUNROOT SRC` after `coord.py stage` for
   secrets-fast; on Linux the rows use the image's own `/opt/tools` install. The Air was NOT piloted: a RUNROOT
   under `~/asb-bench` breaks the per-entrant sandbox profile (it denies the home folder), see `RIVALS.md`.
2. **Provenance labels were not changed by the pilot.** Each row carries `provenance`:
   `self-tested` (ran here), `round-1 argv` (same argv shape that validated in round 1, new layout),
   `audit fix, unverified`, `new, unverified`. Counts: Mac 139 rows, Linux 103 rows (the dotenvx npm row is
   Mac-only: no node in the bench image). The pilot record per row is in `RIVALS.md`, not in these labels.
   Rows that fail their contract by tool behavior (all values injected): `dotenvx.file.run1`,
   `dotenvx.file.run1-masked`, `secretspec.sops.run1`.
3. **The secrets-fast `run` rows assume a CLI** (`run NAME... -- CMD`, `run --mask`) that the rebuilt product
   may or may not have. The round-1 binary has no `run` and fails those rows (exit 2), as it should.
4. **secrets-fast cannot use a passphrase-wrapped identity.** The equal-protection row
   (`secrets-fast.pwkey.get1`) fails on the round-1 binary ("no age identity at /dev/stdin"). Shown as a
   failure, not faked. The Linux image has no `age-plugin-batchpass`, so both pwkey rows fail there too.
5. **Linux image changes are needed before a Linux run:** the coordinator must run as root inside the
   `--network none` container (to drop each helper to its own uid); the baked `/bench/fixture.env` from round 1
   is owned by uid 1000 and readable by the old entrants, so it must not be used (`coord.py init` writes new
   fixtures under `RUNROOT/private`, mode 0700, root-owned).
6. **Cold rows** need their own config dir and daemon instance per tool so that stopping a daemon for a cold
   sample cannot chill a warm row. Only secrets-fast (no daemon) is set up for that today.

## Files

| File | What it does |
|---|---|
| `coord.py` | Coordinator. Owns fixtures and results (`RUNROOT/private`, 0700). Starts one spawner helper per entrant inside that entrant's boundary, runs setup (fixture plaintext goes in on stdin, never as a readable file), pilot, seeded rounds, slow pass, cold `pre` steps, `par20`, records every attempt, judges contracts, samples load each round, disables GC during rounds, writes `session.json` + `attempts.jsonl`. Also `overhead` (coordinator overhead vs a native spawn loop) and `profile`. |
| `native/` | Rust crate, no dependencies. `sb-spawner`: the per-entrant helper (posix_spawn via std, own process group per child, 10 s deadline with group kill, captures stdout/stderr up to 1 MiB each, times spawn-to-reap with the monotonic clock, Linux `--uid/--gid` drop + no_new_privs). `sb-child`: the shared child for run1, run1-masked, run5 (prints sorted inherited `BENCH_*` names, sha256(value + nonce), and with `--raw` the raw value between `SBRAW[`...`]SBRAW` on stdout and stderr). `lib.rs`: SHA-256 and the framed wire format, with unit tests. |
| `gen_cases.py` | The ONE adapter generator for both machines. One id scheme `TOOL.CONFIG.OP[.SHAPE]`. Every row: `key_at_rest`, `resident`, `version`, `artifact` (+ sha256), exact `argv`, `mode` (default or the exact non-default setting), `composition`, `author`, `provenance`, `notes`. Also per-entrant setup steps and daemons, and a `skipped` list. |
| `stats.py` | Tables (one per op; median of session medians, min/max session median, pooled p90/p99, failures) and paired comparisons: per-round A-B inside each session, block bootstrap over sessions and 10-round blocks, 95% interval, fixed tie rule. Ranking rules in its docstring. |
| `test_stats.py` | Unit tests for `stats.py` on synthetic sessions (null, known shift, sub-margin shift, relative margin, session drift, noisy/short, pairing, 99% rule, 5-session rule, load discard, different passes, determinism). |
| `selftest/fake.sh` | Fake entrants: honest, and cheats (sixth value, empty output, hang, hang every 3rd call, 2% failures, other entrant's store, fixture read, results write, over-injection, fake child output, no masking, miss exits 0). |
| `cases-mac.json`, `cases-linux.json` | Generator output (secrets-fast path = round-1 copy; regenerate with the rebuilt binary). |
| `selftest/selftest.py` | Runs everything above end to end and checks that each cheat is caught, with positive controls. Writes `selftest/last-<machine>.json`. |

## Layout of a run root (must be outside `$HOME` on macOS)

```
RUNROOT/            0755
  private/          0700  coordinator only: fixtures/, results/, profiles/, helpers.log, entrant-uids.json (Linux)
  bin/              0755  sb-spawner, sb-child (read-only to entrants)
  tools/<tool>/     0755  staged artifacts (read-only to entrants)
  entrants/<name>/  0700  the entrant's own store, keys, home/, tmp/, state/<case id>/
```

Isolation:
- **macOS**: each helper is started once as `sandbox-exec -f private/profiles/<entrant>.sb sb-spawner`; every
  child inherits it, so there is no per-sample sandbox cost. Profile: writes denied everywhere except the
  entrant dir, `/dev` and `/private/var/folders`; reads and writes denied on `$HOME` and the whole RUNROOT,
  then allowed on the entrant dir; `bin/` and `tools/` read-only; outbound network only to localhost and unix
  sockets. Residual: an entrant can still read world-readable paths outside RUNROOT and `$HOME`, can write
  into the shared per-user temp folder, and can see other processes. This departs from round-1 rule 5's
  wording ("one sandbox around the whole runner"): the coordinator is now outside every sandbox and each
  entrant has its own, which is the stronger form of the same rule.
- **Linux**: run the coordinator as root inside `docker run --network none`; each helper drops to uid
  20000+i (stable per entrant, `private/entrant-uids.json`) with no supplementary groups and no_new_privs;
  entrant dirs are chowned to that uid, mode 0700; `private/` is root 0700.
- In both, the helper never sees expected values; the coordinator judges. The coordinator also cross-checks
  every sample: a helper-reported time larger than the coordinator's own round trip fails the attempt.

## Build

```sh
cd native
cargo test --release --lib
cargo build --release                                    # macOS arm64 (links libSystem; macOS has no fully static binaries)
CARGO_TARGET_X86_64_UNKNOWN_LINUX_MUSL_LINKER=rust-lld \
  cargo build --release --target x86_64-unknown-linux-musl   # Linux: static-pie, no libc needed in the image
```

## Run on the Mac (M5 or Air)

```sh
R=/private/tmp/asb-run   # outside $HOME
python3 -I coord.py init  $R --bin native/target/release
python3 -I coord.py stage $R secrets-fast/secrets-fast=/path/to/any-build fnox=/path/to/fnox ...   # NAME=SRC or NAME/FILE=SRC
python3 -I gen_cases.py mac cases-mac.json --secrets-fast /path/to/secrets-fast
python3 -I coord.py setup    cases-mac.json $R
python3 -I coord.py validate cases-mac.json $R --attempts 5       # every row, every failure reason printed
for s in 1 2 3 4 5; do python3 -I coord.py session cases-mac.json $R --seed $s; done   # 5 independently started sessions
python3 -I stats.py table   $R/private/results/session-*
python3 -I stats.py compare CASE_A CASE_B $R/private/results/session-*
# protocol v0.3 (drive-idle.sh, kinds main/par20/cold): table only this machine's v0.3 sessions; stats.py refuses a mix
python3 -I stats.py table   $R/private/results/session-*-m5-v03-*
```
Homebrew `age` 1.3.2 and `age-plugin-se` 0.2.1 are pinned; the Secure Enclave rows use a tag key made with
`--access-control none` (no prompt) and stores written by age 1.3.2 for every tool.

## Run on Linux (VPS, inside the bench image)

```sh
docker run --rm --network none --user 0 --entrypoint /bin/sh -v <bench-host-dir>/round2-harness:/h <round-1 image> -c '
  python3 -I /h/harness/coord.py init /sbrun --bin /h/bin && ...same commands as above with "linux"... '
```
Results stay in `/sbrun/private` inside the container; copy them to the mounted `/h/out` at the end
(the mount itself must not be readable by entrants: mount it under a root-only path, as `/h` is).
`selftest` on Linux: `sh <bench-host-dir>/round2-harness/run-selftest.sh` (that wrapper is not published).

## Session mechanics (what `coord.py session` does)

1. Start each entrant's helper and its daemons (with a readiness probe).
2. Pilot: 5 attempts per case, recorded. A case with 0 of 5 passing is marked "failed validation" and not run
   further (it is printed with its failures). Pilot median > 250 ms puts the case in the slow pass.
3. Fast pass: 20 warmup rounds + 300 timed rounds; slow pass: 3 warmup + 60 timed rounds. Order is
   `random.Random(seed)` shuffled per round; 1-minute load recorded every round.
4. Every attempt is written to `attempts.jsonl`: phase, round, case, ns (helper), coordinator round trip,
   ok, reason, status, exit code, stdout and stderr sizes, scrubbed first stderr line, pipes-held flag.
   stdout is never stored. Fixture values are scrubbed from the stderr line.
5. A case whose timeouts alone exceed 1% of its planned rounds is stopped (it cannot be ranked any more).
6. GC is frozen and disabled during rounds and collected between rounds (the timing itself is native).
7. `session.json`: machine, seed, per-round load, discard verdict (load > cores/2 in > 5% of rounds),
   artifact sha256 re-hashed at session start, harness and helper sha256, per-case status.

## Harness choices the protocol does not fix (listed here, PROTOCOL.md untouched)

- Slow-pass warmup is 3 rounds (protocol says only "60 rounds").
- "Failed validation" (0/5 pilot) and "stop after timeouts exceed 1%" are harness policies to keep a hanging
  case from costing 10 s x 320 rounds.
- Timing ends at the reap of the direct child once its pipes are closed. If a descendant keeps the pipes
  open after the child exits, the sample ends at the reap and is flagged `held`.
- `par20` is 20 children spawned back-to-back by the helper; the time is first spawn to last reap, and every
  child must meet the get1 contract.
- Scale shapes: s500, s5000 (one scope), scope5 (5 scopes x 20 values, scopes 2 and 4 encrypted to a key the
  machine does not keep, target in scope 5).
- The miss/wrongkey contract is "non-zero exit and empty stdout"; stderr is recorded, not judged.
