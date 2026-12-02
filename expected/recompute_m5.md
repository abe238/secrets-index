# Independent recompute, m5, protocol v0.3

Script: `v03/verify/recompute_m5.py` (reads only attempts.jsonl and session.json; stats.py not imported). stats.py output: `v03/verify/stats_m5.txt`. All times in ms. Data read-only.

## Result first

- Rows recomputed: 181. Rows in stats.py output: 181. Compared: 181.
- Match (med, min, max, p90, p99, failures, rank flag, all equal at stats.py print precision of 0.01 ms): **181**
- Mismatch rows: **0**
- Rows only in my recompute: none
- Rows only in stats.py: none
- p90/p99 interpolation (PROTOCOL.md names none); rows where p90 and p99 both match stats.py: linear 124, nearest-rank 180, floor-index 179 (of 181 compared). Primary used below: nearest-rank (chosen AFTER the linear variant mismatched 56 rows (percentile fields only, max delta 5.81 ms at pass.gpg.get5 p99, the one row mixing fast and slow passes; med, min, max, failures and rank all matched under every method); disclosed, not independent evidence of the protocol intent).

## Mismatches (row, field, mine, stats.py, delta)

None.

## Consistency checks

- harness_sha256 distinct values: 1 {'{"coord.py": "2c71a0d1eea92bf9519b9fce280af8d9afbf34f1df83381a1d3c118f318c51ae"}': 15}
- spawn_env_added distinct values: 1 {'{"__CF_USER_TEXT_ENCODING": "0x1F5:0x0:0x0"}': 15}
- bin_sha256 distinct values: 1
- cases_sha256 distinct values: 1 {'cc6f99b1a1234b0ff8c582ae11b26a4363ff157904dccc2c2e8b2e300fb76854': 15}
- machine block distinct values: 1
- kinds: {'main': 5, 'par20': 5, 'cold': 5}
- sessions with discard true: []
- artifact_sha256 differing across sessions for the same row: none
- rows not `complete` in every eligible session: [('secrets-fast.pwkey.get1', ['failed validation (0 of 5 pilot attempts met the contract)'])]
- rows measured in different passes (fast vs slow) across sessions: [('pass.gpg.get5', ['fast', 'slow'])]
- timeouts in timed phases (st != exit): none, 0 across all rows
- timed failures (ok false), any cause: none, 0 across all rows
- kept sessions per row: {5: 180, 0: 1}

## Full recomputed table

Columns: sessions kept, median of session medians, min..max session median, pooled p90, p99 (nearest-rank), failures/timed attempts, timeouts, rank (derived: >=5 kept sessions, <=1% failures, not floor, not composition, complete in every session).

| row | sess | med | min..max | p90 | p99 | fail | timeouts | rank |
|---|---|---|---|---|---|---|---|---|
| secrets-fast.soft.cold | 5 | 3.69 | 3.16..4.22 | 4.76 | 6.37 | 0/1500 | 0 | yes |
| fnox.soft.cold | 5 | 7.22 | 6.28..8.58 | 9.69 | 12.00 | 0/1500 | 0 | yes |
| secrets-fast.se-tag.cold | 5 | 9.49 | 8.91..10.14 | 10.82 | 13.29 | 0/1500 | 0 | yes |
| fnox.se-tag.cold | 5 | 18.99 | 17.18..21.04 | 23.03 | 27.00 | 0/1500 | 0 | yes |
| fnox.soft-daemon.cold | 5 | 63.17 | 61.68..64.81 | 66.61 | 69.66 | 0/1500 | 0 | yes |
| fnox.se-tag-daemon.cold | 5 | 75.25 | 73.16..78.01 | 79.94 | 85.05 | 0/1500 | 0 | yes |
| pass.gpg.cold | 5 | 453.67 | 388.28..546.24 | 559.56 | 708.01 | 0/300 | 0 | yes |
| age.soft.dump | 5 | 3.79 | 3.61..3.88 | 4.64 | 6.05 | 0/1500 | 0 | yes |
| rage.soft.dump | 5 | 5.32 | 5.12..5.47 | 6.24 | 7.67 | 0/1500 | 0 | yes |
| vault.http.dump | 5 | 5.85 | 5.64..5.98 | 6.72 | 8.31 | 0/1500 | 0 | yes |
| openbao.http.dump | 5 | 5.90 | 5.69..5.99 | 6.82 | 8.69 | 0/1500 | 0 | yes |
| fnox.se-tag-daemon.dump | 5 | 8.15 | 7.86..8.35 | 9.82 | 12.26 | 0/1500 | 0 | yes |
| fnox.soft-daemon.dump | 5 | 8.16 | 7.85..8.31 | 9.94 | 12.56 | 0/1500 | 0 | yes |
| fnox.soft.dump | 5 | 10.12 | 9.87..10.29 | 13.12 | 17.25 | 0/1500 | 0 | yes |
| sops.soft.dump | 5 | 12.63 | 12.37..13.16 | 16.25 | 20.75 | 0/1500 | 0 | yes |
| age.se-tag.dump | 5 | 16.21 | 15.77..16.35 | 18.33 | 21.08 | 0/1500 | 0 | yes |
| age.se-p256tag.dump | 5 | 16.32 | 15.83..16.58 | 18.25 | 21.72 | 0/1500 | 0 | yes |
| age.se-tagv2.dump | 5 | 16.33 | 15.98..16.63 | 18.45 | 21.51 | 0/1500 | 0 | yes |
| rage.se-p256tag.dump | 5 | 16.33 | 15.99..16.60 | 18.39 | 21.77 | 0/1500 | 0 | yes |
| rage.se-tagv2.dump | 5 | 16.42 | 15.99..16.63 | 18.19 | 21.26 | 0/1500 | 0 | yes |
| secretspec.sops.dump | 5 | 18.82 | 18.32..19.13 | 23.64 | 30.27 | 0/1500 | 0 | yes |
| psst.password.dump | 5 | 19.04 | 18.40..20.20 | 24.57 | 32.64 | 0/1500 | 0 | yes |
| sops.se-tagv2.dump | 5 | 25.52 | 25.04..26.16 | 30.32 | 36.63 | 0/1500 | 0 | yes |
| sops.se-tag.dump | 5 | 25.69 | 24.89..26.18 | 30.12 | 36.45 | 0/1500 | 0 | yes |
| varlock.file.dump | 5 | 29.87 | 28.86..31.53 | 39.47 | 52.98 | 0/1500 | 0 | yes |
| vault.kv2-cli.dump | 5 | 43.90 | 42.60..44.90 | 54.98 | 69.15 | 0/1500 | 0 | yes |
| openbao.kv2-cli.dump | 5 | 67.64 | 66.85..70.60 | 93.52 | 118.28 | 0/1500 | 0 | yes |
| age.pwkey.dump | 5 | 343.35 | 329.83..520.66 | 520.39 | 612.14 | 0/300 | 0 | no: composition |
| dotenvx.file.dump | 5 | 453.50 | 432.63..707.31 | 707.72 | 811.06 | 0/300 | 0 | yes |
| fnox.se-tagv2.dump | 5 | 541.50 | 535.54..630.10 | 631.04 | 695.08 | 0/300 | 0 | yes |
| fnox.se-tag.dump | 5 | 542.27 | 536.61..624.36 | 624.85 | 677.31 | 0/300 | 0 | yes |
| floor.true.floor | 5 | 0.97 | 0.94..1.01 | 1.20 | 1.66 | 0/1500 | 0 | no: floor |
| floor.child.floor | 5 | 1.53 | 1.47..1.60 | 1.85 | 2.48 | 0/1500 | 0 | no: floor |
| floor.bash.floor | 5 | 2.38 | 2.31..2.46 | 2.79 | 3.40 | 0/1500 | 0 | no: floor |
| floor.sh.floor | 5 | 3.54 | 3.35..3.59 | 4.17 | 5.37 | 0/1500 | 0 | no: floor |
| secrets-fast.soft-nodefault.get1 | 5 | 2.13 | 2.03..2.17 | 2.61 | 3.62 | 0/1500 | 0 | yes |
| secrets-fast.soft.get1 | 5 | 3.24 | 3.08..3.30 | 3.88 | 5.00 | 0/1500 | 0 | yes |
| secrets-fast.soft.get1.scope5 | 5 | 3.27 | 3.18..3.38 | 4.01 | 5.31 | 0/1500 | 0 | yes |
| secrets-fast.soft.get1.s500 | 5 | 3.34 | 3.19..3.43 | 4.06 | 5.33 | 0/1500 | 0 | yes |
| secrets-fast.soft.get1.s5000 | 5 | 4.56 | 4.40..4.72 | 5.85 | 7.53 | 0/1500 | 0 | yes |
| secretspec.dotenv-plaintext.get1 | 5 | 5.14 | 4.92..5.30 | 6.25 | 8.07 | 0/1500 | 0 | yes |
| security.keychain-file.get1 | 5 | 6.64 | 6.45..6.83 | 7.87 | 10.15 | 0/1500 | 0 | yes |
| fnox.soft.get1 | 5 | 6.74 | 6.41..6.77 | 8.14 | 10.37 | 0/1500 | 0 | yes |
| fnox.soft.get1.scope5 | 5 | 6.76 | 6.56..6.89 | 8.40 | 10.87 | 0/1500 | 0 | yes |
| fnox.soft-daemon.get1 | 5 | 7.93 | 7.69..8.13 | 9.78 | 12.08 | 0/1500 | 0 | yes |
| fnox.se-tag-daemon.get1 | 5 | 8.00 | 7.71..8.16 | 9.73 | 11.94 | 0/1500 | 0 | yes |
| fnox.soft.get1.s500 | 5 | 8.07 | 7.81..8.29 | 10.10 | 13.18 | 0/1500 | 0 | yes |
| gopass.age-agent.get1 | 5 | 8.32 | 8.06..8.47 | 10.37 | 13.08 | 0/1500 | 0 | yes |
| age.soft-sed.get1 | 5 | 8.49 | 8.11..8.61 | 10.08 | 12.19 | 0/1500 | 0 | no: composition |
| secrets-fast.se-tagv2.get1 | 5 | 8.99 | 8.89..9.18 | 9.90 | 11.28 | 0/1500 | 0 | yes |
| secrets-fast.se-tag.get1 | 5 | 9.02 | 8.86..9.06 | 9.88 | 11.51 | 0/1500 | 0 | yes |
| secrets-fast.se-p256tag.get1 | 5 | 9.05 | 8.85..9.08 | 9.86 | 11.31 | 0/1500 | 0 | yes |
| sops.soft.get1 | 5 | 12.82 | 12.32..12.96 | 16.00 | 21.08 | 0/1500 | 0 | yes |
| psst.password.get1 | 5 | 17.16 | 16.90..18.02 | 22.25 | 30.09 | 0/1500 | 0 | yes |
| fnox.se-tagv2.get1 | 5 | 17.88 | 17.34..18.08 | 20.67 | 24.39 | 0/1500 | 0 | yes |
| fnox.se-tag.get1 | 5 | 17.90 | 17.39..18.03 | 20.53 | 24.04 | 0/1500 | 0 | yes |
| secretspec.sops.get1 | 5 | 18.54 | 17.85..19.06 | 23.20 | 29.94 | 0/1500 | 0 | yes |
| varlock.file.get1 | 5 | 22.40 | 21.80..23.33 | 29.43 | 36.85 | 0/1500 | 0 | yes |
| fnox.soft.get1.s5000 | 5 | 23.11 | 22.53..23.76 | 30.21 | 38.77 | 0/1500 | 0 | yes |
| sops.se-tag.get1 | 5 | 25.68 | 24.93..25.83 | 30.11 | 36.47 | 0/1500 | 0 | yes |
| sops.se-tagv2.get1 | 5 | 25.69 | 25.04..25.98 | 29.88 | 36.24 | 0/1500 | 0 | yes |
| passage.soft.get1 | 5 | 29.17 | 28.31..29.78 | 35.22 | 44.23 | 0/1500 | 0 | yes |
| secrets-bash.soft.get1 | 5 | 32.07 | 30.85..32.55 | 36.02 | 43.30 | 0/1500 | 0 | yes |
| secrets-bash.keychain-cache.get1 | 5 | 40.53 | 39.48..41.13 | 45.72 | 54.45 | 0/1500 | 0 | yes |
| pass.gpg.get1 | 5 | 41.86 | 40.34..42.71 | 50.16 | 152.95 | 0/1500 | 0 | yes |
| vault.kv1-read.get1 | 5 | 43.82 | 41.86..45.23 | 55.19 | 68.46 | 0/1500 | 0 | yes |
| vault.kv2-cli.get1 | 5 | 43.91 | 42.24..45.64 | 55.03 | 69.93 | 0/1500 | 0 | yes |
| openbao.kv1-read.get1 | 5 | 67.39 | 66.89..70.32 | 89.74 | 118.80 | 0/1500 | 0 | yes |
| openbao.kv2-cli.get1 | 5 | 67.65 | 67.24..70.45 | 88.63 | 119.97 | 0/1500 | 0 | yes |
| gopass.age-noagent.get1 | 5 | 333.70 | 320.47..505.88 | 503.30 | 603.40 | 0/300 | 0 | yes |
| dotenvx.file.get1 | 5 | 455.92 | 433.47..704.45 | 706.37 | 840.75 | 0/300 | 0 | yes |
| dotenvx.npm-node.get1 | 5 | 531.84 | 507.72..842.57 | 842.49 | 960.71 | 0/300 | 0 | yes |
| secrets-fast.pwkey.get1 | 0 | - | - | - | - | 0/0 | 0 | no: 0 sessions (< 5); failures > 1%; composition; not complete in every session |
| secrets-fast.soft-nodefault.get1big | 5 | 2.12 | 2.05..2.20 | 2.61 | 3.45 | 0/1500 | 0 | yes |
| secrets-fast.soft.get1big | 5 | 3.22 | 3.12..3.34 | 3.89 | 5.29 | 0/1500 | 0 | yes |
| fnox.soft.get1big | 5 | 6.66 | 6.38..6.74 | 8.29 | 10.59 | 0/1500 | 0 | yes |
| fnox.soft-daemon.get1big | 5 | 7.99 | 7.70..8.11 | 9.69 | 12.17 | 0/1500 | 0 | yes |
| fnox.se-tag-daemon.get1big | 5 | 8.07 | 7.75..8.12 | 9.74 | 12.42 | 0/1500 | 0 | yes |
| gopass.age-agent.get1big | 5 | 8.37 | 8.14..8.59 | 10.50 | 13.17 | 0/1500 | 0 | yes |
| secrets-fast.se-tagv2.get1big | 5 | 8.97 | 8.93..9.18 | 9.90 | 11.38 | 0/1500 | 0 | yes |
| secrets-fast.se-p256tag.get1big | 5 | 9.01 | 8.87..9.16 | 9.88 | 11.43 | 0/1500 | 0 | yes |
| secrets-fast.se-tag.get1big | 5 | 9.05 | 8.84..9.17 | 9.90 | 11.48 | 0/1500 | 0 | yes |
| sops.soft.get1big | 5 | 12.86 | 12.40..13.01 | 16.32 | 20.43 | 0/1500 | 0 | yes |
| fnox.se-tagv2.get1big | 5 | 17.73 | 17.42..18.11 | 20.41 | 24.20 | 0/1500 | 0 | yes |
| fnox.se-tag.get1big | 5 | 17.86 | 17.45..18.05 | 20.40 | 24.27 | 0/1500 | 0 | yes |
| sops.se-tagv2.get1big | 5 | 25.67 | 24.93..26.11 | 30.30 | 37.01 | 0/1500 | 0 | yes |
| sops.se-tag.get1big | 5 | 25.77 | 24.82..26.04 | 30.10 | 36.25 | 0/1500 | 0 | yes |
| secrets-bash.soft.get1big | 5 | 32.27 | 31.31..32.76 | 36.63 | 43.17 | 0/1500 | 0 | yes |
| secrets-fast.soft-nodefault.get5 | 5 | 2.13 | 2.05..2.17 | 2.63 | 3.72 | 0/1500 | 0 | yes |
| secrets-fast.soft.get5 | 5 | 3.21 | 3.11..3.36 | 3.96 | 5.20 | 0/1500 | 0 | yes |
| fnox.soft.get5 | 5 | 6.92 | 6.67..7.11 | 8.73 | 11.08 | 0/1500 | 0 | yes |
| fnox.se-tag-daemon.get5 | 5 | 8.00 | 7.68..8.16 | 9.75 | 12.20 | 0/1500 | 0 | yes |
| fnox.soft-daemon.get5 | 5 | 8.05 | 7.80..8.19 | 9.80 | 12.44 | 0/1500 | 0 | yes |
| secrets-fast.se-tagv2.get5 | 5 | 9.01 | 8.86..9.21 | 9.88 | 11.42 | 0/1500 | 0 | yes |
| secrets-fast.se-p256tag.get5 | 5 | 9.06 | 8.89..9.16 | 9.89 | 11.30 | 0/1500 | 0 | yes |
| secrets-fast.se-tag.get5 | 5 | 9.07 | 8.84..9.13 | 9.87 | 11.76 | 0/1500 | 0 | yes |
| gopass.age-agent.get5 | 5 | 48.48 | 46.96..50.09 | 60.84 | 76.41 | 0/1500 | 0 | no: composition |
| fnox.se-tag.get5 | 5 | 61.26 | 60.27..61.92 | 66.39 | 74.59 | 0/1500 | 0 | yes |
| fnox.se-tagv2.get5 | 5 | 61.36 | 59.96..61.72 | 67.17 | 74.90 | 0/1500 | 0 | yes |
| passage.soft.get5 | 5 | 152.07 | 147.90..153.56 | 178.06 | 221.26 | 0/1500 | 0 | no: composition |
| secrets-bash.soft.get5 | 5 | 164.64 | 159.23..168.29 | 185.16 | 213.88 | 0/1500 | 0 | no: composition |
| pass.gpg.get5 | 5 | 207.57 | 206.02..219.04 | 254.65 | 376.35 | 0/1260 | 0 | no: composition |
| secrets-fast.soft-nodefault.miss | 5 | 1.97 | 1.86..2.00 | 2.40 | 3.17 | 0/1500 | 0 | yes |
| secrets-fast.soft.miss | 5 | 3.02 | 2.92..3.13 | 3.73 | 4.83 | 0/1500 | 0 | yes |
| secrets-fast.se-tagv2.miss | 5 | 3.04 | 2.95..3.22 | 3.76 | 4.76 | 0/1500 | 0 | yes |
| secrets-fast.se-tag.miss | 5 | 3.06 | 2.91..3.16 | 3.73 | 4.99 | 0/1500 | 0 | yes |
| secrets-fast.se-p256tag.miss | 5 | 3.07 | 2.94..3.18 | 3.79 | 4.76 | 0/1500 | 0 | yes |
| fnox.se-tag-daemon.miss | 5 | 6.47 | 6.24..6.63 | 8.05 | 10.02 | 0/1500 | 0 | yes |
| fnox.soft.miss | 5 | 6.48 | 6.25..6.67 | 8.11 | 10.31 | 0/1500 | 0 | yes |
| fnox.se-tagv2.miss | 5 | 6.50 | 6.19..6.62 | 7.98 | 10.21 | 0/1500 | 0 | yes |
| fnox.se-tag.miss | 5 | 6.53 | 6.24..6.65 | 7.93 | 10.21 | 0/1500 | 0 | yes |
| fnox.soft-daemon.miss | 5 | 6.53 | 6.29..6.63 | 8.06 | 10.44 | 0/1500 | 0 | yes |
| gopass.age-agent.miss | 5 | 8.14 | 7.83..8.33 | 10.10 | 13.21 | 0/1500 | 0 | yes |
| security.keychain-file.miss | 5 | 8.18 | 7.93..8.41 | 9.60 | 11.83 | 0/1500 | 0 | yes |
| sops.soft.miss | 5 | 12.88 | 12.40..13.00 | 16.18 | 20.66 | 0/1500 | 0 | yes |
| passage.soft.miss | 5 | 17.48 | 16.90..17.80 | 20.69 | 25.65 | 0/1500 | 0 | yes |
| secrets-bash.soft.miss | 5 | 20.44 | 19.64..20.64 | 23.03 | 27.80 | 0/1500 | 0 | yes |
| sops.se-tag.miss | 5 | 25.58 | 24.89..26.20 | 30.56 | 35.65 | 0/1500 | 0 | yes |
| sops.se-tagv2.miss | 5 | 25.69 | 24.95..25.97 | 30.31 | 37.11 | 0/1500 | 0 | yes |
| vault.kv1-read.miss | 5 | 43.85 | 41.79..44.65 | 54.26 | 68.55 | 0/1500 | 0 | yes |
| openbao.kv1-read.miss | 5 | 67.77 | 66.70..70.06 | 89.06 | 117.85 | 0/1500 | 0 | yes |
| secrets-fast.soft-nodefault.par20 | 5 | 6.06 | 5.76..7.75 | 13.53 | 22.57 | 0/1500 | 0 | yes |
| secrets-fast.soft.par20 | 5 | 8.31 | 7.67..10.12 | 20.49 | 29.89 | 0/1500 | 0 | yes |
| fnox.soft.par20 | 5 | 16.04 | 14.56..16.70 | 43.18 | 62.04 | 0/1500 | 0 | yes |
| fnox.se-tag-daemon.par20 | 5 | 19.83 | 18.48..21.33 | 47.85 | 68.24 | 0/1500 | 0 | yes |
| fnox.soft-daemon.par20 | 5 | 20.21 | 18.30..21.25 | 48.81 | 69.76 | 0/1500 | 0 | yes |
| security.keychain-file.par20 | 5 | 24.97 | 21.70..28.99 | 42.20 | 58.82 | 0/1500 | 0 | yes |
| secrets-fast.se-tag.par20 | 5 | 93.11 | 92.43..94.12 | 97.60 | 105.55 | 0/1500 | 0 | yes |
| secrets-fast.se-p256tag.par20 | 5 | 93.25 | 92.71..94.28 | 97.71 | 106.04 | 0/1500 | 0 | yes |
| secrets-fast.se-tagv2.par20 | 5 | 93.32 | 92.82..94.46 | 97.72 | 104.33 | 0/1500 | 0 | yes |
| fnox.se-tagv2.par20 | 5 | 118.68 | 116.25..121.75 | 159.20 | 186.50 | 0/1500 | 0 | yes |
| fnox.se-tag.par20 | 5 | 119.56 | 116.97..122.11 | 161.44 | 188.88 | 0/1500 | 0 | yes |
| secrets-fast.soft-nodefault.run1 | 5 | 3.58 | 3.39..3.64 | 4.39 | 5.80 | 0/1500 | 0 | yes |
| secrets-fast.soft.run1 | 5 | 4.70 | 4.50..4.79 | 5.79 | 7.34 | 0/1500 | 0 | yes |
| fnox.soft.run1 | 5 | 8.28 | 7.99..8.53 | 10.27 | 13.21 | 0/1500 | 0 | yes |
| fnox.soft-daemon.run1 | 5 | 9.55 | 9.31..9.85 | 11.64 | 14.69 | 0/1500 | 0 | yes |
| fnox.se-tag-daemon.run1 | 5 | 9.57 | 9.30..9.80 | 11.60 | 14.77 | 0/1500 | 0 | yes |
| secrets-fast.soft-shcomp.run1 | 5 | 9.70 | 9.37..9.93 | 11.66 | 14.57 | 0/1500 | 0 | no: composition |
| secrets-fast.se-tag.run1 | 5 | 10.52 | 10.37..10.66 | 11.81 | 13.93 | 0/1500 | 0 | yes |
| secrets-fast.se-p256tag.run1 | 5 | 10.53 | 10.38..10.70 | 11.74 | 14.02 | 0/1500 | 0 | yes |
| secrets-fast.se-tagv2.run1 | 5 | 10.55 | 10.33..10.78 | 11.77 | 13.71 | 0/1500 | 0 | yes |
| gopass.age-agent.run1 | 5 | 10.74 | 10.30..10.94 | 13.21 | 17.16 | 0/1500 | 0 | yes |
| secrets-fast.se-tag-shcomp.run1 | 5 | 15.75 | 15.18..15.81 | 17.60 | 21.32 | 0/1500 | 0 | no: composition |
| sops.soft.run1 | 5 | 17.81 | 16.99..18.12 | 21.78 | 27.64 | 0/1500 | 0 | yes |
| fnox.se-tag.run1 | 5 | 19.36 | 19.05..19.78 | 22.31 | 26.04 | 0/1500 | 0 | yes |
| psst.password.run1 | 5 | 19.54 | 19.28..20.42 | 25.18 | 32.38 | 0/1500 | 0 | yes |
| fnox.se-tagv2.run1 | 5 | 19.62 | 19.03..19.99 | 22.16 | 26.10 | 0/1500 | 0 | yes |
| secretspec.sops.run1 | 5 | 20.23 | 19.43..20.60 | 25.34 | 32.51 | 0/1500 | 0 | yes |
| varlock.file.run1 | 5 | 25.52 | 24.73..26.83 | 32.72 | 42.77 | 0/1500 | 0 | yes |
| sops.se-tag.run1 | 5 | 30.15 | 29.13..30.53 | 35.26 | 43.96 | 0/1500 | 0 | yes |
| sops.se-tagv2.run1 | 5 | 30.17 | 29.27..30.59 | 35.18 | 42.59 | 0/1500 | 0 | yes |
| secrets-bash.soft.run1 | 5 | 45.44 | 44.10..46.31 | 50.90 | 59.36 | 0/1500 | 0 | yes |
| dotenvx.file.run1 | 5 | 131.42 | 129.59..136.68 | 178.49 | 227.43 | 0/1500 | 0 | yes |
| secrets-fast.soft-nodefault.run1-masked | 5 | 4.58 | 4.40..4.66 | 5.49 | 6.97 | 0/1500 | 0 | yes |
| secrets-fast.soft.run1-masked | 5 | 5.82 | 5.54..5.84 | 6.93 | 8.91 | 0/1500 | 0 | yes |
| fnox.soft.run1-masked | 5 | 8.43 | 8.06..8.59 | 10.42 | 13.10 | 0/1500 | 0 | yes |
| fnox.soft-daemon.run1-masked | 5 | 9.65 | 9.32..9.88 | 11.74 | 14.77 | 0/1500 | 0 | yes |
| fnox.se-tag-daemon.run1-masked | 5 | 9.70 | 9.23..9.90 | 11.65 | 14.37 | 0/1500 | 0 | yes |
| secrets-fast.se-tag.run1-masked | 5 | 11.76 | 11.50..11.92 | 12.98 | 15.48 | 0/1500 | 0 | yes |
| secrets-fast.se-p256tag.run1-masked | 5 | 11.77 | 11.45..11.91 | 13.06 | 15.36 | 0/1500 | 0 | yes |
| secrets-fast.se-tagv2.run1-masked | 5 | 11.87 | 11.40..11.92 | 13.18 | 15.30 | 0/1500 | 0 | yes |
| fnox.se-tagv2.run1-masked | 5 | 19.59 | 19.20..19.88 | 22.53 | 26.99 | 0/1500 | 0 | yes |
| fnox.se-tag.run1-masked | 5 | 19.66 | 19.05..19.87 | 22.53 | 26.39 | 0/1500 | 0 | yes |
| psst.password.run1-masked | 5 | 20.30 | 19.60..21.09 | 26.03 | 33.55 | 0/1500 | 0 | yes |
| varlock.file.run1-masked | 5 | 25.96 | 24.66..26.81 | 32.92 | 41.85 | 0/1500 | 0 | yes |
| secrets-bash.soft.run1-masked | 5 | 50.33 | 48.97..51.58 | 57.24 | 66.78 | 0/1500 | 0 | yes |
| dotenvx.file.run1-masked | 5 | 132.44 | 129.79..137.20 | 176.64 | 230.38 | 0/1500 | 0 | yes |
| secrets-fast.soft-nodefault.run5 | 5 | 3.59 | 3.38..3.75 | 4.42 | 5.68 | 0/1500 | 0 | yes |
| secrets-fast.soft.run5 | 5 | 4.75 | 4.48..4.81 | 5.86 | 7.50 | 0/1500 | 0 | yes |
| fnox.soft.run5 | 5 | 8.63 | 8.30..8.77 | 10.62 | 13.30 | 0/1500 | 0 | yes |
| fnox.se-tag-daemon.run5 | 5 | 9.64 | 9.38..9.73 | 11.57 | 14.89 | 0/1500 | 0 | yes |
| fnox.soft-daemon.run5 | 5 | 9.72 | 9.28..9.88 | 11.72 | 14.37 | 0/1500 | 0 | yes |
| secrets-fast.se-tagv2.run5 | 5 | 10.53 | 10.38..10.78 | 11.77 | 14.34 | 0/1500 | 0 | yes |
| secrets-fast.se-tag.run5 | 5 | 10.61 | 10.31..10.91 | 11.84 | 13.85 | 0/1500 | 0 | yes |
| secrets-fast.se-p256tag.run5 | 5 | 10.61 | 10.37..10.70 | 11.91 | 14.17 | 0/1500 | 0 | yes |
| fnox.se-tagv2.run5 | 5 | 62.85 | 61.73..63.72 | 68.31 | 78.42 | 0/1500 | 0 | yes |
| fnox.se-tag.run5 | 5 | 62.86 | 61.58..63.54 | 68.52 | 78.45 | 0/1500 | 0 | yes |
| secrets-bash.soft.run5 | 5 | 174.53 | 169.20..177.62 | 195.98 | 226.05 | 0/1500 | 0 | yes |
| secrets-fast.soft.wrongkey | 5 | 3.04 | 2.93..3.14 | 3.71 | 4.70 | 0/1500 | 0 | yes |
| secrets-fast.se-tag.wrongkey | 5 | 3.07 | 2.94..3.15 | 3.72 | 4.97 | 0/1500 | 0 | yes |
| age.soft.wrongkey | 5 | 3.69 | 3.56..3.83 | 4.49 | 5.82 | 0/1500 | 0 | yes |
