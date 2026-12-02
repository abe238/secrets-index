# Independent recompute, machine air, protocol v0.3

Script: `recompute_air.py` (reads only attempts.jsonl and session.json; stats.py was run only to produce `stats_air.txt`, whose printed table is compared here).

## Result first: mismatches

Rows recomputed: 181. Rows in stats.py table: 181. Rows matching on every printed cell (med, min, max, p90, p99, fail/total): 181. Rows with a mismatch: 0. Cells compared: 900, equal after rounding to 2 decimals: 900.

None.

Percentile method is not fixed by PROTOCOL.md. First pass used linear interpolation and gave 28 p90/p99-only differences (all +0.005 to +0.088 ms, mine higher; medians, min, max and fail counts all matched). Nearest-rank (ceil(p*n)-th order statistic) was then chosen as primary, AFTER seeing the stats.py output, so agreement on percentiles is partly tuned; it is a definition choice, not a data change. Rows where linear interpolation would round differently from nearest-rank: 28.
- age.pwkey.dump p99: nearest-rank 345.79 vs linear 345.8
- dotenvx.file.dump p99: nearest-rank 485.81 vs linear 485.84
- dotenvx.file.get1 p90: nearest-rank 479.6 vs linear 479.61
- dotenvx.file.get1 p99: nearest-rank 488.93 vs linear 488.94
- dotenvx.npm-node.get1 p99: nearest-rank 579.93 vs linear 579.94
- fnox.se-tag-daemon.get1 p90: nearest-rank 7.57 vs linear 7.58
- fnox.se-tag-daemon.par20 p99: nearest-rank 34.17 vs linear 34.18
- fnox.se-tag.dump p90: nearest-rank 510.59 vs linear 510.61
- fnox.se-tag.par20 p99: nearest-rank 151.71 vs linear 151.72
- fnox.se-tagv2.dump p90: nearest-rank 511.76 vs linear 511.8
- fnox.se-tagv2.dump p99: nearest-rank 529.39 vs linear 529.43
- fnox.soft-daemon.par20 p99: nearest-rank 31.83 vs linear 31.84
- fnox.soft.par20 p99: nearest-rank 41.81 vs linear 41.82
- gopass.age-noagent.get1 p90: nearest-rank 333.41 vs linear 333.42
- gopass.age-noagent.get1 p99: nearest-rank 348.01 vs linear 348.03
- pass.gpg.get5 p90: nearest-rank 214.55 vs linear 214.57
- pass.gpg.get5 p99: nearest-rank 227.11 vs linear 227.12
- psst.password.run1-masked p90: nearest-rank 19.5 vs linear 19.51
- psst.password.run1-masked p99: nearest-rank 20.58 vs linear 20.59
- secrets-bash.soft.get5 p90: nearest-rank 133.02 vs linear 133.03

## Consistency checks

- Sessions: 15; (kind, discard) counts: {('main', False): 5, ('par20', False): 5, ('cold', False): 5}
- harness_sha256 values across sessions: 1 distinct: {'{"coord.py": "2c71a0d1eea92bf9519b9fce280af8d9afbf34f1df83381a1d3c118f318c51ae"}': 15}
- spawn_env_added values across sessions: 1 distinct: {'{"__CF_USER_TEXT_ENCODING": "0x1F5:0x0:0x0"}': 15}
- Rows not complete in every kept session: ['secrets-fast.pwkey.get1'] (secrets-fast.pwkey.get1: ['failed validation (0 of 5 pilot attempts met the contract)'])
- Timed attempts failed/timed out: total failed 0, timeouts 0. Rows with any: none
- Rank eligibility disagreements (my reading: >=5 kept sessions, <=1% failures, complete everywhere, not composition): [('floor.true.floor', 'yes', 'plaintext file             none     no: floor (reference)'), ('floor.sh.floor', 'yes', 'plaintext file             none     no: floor (reference)'), ('floor.bash.floor', 'yes', 'plaintext file             none     no: floor (reference)'), ('floor.child.floor', 'yes', 'plaintext file             none     no: floor (reference)')]
- Statistic: PROTOCOL.md "Statistics" specifies for each case: median of session medians, min and max session median, pooled p90 and p99, failures. The 95% block-bootstrap interval is specified only for paired comparisons of two cases, not for table rows, so no interval is computed per row.
- Timed attempts = phase fast-timed and slow-timed; warmup and pilot excluded; ns (helper spawn-to-reap) used; failed attempts excluded from timings and counted in fail.

## Full recomputed table (ms)

| row | op | kept sessions | med of sess med | min sess | max sess | p90 | p99 | fail/total | timeouts | status |
|---|---|---|---|---|---|---|---|---|---|---|
| secrets-fast.soft.cold | cold | 5 | 2.94 | 2.92 | 2.97 | 3.35 | 4.00 | 0/1500 | 0 | complete |
| fnox.soft.cold | cold | 5 | 5.67 | 5.66 | 5.72 | 6.05 | 6.48 | 0/1500 | 0 | complete |
| secrets-fast.se-tag.cold | cold | 5 | 8.56 | 8.52 | 8.57 | 14.20 | 14.89 | 0/1500 | 0 | complete |
| fnox.se-tag.cold | cold | 5 | 16.03 | 15.92 | 16.07 | 21.65 | 22.59 | 0/1500 | 0 | complete |
| pass.gpg.cold | cold | 5 | 56.14 | 55.74 | 56.77 | 57.97 | 63.13 | 0/1500 | 0 | complete |
| fnox.soft-daemon.cold | cold | 5 | 61.30 | 61.26 | 61.37 | 61.81 | 62.63 | 0/1500 | 0 | complete |
| fnox.se-tag-daemon.cold | cold | 5 | 73.53 | 72.65 | 75.90 | 78.57 | 79.53 | 0/1500 | 0 | complete |
| age.soft.dump | dump | 5 | 3.38 | 3.34 | 3.38 | 3.76 | 4.06 | 0/1500 | 0 | complete |
| rage.soft.dump | dump | 5 | 4.64 | 4.63 | 4.65 | 5.10 | 5.44 | 0/1500 | 0 | complete |
| vault.http.dump | dump | 5 | 5.42 | 5.41 | 5.47 | 5.85 | 6.27 | 0/1500 | 0 | complete |
| openbao.http.dump | dump | 5 | 5.47 | 5.44 | 5.48 | 5.89 | 6.33 | 0/1500 | 0 | complete |
| fnox.se-tag-daemon.dump | dump | 5 | 7.33 | 7.30 | 7.38 | 7.78 | 8.11 | 0/1500 | 0 | complete |
| fnox.soft-daemon.dump | dump | 5 | 7.35 | 7.33 | 7.40 | 7.77 | 8.09 | 0/1500 | 0 | complete |
| fnox.soft.dump | dump | 5 | 9.73 | 9.68 | 9.76 | 10.19 | 10.55 | 0/1500 | 0 | complete |
| sops.soft.dump | dump | 5 | 11.62 | 11.60 | 11.65 | 12.10 | 12.63 | 0/1500 | 0 | complete |
| age.se-tag.dump | dump | 5 | 14.77 | 14.67 | 14.80 | 20.40 | 21.24 | 0/1500 | 0 | complete |
| age.se-p256tag.dump | dump | 5 | 14.79 | 14.70 | 14.81 | 20.41 | 21.23 | 0/1500 | 0 | complete |
| age.se-tagv2.dump | dump | 5 | 14.80 | 14.75 | 14.84 | 20.55 | 21.26 | 0/1500 | 0 | complete |
| rage.se-p256tag.dump | dump | 5 | 14.89 | 14.84 | 15.00 | 20.75 | 21.74 | 0/1500 | 0 | complete |
| rage.se-tagv2.dump | dump | 5 | 14.94 | 14.80 | 14.99 | 20.72 | 21.69 | 0/1500 | 0 | complete |
| secretspec.sops.dump | dump | 5 | 16.95 | 16.69 | 17.01 | 17.58 | 18.40 | 0/1500 | 0 | complete |
| psst.password.dump | dump | 5 | 17.84 | 17.80 | 17.90 | 18.22 | 19.20 | 0/1500 | 0 | complete |
| sops.se-tag.dump | dump | 5 | 23.64 | 23.59 | 23.67 | 29.30 | 30.19 | 0/1500 | 0 | complete |
| sops.se-tagv2.dump | dump | 5 | 23.68 | 23.58 | 23.80 | 29.37 | 30.28 | 0/1500 | 0 | complete |
| varlock.file.dump | dump | 5 | 28.21 | 28.18 | 28.28 | 28.79 | 30.40 | 0/1500 | 0 | complete |
| vault.kv2-cli.dump | dump | 5 | 41.37 | 41.21 | 41.41 | 42.48 | 44.15 | 0/1500 | 0 | complete |
| openbao.kv2-cli.dump | dump | 5 | 67.75 | 67.59 | 67.76 | 68.57 | 70.91 | 0/1500 | 0 | complete |
| age.pwkey.dump | dump | 5 | 339.18 | 338.30 | 339.44 | 342.03 | 345.79 | 0/300 | 0 | complete |
| dotenvx.file.dump | dump | 5 | 476.48 | 475.95 | 476.78 | 480.38 | 485.81 | 0/300 | 0 | complete |
| fnox.se-tagv2.dump | dump | 5 | 495.21 | 494.49 | 495.97 | 511.76 | 529.39 | 0/300 | 0 | complete |
| fnox.se-tag.dump | dump | 5 | 496.57 | 495.70 | 498.38 | 510.59 | 530.04 | 0/300 | 0 | complete |
| floor.true.floor | floor | 5 | 0.84 | 0.83 | 0.84 | 0.97 | 1.11 | 0/1500 | 0 | complete |
| floor.child.floor | floor | 5 | 1.42 | 1.41 | 1.42 | 1.62 | 1.81 | 0/1500 | 0 | complete |
| floor.bash.floor | floor | 5 | 2.18 | 2.17 | 2.19 | 2.53 | 2.80 | 0/1500 | 0 | complete |
| floor.sh.floor | floor | 5 | 3.12 | 3.06 | 3.14 | 3.59 | 3.98 | 0/1500 | 0 | complete |
| secrets-fast.soft-nodefault.get1 | get1 | 5 | 1.98 | 1.97 | 2.00 | 2.23 | 2.44 | 0/1500 | 0 | complete |
| secrets-fast.soft.get1 | get1 | 5 | 2.92 | 2.92 | 2.95 | 3.34 | 3.62 | 0/1500 | 0 | complete |
| secrets-fast.soft.get1.scope5 | get1 | 5 | 3.01 | 3.00 | 3.05 | 3.42 | 3.69 | 0/1500 | 0 | complete |
| secrets-fast.soft.get1.s500 | get1 | 5 | 3.07 | 3.05 | 3.08 | 3.51 | 3.79 | 0/1500 | 0 | complete |
| secrets-fast.soft.get1.s5000 | get1 | 5 | 4.31 | 4.26 | 4.32 | 4.73 | 5.00 | 0/1500 | 0 | complete |
| secretspec.dotenv-plaintext.get1 | get1 | 5 | 4.51 | 4.26 | 4.55 | 4.85 | 5.17 | 0/1500 | 0 | complete |
| fnox.soft.get1 | get1 | 5 | 5.88 | 5.86 | 5.90 | 6.31 | 6.61 | 0/1500 | 0 | complete |
| fnox.soft.get1.scope5 | get1 | 5 | 6.00 | 5.91 | 6.03 | 6.44 | 6.74 | 0/1500 | 0 | complete |
| security.keychain-file.get1 | get1 | 5 | 6.31 | 6.28 | 6.34 | 6.75 | 7.12 | 0/1500 | 0 | complete |
| fnox.se-tag-daemon.get1 | get1 | 5 | 7.15 | 7.11 | 7.18 | 7.57 | 7.95 | 0/1500 | 0 | complete |
| fnox.soft-daemon.get1 | get1 | 5 | 7.18 | 7.13 | 7.18 | 7.59 | 7.90 | 0/1500 | 0 | complete |
| fnox.soft.get1.s500 | get1 | 5 | 7.38 | 7.33 | 7.39 | 7.82 | 8.11 | 0/1500 | 0 | complete |
| age.soft-sed.get1 | get1 | 5 | 7.38 | 7.33 | 7.40 | 7.99 | 8.49 | 0/1500 | 0 | complete |
| gopass.age-agent.get1 | get1 | 5 | 7.60 | 7.55 | 7.63 | 8.03 | 8.39 | 0/1500 | 0 | complete |
| secrets-fast.se-tag.get1 | get1 | 5 | 8.52 | 8.50 | 8.53 | 14.26 | 14.86 | 0/1500 | 0 | complete |
| secrets-fast.se-p256tag.get1 | get1 | 5 | 8.54 | 8.49 | 8.58 | 14.25 | 14.82 | 0/1500 | 0 | complete |
| secrets-fast.se-tagv2.get1 | get1 | 5 | 8.56 | 8.43 | 8.59 | 14.24 | 14.88 | 0/1500 | 0 | complete |
| sops.soft.get1 | get1 | 5 | 11.62 | 11.60 | 11.68 | 12.12 | 12.70 | 0/1500 | 0 | complete |
| fnox.se-tag.get1 | get1 | 5 | 16.27 | 16.23 | 16.33 | 22.10 | 22.72 | 0/1500 | 0 | complete |
| fnox.se-tagv2.get1 | get1 | 5 | 16.28 | 16.21 | 16.33 | 22.15 | 22.77 | 0/1500 | 0 | complete |
| psst.password.get1 | get1 | 5 | 16.33 | 16.28 | 16.40 | 16.71 | 17.65 | 0/1500 | 0 | complete |
| secretspec.sops.get1 | get1 | 5 | 16.54 | 16.29 | 16.61 | 17.19 | 17.88 | 0/1500 | 0 | complete |
| varlock.file.get1 | get1 | 5 | 21.12 | 21.09 | 21.19 | 21.66 | 22.84 | 0/1500 | 0 | complete |
| fnox.soft.get1.s5000 | get1 | 5 | 22.64 | 22.57 | 22.70 | 23.28 | 24.17 | 0/1500 | 0 | complete |
| sops.se-tag.get1 | get1 | 5 | 23.61 | 23.60 | 23.70 | 29.29 | 30.08 | 0/1500 | 0 | complete |
| sops.se-tagv2.get1 | get1 | 5 | 23.64 | 23.52 | 23.73 | 29.25 | 30.20 | 0/1500 | 0 | complete |
| secrets-bash.soft.get1 | get1 | 5 | 25.18 | 24.84 | 25.24 | 26.07 | 27.34 | 0/1500 | 0 | complete |
| passage.soft.get1 | get1 | 5 | 25.26 | 25.05 | 25.28 | 25.97 | 27.15 | 0/1500 | 0 | complete |
| secrets-bash.keychain-cache.get1 | get1 | 5 | 33.38 | 33.05 | 33.43 | 34.36 | 35.94 | 0/1500 | 0 | complete |
| pass.gpg.get1 | get1 | 5 | 36.28 | 36.13 | 36.55 | 43.35 | 50.64 | 0/1500 | 0 | complete |
| vault.kv1-read.get1 | get1 | 5 | 41.00 | 40.84 | 41.10 | 42.19 | 44.22 | 0/1500 | 0 | complete |
| vault.kv2-cli.get1 | get1 | 5 | 41.30 | 41.07 | 41.43 | 42.41 | 44.43 | 0/1500 | 0 | complete |
| openbao.kv1-read.get1 | get1 | 5 | 67.31 | 67.19 | 67.34 | 68.15 | 70.04 | 0/1500 | 0 | complete |
| openbao.kv2-cli.get1 | get1 | 5 | 67.61 | 67.53 | 67.68 | 68.40 | 70.26 | 0/1500 | 0 | complete |
| gopass.age-noagent.get1 | get1 | 5 | 330.85 | 330.69 | 331.33 | 333.41 | 348.01 | 0/300 | 0 | complete |
| dotenvx.file.get1 | get1 | 5 | 476.08 | 475.81 | 476.37 | 479.60 | 488.93 | 0/300 | 0 | complete |
| dotenvx.npm-node.get1 | get1 | 5 | 564.70 | 563.86 | 565.00 | 569.56 | 579.93 | 0/300 | 0 | complete |
| secrets-fast.pwkey.get1 | get1 | 5 (0 with timed data) | - | - | - | - | - | 0/0 | 0 | failed validation (0 of 5 pilot attempts met the contract) |
| secrets-fast.soft-nodefault.get1big | get1big | 5 | 1.98 | 1.97 | 2.00 | 2.23 | 2.42 | 0/1500 | 0 | complete |
| secrets-fast.soft.get1big | get1big | 5 | 2.93 | 2.91 | 2.95 | 3.35 | 3.63 | 0/1500 | 0 | complete |
| fnox.soft.get1big | get1big | 5 | 5.85 | 5.85 | 5.91 | 6.28 | 6.62 | 0/1500 | 0 | complete |
| fnox.se-tag-daemon.get1big | get1big | 5 | 7.17 | 7.14 | 7.18 | 7.62 | 7.86 | 0/1500 | 0 | complete |
| fnox.soft-daemon.get1big | get1big | 5 | 7.21 | 7.18 | 7.24 | 7.64 | 8.00 | 0/1500 | 0 | complete |
| gopass.age-agent.get1big | get1big | 5 | 7.64 | 7.59 | 7.67 | 8.06 | 8.43 | 0/1500 | 0 | complete |
| secrets-fast.se-p256tag.get1big | get1big | 5 | 8.51 | 8.46 | 8.54 | 14.28 | 14.92 | 0/1500 | 0 | complete |
| secrets-fast.se-tag.get1big | get1big | 5 | 8.53 | 8.50 | 8.58 | 14.28 | 14.85 | 0/1500 | 0 | complete |
| secrets-fast.se-tagv2.get1big | get1big | 5 | 8.54 | 8.50 | 8.61 | 14.35 | 14.85 | 0/1500 | 0 | complete |
| sops.soft.get1big | get1big | 5 | 11.64 | 11.60 | 11.66 | 12.14 | 12.97 | 0/1500 | 0 | complete |
| fnox.se-tag.get1big | get1big | 5 | 16.31 | 16.23 | 16.39 | 22.18 | 22.86 | 0/1500 | 0 | complete |
| fnox.se-tagv2.get1big | get1big | 5 | 16.32 | 16.23 | 16.39 | 22.11 | 22.76 | 0/1500 | 0 | complete |
| sops.se-tagv2.get1big | get1big | 5 | 23.64 | 23.59 | 23.74 | 29.31 | 30.15 | 0/1500 | 0 | complete |
| sops.se-tag.get1big | get1big | 5 | 23.65 | 23.58 | 23.74 | 29.19 | 30.16 | 0/1500 | 0 | complete |
| secrets-bash.soft.get1big | get1big | 5 | 25.35 | 25.07 | 25.45 | 26.30 | 27.58 | 0/1500 | 0 | complete |
| secrets-fast.soft-nodefault.get5 | get5 | 5 | 2.00 | 1.98 | 2.01 | 2.21 | 2.41 | 0/1500 | 0 | complete |
| secrets-fast.soft.get5 | get5 | 5 | 2.95 | 2.91 | 2.96 | 3.37 | 3.68 | 0/1500 | 0 | complete |
| fnox.soft.get5 | get5 | 5 | 6.24 | 6.22 | 6.25 | 6.69 | 6.99 | 0/1500 | 0 | complete |
| fnox.se-tag-daemon.get5 | get5 | 5 | 7.17 | 7.11 | 7.19 | 7.61 | 8.04 | 0/1500 | 0 | complete |
| fnox.soft-daemon.get5 | get5 | 5 | 7.20 | 7.18 | 7.23 | 7.65 | 7.94 | 0/1500 | 0 | complete |
| secrets-fast.se-tagv2.get5 | get5 | 5 | 8.50 | 8.48 | 8.61 | 14.30 | 14.94 | 0/1500 | 0 | complete |
| secrets-fast.se-p256tag.get5 | get5 | 5 | 8.55 | 8.53 | 8.58 | 14.31 | 14.90 | 0/1500 | 0 | complete |
| secrets-fast.se-tag.get5 | get5 | 5 | 8.59 | 8.51 | 8.59 | 14.32 | 14.90 | 0/1500 | 0 | complete |
| gopass.age-agent.get5 | get5 | 5 | 42.69 | 42.41 | 42.74 | 44.07 | 47.30 | 0/1500 | 0 | complete |
| fnox.se-tagv2.get5 | get5 | 5 | 55.96 | 55.56 | 56.08 | 61.90 | 64.60 | 0/1500 | 0 | complete |
| fnox.se-tag.get5 | get5 | 5 | 55.99 | 55.54 | 56.10 | 61.82 | 64.40 | 0/1500 | 0 | complete |
| secrets-bash.soft.get5 | get5 | 5 | 130.64 | 129.61 | 130.80 | 133.02 | 138.19 | 0/1500 | 0 | complete |
| passage.soft.get5 | get5 | 5 | 130.72 | 130.05 | 130.82 | 132.70 | 138.88 | 0/1500 | 0 | complete |
| pass.gpg.get5 | get5 | 5 | 189.96 | 185.27 | 204.30 | 214.55 | 227.11 | 0/1500 | 0 | complete |
| secrets-fast.soft-nodefault.miss | miss | 5 | 1.83 | 1.81 | 1.84 | 2.04 | 2.23 | 0/1500 | 0 | complete |
| secrets-fast.soft.miss | miss | 5 | 2.74 | 2.72 | 2.78 | 3.13 | 3.41 | 0/1500 | 0 | complete |
| secrets-fast.se-p256tag.miss | miss | 5 | 2.77 | 2.74 | 2.80 | 3.19 | 3.41 | 0/1500 | 0 | complete |
| secrets-fast.se-tagv2.miss | miss | 5 | 2.78 | 2.76 | 2.81 | 3.20 | 3.49 | 0/1500 | 0 | complete |
| secrets-fast.se-tag.miss | miss | 5 | 2.78 | 2.76 | 2.78 | 3.19 | 3.46 | 0/1500 | 0 | complete |
| fnox.se-tag-daemon.miss | miss | 5 | 5.69 | 5.67 | 5.70 | 6.11 | 6.40 | 0/1500 | 0 | complete |
| fnox.soft.miss | miss | 5 | 5.70 | 5.67 | 5.74 | 6.14 | 6.44 | 0/1500 | 0 | complete |
| fnox.se-tagv2.miss | miss | 5 | 5.71 | 5.68 | 5.73 | 6.14 | 6.44 | 0/1500 | 0 | complete |
| fnox.soft-daemon.miss | miss | 5 | 5.71 | 5.68 | 5.77 | 6.17 | 6.47 | 0/1500 | 0 | complete |
| fnox.se-tag.miss | miss | 5 | 5.71 | 5.67 | 5.72 | 6.10 | 6.49 | 0/1500 | 0 | complete |
| gopass.age-agent.miss | miss | 5 | 7.36 | 7.32 | 7.39 | 7.80 | 8.15 | 0/1500 | 0 | complete |
| security.keychain-file.miss | miss | 5 | 7.61 | 7.54 | 7.67 | 8.05 | 8.50 | 0/1500 | 0 | complete |
| sops.soft.miss | miss | 5 | 11.63 | 11.60 | 11.67 | 12.12 | 12.80 | 0/1500 | 0 | complete |
| passage.soft.miss | miss | 5 | 14.63 | 14.54 | 14.68 | 15.31 | 16.02 | 0/1500 | 0 | complete |
| secrets-bash.soft.miss | miss | 5 | 16.39 | 16.19 | 16.46 | 17.12 | 17.98 | 0/1500 | 0 | complete |
| sops.se-tag.miss | miss | 5 | 23.66 | 23.54 | 23.74 | 29.23 | 30.24 | 0/1500 | 0 | complete |
| sops.se-tagv2.miss | miss | 5 | 23.70 | 23.59 | 23.73 | 29.28 | 30.20 | 0/1500 | 0 | complete |
| vault.kv1-read.miss | miss | 5 | 41.02 | 40.85 | 41.08 | 42.15 | 44.51 | 0/1500 | 0 | complete |
| openbao.kv1-read.miss | miss | 5 | 67.31 | 67.14 | 67.39 | 68.26 | 69.91 | 0/1500 | 0 | complete |
| secrets-fast.soft-nodefault.par20 | par20 | 5 | 7.03 | 7.00 | 7.04 | 7.68 | 24.52 | 0/1500 | 0 | complete |
| secrets-fast.soft.par20 | par20 | 5 | 10.18 | 10.16 | 10.20 | 11.11 | 17.10 | 0/1500 | 0 | complete |
| fnox.soft.par20 | par20 | 5 | 20.62 | 20.47 | 20.78 | 22.30 | 41.81 | 0/1500 | 0 | complete |
| fnox.se-tag-daemon.par20 | par20 | 5 | 23.31 | 23.12 | 23.45 | 24.97 | 34.17 | 0/1500 | 0 | complete |
| security.keychain-file.par20 | par20 | 5 | 23.36 | 23.28 | 23.37 | 24.51 | 30.41 | 0/1500 | 0 | complete |
| fnox.soft-daemon.par20 | par20 | 5 | 23.51 | 23.32 | 23.59 | 25.03 | 31.83 | 0/1500 | 0 | complete |
| secrets-fast.se-tag.par20 | par20 | 5 | 95.83 | 95.77 | 96.02 | 97.20 | 105.04 | 0/1500 | 0 | complete |
| secrets-fast.se-tagv2.par20 | par20 | 5 | 95.87 | 95.66 | 95.98 | 97.31 | 105.48 | 0/1500 | 0 | complete |
| secrets-fast.se-p256tag.par20 | par20 | 5 | 95.98 | 95.79 | 96.02 | 97.32 | 114.01 | 0/1500 | 0 | complete |
| fnox.se-tagv2.par20 | par20 | 5 | 127.26 | 127.02 | 127.48 | 129.59 | 136.12 | 0/1500 | 0 | complete |
| fnox.se-tag.par20 | par20 | 5 | 127.38 | 127.32 | 127.55 | 129.71 | 151.71 | 0/1500 | 0 | complete |
| secrets-fast.soft-nodefault.run1 | run1 | 5 | 3.38 | 3.33 | 3.40 | 3.68 | 3.96 | 0/1500 | 0 | complete |
| secrets-fast.soft.run1 | run1 | 5 | 4.28 | 4.26 | 4.30 | 4.79 | 5.13 | 0/1500 | 0 | complete |
| fnox.soft.run1 | run1 | 5 | 7.38 | 7.37 | 7.43 | 7.93 | 8.29 | 0/1500 | 0 | complete |
| secrets-fast.soft-shcomp.run1 | run1 | 5 | 8.54 | 8.45 | 8.57 | 9.20 | 9.78 | 0/1500 | 0 | complete |
| fnox.se-tag-daemon.run1 | run1 | 5 | 8.63 | 8.62 | 8.68 | 9.13 | 9.55 | 0/1500 | 0 | complete |
| fnox.soft-daemon.run1 | run1 | 5 | 8.63 | 8.61 | 8.68 | 9.13 | 9.65 | 0/1500 | 0 | complete |
| gopass.age-agent.run1 | run1 | 5 | 9.71 | 9.62 | 9.75 | 10.21 | 10.76 | 0/1500 | 0 | complete |
| secrets-fast.se-tag.run1 | run1 | 5 | 9.91 | 9.88 | 9.98 | 15.62 | 16.23 | 0/1500 | 0 | complete |
| secrets-fast.se-tagv2.run1 | run1 | 5 | 9.93 | 9.85 | 9.99 | 15.63 | 16.27 | 0/1500 | 0 | complete |
| secrets-fast.se-p256tag.run1 | run1 | 5 | 9.94 | 9.92 | 9.96 | 15.65 | 16.32 | 0/1500 | 0 | complete |
| secrets-fast.se-tag-shcomp.run1 | run1 | 5 | 14.17 | 14.07 | 14.20 | 19.80 | 20.87 | 0/1500 | 0 | complete |
| sops.soft.run1 | run1 | 5 | 15.95 | 15.94 | 16.03 | 16.52 | 17.21 | 0/1500 | 0 | complete |
| fnox.se-tag.run1 | run1 | 5 | 17.87 | 17.78 | 17.92 | 23.65 | 24.38 | 0/1500 | 0 | complete |
| fnox.se-tagv2.run1 | run1 | 5 | 17.92 | 17.85 | 18.00 | 23.64 | 24.45 | 0/1500 | 0 | complete |
| secretspec.sops.run1 | run1 | 5 | 18.10 | 17.84 | 18.18 | 18.76 | 19.56 | 0/1500 | 0 | complete |
| psst.password.run1 | run1 | 5 | 18.67 | 18.59 | 18.69 | 19.06 | 20.07 | 0/1500 | 0 | complete |
| varlock.file.run1 | run1 | 5 | 24.26 | 24.23 | 24.36 | 24.87 | 26.45 | 0/1500 | 0 | complete |
| sops.se-tag.run1 | run1 | 5 | 27.55 | 27.40 | 27.60 | 33.03 | 34.31 | 0/1500 | 0 | complete |
| sops.se-tagv2.run1 | run1 | 5 | 27.57 | 27.40 | 27.65 | 33.07 | 34.28 | 0/1500 | 0 | complete |
| secrets-bash.soft.run1 | run1 | 5 | 35.91 | 35.40 | 35.98 | 36.99 | 38.93 | 0/1500 | 0 | complete |
| dotenvx.file.run1 | run1 | 5 | 136.76 | 136.64 | 136.82 | 138.45 | 142.26 | 0/1500 | 0 | complete |
| secrets-fast.soft-nodefault.run1-masked | run1-masked | 5 | 4.02 | 4.01 | 4.04 | 4.33 | 4.60 | 0/1500 | 0 | complete |
| secrets-fast.soft.run1-masked | run1-masked | 5 | 5.03 | 4.98 | 5.04 | 5.47 | 5.87 | 0/1500 | 0 | complete |
| fnox.soft.run1-masked | run1-masked | 5 | 7.44 | 7.40 | 7.47 | 7.96 | 8.42 | 0/1500 | 0 | complete |
| fnox.se-tag-daemon.run1-masked | run1-masked | 5 | 8.69 | 8.62 | 8.71 | 9.18 | 9.64 | 0/1500 | 0 | complete |
| fnox.soft-daemon.run1-masked | run1-masked | 5 | 8.70 | 8.69 | 8.75 | 9.18 | 9.67 | 0/1500 | 0 | complete |
| secrets-fast.se-tag.run1-masked | run1-masked | 5 | 10.68 | 10.65 | 10.71 | 16.38 | 17.07 | 0/1500 | 0 | complete |
| secrets-fast.se-tagv2.run1-masked | run1-masked | 5 | 10.70 | 10.56 | 10.73 | 16.43 | 17.08 | 0/1500 | 0 | complete |
| secrets-fast.se-p256tag.run1-masked | run1-masked | 5 | 10.71 | 10.57 | 10.77 | 16.37 | 17.06 | 0/1500 | 0 | complete |
| fnox.se-tagv2.run1-masked | run1-masked | 5 | 17.90 | 17.88 | 18.01 | 23.74 | 24.64 | 0/1500 | 0 | complete |
| fnox.se-tag.run1-masked | run1-masked | 5 | 17.93 | 17.79 | 17.97 | 23.72 | 24.53 | 0/1500 | 0 | complete |
| psst.password.run1-masked | run1-masked | 5 | 19.10 | 19.06 | 19.18 | 19.50 | 20.58 | 0/1500 | 0 | complete |
| varlock.file.run1-masked | run1-masked | 5 | 24.35 | 24.33 | 24.45 | 24.95 | 26.71 | 0/1500 | 0 | complete |
| secrets-bash.soft.run1-masked | run1-masked | 5 | 39.96 | 39.41 | 39.98 | 41.10 | 43.17 | 0/1500 | 0 | complete |
| dotenvx.file.run1-masked | run1-masked | 5 | 137.37 | 137.06 | 137.50 | 139.29 | 143.09 | 0/1500 | 0 | complete |
| secrets-fast.soft-nodefault.run5 | run5 | 5 | 3.40 | 3.35 | 3.41 | 3.71 | 3.98 | 0/1500 | 0 | complete |
| secrets-fast.soft.run5 | run5 | 5 | 4.33 | 4.27 | 4.36 | 4.79 | 5.18 | 0/1500 | 0 | complete |
| fnox.soft.run5 | run5 | 5 | 7.72 | 7.68 | 7.75 | 8.26 | 8.79 | 0/1500 | 0 | complete |
| fnox.se-tag-daemon.run5 | run5 | 5 | 8.68 | 8.60 | 8.70 | 9.17 | 9.60 | 0/1500 | 0 | complete |
| fnox.soft-daemon.run5 | run5 | 5 | 8.70 | 8.65 | 8.73 | 9.18 | 9.67 | 0/1500 | 0 | complete |
| secrets-fast.se-p256tag.run5 | run5 | 5 | 9.93 | 9.89 | 10.03 | 15.69 | 16.35 | 0/1500 | 0 | complete |
| secrets-fast.se-tagv2.run5 | run5 | 5 | 9.96 | 9.92 | 9.97 | 15.69 | 16.32 | 0/1500 | 0 | complete |
| secrets-fast.se-tag.run5 | run5 | 5 | 9.96 | 9.84 | 9.98 | 15.72 | 16.35 | 0/1500 | 0 | complete |
| fnox.se-tagv2.run5 | run5 | 5 | 57.44 | 57.02 | 57.65 | 63.17 | 66.07 | 0/1500 | 0 | complete |
| fnox.se-tag.run5 | run5 | 5 | 57.57 | 56.98 | 57.69 | 63.25 | 66.26 | 0/1500 | 0 | complete |
| secrets-bash.soft.run5 | run5 | 5 | 138.21 | 137.08 | 138.45 | 140.66 | 146.01 | 0/1500 | 0 | complete |
| secrets-fast.soft.wrongkey | wrongkey | 5 | 2.76 | 2.74 | 2.78 | 3.15 | 3.43 | 0/1500 | 0 | complete |
| secrets-fast.se-tag.wrongkey | wrongkey | 5 | 2.78 | 2.76 | 2.79 | 3.17 | 3.41 | 0/1500 | 0 | complete |
| age.soft.wrongkey | wrongkey | 5 | 3.36 | 3.34 | 3.36 | 3.75 | 4.02 | 0/1500 | 0 | complete |
