---
pretty_name: secrets-index
license: apache-2.0
language:
- en
tags:
- benchmark
- latency
- secrets-management
- command-line
- agents
- security
size_categories:
- 1M<n<10M
{dataset_info}
configs:
- config_name: leaderboard
  default: true
  data_files:
  - split: v0_4
    path: data/leaderboard/v0_4.jsonl
  - split: v0_3_1
    path: data/leaderboard/v0_3_1.jsonl
- config_name: comparisons
  data_files:
  - split: v0_4
    path: data/comparisons/v0_4.jsonl
  - split: v0_3_1
    path: data/comparisons/v0_3_1.jsonl
- config_name: attempts
  data_files:
  - split: v0_4
    path: data/attempts/v0_4/*.jsonl.gz
  - split: v0_3_1
    path: data/attempts/v0_3_1/*.jsonl.gz
- config_name: sessions
  data_files:
  - split: v0_4
    path: data/sessions/v0_4.jsonl
  - split: v0_3_1
    path: data/sessions/v0_3_1.jsonl
- config_name: cases
  data_files:
  - split: v0_4
    path: data/cases/v0_4.jsonl
  - split: v0_3_1
    path: data/cases/v0_3_1.jsonl
---

# secrets-index: every timed attempt

**A benchmark of how fast AI agents and command-line tools can read secrets on macOS and Linux.** This dataset is the raw
data and the computed tables behind the [secrets-index](https://secrets-index.abediaz.ai) benchmark of local secrets
tools: every timed attempt, every session, every case definition, and the leaderboard rows and paired verdicts
computed from them.

[Leaderboard](https://secrets-index.abediaz.ai) ·
[Space](https://huggingface.co/spaces/abe238/secrets-index) ·
[Source, protocol and `verify.py`](https://github.com/abe238/secrets-index) ·
[Request a tool](https://github.com/abe238/secrets-index/issues/new?template=request-a-tool.yml)

**Conflict of interest:** the benchmark's author also wrote one entrant, `fastsecrets` (and the bash tool in the
`secrets-bash` rows). Those rows have `author = true` in every config, and are measured by the same harness and rules
as the rest.

## Editions

Each edition is its own session set and its own split. Rows from different editions are never ranked or pooled
together.

| split | edition | data date | machines | sessions used / recorded | attempts |
|---|---|---|---|---|---|
| `v0_4` | v0.4: Bypass joins; fastsecrets 0.4.1 release build | 2026-12-03 | M5 Pro | 15 / 18 | {n_attempts_v0_4} |
| `v0_3_1` | v0.3.1 | 2026-12-02 | M5 Pro, MacBook Air M4, Linux VPS | 51 / 51 (Linux strict: 12 / 21) | {n_attempts_v0_3_1} |

Edition v0.4 ran in the daytime (11:51 to 15:59 PT) while the owner used the Mac; the load rule discarded 3
sessions, which were replaced. The v0.3.1 sessions ran at night. See the
[edition v0.4 notes](https://github.com/abe238/secrets-index/blob/main/editions/v0.4/README.md) and
[PROTOCOL.md](https://github.com/abe238/secrets-index/blob/main/PROTOCOL.md) for the rules and their dated change log.

### Machines

| `machine` | hardware | editions |
|---|---|---|
| `m5` | macOS, Apple M5 Pro (18 cores) | v0.4, v0.3.1 |
| `air` | macOS, MacBook Air, Apple M4 (10 cores) | v0.3.1 |
| `vps` | Linux VPS, AMD EPYC 9354P (8 cores), as published: load rule waived on a shared VPS for the main sessions | v0.3.1 |
| `vps-strict` | the same Linux sessions with the load rule applied (2 of 11 main sessions kept) | v0.3.1 (leaderboard, comparisons, sessions) |

`vps` and `vps-strict` are the same 21 recorded sessions; only which sessions count differs. Their attempts are
identical, so the `attempts` config has them once, under `vps`. To get the strict view, keep the `vps` attempts whose
session has `used = true` for machine `vps-strict` in the `sessions` config.

### Modes (where the key lives)

| `mode` | meaning |
|---|---|
| `software` | The key is an unencrypted file on disk. Anyone who can read the key file can read every secret. |
| `chip` | The key lives in the Secure Enclave and is used with no prompt (macOS only). Rows with a resident daemon keep resolved values in memory and are compared separately. |
| `keychain` | Reference rows: a throwaway macOS keychain file read through `/usr/bin/security`. Outside the headline claim. |
| `other` | Passphrase-wrapped keys and local servers (Vault, OpenBao). Informational, outside the claim. |
| `floor` | Reference rows: `true`, `sh -c true`, `bash -c true` and the shared child program alone. Never ranked. |

In the `cases` and `attempts` configs, `mode` is the tool's own mode as the harness records it (`default` or the
documented non-default it runs in); the leaderboard's `mode` is the table it is shown in, above.

### Operations

| `op` | what is timed |
|---|---|
| `get1` | Print one named value. |
| `get1.s500`, `get1.s5000` | Print one value from a 500-value or 5000-value store. |
| `get1.scope5` | Print one value from a 5-scope store where 2 scopes cannot be decrypted on this machine. |
| `get5` | Print five named values, and nothing else. |
| `get1big` | Print the 4 KB value. |
| `dump` | Print the whole store (its own table, never mixed with `get5`). |
| `miss` | Ask for a name that does not exist: non-zero exit, empty output. |
| `wrongkey` | Read a store this machine's key cannot decrypt: non-zero exit, empty output. |
| `run1`, `run5` | Start a child program with one or five secrets in its environment. |
| `run1-masked` | As `run1`, and the tool must redact the value when the child prints it. |
| `par20` | 20 concurrent `get1` from one parent; wall time until all exit. |
| `cold` | First read after the tool's daemon or agent is stopped and its caches are deleted. |
| `floor` | Reference floors (process start, shells, the shared child). |

## Edition v0.4 at a glance: `get1` on the M5 Pro

Ranked rows only, from the `leaderboard` config (milliseconds, median of session medians).

{glance_v0_4}

The full tables, with unranked rows and the reasons they are unranked, are on the
[leaderboard](https://secrets-index.abediaz.ai) and in the `leaderboard` config.

## Configs

| config | rows (v0_4 / v0_3_1) | one row per |
|---|---|---|
| `leaderboard` (default) | {n_leaderboard_v0_4} / {n_leaderboard_v0_3_1} | machine and case: the published table row |
| `comparisons` | {n_comparisons_v0_4} / {n_comparisons_v0_3_1} | paired verdict: A vs B, median difference and its 95% CI |
| `attempts` | {n_attempts_v0_4} / {n_attempts_v0_3_1} | attempt (pilot, warmup and timed), joined with its case |
| `sessions` | {n_sessions_v0_4} / {n_sessions_v0_3_1} | recorded session, with whether the leaderboard used it |
| `cases` | {n_cases_v0_4} / {n_cases_v0_3_1} | machine and case: tool, config, op, argv, version, notes |

```python
from datasets import load_dataset

board = load_dataset("abe238/secrets-index", "leaderboard", split="v0_4")
attempts = load_dataset("abe238/secrets-index", "attempts", split="v0_4")

# timed attempts that the published v0.4 tables use
timed = attempts.filter(lambda a: a["session_used"] and a["phase"].endswith("-timed"))
```

### `leaderboard`

`id` is `tool.config.op`. `median_ms` is the median of the per-session medians, with the lowest and highest session
median beside it; `p90_ms` and `p99_ms` are pooled over all timed attempts (nearest rank). `failures` counts timed
attempts that missed the contract out of `attempts`. `ranked` is false for floors, compositions (a second program
prints the value), rows with failures and the other cases PROTOCOL.md names; `not_ranked_because` says which.
`table` and `bucket` say which leaderboard table and claim group the row belongs to. `source_path` and `source_line`
point at the published text table in the GitHub repository that the number was checked against.

### `comparisons`

Paired comparisons between rows of the same session set: `diff_ms` is the median of A minus B over paired attempts,
`ci95_low_ms` and `ci95_high_ms` its bootstrap 95% confidence interval, and `result` the verdict under the protocol's
margin, or why there is no verdict (fewer than 5 sessions, no paired comparison). `final` is the verdict as the
leaderboard shows it: in v0.3.1, from the author's row A (`win`, `LOSS`, `tie`); in v0.4, where A is Bypass, it
restates `result`. `section` names the comparison family.

### `attempts`

| column | meaning |
|---|---|
| `session`, `session_kind`, `session_used` | the session (`main`, `par20` or `cold`) and whether the published tables use it |
| `case_id`, `tool`, `config`, `op`, `mode`, `key_at_rest`, `resident`, `composition`, `author` | the case, from the machine's cases file |
| `phase`, `round` | `pilot`, or `<pass>-warmup` / `<pass>-timed` with the pass (`fast`, or `slow` for slow cases); round number within the phase |
| `wall_ns`, `wall_ms` | wall time from spawn to exit, measured by the native spawner |
| `round_trip_ns` | the coordinator's round trip for the same attempt (always at least `wall_ns`) |
| `ok`, `fail_reason` | whether the output met the case's contract, and why not |
| `exit_status`, `exit_code` | `exit`, `signal`, `timeout` or `spawnfail`, and the exit code |
| `stdout_bytes`, `stderr_bytes`, `stderr_first_line` | output sizes and the first stderr line (secret values are masked) |
| `pipes_held` | a descendant still held stdout or stderr open after the child exited |
| `load_1min` | 1-minute load average read before the round (timed phases) |
| `copies_ok` | `par20` only: how many of the 20 copies met the contract |

### `sessions` and `cases`

`sessions` carries each session's seed, start and end time, CPU, platform, harness version, rounds and warmups, the
load rule's threshold and how many rounds went over it, and whether the rule was waived (`vps`). `cases` carries the
exact `argv` each case runs, the tool version and the sha256 of the binary that was measured.

## Reproduce and verify

This dataset is generated, not edited. From a clone of the GitHub repository:

```bash
python3 scripts/export-hf-dataset.py OUT_DIR            # this dataset, byte for byte (standard library only)
python3 scripts/export-hf-dataset.py OUT_DIR --check    # check a downloaded copy against a fresh export
python3 verify.py                                       # recompute every published number from the raw sessions
```

`MANIFEST.json` lists the sha256 of every data file and the row counts. This copy was exported from commit
`{commit}`.

## License and citation

Apache-2.0, for the code, the data and the published outputs.

```bibtex
@misc{secrets-index,
  title  = {secrets-index: a public benchmark of local secrets tools},
  author = {abe238},
  year   = {2026},
  url    = {https://github.com/abe238/secrets-index},
  note   = {Editions v0.4 (2026-12-03) and v0.3.1 (2026-12-02)}
}
```
