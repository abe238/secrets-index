# Edition v0.4 (M5 only): Bypass joins, fastsecrets 0.4.1

Status on 2026-12-03: **run, verified and published.** 18 sessions ran on the M5 on 2026-12-03 from 11:51 to 15:59
PT; 15 were kept (main 5 of 7, par20 5 of 6, cold 5 of 5). Results: `expected-v0.4/` (start with
`expected-v0.4/SUMMARY.md`); raw sessions: `data/v04/m5/`. `python3 editions/v0.4/verify_edition.py` re-derives every
file in `expected-v0.4/` from the raw data and re-runs `verify.py` for v0.3.1. The published v0.3.1 edition is
unchanged: `harness/`, `expected/`, `data/v03/` and `verify.py` are untouched. `PROTOCOL.md` changed only by the
appended v0.4 amendment (below), approved by the benchmark author on 2026-12-03.

## Read first (bad news and open decisions)

1. **The sessions ran in the daytime, with the owner using the Mac.** The documented driver gates are local time
   23:00 to 08:00 and at least 600 s of user idle time (`RERUN.md`, `harness/drive-idle.sh`). For this run the
   benchmark author chose to override both: `ASB_ANY_HOUR=1` and `IDLE_MIN=0` (commit `a3fd554`; the driver's start
   line records `idle_min=0 any_hour=1`, see `run/drive-idle.log`). The load gate (1-minute load below cores/2 - 2
   to start a session) and the protocol's load rule for every round stayed on. The load rule discarded 3 sessions
   (main seeds 23 and 25: 22 and 32 of 360 rounds over; par20 seed 24: 20 of 300 rounds over), and the driver
   replaced them with new seeds. Of the kept sessions, one (main seed 26) had 4 of 360 rounds over, under the 5%
   limit; the others had 0. Activity on the Mac below those limits can still have slowed some rounds, and it does
   so for every entrant in the same rounds. The v0.3.1 M5 sessions ran at night (session starts 01:58 to 04:33 PT on 2026-12-02)
   under the default gates.
2. **One pair has no verdict, and there Bypass has the lower median.** `bypass.session.get1` (25.37 ms) vs
   `fastsecrets.pwkey.get1` (333.56 ms): the two rows ran in different passes (the pwkey row is over 250 ms, so it
   runs in the slow pass), so there is no paired comparison. On the median, Bypass is faster there. In the other
   29 of 30 Bypass vs fastsecrets comparisons, fastsecrets is faster (`expected-v0.4/SUMMARY.md`).
3. **Bypass runs with two per-entrant sandbox exceptions** (the amendment below). Without them, every Bypass request
   fails inside the bench sandbox. The exceptions are recorded in every main and par20 `session.json`
   (`sandbox_exceptions`); the cold sessions have no Bypass row and record none.
4. **The 8 `fastsecrets.soft-nodefault.*` rows are dropped.** They ran a `--no-default-features` build, and the
   0.4.1 release ships only the default build. These were the author's fastest software rows (2.13 ms get1 in
   v0.3.1). Dropping them hurts the author, not a rival.
5. **`fastsecrets.pwkey.get1` is now measured: 333.56 ms, 0 of 300 failed.** It failed validation in every v0.3.1
   session because the 0.3.1 product rejected `AGE_KEY=/dev/stdin`. It is a composition, so it is unranked. As
   `analysis/FAIRNESS.md` expected, it is far slower than the other passphrase-wrapped rows on this machine:
   `psst.password.get1` 16.90 ms and `gopass.age-agent.get1` 8.18 ms.
6. **Bypass's three read rows (get1, get5, get1big) and par20 are labeled compositions, so they are never ranked.**
   Bypass has no read command. A value reaches stdout only through a second program (`/usr/bin/printenv`, or
   `/usr/bin/env` for get5) that `bypass run` launches. `run1` and `run5` are Bypass's own operation and are
   ranked like any other row.
7. **tmux is used in place from Homebrew (3.8) and is not pinned.** It drives the TUI at daemon start only, and is
   never timed. Its sha256 is recorded in `RUNROOT/tools/bypass/BUILD` at prepare time.
8. **Run-time limits:** `/private/tmp` does not survive a reboot. After a reboot, the night runner exits 2 with
   that reason until `editions/v0.4/prepare.sh` is run again.

## How an edition works

- An edition is a new session set with its own harness hash. It is never pooled with another edition.
  - `stats.py` refuses to mix protocol generations.
  - Separately from that, the night runner and `summarize.py` refuse sessions that differ in `coord.py` hash,
    cases-file hash or `edition`.
  - Every v0.4 `session.json` records `"edition": "v0.4"` and its own `coord.py` hash (`harness_sha256`).
- The edition's harness lives in `editions/v0.4/harness/`, so the pinned v0.3.1 files that `verify.py` checks stay
  byte-identical:

| file | sha256 | relation to v0.3.1 |
|---|---|---|
| `coord.py` | `8120609db0d7a98a2505bd7de267518d14065bd588750934cf80574ae134c5b0` | `harness/coord.py` plus per-entrant sandbox exceptions, `edition` and `sandbox_exceptions` in session.json, `HARNESS_VERSION` 0.4.0. For an entrant that declares no exception, the profile is byte-identical. |
| `stats.py` | `c1fb7df20cc538998ea4bce8dcc9cd8db5f5476a35dd825278d79b14416ed24c` | byte-identical to `harness/stats.py` |
| `drive-idle.sh` | `7a9d1d063faeda09c1a7328b2ffed7d1fe93a14366694f9644638b34606ea3f3` | `harness/drive-idle.sh` with the session label (`<M>-v04-<kind>`) and the default H and R changed, plus the `ASB_ANY_HOUR=1` override (commit `a3fd554`; used for this run) |
| `edition_cases.py` | `7251d743dee10ab1f91b76fbbbba3c22481ea09f476f0c40661ec25051c55584` | new |
| `cases-mac.json` (made by prepare.sh) | `71373b85598a70258b2d3939f61d3540c462831602d177914e40418dd5d77c0e` | see below |

- **Cases.** `edition_cases.py` starts from the exact file the published M5 sessions ran (`data/v03/m5/cases-mac.json`,
  sha256 `54097ef1...`). It then:
  - keeps 173 rows byte-identical;
  - drops the 8 soft-nodefault rows;
  - adds 6 Bypass rows and the `bypass` entrant;
  - marks `edition` and `protocol` as v0.4.

  Result: 179 rows. The fastsecrets rows keep their argv and stores. Only the binary staged at
  `{tools}/fastsecrets/fastsecrets` changes, to the 0.4.1 release binary.
- **Results.** They go to `data/v04/m5/` (sessions) and to `expected-v0.4/`, a sibling of `expected/`.
  - The site leaderboard (`scripts/build-index-data.py`) reads `expected/` for v0.3.1 and `expected-v0.4/` for v0.4,
    and keeps them apart as two editions (an edition switcher; each machine opens on its newest edition).
  - The fastsecrets site check (`check.mjs`) treats every entry of `expected/` as a file.
  - So the new edition never goes inside `expected/`.
- **Session set.** The same structure as v0.3.1 on the M5: `drive-idle.sh m5 5 8 20`. That means main, par20 and
  cold sessions, 5 kept of each, at most 8 started of each, and seeds from 20.

## Bypass: classification and rows

- **Default mode: not timeable.** Bypass's default is that a person approves every `bypass run` request in the
  running TUI. A timed sample would time a person. It is listed under `skipped`.
- **Measured mode: "approve for this session".** It is classified the way PROTOCOL.md and FAIRNESS.md classify the
  fnox daemon rows (a resident unlocked process), with the same labels:
  - `resident: daemon`: the Bypass TUI holds the unlocked vault in memory and answers each `bypass run` over its
    Unix socket.
  - `key_at_rest: passphrase-wrapped`: a KDBX 4 vault behind a master password (ChaCha20, Argon2d, gokeepasslib
    3.6.0 defaults).
  - `mode: non-default: session approval ...`, with the exact setting: the grant is made once per bench identity
    at daemon start, and the TUI runs with `--idle-timeout 24h`.
  - FAIRNESS.md group: "with a value cache", like `fnox.se-tag-daemon` and `fnox.soft-daemon`. Like those rows,
    Bypass rows must stay out of any "cache-free" comparison (FAIRNESS H1).
- **Identity.** Every row runs as `BYPASS_IDENTITY_TOKEN=secrets-index-bench-e46d70c2...`, a dummy bearer for a
  dummy vault. One grant covers the 6 entries the rows read (BENCH_TOKEN_01 to 05 and BENCH_BIG_4K).

| row | argv after `bypass run --env-file {entrant}/refs/<f>.env --` | ranked? |
|---|---|---|
| `bypass.session.get1` | `/usr/bin/printenv BENCH_TOKEN_01` (refs `one`) | no: composition |
| `bypass.session.get5` | `/usr/bin/env` (refs `five`). macOS `printenv` takes one name; `env` also prints the row's non-secret variables | no: composition |
| `bypass.session.get1big` | `/usr/bin/printenv BENCH_BIG_4K` (refs `big`) | no: composition |
| `bypass.session.par20` | as get1, 20 concurrent (par20 sessions) | no: composition |
| `bypass.session.run1` | `{child} {nonce} BENCH_TOKEN_01` (refs `one`) | yes |
| `bypass.session.run5` | `{child} {nonce} BENCH_TOKEN_01..05` (refs `five`) | yes |

Not possible, with reasons (recorded in the cases file's `skipped`):
- **miss:** a reference to a missing entry opens a review dialog and waits for a person until `--timeout`. This was
  seen in the spike, so a miss row would time the timeout.
- **wrongkey and cold:** both need the TUI restarted and the vault unlocked. A restart drops the session grant, so
  the first read needs a person.
- **run1-masked:** Bypass does not mask command output (its CLI.md).
- **dump:** Bypass has no export or list-values command.
- **Scale shapes (s500, s5000, scope5):** possible (one vault per shape, opened in the same TUI), but not built in
  this edition.

## Protocol amendment (approved 2026-12-03, appended to PROTOCOL.md's change log)

The text as proposed before the run. It was approved unedited and appended to PROTOCOL.md under "v0.4 (approved
2026-12-03 ...)":

> ### v0.4 (proposed 2026-12-03; edition v0.4, M5 only)
>
> **Per-entrant sandbox exceptions (macOS).** An entrant may declare exceptions to its sandbox profile in its cases entry, and only these two kinds. Every exception is printed in `session.json` (`sandbox_exceptions`). An entrant that declares none gets the v0.3.1 profile byte for byte.
> - `sandbox_write_regex`: a path the tool hard-codes outside its own directory, anchored under `/private/tmp/`. Bypass 0.5.0: `^/private/tmp/bypass-[0-9]+-[0-9a-f]+(/|$)`, its IPC socket directory (Bypass `internal/run/protocol.go`, `SocketPath`).
> - `sandbox_exec_no_sandbox`: a setuid system binary the tool runs. It then runs outside the sandbox. Only `/bin/ps` is accepted. Bypass 0.5.0 runs `/bin/ps -p PID -o comm=` on both ends of every request to check that the peer is the same Bypass binary (`internal/run/auth_darwin.go`). A sandboxed process cannot exec a setuid binary at all, so without this rule every Bypass request fails with "cannot identify IPC peer".
>
> What the two exceptions open. The entrant can write under `/private/tmp/bypass-*`. It can run `/bin/ps`, which lists processes. The harness README already lists "can see other processes" as a residual of the sandbox. On this M5 (macOS 27.2.1), `ps -E` run that way did not show another process's environment. This was one test, not a proof.
>
> What they cost or give. `ps` adds work to every Bypass request (two `ps` runs per request at least, plus the TUI's caller-ancestry walk of up to 6 more). That work is Bypass's own and is timed. The exceptions give Bypass no access to the fixture, the results or another entrant's directory.
>
> **Entrant daemons driven by a terminal (Bypass).** A daemon may start a terminal program in a detached tmux session, with a private socket in the entrant's tmp directory. It may type a dummy password and approve a request with key presses, all inside the entrant's sandbox. It must write its ready file only after a repeat request succeeds without a key press. If any step fails, it writes no ready file, and the rows fail their contract.
>
> **Rows.** The 8 `fastsecrets.soft-nodefault.*` rows are dropped: the 0.4.1 release has no `--no-default-features` artifact. The fastsecrets rows run the 0.4.1 release binary.

## Pins (`editions/v0.4/tools.lock.json`; downloaded to the bench tools area, never installed)

| tool | archive sha256 | staged file sha256 | publisher check |
|---|---|---|---|
| Bypass 0.5.0 `bypass_0.5.0_darwin_arm64.tar.gz` | `a936dc0c...5a38` | `bypass` `6b6dfaa1...0dee` | matches the release `SHA256SUMS` |
| fastsecrets 0.4.1 `fastsecrets-aarch64-apple-darwin.tar.gz` | `ddc32314...942a` | `bin/fastsecrets` `43ded65f...731a` | matches the release `SHA256SUMS` |
| age 1.4.0 `age-v1.4.0-darwin-arm64.tar.gz` (tools/age140) | `4df1e454...4876` | `age` `07af3c9e...dc81` | equals the age140 hash recorded in the published M5 sessions |
| age-plugin-se 0.3.0 `age-plugin-se-v0.3.0-macos.zip` (tools/age140) | `c1950c68...2df9` | `7452c47d...637f` | no published checksum |
| mkvault (built here, Go 1.27.4, `-trimpath`) | n/a | `d0f61fea...d122` | two builds gave the same hash |

The other rivals are unchanged from `rerun/mac/tools.lock.json`. `prepare.sh` re-fetches them, and
`rerun/check_staged.py` found all 13 rival binaries byte-identical to the published sessions. The age 1.4.0 and
age-plugin-se 0.3.0 staging was a manual step in v0.3.1 (GAPS.md 5) and is now code.

The dummy vault is made by `mkvault` in the entrant's setup step, inside its sandbox:
- the fixture reaches it on stdin;
- the master password is a dummy passed in the environment;
- no value reaches argv or any file except the vault.

Each run root has its own random fixtures, so no vault is committed.

## Validate (2026-12-03, `validate/`; 5 attempts per row, not timing)

- **179 of 179 rows passed 5/5, unattended.** This includes all 6 Bypass rows and all fastsecrets rows on 0.4.1.
  The log and JSON are in `validate/`. Validate medians come from a busy machine and are not results.
- **Two earlier validates failed, and both causes are fixed:**
  - Without the `/bin/ps` exception, all Bypass rows were 0/5: "cannot identify IPC peer". A sandboxed process
    cannot exec setuid `/bin/ps` under any profile without `(with no-sandbox)`.
  - `get5` was 0/5 with `printenv` given five names: macOS `printenv` prints one.
- **Night-scale check (2026-12-03):** `validate --attempts 325 --entrants bypass` passed 325/325 on all 6 Bypass
  rows. That is one TUI answering about 1,600 requests, plus 6,500 par20 connections. The machine was busy (medians
  45 to 61 ms, par20 656 ms), so these are not results. If `bypass.session.par20` pilots over 250 ms at night, it
  runs in the slow pass (60 rounds). Then it has no paired comparison with the fastsecrets par20 rows, and the
  summary prints that pair as "no paired comparison", never as "no".
- **Soak (2026-12-03):** the daemon was started exactly as `coord.py` starts it (same profile and env), and the TUI
  was left untouched for 16 min. The default idle lock is 15 min. A sandboxed request then still returned the value
  (41 bytes), no screen line mentioned "locked", and no Bypass process was left after TERM. The TUI is started fresh
  by `coord.py` for every session, with `--idle-timeout 24h`.

## How the TUI is automated (`bypass/bench-tui.sh`, the entrant's daemon)

`coord.py` starts it inside the entrant's sandbox for every validate and every session, as it starts the fnox and
gopass supervisors. It uses the same tmux calls as Bypass's own evals (`evals/tmux_integration_test.go`):

1. `tmux new-session -d -x 120 -y 35` runs `bypass --idle-timeout 24h vault/bench.kdbx`.
2. It waits for "UNLOCK VAULT", then `send-keys -l` the dummy password and Enter, then waits for `BENCH_TOKEN_01`
   on screen.
3. It sends one request for the 6 entries as the bench identity (`bypass run --env-file refs/grant.env --
   /usr/bin/true`), waits for "Approve for this session", and presses `s`.
4. It checks that the request exited 0, that a second request exits 0 with no key pressed, and that nothing is
   pending. Only then does it write `tui.ready`, which is coord.py's ready check.
5. On TERM (end of session), it runs `tmux kill-server`.

Each step has a time limit. A failure is written to `entrants/bypass/tui.log` with the last screen lines (no values
are ever on screen). Every request in this script runs `/usr/bin/true`.

## Night runner

- `scripts/night-edition.sh` runs one night: preflight, the gated driver, then package, summarize, verify and
  summary. Its header lists the exit codes.
- `scripts/com.local.secrets-index-night.plist.example` is a LaunchAgent that starts the runner at 22:45 daily.
  It is not loaded.
- `editions/v0.4/summarize.py` writes `expected-v0.4/`.
  - It runs `stats.py compare` for every Bypass row against every fastsecrets row of the same op.
  - It exits 10, printing "ask the owner", if Bypass is faster on any pair, or might be (no verdict while its median is
    lower).
  - It was tested on the published v0.3 M5 data with fnox as the rival: it flagged `fnox.se-tag-daemon` against
    the chip rows and did not flag `fnox.soft.get1` against `fastsecrets.soft.get1`.
- `editions/v0.4/verify_edition.py` re-derives `expected-v0.4/` from `data/v04/m5`. It checks one coord.py, one
  cases file and edition v0.4 across all sessions, and it re-runs `verify.py` for v0.3.1.

**Time estimate (M5).** The v0.3.1 M5 set took 151 min of session time, 2 h 36 min from first start to last end
(main 22 to 24 min, par20 5 min, cold 2 min).

| change in v0.4 | effect per round | effect per session |
|---|---|---|
| main sessions: 5 Bypass rows added (about 26 to 33 ms each in validate) | about +130 ms | about +45 s |
| main sessions: `fastsecrets.pwkey.get1` joins the slow pass (about 400 ms x 63) | | about +25 s |
| main sessions: 7 nodefault rows dropped | about -15 ms | |
| par20 sessions: `bypass.session.par20` added (about 160 to 180 ms) | | about +1 min |

- Total: about 160 min of session time, so about **2 h 45 min** of wall time if every gate passes from 23:00.
- That fits one 23:00 to 08:00 window, with about 6 h of slack for gate waits (user idle 600 s, load).
- Actual run (2026-12-03, daytime, see "Read first" 1): 11:51 to 15:59 PT, 4 h 8 min for 18 sessions, 3 of them
  discarded by the load rule and replaced.
- The preflight validate adds about 1 min before the driver starts. `verify_edition.py` adds about 5 min at the
  end (it re-runs `verify.py`).
