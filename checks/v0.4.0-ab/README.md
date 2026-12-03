# Check: fastsecrets 0.4.0 against the measured 0.3.1 build (M5, 2026-12-03)

The published rows measured `fastsecrets` 0.3.1 (Mac sha256 `6563a1b9...`). The first public release is 0.4.0.
This check asks one question: does 0.4.0 read a secret as fast as the build that was measured?

**Answer: yes. No difference above noise in any of the three cases.**

How it ran:
- The benchmark's own pinned harness (`coord.py` and `stats.py` with the hashes in RERUN.md), on the same M5 Pro.
- Rows: the three published fastsecrets rows unchanged (0.3.1, the control), plus a copy of each that runs 0.4.0
  (`fastsecrets040.*`). Same store, same key, same argv and environment. `make_cases.py` builds `cases-ab.json`
  from the published cases.
- 0.4.0 was a local `cargo build --release --locked` of the release tree (sha256 `af88db6e...`), not the release
  download, which is built on a GitHub runner and has a different hash.
- 10 sessions (seeds 20 to 29), 300 timed rounds each, order shuffled per round. Validate 5 of 5 on all six rows,
  0 failures in 3000 attempts per row. 1-minute load 3.2 to 4.1 on 18 cores (threshold 9), no session discarded.

Paired comparison, 0.4.0 minus 0.3.1 (`stats.py compare`, 3000 pairs):

| case | difference | 95% interval |
|---|---|---|
| soft get1 | -0.013 ms | [-0.029, +0.003] |
| se-p256tag get1 | -0.006 ms | [-0.029, +0.017] |
| se-p256tag get5 | -0.015 ms | [-0.032, +0.007] |

Every interval includes zero.

Limits, so nobody over-reads this:
- These sessions do not follow the full protocol: each round ran 6 rows instead of about 139, and the run was not
  gated by `drive-idle.sh` (other work was running on the Mac). They are not pooled with the published sessions.
- Absolute medians here are about 5% lower than the published ones for BOTH builds (soft get1 3.03 vs 3.24 ms).
  The unchanged 0.3.1 control moved by the same amount, so the shift comes from the session, not the build.
  Nothing here supports a claim that 0.4.0 is faster than the published numbers.

Reproduce the comparison: gunzip each `attempts.jsonl.gz` next to its `session.json`, then
`python3 -I harness/stats.py compare fastsecrets040.soft.get1 fastsecrets.soft.get1 <session dirs>`.
Paths in `session.json` were rewritten from the run's temporary folder to `/private/tmp/asb-ab`.
