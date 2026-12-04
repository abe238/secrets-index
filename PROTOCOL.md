# secrets-index protocol v0.3.1

Version history in one line: v0.2 frozen 2026-12-01, before any round-2 product change was measured; v0.3 and v0.3.1 amended 2026-12-02, after data was seen (see "Change log" at the bottom).

Changes to this file after this date must be listed at the bottom with a date and a reason. The author of the benchmark also authors one entrant ("fastsecrets"); that entrant is tagged "author" everywhere.

## Fixture
51 dummy values: `BENCH_TOKEN_01..50` (40 hex chars) and `BENCH_BIG_4K` (4096 hex chars). Each entrant gets its own store built from the fixture, in its own directory. Larger shapes for the scale cases: 500 and 5000 values; a 5-scope store where 2 scopes are not decryptable by this machine.

## Operations (one table per operation per machine; no blended score)
- `get1`: print exactly one named value. stdout minus one trailing newline must equal the value.
- `get5`: print exactly five named values. Output containing a sixth fixture value fails.
- `dump`: print the whole store (separate table, never mixed with get5).
- `get1big`: the 4 KB value.
- `run1`: start the shared child program with exactly one secret in its environment. The child prints the sorted NAMES of fixture variables it inherited and sha256(value + nonce). A case fails if the child received any other fixture variable or the digest is wrong.
- `run1-masked`: as run1, and the child also prints the raw value between known delimiters on stdout and stderr. The raw value must be absent, the tool's redaction mark present, and the surrounding text intact.
- `run5`: five secrets, one child.
- `miss`: a name that does not exist. Expected: non-zero exit, empty stdout. Timed.
- `wrongkey`: a store this machine's key cannot decrypt. Expected: non-zero exit, empty stdout. Timed.
- `cold`: first read after the tool's daemon or agent (if any) is stopped and the tool's caches are deleted. One sample per round.
- `par20`: 20 concurrent get1 from one parent; wall time until all exit.
- Scale: get1 on the 500 and 5000 value stores; get1 on the 5-scope store.

## Eligibility and configuration
- Every entrant runs in its documented default mode for the platform. A non-default mode is allowed as an extra row labeled with the exact setting. Tools whose default needs the login keychain or a GUI prompt run only in a documented headless mode and the row says "non-default".
- Columns on every row: key at rest (plaintext file, passphrase-wrapped, Secure Enclave no prompt, Secure Enclave with prompt, OS keychain, server), resident process (none, agent, daemon, server), version, sha256 of the artifact, exact argv.
- Secure Enclave comparisons use the same recipient type for every tool, written by the same age version.
- Versions are pinned; both machines use one adapter generator and one case-id scheme.
- Cloud services are not measured. Community-reported numbers appear in a separate cited table with no ranks or ratios.

## Measurement
- Fresh process per sample, no shell unless the row is a labeled composition. Wall time around spawn-to-exit with stdout and stderr captured. Per-case deadline 10 s; a timeout is a failure.
- Every attempt is recorded with its outcome. A case is ranked only if at least 99% of attempts meet its contract; the failure count is printed in the table.
- Each case has its own state directory. Entrants cannot read the fixture, other entrants' stores or the results.
- Floors (`true`, `sh -c true`, `bash -c true`, the shared child alone) are printed as reference rows. No floor-subtracted ranking and no ratios built on floor-subtracted numbers.
- A session = 20 warmup rounds + 300 timed rounds, cases in a seeded random order per round, 1-minute load recorded every round. A session is discarded if load exceeds cores/2 for more than 5% of rounds.
- At least 5 independently started sessions per machine. Slow cases (median over 250 ms) run in their own pass with 60 rounds.

## Statistics
- Reported per case: median of session medians, min and max session median, p90 and p99 pooled, failures. Percentiles use the nearest-rank method over all successful timed attempts pooled across kept sessions: sort the n values and take the value at position ceil(q x n), 1-based (`harness/stats.py` nearest_rank).
- Comparison of two cases on one machine: per-round paired differences inside each session, block bootstrap over sessions and 10-round blocks, 95% interval on the median difference.
- Tie margin, fixed in advance: two cases are "tied" unless the interval excludes zero AND the median difference exceeds both 0.5 ms and 5% of the faster case. Otherwise "inconclusive" or "tied" is printed. No cross-machine comparisons.

## Security observations (not a score)
Reported per tool and configuration as: exposure observed, resistance observed, unknown (detector could not see its positive control), not applicable. Every detector has a positive control. TTL and audit-log support are listed in a feature matrix, not here.

## Change log
(none before v0.3)

### v0.3 (2026-12-02, approved by the benchmark author)

**Made after round-2 data was seen.** It changes how sessions are grouped and judged for load, and (macOS) adds one environment variable that every login session has. It changes no contract, timing method (wall time around spawn-to-exit), statistic or tie margin. It does change WHEN par20 rounds run: par20 rows run in their own sessions, with a quiet pause about every 10 rounds (see "Pacing" below), and that pacing measurably changes par20 numbers. Argv changes only for the rows named at the end.

What changed:
- `par20` rows (20 concurrent readers) run in their own session kind, labeled with the suffix `par20` (`coord.py session --kind par20`). Main sessions (`--kind main`) exclude them. Cold sessions are unchanged.
- Main and cold sessions keep the v0.2 load rule exactly: one 1-minute load sample per timed round, read before any case of the round spawns; discard if more than 5% of rounds exceed cores/2.
- par20 sessions are judged on OUTSIDE load instead (amended twice on 2026-12-02, see "Outside load" below): busy cores used by processes outside the benchmark's own process tree, read in quiet probes between rounds. A round is over if the larger of the probes just before and just after it exceeds cores/2; the session is discarded if more than 5% of timed rounds are over. The 1-minute load is still recorded before and after each round, for reporting only (`load`, `load_end_of_round`, `load_rule.load1_rounds_over_not_judged`).
- `stats.py` refuses to pool sessions of different generations (v0.2 vs v0.3, with vs without a kind), so old sessions in a reused run root can never count toward the 5-session minimum.
- `stats.py`: par20 rows rank only from kept par20 sessions (at least 5). Every other row ranks only from kept non-par20 sessions, as before. The tie rule is unchanged. A session without a recorded kind (every v0.2 session) counts for every row it holds, as in v0.2.
- macOS: every environment the harness gives any entrant (timed runs, cold-row pre steps, setup steps, daemons and their ready checks) gets `__CF_USER_TEXT_ENCODING`, set to the value a login session on that Mac has (see "Fairness fix" below). Linux is unchanged.

#### Outside load (par20 sessions; amended 2026-12-02, twice, after two earlier rules failed in measurement)

**Current rule (second amendment, quiet probes; `coord.py` `OutsideCpu.probe`, `OutsideCpu.per_round`).** The reviewer (`v03/REVIEW.md`, finding 1) showed that the first amendment below measured the CPU outside processes GOT while 20 readers ran, not the CPU they WANTED: on the M5, 10 dummy burners that read 12.1 cores with no bench read 5.8 to 8.1 during a par20 session, and the session was kept. Outside demand can only be read while the bench is not competing for CPU. So:
- A quiet probe is a pause in which the bench spawns nothing. macOS: wait for the next host-counter batch (the kernel publishes `host_statistics` CPU ticks about once per second), then span 2 more batches (about 2 s); outside cores = (busy ticks / all ticks) x cores - bench tree CPU / wall. The ratio needs no wall-clock alignment. Linux: `/proc/stat` over 2.0 s, same formula (steal counts as busy). The bench tree's own share is recorded per probe (`outside_probes`), for reporting.
- Probes run before the first timed round of each pass, after every 10 timed rounds (the stats block size) and after the last timed round. Each timed round is judged on the larger of the probes just before and just after it. Then the unchanged threshold (cores/2) and 5% rule.
- No-bench meter check (M5, 18 cores, `v03/FIXES.md` section 5): 0 burners 1.5 to 1.8, 4 burners 5.8 to 6.2, 8 burners 9.1 to 9.3, 10 burners 10.7 to 11.3 busy cores.

**Proof on the M5 (cutoff 9; dummy data; rows `fastsecrets.soft.par20`, `fnox.soft.par20`, `fnox.soft-daemon.par20`):**
- Otherwise idle, two full sessions (300 timed rounds, seeds 50 and 52): both **kept**, 0 of 300 over, probes 1.5 to 2.8 cores (medians 1.8 and 2.0). Session length 96 and 99 s.
- 10 burners outside the tree (100 timed rounds, seed 90): **discarded**, 100 of 100 over, probes median 11.1. The 1-minute load rule would have marked only 20 of 100 rounds over.
- 4 burners (seed 91): **kept**, 0 of 100 over, probes median 5.8. Its par20 medians were 51% to 71% above idle. This is the cores/2 threshold working as designed, not a meter fault: load below half the cores is allowed in every session kind.
- 8 burners (seed 92): **discarded**, 90 of 100 over, probes median 9.2. Borderline by construction (8 burners plus about 1.6 cores of background sit just above 9).
- Linux (VPS container, 8 cores, cutoff 4), one full idle session of `fastsecrets.soft.par20` (seed 46): kept, 0 of 300 over, probes 0.3 to 2.5 cores (median 1.4). Session length 79 s.

**Pacing (measured; an operator decision before launch).** Pausing changes par20 numbers, so the probe cadence is part of the measurement. M5 medians in ms (`fastsecrets.soft.par20` / `fnox.soft.par20` / `fnox.soft-daemon.par20`):
| how par20 rounds ran | sessions | medians |
|---|---|---|
| v0.2 style: par20 rows mixed among 45 single-process rows, no `--kind` (seeds 70, 80, 100 rounds) | 2 | 7.16 / 13.50 / 17.11 and 7.19 / 13.64 / 17.22 |
| par20 only, probe every 10 rounds (shipped; seeds 50, 52, 300 rounds) | 2 | 7.17 / 13.52 / 17.19 and 7.21 / 13.71 / 17.32 |
| par20 only, probe before every round (seeds 71, 81, 100 rounds) | 2 | 9.03 / 15.47 / 22.18 and 8.71 / 15.77 / 20.88 |
| par20 only, back to back (the first v0.3 code; seeds 72, 82 at 100 rounds; seed 51 at 300) | 3 | 8.82 / 18.43 / 21.66, 8.66 / 17.91 / 21.74; 9.52 / 22.20 / 25.98 |
- Back-to-back par20 rounds load the machine with the bench's own work, and it grows with session length; that also inflated the earlier v0.3 proofs (seed 42: 10.24 / 22.60 / 30.08). A pause before every round makes each round start cold. Every 10 rounds reproduced the v0.2 mixed-session numbers within 1.5% on all three rows in both sessions, which is why it was kept. The effect is unequal across entrants (fnox.soft moved most), so the cadence changes comparisons, not only levels.
- Within a probe-every-10 session, the round right after a probe is slower (M5 seed 50: 8.86 vs 7.09, 15.45 vs 13.38, 21.71 vs 17.02 ms); that is 1 round in 10, and the round's case order is shuffled as always.
- Linux shows the same direction: seed 46 (probes) median 6.78 ms vs seed 44 (back to back) 9.29 ms.
- Not measured: a par20 session with the launch row set (11 par20 rows on the Macs, 6 of them Secure Enclave rows). Between two probes the bench then runs 10 rounds of 11 rows, far longer than in the 3-row pilot, so the pacing match above may not carry over, on the M5 too.
- Not measured: the Air. There, the v0.2 mixed session and the back-to-back helper par20 sessions gave nearly the same par20 medians (for example `fnox.soft.par20` 22.96 vs 22.44, `security.keychain-file.par20` 25.24 vs 25.02), so on the Air probes may move par20 numbers in a direction not yet seen. `v03/LAUNCH.md` makes this the first par20 check on the Air.

Known limits of the current rule:
- CPU the bench causes in OTHER processes that is still running during a probe counts as outside load (securityd for keychain rows, the Secure Enclave and CryptoTokenKit daemons for chip rows, a daemon that re-parented itself out of the tree). Probes start at the next counter batch after the round, so short-lived induced work mostly falls outside them. Not measured for keychain or chip rows (no chip reads were allowed tonight). So a row's behavior CAN change whether its session is kept, though only for the whole session and every par20 row in it together.
- CPU burned inside the bench tree (a spinning rival daemon) is subtracted, so it is not judged; each probe's `tree` share is recorded so it can be audited.
- Outside load that starts and stops between two probes (about 2 s apart plus 10 rounds) is not seen.

**First amendment (superseded): trailing 30 s window.**

The first v0.3 draft judged par20 sessions on the 1-minute load read just before each round. That is the v0.2 sample point, and the 1-minute load is a slow average, so it reads nearly the same just before a round as during one. In the Air helper run, all five par20-only sessions were over the limit in 97, 121, 219, 283 and 300 of 300 rounds (`helper/data/air-protocol/analysis/par20-discarded-info.txt`). On an otherwise idle M5, a par20 session pushed the 1-minute load to 13 to 23 (cutoff 9). The bench was measuring itself.

Method (`coord.py` `OutsideCpu`): outside busy cores = (host busy CPU time - benchmark tree CPU time) / wall time.
- Host busy time: macOS `host_statistics(HOST_CPU_LOAD_INFO)` user+system+nice ticks; Linux `/proc/stat` user+nice+system+irq+softirq+steal. Steal is time that other tenants of the VM host took, so it counts as outside load.
- Benchmark tree: `coord.py` and every live descendant (spawner helpers, the daemons they start, running children), each with its own CPU time plus that of its exited, reaped children. macOS uses `proc_pid_rusage` v2 and Linux uses `/proc/<pid>/stat` utime+stime+cutime+cstime. No process is spawned to take a sample.
- Window: 30 s ending at each timed round, or back to the session's first sample when the session is younger. Why not the round alone: macOS publishes its host tick counters in batches about once per second, and a par20 round lasts about 0.1 s. A per-round reading on the idle M5 ranged from -12 to +136 cores and discarded the session (24 of 300 rounds over). A 10 s window still swung by about 3 cores, so the window is 30 s.
- Threshold in the same spirit as v0.2: more than half the cores busy with work that is not the benchmark's, in more than 5% of timed rounds.

Proof on the M5 (18 cores, cutoff 9; dummy data; the three par20 rows that need no Secure Enclave: `fastsecrets.soft.par20`, `fnox.soft.par20`, `fnox.soft-daemon.par20`; `v03/FIXES.md` section 4):
- Otherwise idle machine, one full session (300 timed rounds): **kept**, with 0 of 300 rounds over and outside load 0.8 to 3.7 cores (median 3.1). The 1-minute load was 13.1 to 16.9, so the v0.2 rule would have marked 300 of 300 rounds over.
- The same session with 16 CPU burners started outside the tree: **discarded**, with 300 of 300 rounds over and outside load 9.5 to 13.0 cores (median 10.5). The burners were then killed, and none were left.
- Linux (VPS container, 8 cores, cutoff 4), one full session of `fastsecrets.soft.par20`: kept, 0 of 300 over, outside load 0.6 to 0.9 cores.

Known limits of the first amendment, as written then:
- CPU the benchmark causes in OTHER processes counts as outside load. Examples: securityd for the keychain rows, the Secure Enclave and CryptoTokenKit daemons for chip rows, exec and code-signing checks, and a daemon that re-parents itself out of the tree. On the idle M5 the outside reading during the bench (median 3.1 cores) was about 1 core above a 2.2-core host reading taken over 1 s with no bench running (a rough baseline). The keychain-file and chip par20 rows were NOT run under this rule on the M5. Their induced load on the Air is unmeasured.
- A burst of outside load shorter than the window is diluted. It is still far less diluted than in the 1-minute average.
- macOS does not let a non-root process read other users' process CPU, so outside processes are seen only through the host counters. Those counters include processes that started and ended inside the window, which is why this method was chosen over summing `ps` deltas.
- Under saturation, outside processes get less CPU than they ask for. 16 burners showed as about 10.5 busy cores. (This limit is what finding 1 of the review turned into a failing check; the second amendment replaced the rule.)

#### Fairness fix: `__CF_USER_TEXT_ENCODING` (macOS; added 2026-12-02; it makes rivals faster)

The v0.2 harness ran every entrant with a cleared environment. A real macOS login session always exports `__CF_USER_TEXT_ENCODING`. Without it, every tool that loads CoreFoundation does extra start-up work. Evidence (Air, 5 sessions each, `helper/data/air-protocol/analysis/tables-main.txt` vs `analysis-cf/tables-main.txt`): with the variable set, `fnox.soft.get1` went from 6.35 to 5.41 ms, `security.keychain-file.get1` from 6.38 to 5.83, `fnox.se-tag-daemon.get1` from 6.86 to 6.58, and fastsecrets default in-process from 8.58 to 8.04. The `--no-default-features` fastsecrets rows did not move, because that build presets the variable itself. Rivals get faster, and so does the author's default build.
- Value, derived as macOS does: `0x<uid in hex>:` followed by the contents of `~/.CFUserTextEncoding`. This gives `0x1F5:0x0:0x0` on the M5, the same value the M5's own login shell has. The Air run above used the same value. `coord.py` derives it once, outside the sandbox, and records it in every `session.json` and validate file (`spawn_env_added`).
- It is identical for every entrant and every row, including floors. No case file changes. Linux gets nothing, since CoreFoundation is not involved there.
- Every v0.3 M5 sandbox row was re-validated with it: 49 of 51 at 5/5. The two that failed, failed the same way before the change. `fastsecrets.pwkey.get1` fails because of the product (see below). `dotenvx.npm-node.get1` fails because its npm package is not staged in the M5 sandbox; this is a sandbox gap, and the row also fails with the v0.2 coord.py. (Superseded: in the v0.3 runs the row passed with 0 failures on the M5 and the Air; see v03/verify/FAIRNESS.md L8.)

Measured evidence (Air, 10 cores, cutoff 5; `results/mac/air/diag*.log`, `results/mac/RUNLOG.md`):
- In two diagnostic sessions (100 rounds, same seed, same machine, minutes apart), `diag-base` with 7 par20 rows had 40 of 100 rounds over 5 (max 8.21). `diag-base-nopar20`, the same rows minus par20, had 0 of 100 (max 3.27).
- Counter-evidence, also on record: in Air seed 1, 336 of 360 timed rounds stayed under 5 with all 11 par20 rows running (session.json: 24 over). RUNLOG ties the over-limit rounds to the operator's own activity. Other outside load (CI runners, on-device inference) was sampled in later Air sessions.
- Linux (VPS, 8 cores, cutoff 4) discarded 8 of 8 sessions (22 to 254 of 360 rounds over). No par20-free control session was run there, so par20 is not shown to be the Linux cause.

Why it does not favor any entrant: the same rows, argv, contracts and timing method apply to every entrant. par20 rows of every tool (fastsecrets, fnox, macOS security) move together into par20 sessions. Every other row of every tool stays in main sessions. The threshold (cores/2) and the 5% rule are unchanged. The outside-load rule judges a whole par20 session, never a row, and it reads machine counters, not any entrant's timings. A row's timings cannot change which session kind it lands in. CPU a row causes in system daemons can count as outside load (see the limits above), but then the whole session, with every entrant's par20 row, is kept or dropped together. The `__CF_USER_TEXT_ENCODING` fix is identical for all entrants. It makes every CoreFoundation-loading entrant faster, rivals and the author's default build alike, and it does nothing for a build that already presets the variable.

History (superseded by "Outside load" above): the first v0.3 draft kept the 1-minute load for par20 sessions, and the builder reported this limit: the 1-minute load is a trailing average, and par20 rounds run back to back, so a par20-only session also loads the machine. Two 120-round M5 tests with 3 par20 rows ran 10 to 11 seconds each. The pre-round load rose by 2.5 and 3.5, and 17% and 22% of rounds were over 4 and over 5. A control session of the same tools' get1 rows, about as long, rose by 1.3 with 0 rounds over 4. These are short runs with 3 or 4 distinct readings each (`v03/FIXES.md`). The Air helper run then confirmed it: 5 of 5 par20 sessions were discarded.

Also in v0.3 (setup and argv fixes, listed per row with before and after in `v03/OLDNEW.md`): `dotenvx.file.run1` and `run1-masked` read a one-value file (the sops run1 precedent). `secretspec.sops.run1` uses the tool's documented `--scope`. Linux puts `age-plugin-batchpass` from the image's unpacked age 1.4.0 release on the pwkey rows' PATH. `fastsecrets.pwkey.get1` gets the same plugin PATH fix and still fails, because of the product.

### v0.3.1 (2026-12-02, benchmark author decision; made after the Linux data was seen)

**Deviation: the load rule was waived for the Linux VPS main sessions.** The rule itself is unchanged (main and cold sessions: discard if the 1-minute load read before a round exceeds cores/2 in more than 5% of rounds). On the VPS (8 cores, cutoff 4), 9 of the 11 main sessions broke it (20 to 189 of 360 rounds over; only seeds 21 and 22 were kept). stats.py needs 5 kept sessions to rank a row, so under the rule as written no Linux main-session row (every op except par20 and cold) can be ranked. The benchmark author decided to publish with the 11 sessions at hand and to mark them as kept. The 5 par20 and 5 cold VPS sessions met their own rules (0 rounds over) and are not affected. The macOS machines are not affected: all 15 sessions per Mac met the rule, and this waiver is no precedent for them.

**Why the sessions broke the rule: CPU steal on a shared VPS host.** Other tenants of the VM host took CPU time from this VM. Host CPU steal was 1% to 4% early in the night and 5% to 14% later, against mostly 1% to 2% on 7 earlier nights, with no swap activity. A zombie-process pile-up in the container was suspected first and ruled out: sessions after a container recreate with zero zombies were still discarded. Details, scripts and raw output: `analysis/vps-steal/FINDINGS.md`. This is a correlation across sessions, not a controlled test.

**What the same investigation found against the waiver, stated here so the waiver is not read as supported by it.** The flagged sessions really were slower. Against the two kept sessions, the per-case median ratio rose through the night from 0.98 to 1.26 (seed 30, the last session, is the slowest; `analysis/vps-steal/loadcheck_11main.out`), and inside a session, rounds over the cutoff ran 4% to 7% slower than the rest (per-case median) in 7 of the 11 sessions, while the even/odd split, the noise floor, stays within 1%. The investigation recommended keeping the rule and rerunning on quieter nights; the author chose the waiver instead. Consequences: Linux absolute times are inflated by neighbors on the host by an unknown amount, up to about 26% at the per-case median in the slowest session, and differ by night. The paired verdicts are less exposed, because both rows of a pair run in the same rounds: in each of the 11 main sessions, fastsecrets's software rows beat every rival row of the same op by per-session median (65 of 65 pairs per session, closest 3.88x; `analysis/vps-steal/paired_11main.txt`), which is a per-session check, not the stats.py interval rule.

**How the waiver is recorded.** `data/v03/vps-raw` holds every VPS session.json as recorded. `data/v03/vps` is a copy in which, for the 9 discarded main sessions, `load_rule.discard` is false, and every session carries a `load_rule_waived` note restating the recorded discard flag and round counts. Attempts and the cases file are byte-identical in both. `analysis/vps_waiver_diff.py` checks that these are the only differences (verify.py runs it). One packaging edit was made to the note itself: its `why` text named a person and a private path, and was reworded; no number or flag was touched.

**Reporting rule from v0.3.1 on.** Linux results are always printed both ways: as published (waived, all 11 main sessions) and strict (stats.py on `data/v03/vps-raw`, 2 kept main sessions, so main-session rows are unranked and their claims are "unresolved: fewer than 5 sessions"). Both are recomputed by `verify.py`. A waived row is never called ranked without the waiver named next to it.

**Pooling caveat, not resolved.** Seeds 28, 29 and 30 ran after the VPS container was recreated with `--init`; the others ran before. Same harness hashes, same rule; the only difference is the container's PID 1. They are pooled in the published Linux tables. The post-recreate sessions are the three slowest (ratio 1.16 to 1.26 against the kept pair, versus 0.98 to 1.13 before), which matches the rising steal through the night as well as it matches the recreate; the two cannot be separated from this data. Listed in GAPS.md.

**Other v0.3.1 changes (packaging only, no rule change).** File references in this protocol to `v03/REVIEW.md`, `v03/FIXES.md`, `v03/OLDNEW.md`, `v03/LAUNCH.md`, `helper/...` and `results/mac/...` point to the authoring workspace, which is not published (see GAPS.md); `v03/verify/FAIRNESS.md` is published as `analysis/FAIRNESS.md`. The percentile definition is unchanged: nearest rank, as stated under "Statistics".

### Editorial (2026-12-03, no rule change)

One sentence was removed from the version-history line at the top of this file. No rule, number or reference changed.

### v0.4 (approved 2026-12-03 by the benchmark author; edition v0.4, M5 only)

Proposed on 2026-12-03 in `editions/v0.4/README.md`, before the v0.4 sessions ran; approved by the benchmark author on 2026-12-03, after the sessions ran and before publishing. It applies to edition v0.4 (`editions/v0.4/harness/coord.py`) only; the v0.3.1 harness, data and tables are unchanged. The text below is the approved text, unedited.

**Per-entrant sandbox exceptions (macOS).** An entrant may declare exceptions to its sandbox profile in its cases entry, and only these two kinds. Every exception is printed in `session.json` (`sandbox_exceptions`). An entrant that declares none gets the v0.3.1 profile byte for byte.
- `sandbox_write_regex`: a path the tool hard-codes outside its own directory, anchored under `/private/tmp/`. Bypass 0.5.0: `^/private/tmp/bypass-[0-9]+-[0-9a-f]+(/|$)`, its IPC socket directory (Bypass `internal/run/protocol.go`, `SocketPath`).
- `sandbox_exec_no_sandbox`: a setuid system binary the tool runs. It then runs outside the sandbox. Only `/bin/ps` is accepted. Bypass 0.5.0 runs `/bin/ps -p PID -o comm=` on both ends of every request to check that the peer is the same Bypass binary (`internal/run/auth_darwin.go`). A sandboxed process cannot exec a setuid binary at all, so without this rule every Bypass request fails with "cannot identify IPC peer".

What the two exceptions open. The entrant can write under `/private/tmp/bypass-*`. It can run `/bin/ps`, which lists processes. The harness README already lists "can see other processes" as a residual of the sandbox. On this M5 (macOS 27.2.1), `ps -E` run that way did not show another process's environment. This was one test, not a proof.

What they cost or give. `ps` adds work to every Bypass request (two `ps` runs per request at least, plus the TUI's caller-ancestry walk of up to 6 more). That work is Bypass's own and is timed. The exceptions give Bypass no access to the fixture, the results or another entrant's directory.

**Entrant daemons driven by a terminal (Bypass).** A daemon may start a terminal program in a detached tmux session, with a private socket in the entrant's tmp directory. It may type a dummy password and approve a request with key presses, all inside the entrant's sandbox. It must write its ready file only after a repeat request succeeds without a key press. If any step fails, it writes no ready file, and the rows fail their contract.

**Rows.** The 8 `fastsecrets.soft-nodefault.*` rows are dropped: the 0.4.1 release has no `--no-default-features` artifact. The fastsecrets rows run the 0.4.1 release binary.
