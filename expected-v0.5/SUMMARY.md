# Edition v0.5, M5: summary

coord.py sha256 `8120609db0d7a98a2505bd7de267518d14065bd588750934cf80574ae134c5b0`; cases sha256 `c2e6283ae1f85a0c72c2b2a4f128ddd57f377aa82685f36bfeeacb78b09868be`; 15 sessions (main 5/5 kept, par20 5/5, cold 5/5). fastsecrets 0.5.0 (staged sha256 de193e690780273e...).

## Bad news first

- bypass.session.get1: not complete in every session: failed validation (0 of 5 pilot attempts met the contract)
- bypass.session.get5: not complete in every session: failed validation (0 of 5 pilot attempts met the contract)
- bypass.session.get1big: not complete in every session: failed validation (0 of 5 pilot attempts met the contract)
- bypass.session.run1: not complete in every session: failed validation (0 of 5 pilot attempts met the contract)
- bypass.session.run5: not complete in every session: failed validation (0 of 5 pilot attempts met the contract)
- bypass.session.par20: not complete in every session: failed validation (0 of 5 pilot attempts met the contract)

### Protocol deviations

- none found by this script

## Does another entrant beat fastsecrets on any row?

Every row of every other entrant (A) is compared with every fastsecrets row (B) of the same operation and store shape, with stats.py's paired test and tie rule. A pair with no paired verdict is never counted as a win, a loss or a tie.

635 pairs. Verdict counts: A faster 93, B faster 480, no paired comparison 47, tied 15.
In words (A is the other entrant, B is fastsecrets): the other entrant faster in 93, fastsecrets faster in 480, no verdict (no paired comparison) in 47, too close to call in 15.

### Another entrant faster than the fastest fastsecrets row of the same operation and store shape: 0 pair(s), 0 more possibly

- none

### Another entrant faster than a fastsecrets row with the same key at rest: 23 pair(s), 7 more possibly

- fnox.soft.run1 (7.94 ms) vs fastsecrets.soft-shcomp.run1 (9.21 ms): A faster by 1.29 ms, 95% CI [-1.3632, -1.2064]; caveats: fastsecrets.soft-shcomp.run1 not ranked: composition
- fnox.se-tag-daemon.get1 (7.64 ms) vs fastsecrets.se-tag.get1 (8.83 ms): A faster by 1.23 ms, 95% CI [-1.3017, -1.1445]
- fnox.se-tag-daemon.get1 (7.64 ms) vs fastsecrets.se-p256tag.get1 (8.78 ms): A faster by 1.20 ms, 95% CI [-1.2636, -1.1334]
- fnox.se-tag-daemon.get1 (7.64 ms) vs fastsecrets.se-tagv2.get1 (8.81 ms): A faster by 1.22 ms, 95% CI [-1.292, -1.1145]
- fnox.se-tag-daemon.get5 (7.67 ms) vs fastsecrets.se-tag.get5 (8.82 ms): A faster by 1.21 ms, 95% CI [-1.3043, -1.1108]
- fnox.se-tag-daemon.get5 (7.67 ms) vs fastsecrets.se-p256tag.get5 (8.86 ms): A faster by 1.19 ms, 95% CI [-1.2529, -1.1114]
- fnox.se-tag-daemon.get5 (7.67 ms) vs fastsecrets.se-tagv2.get5 (8.86 ms): A faster by 1.18 ms, 95% CI [-1.2453, -1.1224]
- fnox.se-tag-daemon.get1big (7.67 ms) vs fastsecrets.se-tag.get1big (8.82 ms): A faster by 1.17 ms, 95% CI [-1.2302, -1.0807]
- fnox.se-tag-daemon.get1big (7.67 ms) vs fastsecrets.se-p256tag.get1big (8.81 ms): A faster by 1.17 ms, 95% CI [-1.2542, -1.0891]
- fnox.se-tag-daemon.get1big (7.67 ms) vs fastsecrets.se-tagv2.get1big (8.84 ms): A faster by 1.19 ms, 95% CI [-1.2378, -1.0942]
- fnox.se-tag-daemon.run1 (9.19 ms) vs fastsecrets.se-tag.run1 (10.25 ms): A faster by 1.11 ms, 95% CI [-1.1949, -1.0218]
- fnox.se-tag-daemon.run1 (9.19 ms) vs fastsecrets.se-tag-shcomp.run1 (15.00 ms): A faster by 5.84 ms, 95% CI [-5.9404, -5.7126]; caveats: fastsecrets.se-tag-shcomp.run1 not ranked: composition
- fnox.se-tag-daemon.run1 (9.19 ms) vs fastsecrets.se-p256tag.run1 (10.32 ms): A faster by 1.14 ms, 95% CI [-1.1903, -1.0709]
- fnox.se-tag-daemon.run1 (9.19 ms) vs fastsecrets.se-tagv2.run1 (10.28 ms): A faster by 1.10 ms, 95% CI [-1.1604, -1.0132]
- fnox.se-tag-daemon.run5 (9.20 ms) vs fastsecrets.se-tag.run5 (10.32 ms): A faster by 1.11 ms, 95% CI [-1.2027, -1.0116]
- fnox.se-tag-daemon.run5 (9.20 ms) vs fastsecrets.se-p256tag.run5 (10.26 ms): A faster by 1.11 ms, 95% CI [-1.2104, -1.0303]
- fnox.se-tag-daemon.run5 (9.20 ms) vs fastsecrets.se-tagv2.run5 (10.32 ms): A faster by 1.12 ms, 95% CI [-1.1897, -1.0274]
- fnox.se-tag-daemon.run1-masked (9.18 ms) vs fastsecrets.se-tag.run1-masked (11.42 ms): A faster by 2.22 ms, 95% CI [-2.2975, -2.1325]
- fnox.se-tag-daemon.run1-masked (9.18 ms) vs fastsecrets.se-p256tag.run1-masked (11.39 ms): A faster by 2.18 ms, 95% CI [-2.2561, -2.0876]
- fnox.se-tag-daemon.run1-masked (9.18 ms) vs fastsecrets.se-tagv2.run1-masked (11.36 ms): A faster by 2.17 ms, 95% CI [-2.2404, -2.0935]
- fnox.se-tag-daemon.par20 (19.54 ms) vs fastsecrets.se-tag.par20 (93.30 ms): A faster by 74.40 ms, 95% CI [-75.0228, -73.4606]
- fnox.se-tag-daemon.par20 (19.54 ms) vs fastsecrets.se-p256tag.par20 (93.08 ms): A faster by 74.33 ms, 95% CI [-74.8287, -73.4319]
- fnox.se-tag-daemon.par20 (19.54 ms) vs fastsecrets.se-tagv2.par20 (93.46 ms): A faster by 74.49 ms, 95% CI [-75.067, -73.4218]
- POSSIBLY: gopass.age-agent.get1 (7.98 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (gopass.age-agent.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: psst.password.get1 (16.46 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (psst.password.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: bypass.session.get1 (24.06 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (bypass.session.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: envio.passphrase.get1 (81.24 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (envio.passphrase.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: tene.no-keychain.get1 (112.33 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (tene.no-keychain.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: keypaste.ci-stdin.get1 (43.65 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (keypaste.ci-stdin.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: kdbx.stdin-password.get1 (9.78 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (kdbx.stdin-password.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)

### Another entrant faster than a fastsecrets row with a different key at rest (for example a software-key row vs a chip-key row): 70 pair(s), 24 more possibly

- age.soft-sed.get1 (8.03 ms) vs fastsecrets.se-tag.get1 (8.83 ms): A faster by 0.87 ms, 95% CI [-0.9199, -0.811]; caveats: age.soft-sed.get1 not ranked: composition
- age.soft-sed.get1 (8.03 ms) vs fastsecrets.se-p256tag.get1 (8.78 ms): A faster by 0.86 ms, 95% CI [-0.9136, -0.7835]; caveats: age.soft-sed.get1 not ranked: composition
- age.soft-sed.get1 (8.03 ms) vs fastsecrets.se-tagv2.get1 (8.81 ms): A faster by 0.87 ms, 95% CI [-0.9441, -0.8018]; caveats: age.soft-sed.get1 not ranked: composition
- fnox.soft.get1 (6.37 ms) vs fastsecrets.se-tag.get1 (8.83 ms): A faster by 2.43 ms, 95% CI [-2.4979, -2.3582]
- fnox.soft.get1 (6.37 ms) vs fastsecrets.se-p256tag.get1 (8.78 ms): A faster by 2.42 ms, 95% CI [-2.4883, -2.3555]
- fnox.soft.get1 (6.37 ms) vs fastsecrets.se-tagv2.get1 (8.81 ms): A faster by 2.45 ms, 95% CI [-2.5189, -2.3491]
- fnox.soft.get5 (6.72 ms) vs fastsecrets.se-tag.get5 (8.82 ms): A faster by 2.14 ms, 95% CI [-2.2298, -2.0461]
- fnox.soft.get5 (6.72 ms) vs fastsecrets.se-p256tag.get5 (8.86 ms): A faster by 2.10 ms, 95% CI [-2.1637, -2.0068]
- fnox.soft.get5 (6.72 ms) vs fastsecrets.se-tagv2.get5 (8.86 ms): A faster by 2.14 ms, 95% CI [-2.1906, -2.0685]
- fnox.soft.get1big (6.31 ms) vs fastsecrets.se-tag.get1big (8.82 ms): A faster by 2.47 ms, 95% CI [-2.5192, -2.4211]
- fnox.soft.get1big (6.31 ms) vs fastsecrets.se-p256tag.get1big (8.81 ms): A faster by 2.45 ms, 95% CI [-2.5105, -2.3845]
- fnox.soft.get1big (6.31 ms) vs fastsecrets.se-tagv2.get1big (8.84 ms): A faster by 2.46 ms, 95% CI [-2.5219, -2.411]
- fnox.soft.run1 (7.94 ms) vs fastsecrets.se-tag.run1 (10.25 ms): A faster by 2.32 ms, 95% CI [-2.4221, -2.2205]
- fnox.soft.run1 (7.94 ms) vs fastsecrets.se-tag-shcomp.run1 (15.00 ms): A faster by 7.04 ms, 95% CI [-7.1564, -6.9395]; caveats: fastsecrets.se-tag-shcomp.run1 not ranked: composition
- fnox.soft.run1 (7.94 ms) vs fastsecrets.se-p256tag.run1 (10.32 ms): A faster by 2.35 ms, 95% CI [-2.427, -2.2725]
- fnox.soft.run1 (7.94 ms) vs fastsecrets.se-tagv2.run1 (10.28 ms): A faster by 2.37 ms, 95% CI [-2.4408, -2.294]
- fnox.soft.run5 (8.26 ms) vs fastsecrets.se-tag.run5 (10.32 ms): A faster by 2.07 ms, 95% CI [-2.1473, -1.9916]
- fnox.soft.run5 (8.26 ms) vs fastsecrets.se-p256tag.run5 (10.26 ms): A faster by 2.05 ms, 95% CI [-2.1178, -1.9801]
- fnox.soft.run5 (8.26 ms) vs fastsecrets.se-tagv2.run5 (10.32 ms): A faster by 2.05 ms, 95% CI [-2.1348, -1.9789]
- fnox.soft.run1-masked (8.02 ms) vs fastsecrets.se-tag.run1-masked (11.42 ms): A faster by 3.40 ms, 95% CI [-3.4522, -3.3363]
- fnox.soft.run1-masked (8.02 ms) vs fastsecrets.se-p256tag.run1-masked (11.39 ms): A faster by 3.35 ms, 95% CI [-3.4136, -3.2966]
- fnox.soft.run1-masked (8.02 ms) vs fastsecrets.se-tagv2.run1-masked (11.36 ms): A faster by 3.36 ms, 95% CI [-3.4185, -3.2822]
- fnox.soft-daemon.get1 (7.62 ms) vs fastsecrets.se-tag.get1 (8.83 ms): A faster by 1.19 ms, 95% CI [-1.2594, -1.1156]
- fnox.soft-daemon.get1 (7.62 ms) vs fastsecrets.se-p256tag.get1 (8.78 ms): A faster by 1.19 ms, 95% CI [-1.2251, -1.1184]
- fnox.soft-daemon.get1 (7.62 ms) vs fastsecrets.se-tagv2.get1 (8.81 ms): A faster by 1.18 ms, 95% CI [-1.2431, -1.0855]
- fnox.soft-daemon.get5 (7.62 ms) vs fastsecrets.se-tag.get5 (8.82 ms): A faster by 1.21 ms, 95% CI [-1.2763, -1.1189]
- fnox.soft-daemon.get5 (7.62 ms) vs fastsecrets.se-p256tag.get5 (8.86 ms): A faster by 1.18 ms, 95% CI [-1.2677, -1.0836]
- fnox.soft-daemon.get5 (7.62 ms) vs fastsecrets.se-tagv2.get5 (8.86 ms): A faster by 1.20 ms, 95% CI [-1.2817, -1.1308]
- fnox.soft-daemon.get1big (7.66 ms) vs fastsecrets.se-tag.get1big (8.82 ms): A faster by 1.20 ms, 95% CI [-1.255, -1.1295]
- fnox.soft-daemon.get1big (7.66 ms) vs fastsecrets.se-p256tag.get1big (8.81 ms): A faster by 1.18 ms, 95% CI [-1.227, -1.1159]
- fnox.soft-daemon.get1big (7.66 ms) vs fastsecrets.se-tagv2.get1big (8.84 ms): A faster by 1.19 ms, 95% CI [-1.233, -1.1357]
- fnox.soft-daemon.run1 (9.11 ms) vs fastsecrets.se-tag.run1 (10.25 ms): A faster by 1.07 ms, 95% CI [-1.1378, -0.9869]
- fnox.soft-daemon.run1 (9.11 ms) vs fastsecrets.se-tag-shcomp.run1 (15.00 ms): A faster by 5.83 ms, 95% CI [-5.934, -5.7541]; caveats: fastsecrets.se-tag-shcomp.run1 not ranked: composition
- fnox.soft-daemon.run1 (9.11 ms) vs fastsecrets.se-p256tag.run1 (10.32 ms): A faster by 1.14 ms, 95% CI [-1.2, -1.0756]
- fnox.soft-daemon.run1 (9.11 ms) vs fastsecrets.se-tagv2.run1 (10.28 ms): A faster by 1.12 ms, 95% CI [-1.1806, -1.0586]
- fnox.soft-daemon.run5 (9.23 ms) vs fastsecrets.se-tag.run5 (10.32 ms): A faster by 1.10 ms, 95% CI [-1.1973, -0.9982]
- fnox.soft-daemon.run5 (9.23 ms) vs fastsecrets.se-p256tag.run5 (10.26 ms): A faster by 1.08 ms, 95% CI [-1.1746, -1.0022]
- fnox.soft-daemon.run5 (9.23 ms) vs fastsecrets.se-tagv2.run5 (10.32 ms): A faster by 1.10 ms, 95% CI [-1.1773, -0.9951]
- fnox.soft-daemon.run1-masked (9.23 ms) vs fastsecrets.se-tag.run1-masked (11.42 ms): A faster by 2.20 ms, 95% CI [-2.2719, -2.1094]
- fnox.soft-daemon.run1-masked (9.23 ms) vs fastsecrets.se-p256tag.run1-masked (11.39 ms): A faster by 2.18 ms, 95% CI [-2.2417, -2.1068]
- fnox.soft-daemon.run1-masked (9.23 ms) vs fastsecrets.se-tagv2.run1-masked (11.36 ms): A faster by 2.14 ms, 95% CI [-2.2069, -2.0624]
- gopass.age-agent.get1 (7.98 ms) vs fastsecrets.se-tag.get1 (8.83 ms): A faster by 0.85 ms, 95% CI [-0.9203, -0.7597]
- gopass.age-agent.get1 (7.98 ms) vs fastsecrets.se-p256tag.get1 (8.78 ms): A faster by 0.83 ms, 95% CI [-0.8972, -0.7255]
- gopass.age-agent.get1 (7.98 ms) vs fastsecrets.se-tagv2.get1 (8.81 ms): A faster by 0.83 ms, 95% CI [-0.9339, -0.7092]
- gopass.age-agent.get1big (8.02 ms) vs fastsecrets.se-tag.get1big (8.82 ms): A faster by 0.77 ms, 95% CI [-0.8359, -0.6765]
- gopass.age-agent.get1big (8.02 ms) vs fastsecrets.se-p256tag.get1big (8.81 ms): A faster by 0.77 ms, 95% CI [-0.8423, -0.6408]
- gopass.age-agent.get1big (8.02 ms) vs fastsecrets.se-tagv2.get1big (8.84 ms): A faster by 0.77 ms, 95% CI [-0.82, -0.6967]
- gopass.age-agent.run1 (10.17 ms) vs fastsecrets.se-tag-shcomp.run1 (15.00 ms): A faster by 4.76 ms, 95% CI [-4.83, -4.6694]; caveats: fastsecrets.se-tag-shcomp.run1 not ranked: composition
- secretspec.dotenv-plaintext.get1 (4.84 ms) vs fastsecrets.se-tag.get1 (8.83 ms): A faster by 4.04 ms, 95% CI [-4.2094, -3.9349]
- secretspec.dotenv-plaintext.get1 (4.84 ms) vs fastsecrets.se-p256tag.get1 (8.78 ms): A faster by 4.03 ms, 95% CI [-4.2106, -3.9124]
- secretspec.dotenv-plaintext.get1 (4.84 ms) vs fastsecrets.se-tagv2.get1 (8.81 ms): A faster by 4.03 ms, 95% CI [-4.1795, -3.91]
- security.keychain-file.get1 (6.32 ms) vs fastsecrets.se-tag.get1 (8.83 ms): A faster by 2.48 ms, 95% CI [-2.5693, -2.4172]
- security.keychain-file.get1 (6.32 ms) vs fastsecrets.se-p256tag.get1 (8.78 ms): A faster by 2.45 ms, 95% CI [-2.4908, -2.4077]
- security.keychain-file.get1 (6.32 ms) vs fastsecrets.se-tagv2.get1 (8.81 ms): A faster by 2.45 ms, 95% CI [-2.4999, -2.3977]
- mise.sops-file.run1 (10.01 ms) vs fastsecrets.se-tag-shcomp.run1 (15.00 ms): A faster by 4.89 ms, 95% CI [-5.0363, -4.6812]; caveats: fastsecrets.se-tag-shcomp.run1 not ranked: composition
- kyvault.file.run1 (11.19 ms) vs fastsecrets.se-tag-shcomp.run1 (15.00 ms): A faster by 3.71 ms, 95% CI [-3.8174, -3.5755]; caveats: fastsecrets.se-tag-shcomp.run1 not ranked: composition
- envchain.sandbox-keychain.run1 (10.40 ms) vs fastsecrets.se-tag-shcomp.run1 (15.00 ms): A faster by 4.63 ms, 95% CI [-4.8018, -4.4491]; caveats: fastsecrets.se-tag-shcomp.run1 not ranked: composition
- fnox.soft.par20 (15.87 ms) vs fastsecrets.se-tag.par20 (93.30 ms): A faster by 78.00 ms, 95% CI [-78.3953, -77.1754]
- fnox.soft.par20 (15.87 ms) vs fastsecrets.se-p256tag.par20 (93.08 ms): A faster by 77.74 ms, 95% CI [-78.2408, -76.8068]
- fnox.soft.par20 (15.87 ms) vs fastsecrets.se-tagv2.par20 (93.46 ms): A faster by 77.96 ms, 95% CI [-78.4231, -77.1611]
- fnox.soft-daemon.par20 (19.61 ms) vs fastsecrets.se-tag.par20 (93.30 ms): A faster by 74.34 ms, 95% CI [-74.8619, -73.3763]
- fnox.soft-daemon.par20 (19.61 ms) vs fastsecrets.se-p256tag.par20 (93.08 ms): A faster by 74.11 ms, 95% CI [-74.674, -73.2512]
- fnox.soft-daemon.par20 (19.61 ms) vs fastsecrets.se-tagv2.par20 (93.46 ms): A faster by 74.39 ms, 95% CI [-74.9143, -73.3568]
- security.keychain-file.par20 (25.11 ms) vs fastsecrets.se-tag.par20 (93.30 ms): A faster by 69.12 ms, 95% CI [-70.6086, -66.186]
- security.keychain-file.par20 (25.11 ms) vs fastsecrets.se-p256tag.par20 (93.08 ms): A faster by 68.98 ms, 95% CI [-70.506, -66.3665]
- security.keychain-file.par20 (25.11 ms) vs fastsecrets.se-tagv2.par20 (93.46 ms): A faster by 69.26 ms, 95% CI [-70.8244, -66.4005]
- kyvault.file.par20 (21.49 ms) vs fastsecrets.se-tag.par20 (93.30 ms): A faster by 72.62 ms, 95% CI [-73.259, -71.2555]
- kyvault.file.par20 (21.49 ms) vs fastsecrets.se-p256tag.par20 (93.08 ms): A faster by 72.44 ms, 95% CI [-73.0509, -71.1408]
- kyvault.file.par20 (21.49 ms) vs fastsecrets.se-tagv2.par20 (93.46 ms): A faster by 72.61 ms, 95% CI [-73.3058, -71.1496]
- fnox.soft.cold (6.17 ms) vs fastsecrets.se-tag.cold (8.79 ms): A faster by 2.59 ms, 95% CI [-2.6439, -2.5437]
- POSSIBLY: secrets-bash.soft.get1 (30.37 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (secrets-bash.soft.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: secrets-bash.keychain-cache.get1 (38.51 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (secrets-bash.keychain-cache.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: age.soft-sed.get1 (8.03 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (age.soft-sed.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: fnox.soft.get1 (6.37 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (fnox.soft.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: fnox.soft-daemon.get1 (7.62 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (fnox.soft-daemon.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: fnox.se-tag.get1 (17.34 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (fnox.se-tag.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: fnox.se-tag-daemon.get1 (7.64 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (fnox.se-tag-daemon.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: sops.soft.get1 (12.30 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (sops.soft.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: sops.se-tag.get1 (24.61 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (sops.se-tag.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: passage.soft.get1 (27.93 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (passage.soft.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: pass.gpg.get1 (39.77 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (pass.gpg.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: secretspec.sops.get1 (17.53 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (secretspec.sops.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: secretspec.dotenv-plaintext.get1 (4.84 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (secretspec.dotenv-plaintext.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: varlock.file.get1 (21.29 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (varlock.file.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: vault.kv2-cli.get1 (41.66 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (vault.kv2-cli.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: vault.kv1-read.get1 (41.44 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (vault.kv1-read.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: openbao.kv2-cli.get1 (66.03 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (openbao.kv2-cli.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: openbao.kv1-read.get1 (65.82 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (openbao.kv1-read.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: security.keychain-file.get1 (6.32 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (security.keychain-file.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: fnox.se-tagv2.get1 (17.33 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (fnox.se-tagv2.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: sops.se-tagv2.get1 (24.66 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (sops.se-tagv2.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: mise.sops-file.get1 (9.91 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (mise.sops-file.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: kyvault.file.get1 (9.86 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (kyvault.file.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- POSSIBLY: envchain.sandbox-keychain.get1 (42.91 ms) vs fastsecrets.pwkey.get1 (331.39 ms): no paired comparison (envchain.sandbox-keychain.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)


**47 of 635 pairs have no paired verdict:**
- secrets-bash.soft.get1 vs fastsecrets.pwkey.get1: no paired comparison (secrets-bash.soft.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- secrets-bash.keychain-cache.get1 vs fastsecrets.pwkey.get1: no paired comparison (secrets-bash.keychain-cache.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- age.soft-sed.get1 vs fastsecrets.pwkey.get1: no paired comparison (age.soft-sed.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- fnox.soft.get1 vs fastsecrets.pwkey.get1: no paired comparison (fnox.soft.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- fnox.soft-daemon.get1 vs fastsecrets.pwkey.get1: no paired comparison (fnox.soft-daemon.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- fnox.se-tag.get1 vs fastsecrets.pwkey.get1: no paired comparison (fnox.se-tag.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- fnox.se-tag-daemon.get1 vs fastsecrets.pwkey.get1: no paired comparison (fnox.se-tag-daemon.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- sops.soft.get1 vs fastsecrets.pwkey.get1: no paired comparison (sops.soft.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- sops.se-tag.get1 vs fastsecrets.pwkey.get1: no paired comparison (sops.se-tag.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- gopass.age-agent.get1 vs fastsecrets.pwkey.get1: no paired comparison (gopass.age-agent.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- gopass.age-noagent.get1 vs fastsecrets.soft.get1: no paired comparison (gopass.age-noagent.get1 and fastsecrets.soft.get1 ran in different passes (slow vs fast); no paired comparison)
- gopass.age-noagent.get1 vs fastsecrets.se-tag.get1: no paired comparison (gopass.age-noagent.get1 and fastsecrets.se-tag.get1 ran in different passes (slow vs fast); no paired comparison)
- gopass.age-noagent.get1 vs fastsecrets.se-p256tag.get1: no paired comparison (gopass.age-noagent.get1 and fastsecrets.se-p256tag.get1 ran in different passes (slow vs fast); no paired comparison)
- gopass.age-noagent.get1 vs fastsecrets.se-tagv2.get1: no paired comparison (gopass.age-noagent.get1 and fastsecrets.se-tagv2.get1 ran in different passes (slow vs fast); no paired comparison)
- passage.soft.get1 vs fastsecrets.pwkey.get1: no paired comparison (passage.soft.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- pass.gpg.get1 vs fastsecrets.pwkey.get1: no paired comparison (pass.gpg.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- dotenvx.file.get1 vs fastsecrets.soft.get1: no paired comparison (dotenvx.file.get1 and fastsecrets.soft.get1 ran in different passes (slow vs fast); no paired comparison)
- dotenvx.file.get1 vs fastsecrets.se-tag.get1: no paired comparison (dotenvx.file.get1 and fastsecrets.se-tag.get1 ran in different passes (slow vs fast); no paired comparison)
- dotenvx.file.get1 vs fastsecrets.se-p256tag.get1: no paired comparison (dotenvx.file.get1 and fastsecrets.se-p256tag.get1 ran in different passes (slow vs fast); no paired comparison)
- dotenvx.file.get1 vs fastsecrets.se-tagv2.get1: no paired comparison (dotenvx.file.get1 and fastsecrets.se-tagv2.get1 ran in different passes (slow vs fast); no paired comparison)
- dotenvx.npm-node.get1 vs fastsecrets.soft.get1: no paired comparison (dotenvx.npm-node.get1 and fastsecrets.soft.get1 ran in different passes (slow vs fast); no paired comparison)
- dotenvx.npm-node.get1 vs fastsecrets.se-tag.get1: no paired comparison (dotenvx.npm-node.get1 and fastsecrets.se-tag.get1 ran in different passes (slow vs fast); no paired comparison)
- dotenvx.npm-node.get1 vs fastsecrets.se-p256tag.get1: no paired comparison (dotenvx.npm-node.get1 and fastsecrets.se-p256tag.get1 ran in different passes (slow vs fast); no paired comparison)
- dotenvx.npm-node.get1 vs fastsecrets.se-tagv2.get1: no paired comparison (dotenvx.npm-node.get1 and fastsecrets.se-tagv2.get1 ran in different passes (slow vs fast); no paired comparison)
- secretspec.sops.get1 vs fastsecrets.pwkey.get1: no paired comparison (secretspec.sops.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- secretspec.dotenv-plaintext.get1 vs fastsecrets.pwkey.get1: no paired comparison (secretspec.dotenv-plaintext.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- varlock.file.get1 vs fastsecrets.pwkey.get1: no paired comparison (varlock.file.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- psst.password.get1 vs fastsecrets.pwkey.get1: no paired comparison (psst.password.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- vault.kv2-cli.get1 vs fastsecrets.pwkey.get1: no paired comparison (vault.kv2-cli.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- vault.kv1-read.get1 vs fastsecrets.pwkey.get1: no paired comparison (vault.kv1-read.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- openbao.kv2-cli.get1 vs fastsecrets.pwkey.get1: no paired comparison (openbao.kv2-cli.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- openbao.kv1-read.get1 vs fastsecrets.pwkey.get1: no paired comparison (openbao.kv1-read.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- security.keychain-file.get1 vs fastsecrets.pwkey.get1: no paired comparison (security.keychain-file.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- fnox.se-tagv2.get1 vs fastsecrets.pwkey.get1: no paired comparison (fnox.se-tagv2.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- sops.se-tagv2.get1 vs fastsecrets.pwkey.get1: no paired comparison (sops.se-tagv2.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- bypass.session.get1 vs fastsecrets.pwkey.get1: no paired comparison (bypass.session.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- mise.sops-file.get1 vs fastsecrets.pwkey.get1: no paired comparison (mise.sops-file.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- kyvault.file.get1 vs fastsecrets.pwkey.get1: no paired comparison (kyvault.file.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- envchain.sandbox-keychain.get1 vs fastsecrets.pwkey.get1: no paired comparison (envchain.sandbox-keychain.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- envio.passphrase.get1 vs fastsecrets.pwkey.get1: no paired comparison (envio.passphrase.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- tene.no-keychain.get1 vs fastsecrets.pwkey.get1: no paired comparison (tene.no-keychain.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- keypaste.ci-stdin.get1 vs fastsecrets.pwkey.get1: no paired comparison (keypaste.ci-stdin.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- kdbx.stdin-password.get1 vs fastsecrets.pwkey.get1: no paired comparison (kdbx.stdin-password.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)
- tene.no-keychain.par20 vs fastsecrets.soft.par20: no paired comparison (tene.no-keychain.par20 and fastsecrets.soft.par20 ran in different passes (slow vs fast); no paired comparison)
- tene.no-keychain.par20 vs fastsecrets.se-tag.par20: no paired comparison (tene.no-keychain.par20 and fastsecrets.se-tag.par20 ran in different passes (slow vs fast); no paired comparison)
- tene.no-keychain.par20 vs fastsecrets.se-p256tag.par20: no paired comparison (tene.no-keychain.par20 and fastsecrets.se-p256tag.par20 ran in different passes (slow vs fast); no paired comparison)
- tene.no-keychain.par20 vs fastsecrets.se-tagv2.par20: no paired comparison (tene.no-keychain.par20 and fastsecrets.se-tagv2.par20 ran in different passes (slow vs fast); no paired comparison)

## Every comparison (A = the other entrant's row, B = the fastsecrets row)

A positive A-B means the other entrant took longer, so fastsecrets was faster. The last column says it in words.

| A | B | A med | B med | A-B ms | 95% CI | verdict | in words |
|---|---|---|---|---|---|---|---|
| secrets-bash.soft.get1 | fastsecrets.soft.get1 | 30.37 | 3.07 | 27.5515 | [27.2148, 27.9176] | B faster | fastsecrets faster by 27.55 ms (9.9x as fast) |
| secrets-bash.soft.get1 | fastsecrets.se-tag.get1 | 30.37 | 8.83 | 21.7686 | [21.4855, 22.1875] | B faster | fastsecrets faster by 21.77 ms (3.4x as fast) |
| secrets-bash.soft.get1 | fastsecrets.pwkey.get1 | 30.37 | 331.39 | - | - | no paired comparison | no verdict; on medians alone secrets-bash is lower (30.37 vs 331.39 ms) |
| secrets-bash.soft.get1 | fastsecrets.se-p256tag.get1 | 30.37 | 8.78 | 21.7878 | [21.4887, 22.222] | B faster | fastsecrets faster by 21.79 ms (3.5x as fast) |
| secrets-bash.soft.get1 | fastsecrets.se-tagv2.get1 | 30.37 | 8.81 | 21.7864 | [21.4548, 22.1709] | B faster | fastsecrets faster by 21.79 ms (3.4x as fast) |
| secrets-bash.soft.get1big | fastsecrets.soft.get1big | 30.85 | 3.09 | 27.6842 | [27.4715, 28.0322] | B faster | fastsecrets faster by 27.68 ms (10.0x as fast) |
| secrets-bash.soft.get1big | fastsecrets.se-tag.get1big | 30.85 | 8.82 | 21.9189 | [21.6632, 22.3234] | B faster | fastsecrets faster by 21.92 ms (3.5x as fast) |
| secrets-bash.soft.get1big | fastsecrets.se-p256tag.get1big | 30.85 | 8.81 | 21.951 | [21.6282, 22.2778] | B faster | fastsecrets faster by 21.95 ms (3.5x as fast) |
| secrets-bash.soft.get1big | fastsecrets.se-tagv2.get1big | 30.85 | 8.84 | 21.9467 | [21.6911, 22.2245] | B faster | fastsecrets faster by 21.95 ms (3.5x as fast) |
| secrets-bash.soft.get5 | fastsecrets.soft.get5 | 157.87 | 3.08 | 154.7944 | [153.1734, 156.96] | B faster | fastsecrets faster by 154.79 ms (51.2x as fast) |
| secrets-bash.soft.get5 | fastsecrets.se-tag.get5 | 157.87 | 8.82 | 148.9974 | [147.4363, 151.2368] | B faster | fastsecrets faster by 149.00 ms (17.9x as fast) |
| secrets-bash.soft.get5 | fastsecrets.se-p256tag.get5 | 157.87 | 8.86 | 148.9012 | [147.2895, 151.2864] | B faster | fastsecrets faster by 148.90 ms (17.8x as fast) |
| secrets-bash.soft.get5 | fastsecrets.se-tagv2.get5 | 157.87 | 8.86 | 149.058 | [147.3653, 151.2307] | B faster | fastsecrets faster by 149.06 ms (17.8x as fast) |
| secrets-bash.soft.miss | fastsecrets.soft.miss | 19.25 | 2.91 | 16.3831 | [16.2187, 16.595] | B faster | fastsecrets faster by 16.38 ms (6.6x as fast) |
| secrets-bash.soft.miss | fastsecrets.se-tag.miss | 19.25 | 2.91 | 16.3722 | [16.1791, 16.5753] | B faster | fastsecrets faster by 16.37 ms (6.6x as fast) |
| secrets-bash.soft.miss | fastsecrets.se-p256tag.miss | 19.25 | 2.94 | 16.3583 | [16.22, 16.5436] | B faster | fastsecrets faster by 16.36 ms (6.5x as fast) |
| secrets-bash.soft.miss | fastsecrets.se-tagv2.miss | 19.25 | 2.93 | 16.3679 | [16.2361, 16.5906] | B faster | fastsecrets faster by 16.37 ms (6.6x as fast) |
| secrets-bash.soft.run1 | fastsecrets.soft.run1 | 43.55 | 4.39 | 39.1958 | [38.8938, 39.7542] | B faster | fastsecrets faster by 39.20 ms (9.9x as fast) |
| secrets-bash.soft.run1 | fastsecrets.se-tag.run1 | 43.55 | 10.25 | 33.3657 | [32.9779, 33.8989] | B faster | fastsecrets faster by 33.37 ms (4.2x as fast) |
| secrets-bash.soft.run1 | fastsecrets.soft-shcomp.run1 | 43.55 | 9.21 | 34.3678 | [34.0343, 34.9038] | B faster | fastsecrets faster by 34.37 ms (4.7x as fast) |
| secrets-bash.soft.run1 | fastsecrets.se-tag-shcomp.run1 | 43.55 | 15.0 | 28.6096 | [28.2727, 29.0355] | B faster | fastsecrets faster by 28.61 ms (2.9x as fast) |
| secrets-bash.soft.run1 | fastsecrets.se-p256tag.run1 | 43.55 | 10.32 | 33.3233 | [33.0123, 33.8117] | B faster | fastsecrets faster by 33.32 ms (4.2x as fast) |
| secrets-bash.soft.run1 | fastsecrets.se-tagv2.run1 | 43.55 | 10.28 | 33.3005 | [32.9809, 33.8459] | B faster | fastsecrets faster by 33.30 ms (4.2x as fast) |
| secrets-bash.soft.run5 | fastsecrets.soft.run5 | 167.4 | 4.47 | 162.7728 | [160.9405, 164.5705] | B faster | fastsecrets faster by 162.77 ms (37.5x as fast) |
| secrets-bash.soft.run5 | fastsecrets.se-tag.run5 | 167.4 | 10.32 | 156.8265 | [154.9936, 158.9198] | B faster | fastsecrets faster by 156.83 ms (16.2x as fast) |
| secrets-bash.soft.run5 | fastsecrets.se-p256tag.run5 | 167.4 | 10.26 | 156.9104 | [155.0924, 158.7728] | B faster | fastsecrets faster by 156.91 ms (16.3x as fast) |
| secrets-bash.soft.run5 | fastsecrets.se-tagv2.run5 | 167.4 | 10.32 | 156.903 | [154.9696, 158.794] | B faster | fastsecrets faster by 156.90 ms (16.2x as fast) |
| secrets-bash.soft.run1-masked | fastsecrets.soft.run1-masked | 48.34 | 5.5 | 42.8233 | [42.3208, 43.4964] | B faster | fastsecrets faster by 42.82 ms (8.8x as fast) |
| secrets-bash.soft.run1-masked | fastsecrets.se-tag.run1-masked | 48.34 | 11.42 | 36.8772 | [36.4352, 37.5048] | B faster | fastsecrets faster by 36.88 ms (4.2x as fast) |
| secrets-bash.soft.run1-masked | fastsecrets.se-p256tag.run1-masked | 48.34 | 11.39 | 36.9758 | [36.4533, 37.5483] | B faster | fastsecrets faster by 36.98 ms (4.2x as fast) |
| secrets-bash.soft.run1-masked | fastsecrets.se-tagv2.run1-masked | 48.34 | 11.36 | 36.9448 | [36.5251, 37.6116] | B faster | fastsecrets faster by 36.94 ms (4.3x as fast) |
| secrets-bash.keychain-cache.get1 | fastsecrets.soft.get1 | 38.51 | 3.07 | 35.4132 | [35.0835, 35.9511] | B faster | fastsecrets faster by 35.41 ms (12.6x as fast) |
| secrets-bash.keychain-cache.get1 | fastsecrets.se-tag.get1 | 38.51 | 8.83 | 29.6651 | [29.2813, 30.1484] | B faster | fastsecrets faster by 29.67 ms (4.4x as fast) |
| secrets-bash.keychain-cache.get1 | fastsecrets.pwkey.get1 | 38.51 | 331.39 | - | - | no paired comparison | no verdict; on medians alone secrets-bash is lower (38.51 vs 331.39 ms) |
| secrets-bash.keychain-cache.get1 | fastsecrets.se-p256tag.get1 | 38.51 | 8.78 | 29.6901 | [29.3026, 30.1588] | B faster | fastsecrets faster by 29.69 ms (4.4x as fast) |
| secrets-bash.keychain-cache.get1 | fastsecrets.se-tagv2.get1 | 38.51 | 8.81 | 29.6755 | [29.306, 30.2164] | B faster | fastsecrets faster by 29.68 ms (4.4x as fast) |
| age.soft.wrongkey | fastsecrets.soft.wrongkey | 3.55 | 2.91 | 0.6461 | [0.6212, 0.6751] | B faster | fastsecrets faster by 0.65 ms (1.2x as fast) |
| age.soft.wrongkey | fastsecrets.se-tag.wrongkey | 3.55 | 2.91 | 0.6627 | [0.6423, 0.6938] | B faster | fastsecrets faster by 0.66 ms (1.2x as fast) |
| age.soft-sed.get1 | fastsecrets.soft.get1 | 8.03 | 3.07 | 4.8988 | [4.8163, 4.9668] | B faster | fastsecrets faster by 4.90 ms (2.6x as fast) |
| age.soft-sed.get1 | fastsecrets.se-tag.get1 | 8.03 | 8.83 | -0.8725 | [-0.9199, -0.811] | A faster | age faster by 0.87 ms (1.1x as fast) |
| age.soft-sed.get1 | fastsecrets.pwkey.get1 | 8.03 | 331.39 | - | - | no paired comparison | no verdict; on medians alone age is lower (8.03 vs 331.39 ms) |
| age.soft-sed.get1 | fastsecrets.se-p256tag.get1 | 8.03 | 8.78 | -0.8567 | [-0.9136, -0.7835] | A faster | age faster by 0.86 ms (1.1x as fast) |
| age.soft-sed.get1 | fastsecrets.se-tagv2.get1 | 8.03 | 8.81 | -0.8657 | [-0.9441, -0.8018] | A faster | age faster by 0.87 ms (1.1x as fast) |
| fnox.soft.get1 | fastsecrets.soft.get1 | 6.37 | 3.07 | 3.2889 | [3.2198, 3.3569] | B faster | fastsecrets faster by 3.29 ms (2.1x as fast) |
| fnox.soft.get1 | fastsecrets.se-tag.get1 | 6.37 | 8.83 | -2.4287 | [-2.4979, -2.3582] | A faster | fnox faster by 2.43 ms (1.4x as fast) |
| fnox.soft.get1 | fastsecrets.pwkey.get1 | 6.37 | 331.39 | - | - | no paired comparison | no verdict; on medians alone fnox is lower (6.37 vs 331.39 ms) |
| fnox.soft.get1 | fastsecrets.se-p256tag.get1 | 6.37 | 8.78 | -2.421 | [-2.4883, -2.3555] | A faster | fnox faster by 2.42 ms (1.4x as fast) |
| fnox.soft.get1 | fastsecrets.se-tagv2.get1 | 6.37 | 8.81 | -2.4474 | [-2.5189, -2.3491] | A faster | fnox faster by 2.45 ms (1.4x as fast) |
| fnox.soft.get5 | fastsecrets.soft.get5 | 6.72 | 3.08 | 3.6262 | [3.561, 3.6958] | B faster | fastsecrets faster by 3.63 ms (2.2x as fast) |
| fnox.soft.get5 | fastsecrets.se-tag.get5 | 6.72 | 8.82 | -2.1377 | [-2.2298, -2.0461] | A faster | fnox faster by 2.14 ms (1.3x as fast) |
| fnox.soft.get5 | fastsecrets.se-p256tag.get5 | 6.72 | 8.86 | -2.1008 | [-2.1637, -2.0068] | A faster | fnox faster by 2.10 ms (1.3x as fast) |
| fnox.soft.get5 | fastsecrets.se-tagv2.get5 | 6.72 | 8.86 | -2.1408 | [-2.1906, -2.0685] | A faster | fnox faster by 2.14 ms (1.3x as fast) |
| fnox.soft.get1big | fastsecrets.soft.get1big | 6.31 | 3.09 | 3.2751 | [3.223, 3.3307] | B faster | fastsecrets faster by 3.28 ms (2.0x as fast) |
| fnox.soft.get1big | fastsecrets.se-tag.get1big | 6.31 | 8.82 | -2.4734 | [-2.5192, -2.4211] | A faster | fnox faster by 2.47 ms (1.4x as fast) |
| fnox.soft.get1big | fastsecrets.se-p256tag.get1big | 6.31 | 8.81 | -2.4532 | [-2.5105, -2.3845] | A faster | fnox faster by 2.45 ms (1.4x as fast) |
| fnox.soft.get1big | fastsecrets.se-tagv2.get1big | 6.31 | 8.84 | -2.4649 | [-2.5219, -2.411] | A faster | fnox faster by 2.46 ms (1.4x as fast) |
| fnox.soft.miss | fastsecrets.soft.miss | 6.21 | 2.91 | 3.2898 | [3.2356, 3.3607] | B faster | fastsecrets faster by 3.29 ms (2.1x as fast) |
| fnox.soft.miss | fastsecrets.se-tag.miss | 6.21 | 2.91 | 3.2788 | [3.2235, 3.3553] | B faster | fastsecrets faster by 3.28 ms (2.1x as fast) |
| fnox.soft.miss | fastsecrets.se-p256tag.miss | 6.21 | 2.94 | 3.2791 | [3.2202, 3.3538] | B faster | fastsecrets faster by 3.28 ms (2.1x as fast) |
| fnox.soft.miss | fastsecrets.se-tagv2.miss | 6.21 | 2.93 | 3.2768 | [3.2308, 3.3582] | B faster | fastsecrets faster by 3.28 ms (2.1x as fast) |
| fnox.soft.run1 | fastsecrets.soft.run1 | 7.94 | 4.39 | 3.5371 | [3.4424, 3.6154] | B faster | fastsecrets faster by 3.54 ms (1.8x as fast) |
| fnox.soft.run1 | fastsecrets.se-tag.run1 | 7.94 | 10.25 | -2.3203 | [-2.4221, -2.2205] | A faster | fnox faster by 2.32 ms (1.3x as fast) |
| fnox.soft.run1 | fastsecrets.soft-shcomp.run1 | 7.94 | 9.21 | -1.2875 | [-1.3632, -1.2064] | A faster | fnox faster by 1.29 ms (1.2x as fast) |
| fnox.soft.run1 | fastsecrets.se-tag-shcomp.run1 | 7.94 | 15.0 | -7.0372 | [-7.1564, -6.9395] | A faster | fnox faster by 7.04 ms (1.9x as fast) |
| fnox.soft.run1 | fastsecrets.se-p256tag.run1 | 7.94 | 10.32 | -2.3545 | [-2.427, -2.2725] | A faster | fnox faster by 2.35 ms (1.3x as fast) |
| fnox.soft.run1 | fastsecrets.se-tagv2.run1 | 7.94 | 10.28 | -2.373 | [-2.4408, -2.294] | A faster | fnox faster by 2.37 ms (1.3x as fast) |
| fnox.soft.run5 | fastsecrets.soft.run5 | 8.26 | 4.47 | 3.7611 | [3.7155, 3.8479] | B faster | fastsecrets faster by 3.76 ms (1.8x as fast) |
| fnox.soft.run5 | fastsecrets.se-tag.run5 | 8.26 | 10.32 | -2.0716 | [-2.1473, -1.9916] | A faster | fnox faster by 2.07 ms (1.2x as fast) |
| fnox.soft.run5 | fastsecrets.se-p256tag.run5 | 8.26 | 10.26 | -2.0532 | [-2.1178, -1.9801] | A faster | fnox faster by 2.05 ms (1.2x as fast) |
| fnox.soft.run5 | fastsecrets.se-tagv2.run5 | 8.26 | 10.32 | -2.0498 | [-2.1348, -1.9789] | A faster | fnox faster by 2.05 ms (1.2x as fast) |
| fnox.soft.run1-masked | fastsecrets.soft.run1-masked | 8.02 | 5.5 | 2.5039 | [2.4293, 2.5831] | B faster | fastsecrets faster by 2.50 ms (1.5x as fast) |
| fnox.soft.run1-masked | fastsecrets.se-tag.run1-masked | 8.02 | 11.42 | -3.3988 | [-3.4522, -3.3363] | A faster | fnox faster by 3.40 ms (1.4x as fast) |
| fnox.soft.run1-masked | fastsecrets.se-p256tag.run1-masked | 8.02 | 11.39 | -3.3499 | [-3.4136, -3.2966] | A faster | fnox faster by 3.35 ms (1.4x as fast) |
| fnox.soft.run1-masked | fastsecrets.se-tagv2.run1-masked | 8.02 | 11.36 | -3.3613 | [-3.4185, -3.2822] | A faster | fnox faster by 3.36 ms (1.4x as fast) |
| fnox.soft-daemon.get1 | fastsecrets.soft.get1 | 7.62 | 3.07 | 4.5667 | [4.506, 4.6433] | B faster | fastsecrets faster by 4.57 ms (2.5x as fast) |
| fnox.soft-daemon.get1 | fastsecrets.se-tag.get1 | 7.62 | 8.83 | -1.1919 | [-1.2594, -1.1156] | A faster | fnox faster by 1.19 ms (1.2x as fast) |
| fnox.soft-daemon.get1 | fastsecrets.pwkey.get1 | 7.62 | 331.39 | - | - | no paired comparison | no verdict; on medians alone fnox is lower (7.62 vs 331.39 ms) |
| fnox.soft-daemon.get1 | fastsecrets.se-p256tag.get1 | 7.62 | 8.78 | -1.1891 | [-1.2251, -1.1184] | A faster | fnox faster by 1.19 ms (1.2x as fast) |
| fnox.soft-daemon.get1 | fastsecrets.se-tagv2.get1 | 7.62 | 8.81 | -1.1755 | [-1.2431, -1.0855] | A faster | fnox faster by 1.18 ms (1.2x as fast) |
| fnox.soft-daemon.get5 | fastsecrets.soft.get5 | 7.62 | 3.08 | 4.5526 | [4.4835, 4.6322] | B faster | fastsecrets faster by 4.55 ms (2.5x as fast) |
| fnox.soft-daemon.get5 | fastsecrets.se-tag.get5 | 7.62 | 8.82 | -1.2072 | [-1.2763, -1.1189] | A faster | fnox faster by 1.21 ms (1.2x as fast) |
| fnox.soft-daemon.get5 | fastsecrets.se-p256tag.get5 | 7.62 | 8.86 | -1.1772 | [-1.2677, -1.0836] | A faster | fnox faster by 1.18 ms (1.2x as fast) |
| fnox.soft-daemon.get5 | fastsecrets.se-tagv2.get5 | 7.62 | 8.86 | -1.2016 | [-1.2817, -1.1308] | A faster | fnox faster by 1.20 ms (1.2x as fast) |
| fnox.soft-daemon.get1big | fastsecrets.soft.get1big | 7.66 | 3.09 | 4.5444 | [4.4902, 4.6075] | B faster | fastsecrets faster by 4.54 ms (2.5x as fast) |
| fnox.soft-daemon.get1big | fastsecrets.se-tag.get1big | 7.66 | 8.82 | -1.1982 | [-1.255, -1.1295] | A faster | fnox faster by 1.20 ms (1.2x as fast) |
| fnox.soft-daemon.get1big | fastsecrets.se-p256tag.get1big | 7.66 | 8.81 | -1.1839 | [-1.227, -1.1159] | A faster | fnox faster by 1.18 ms (1.1x as fast) |
| fnox.soft-daemon.get1big | fastsecrets.se-tagv2.get1big | 7.66 | 8.84 | -1.1869 | [-1.233, -1.1357] | A faster | fnox faster by 1.19 ms (1.2x as fast) |
| fnox.soft-daemon.miss | fastsecrets.soft.miss | 6.17 | 2.91 | 3.282 | [3.2285, 3.3359] | B faster | fastsecrets faster by 3.28 ms (2.1x as fast) |
| fnox.soft-daemon.miss | fastsecrets.se-tag.miss | 6.17 | 2.91 | 3.2519 | [3.2051, 3.3245] | B faster | fastsecrets faster by 3.25 ms (2.1x as fast) |
| fnox.soft-daemon.miss | fastsecrets.se-p256tag.miss | 6.17 | 2.94 | 3.2538 | [3.1997, 3.3265] | B faster | fastsecrets faster by 3.25 ms (2.1x as fast) |
| fnox.soft-daemon.miss | fastsecrets.se-tagv2.miss | 6.17 | 2.93 | 3.2535 | [3.1975, 3.3092] | B faster | fastsecrets faster by 3.25 ms (2.1x as fast) |
| fnox.soft-daemon.run1 | fastsecrets.soft.run1 | 9.11 | 4.39 | 4.7518 | [4.7009, 4.809] | B faster | fastsecrets faster by 4.75 ms (2.1x as fast) |
| fnox.soft-daemon.run1 | fastsecrets.se-tag.run1 | 9.11 | 10.25 | -1.0749 | [-1.1378, -0.9869] | A faster | fnox faster by 1.07 ms (1.1x as fast) |
| fnox.soft-daemon.run1 | fastsecrets.soft-shcomp.run1 | 9.11 | 9.21 | -0.0353 | [-0.1241, 0.0346] | tied | too close to call |
| fnox.soft-daemon.run1 | fastsecrets.se-tag-shcomp.run1 | 9.11 | 15.0 | -5.8328 | [-5.934, -5.7541] | A faster | fnox faster by 5.83 ms (1.6x as fast) |
| fnox.soft-daemon.run1 | fastsecrets.se-p256tag.run1 | 9.11 | 10.32 | -1.1424 | [-1.2, -1.0756] | A faster | fnox faster by 1.14 ms (1.1x as fast) |
| fnox.soft-daemon.run1 | fastsecrets.se-tagv2.run1 | 9.11 | 10.28 | -1.1182 | [-1.1806, -1.0586] | A faster | fnox faster by 1.12 ms (1.1x as fast) |
| fnox.soft-daemon.run5 | fastsecrets.soft.run5 | 9.23 | 4.47 | 4.7737 | [4.7063, 4.8719] | B faster | fastsecrets faster by 4.77 ms (2.1x as fast) |
| fnox.soft-daemon.run5 | fastsecrets.se-tag.run5 | 9.23 | 10.32 | -1.1006 | [-1.1973, -0.9982] | A faster | fnox faster by 1.10 ms (1.1x as fast) |
| fnox.soft-daemon.run5 | fastsecrets.se-p256tag.run5 | 9.23 | 10.26 | -1.0803 | [-1.1746, -1.0022] | A faster | fnox faster by 1.08 ms (1.1x as fast) |
| fnox.soft-daemon.run5 | fastsecrets.se-tagv2.run5 | 9.23 | 10.32 | -1.0978 | [-1.1773, -0.9951] | A faster | fnox faster by 1.10 ms (1.1x as fast) |
| fnox.soft-daemon.run1-masked | fastsecrets.soft.run1-masked | 9.23 | 5.5 | 3.7073 | [3.6522, 3.7769] | B faster | fastsecrets faster by 3.71 ms (1.7x as fast) |
| fnox.soft-daemon.run1-masked | fastsecrets.se-tag.run1-masked | 9.23 | 11.42 | -2.1994 | [-2.2719, -2.1094] | A faster | fnox faster by 2.20 ms (1.2x as fast) |
| fnox.soft-daemon.run1-masked | fastsecrets.se-p256tag.run1-masked | 9.23 | 11.39 | -2.1796 | [-2.2417, -2.1068] | A faster | fnox faster by 2.18 ms (1.2x as fast) |
| fnox.soft-daemon.run1-masked | fastsecrets.se-tagv2.run1-masked | 9.23 | 11.36 | -2.1402 | [-2.2069, -2.0624] | A faster | fnox faster by 2.14 ms (1.2x as fast) |
| fnox.soft.get1.s500 | fastsecrets.soft.get1.s500 | 7.81 | 3.19 | 4.576 | [4.4965, 4.6594] | B faster | fastsecrets faster by 4.58 ms (2.4x as fast) |
| fnox.soft.get1.s5000 | fastsecrets.soft.get1.s5000 | 22.26 | 4.46 | 17.9127 | [17.705, 18.2385] | B faster | fastsecrets faster by 17.91 ms (5.0x as fast) |
| fnox.soft.get1.scope5 | fastsecrets.soft.get1.scope5 | 6.46 | 3.17 | 3.338 | [3.2964, 3.3853] | B faster | fastsecrets faster by 3.34 ms (2.0x as fast) |
| fnox.se-tag.get1 | fastsecrets.soft.get1 | 17.34 | 3.07 | 14.2927 | [14.1399, 14.569] | B faster | fastsecrets faster by 14.29 ms (5.7x as fast) |
| fnox.se-tag.get1 | fastsecrets.se-tag.get1 | 17.34 | 8.83 | 8.5546 | [8.4162, 8.8256] | B faster | fastsecrets faster by 8.55 ms (2.0x as fast) |
| fnox.se-tag.get1 | fastsecrets.pwkey.get1 | 17.34 | 331.39 | - | - | no paired comparison | no verdict; on medians alone fnox is lower (17.34 vs 331.39 ms) |
| fnox.se-tag.get1 | fastsecrets.se-p256tag.get1 | 17.34 | 8.78 | 8.5796 | [8.432, 8.8187] | B faster | fastsecrets faster by 8.58 ms (2.0x as fast) |
| fnox.se-tag.get1 | fastsecrets.se-tagv2.get1 | 17.34 | 8.81 | 8.558 | [8.4008, 8.7923] | B faster | fastsecrets faster by 8.56 ms (2.0x as fast) |
| fnox.se-tag.get5 | fastsecrets.soft.get5 | 59.61 | 3.08 | 56.6699 | [56.3668, 57.3472] | B faster | fastsecrets faster by 56.67 ms (19.3x as fast) |
| fnox.se-tag.get5 | fastsecrets.se-tag.get5 | 59.61 | 8.82 | 50.9399 | [50.632, 51.5432] | B faster | fastsecrets faster by 50.94 ms (6.8x as fast) |
| fnox.se-tag.get5 | fastsecrets.se-p256tag.get5 | 59.61 | 8.86 | 50.9476 | [50.6378, 51.5645] | B faster | fastsecrets faster by 50.95 ms (6.7x as fast) |
| fnox.se-tag.get5 | fastsecrets.se-tagv2.get5 | 59.61 | 8.86 | 50.9552 | [50.5641, 51.5377] | B faster | fastsecrets faster by 50.96 ms (6.7x as fast) |
| fnox.se-tag.get1big | fastsecrets.soft.get1big | 17.33 | 3.09 | 14.2724 | [14.1281, 14.4898] | B faster | fastsecrets faster by 14.27 ms (5.6x as fast) |
| fnox.se-tag.get1big | fastsecrets.se-tag.get1big | 17.33 | 8.82 | 8.5274 | [8.3649, 8.7369] | B faster | fastsecrets faster by 8.53 ms (2.0x as fast) |
| fnox.se-tag.get1big | fastsecrets.se-p256tag.get1big | 17.33 | 8.81 | 8.5328 | [8.401, 8.7126] | B faster | fastsecrets faster by 8.53 ms (2.0x as fast) |
| fnox.se-tag.get1big | fastsecrets.se-tagv2.get1big | 17.33 | 8.84 | 8.5171 | [8.3908, 8.739] | B faster | fastsecrets faster by 8.52 ms (2.0x as fast) |
| fnox.se-tag.miss | fastsecrets.soft.miss | 6.19 | 2.91 | 3.2718 | [3.2042, 3.3584] | B faster | fastsecrets faster by 3.27 ms (2.1x as fast) |
| fnox.se-tag.miss | fastsecrets.se-tag.miss | 6.19 | 2.91 | 3.2736 | [3.2111, 3.3585] | B faster | fastsecrets faster by 3.27 ms (2.1x as fast) |
| fnox.se-tag.miss | fastsecrets.se-p256tag.miss | 6.19 | 2.94 | 3.2387 | [3.1916, 3.3173] | B faster | fastsecrets faster by 3.24 ms (2.1x as fast) |
| fnox.se-tag.miss | fastsecrets.se-tagv2.miss | 6.19 | 2.93 | 3.2618 | [3.1951, 3.344] | B faster | fastsecrets faster by 3.26 ms (2.1x as fast) |
| fnox.se-tag.run1 | fastsecrets.soft.run1 | 18.94 | 4.39 | 14.5599 | [14.4428, 14.748] | B faster | fastsecrets faster by 14.56 ms (4.3x as fast) |
| fnox.se-tag.run1 | fastsecrets.se-tag.run1 | 18.94 | 10.25 | 8.742 | [8.6094, 8.9253] | B faster | fastsecrets faster by 8.74 ms (1.8x as fast) |
| fnox.se-tag.run1 | fastsecrets.soft-shcomp.run1 | 18.94 | 9.21 | 9.8323 | [9.676, 10.0708] | B faster | fastsecrets faster by 9.83 ms (2.1x as fast) |
| fnox.se-tag.run1 | fastsecrets.se-tag-shcomp.run1 | 18.94 | 15.0 | 4.0109 | [3.871, 4.1752] | B faster | fastsecrets faster by 4.01 ms (1.3x as fast) |
| fnox.se-tag.run1 | fastsecrets.se-p256tag.run1 | 18.94 | 10.32 | 8.6895 | [8.5611, 8.92] | B faster | fastsecrets faster by 8.69 ms (1.8x as fast) |
| fnox.se-tag.run1 | fastsecrets.se-tagv2.run1 | 18.94 | 10.28 | 8.698 | [8.5601, 8.9343] | B faster | fastsecrets faster by 8.70 ms (1.8x as fast) |
| fnox.se-tag.run5 | fastsecrets.soft.run5 | 61.26 | 4.47 | 56.9004 | [56.5571, 57.5807] | B faster | fastsecrets faster by 56.90 ms (13.7x as fast) |
| fnox.se-tag.run5 | fastsecrets.se-tag.run5 | 61.26 | 10.32 | 51.0649 | [50.646, 51.6752] | B faster | fastsecrets faster by 51.06 ms (5.9x as fast) |
| fnox.se-tag.run5 | fastsecrets.se-p256tag.run5 | 61.26 | 10.26 | 51.0354 | [50.6211, 51.677] | B faster | fastsecrets faster by 51.04 ms (6.0x as fast) |
| fnox.se-tag.run5 | fastsecrets.se-tagv2.run5 | 61.26 | 10.32 | 51.0485 | [50.68, 51.7025] | B faster | fastsecrets faster by 51.05 ms (5.9x as fast) |
| fnox.se-tag.run1-masked | fastsecrets.soft.run1-masked | 18.97 | 5.5 | 13.4873 | [13.3735, 13.6628] | B faster | fastsecrets faster by 13.49 ms (3.4x as fast) |
| fnox.se-tag.run1-masked | fastsecrets.se-tag.run1-masked | 18.97 | 11.42 | 7.6262 | [7.5135, 7.7792] | B faster | fastsecrets faster by 7.63 ms (1.7x as fast) |
| fnox.se-tag.run1-masked | fastsecrets.se-p256tag.run1-masked | 18.97 | 11.39 | 7.6264 | [7.5037, 7.7954] | B faster | fastsecrets faster by 7.63 ms (1.7x as fast) |
| fnox.se-tag.run1-masked | fastsecrets.se-tagv2.run1-masked | 18.97 | 11.36 | 7.6392 | [7.5316, 7.7977] | B faster | fastsecrets faster by 7.64 ms (1.7x as fast) |
| fnox.se-tag-daemon.get1 | fastsecrets.soft.get1 | 7.64 | 3.07 | 4.5269 | [4.4583, 4.6067] | B faster | fastsecrets faster by 4.53 ms (2.5x as fast) |
| fnox.se-tag-daemon.get1 | fastsecrets.se-tag.get1 | 7.64 | 8.83 | -1.225 | [-1.3017, -1.1445] | A faster | fnox faster by 1.23 ms (1.2x as fast) |
| fnox.se-tag-daemon.get1 | fastsecrets.pwkey.get1 | 7.64 | 331.39 | - | - | no paired comparison | no verdict; on medians alone fnox is lower (7.64 vs 331.39 ms) |
| fnox.se-tag-daemon.get1 | fastsecrets.se-p256tag.get1 | 7.64 | 8.78 | -1.2024 | [-1.2636, -1.1334] | A faster | fnox faster by 1.20 ms (1.1x as fast) |
| fnox.se-tag-daemon.get1 | fastsecrets.se-tagv2.get1 | 7.64 | 8.81 | -1.2216 | [-1.292, -1.1145] | A faster | fnox faster by 1.22 ms (1.2x as fast) |
| fnox.se-tag-daemon.get5 | fastsecrets.soft.get5 | 7.67 | 3.08 | 4.567 | [4.5048, 4.6534] | B faster | fastsecrets faster by 4.57 ms (2.5x as fast) |
| fnox.se-tag-daemon.get5 | fastsecrets.se-tag.get5 | 7.67 | 8.82 | -1.2113 | [-1.3043, -1.1108] | A faster | fnox faster by 1.21 ms (1.2x as fast) |
| fnox.se-tag-daemon.get5 | fastsecrets.se-p256tag.get5 | 7.67 | 8.86 | -1.1933 | [-1.2529, -1.1114] | A faster | fnox faster by 1.19 ms (1.2x as fast) |
| fnox.se-tag-daemon.get5 | fastsecrets.se-tagv2.get5 | 7.67 | 8.86 | -1.1839 | [-1.2453, -1.1224] | A faster | fnox faster by 1.18 ms (1.2x as fast) |
| fnox.se-tag-daemon.get1big | fastsecrets.soft.get1big | 7.67 | 3.09 | 4.5535 | [4.4843, 4.6262] | B faster | fastsecrets faster by 4.55 ms (2.5x as fast) |
| fnox.se-tag-daemon.get1big | fastsecrets.se-tag.get1big | 7.67 | 8.82 | -1.1676 | [-1.2302, -1.0807] | A faster | fnox faster by 1.17 ms (1.1x as fast) |
| fnox.se-tag-daemon.get1big | fastsecrets.se-p256tag.get1big | 7.67 | 8.81 | -1.1746 | [-1.2542, -1.0891] | A faster | fnox faster by 1.17 ms (1.1x as fast) |
| fnox.se-tag-daemon.get1big | fastsecrets.se-tagv2.get1big | 7.67 | 8.84 | -1.1915 | [-1.2378, -1.0942] | A faster | fnox faster by 1.19 ms (1.2x as fast) |
| fnox.se-tag-daemon.miss | fastsecrets.soft.miss | 6.2 | 2.91 | 3.2921 | [3.2223, 3.3929] | B faster | fastsecrets faster by 3.29 ms (2.1x as fast) |
| fnox.se-tag-daemon.miss | fastsecrets.se-tag.miss | 6.2 | 2.91 | 3.2687 | [3.2211, 3.3352] | B faster | fastsecrets faster by 3.27 ms (2.1x as fast) |
| fnox.se-tag-daemon.miss | fastsecrets.se-p256tag.miss | 6.2 | 2.94 | 3.2672 | [3.216, 3.3475] | B faster | fastsecrets faster by 3.27 ms (2.1x as fast) |
| fnox.se-tag-daemon.miss | fastsecrets.se-tagv2.miss | 6.2 | 2.93 | 3.2634 | [3.1854, 3.3638] | B faster | fastsecrets faster by 3.26 ms (2.1x as fast) |
| fnox.se-tag-daemon.run1 | fastsecrets.soft.run1 | 9.19 | 4.39 | 4.785 | [4.7152, 4.8589] | B faster | fastsecrets faster by 4.79 ms (2.1x as fast) |
| fnox.se-tag-daemon.run1 | fastsecrets.se-tag.run1 | 9.19 | 10.25 | -1.1109 | [-1.1949, -1.0218] | A faster | fnox faster by 1.11 ms (1.1x as fast) |
| fnox.se-tag-daemon.run1 | fastsecrets.soft-shcomp.run1 | 9.19 | 9.21 | -0.0353 | [-0.1214, 0.0385] | tied | too close to call |
| fnox.se-tag-daemon.run1 | fastsecrets.se-tag-shcomp.run1 | 9.19 | 15.0 | -5.8441 | [-5.9404, -5.7126] | A faster | fnox faster by 5.84 ms (1.6x as fast) |
| fnox.se-tag-daemon.run1 | fastsecrets.se-p256tag.run1 | 9.19 | 10.32 | -1.1397 | [-1.1903, -1.0709] | A faster | fnox faster by 1.14 ms (1.1x as fast) |
| fnox.se-tag-daemon.run1 | fastsecrets.se-tagv2.run1 | 9.19 | 10.28 | -1.0953 | [-1.1604, -1.0132] | A faster | fnox faster by 1.10 ms (1.1x as fast) |
| fnox.se-tag-daemon.run5 | fastsecrets.soft.run5 | 9.2 | 4.47 | 4.7201 | [4.6531, 4.811] | B faster | fastsecrets faster by 4.72 ms (2.1x as fast) |
| fnox.se-tag-daemon.run5 | fastsecrets.se-tag.run5 | 9.2 | 10.32 | -1.1072 | [-1.2027, -1.0116] | A faster | fnox faster by 1.11 ms (1.1x as fast) |
| fnox.se-tag-daemon.run5 | fastsecrets.se-p256tag.run5 | 9.2 | 10.26 | -1.1105 | [-1.2104, -1.0303] | A faster | fnox faster by 1.11 ms (1.1x as fast) |
| fnox.se-tag-daemon.run5 | fastsecrets.se-tagv2.run5 | 9.2 | 10.32 | -1.1186 | [-1.1897, -1.0274] | A faster | fnox faster by 1.12 ms (1.1x as fast) |
| fnox.se-tag-daemon.run1-masked | fastsecrets.soft.run1-masked | 9.18 | 5.5 | 3.6535 | [3.5925, 3.753] | B faster | fastsecrets faster by 3.65 ms (1.7x as fast) |
| fnox.se-tag-daemon.run1-masked | fastsecrets.se-tag.run1-masked | 9.18 | 11.42 | -2.2168 | [-2.2975, -2.1325] | A faster | fnox faster by 2.22 ms (1.2x as fast) |
| fnox.se-tag-daemon.run1-masked | fastsecrets.se-p256tag.run1-masked | 9.18 | 11.39 | -2.1808 | [-2.2561, -2.0876] | A faster | fnox faster by 2.18 ms (1.2x as fast) |
| fnox.se-tag-daemon.run1-masked | fastsecrets.se-tagv2.run1-masked | 9.18 | 11.36 | -2.1705 | [-2.2404, -2.0935] | A faster | fnox faster by 2.17 ms (1.2x as fast) |
| sops.soft.get1 | fastsecrets.soft.get1 | 12.3 | 3.07 | 9.1593 | [9.037, 9.3333] | B faster | fastsecrets faster by 9.16 ms (4.0x as fast) |
| sops.soft.get1 | fastsecrets.se-tag.get1 | 12.3 | 8.83 | 3.4247 | [3.3226, 3.5729] | B faster | fastsecrets faster by 3.42 ms (1.4x as fast) |
| sops.soft.get1 | fastsecrets.pwkey.get1 | 12.3 | 331.39 | - | - | no paired comparison | no verdict; on medians alone sops is lower (12.30 vs 331.39 ms) |
| sops.soft.get1 | fastsecrets.se-p256tag.get1 | 12.3 | 8.78 | 3.4097 | [3.2971, 3.568] | B faster | fastsecrets faster by 3.41 ms (1.4x as fast) |
| sops.soft.get1 | fastsecrets.se-tagv2.get1 | 12.3 | 8.81 | 3.4257 | [3.2703, 3.6086] | B faster | fastsecrets faster by 3.43 ms (1.4x as fast) |
| sops.soft.get1big | fastsecrets.soft.get1big | 12.2 | 3.09 | 9.1185 | [9.0126, 9.2457] | B faster | fastsecrets faster by 9.12 ms (4.0x as fast) |
| sops.soft.get1big | fastsecrets.se-tag.get1big | 12.2 | 8.82 | 3.3928 | [3.287, 3.5176] | B faster | fastsecrets faster by 3.39 ms (1.4x as fast) |
| sops.soft.get1big | fastsecrets.se-p256tag.get1big | 12.2 | 8.81 | 3.4055 | [3.2865, 3.5213] | B faster | fastsecrets faster by 3.41 ms (1.4x as fast) |
| sops.soft.get1big | fastsecrets.se-tagv2.get1big | 12.2 | 8.84 | 3.3762 | [3.2841, 3.5308] | B faster | fastsecrets faster by 3.38 ms (1.4x as fast) |
| sops.soft.run1 | fastsecrets.soft.run1 | 16.8 | 4.39 | 12.3232 | [12.178, 12.4975] | B faster | fastsecrets faster by 12.32 ms (3.8x as fast) |
| sops.soft.run1 | fastsecrets.se-tag.run1 | 16.8 | 10.25 | 6.4774 | [6.324, 6.7125] | B faster | fastsecrets faster by 6.48 ms (1.6x as fast) |
| sops.soft.run1 | fastsecrets.soft-shcomp.run1 | 16.8 | 9.21 | 7.6112 | [7.4688, 7.7593] | B faster | fastsecrets faster by 7.61 ms (1.8x as fast) |
| sops.soft.run1 | fastsecrets.se-tag-shcomp.run1 | 16.8 | 15.0 | 1.8035 | [1.6668, 1.9845] | B faster | fastsecrets faster by 1.80 ms (1.1x as fast) |
| sops.soft.run1 | fastsecrets.se-p256tag.run1 | 16.8 | 10.32 | 6.489 | [6.336, 6.6433] | B faster | fastsecrets faster by 6.49 ms (1.6x as fast) |
| sops.soft.run1 | fastsecrets.se-tagv2.run1 | 16.8 | 10.28 | 6.4596 | [6.33, 6.6062] | B faster | fastsecrets faster by 6.46 ms (1.6x as fast) |
| sops.soft.miss | fastsecrets.soft.miss | 12.18 | 2.91 | 9.3067 | [9.1741, 9.5043] | B faster | fastsecrets faster by 9.31 ms (4.2x as fast) |
| sops.soft.miss | fastsecrets.se-tag.miss | 12.18 | 2.91 | 9.3102 | [9.1514, 9.4809] | B faster | fastsecrets faster by 9.31 ms (4.2x as fast) |
| sops.soft.miss | fastsecrets.se-p256tag.miss | 12.18 | 2.94 | 9.2908 | [9.1812, 9.4619] | B faster | fastsecrets faster by 9.29 ms (4.1x as fast) |
| sops.soft.miss | fastsecrets.se-tagv2.miss | 12.18 | 2.93 | 9.2764 | [9.1493, 9.4573] | B faster | fastsecrets faster by 9.28 ms (4.2x as fast) |
| sops.se-tag.get1 | fastsecrets.soft.get1 | 24.61 | 3.07 | 21.5205 | [21.3642, 21.8008] | B faster | fastsecrets faster by 21.52 ms (8.0x as fast) |
| sops.se-tag.get1 | fastsecrets.se-tag.get1 | 24.61 | 8.83 | 15.7995 | [15.6151, 16.0669] | B faster | fastsecrets faster by 15.80 ms (2.8x as fast) |
| sops.se-tag.get1 | fastsecrets.pwkey.get1 | 24.61 | 331.39 | - | - | no paired comparison | no verdict; on medians alone sops is lower (24.61 vs 331.39 ms) |
| sops.se-tag.get1 | fastsecrets.se-p256tag.get1 | 24.61 | 8.78 | 15.8235 | [15.6414, 16.0633] | B faster | fastsecrets faster by 15.82 ms (2.8x as fast) |
| sops.se-tag.get1 | fastsecrets.se-tagv2.get1 | 24.61 | 8.81 | 15.8122 | [15.6319, 16.0856] | B faster | fastsecrets faster by 15.81 ms (2.8x as fast) |
| sops.se-tag.get1big | fastsecrets.soft.get1big | 24.53 | 3.09 | 21.5366 | [21.3974, 21.7644] | B faster | fastsecrets faster by 21.54 ms (7.9x as fast) |
| sops.se-tag.get1big | fastsecrets.se-tag.get1big | 24.53 | 8.82 | 15.762 | [15.6426, 16.0349] | B faster | fastsecrets faster by 15.76 ms (2.8x as fast) |
| sops.se-tag.get1big | fastsecrets.se-p256tag.get1big | 24.53 | 8.81 | 15.8037 | [15.6933, 16.056] | B faster | fastsecrets faster by 15.80 ms (2.8x as fast) |
| sops.se-tag.get1big | fastsecrets.se-tagv2.get1big | 24.53 | 8.84 | 15.7795 | [15.6281, 16.006] | B faster | fastsecrets faster by 15.78 ms (2.8x as fast) |
| sops.se-tag.run1 | fastsecrets.soft.run1 | 28.78 | 4.39 | 24.4156 | [24.2052, 24.712] | B faster | fastsecrets faster by 24.42 ms (6.6x as fast) |
| sops.se-tag.run1 | fastsecrets.se-tag.run1 | 28.78 | 10.25 | 18.5604 | [18.3619, 18.8684] | B faster | fastsecrets faster by 18.56 ms (2.8x as fast) |
| sops.se-tag.run1 | fastsecrets.soft-shcomp.run1 | 28.78 | 9.21 | 19.647 | [19.473, 19.9058] | B faster | fastsecrets faster by 19.65 ms (3.1x as fast) |
| sops.se-tag.run1 | fastsecrets.se-tag-shcomp.run1 | 28.78 | 15.0 | 13.8645 | [13.6908, 14.0895] | B faster | fastsecrets faster by 13.86 ms (1.9x as fast) |
| sops.se-tag.run1 | fastsecrets.se-p256tag.run1 | 28.78 | 10.32 | 18.5314 | [18.3685, 18.7883] | B faster | fastsecrets faster by 18.53 ms (2.8x as fast) |
| sops.se-tag.run1 | fastsecrets.se-tagv2.run1 | 28.78 | 10.28 | 18.5702 | [18.3517, 18.8238] | B faster | fastsecrets faster by 18.57 ms (2.8x as fast) |
| sops.se-tag.miss | fastsecrets.soft.miss | 24.64 | 2.91 | 21.7215 | [21.5451, 22.0015] | B faster | fastsecrets faster by 21.72 ms (8.5x as fast) |
| sops.se-tag.miss | fastsecrets.se-tag.miss | 24.64 | 2.91 | 21.7182 | [21.5205, 22.0008] | B faster | fastsecrets faster by 21.72 ms (8.5x as fast) |
| sops.se-tag.miss | fastsecrets.se-p256tag.miss | 24.64 | 2.94 | 21.6892 | [21.5259, 21.9484] | B faster | fastsecrets faster by 21.69 ms (8.4x as fast) |
| sops.se-tag.miss | fastsecrets.se-tagv2.miss | 24.64 | 2.93 | 21.6912 | [21.5288, 21.9467] | B faster | fastsecrets faster by 21.69 ms (8.4x as fast) |
| gopass.age-agent.get1 | fastsecrets.soft.get1 | 7.98 | 3.07 | 4.8794 | [4.7852, 4.9845] | B faster | fastsecrets faster by 4.88 ms (2.6x as fast) |
| gopass.age-agent.get1 | fastsecrets.se-tag.get1 | 7.98 | 8.83 | -0.8508 | [-0.9203, -0.7597] | A faster | gopass faster by 0.85 ms (1.1x as fast) |
| gopass.age-agent.get1 | fastsecrets.pwkey.get1 | 7.98 | 331.39 | - | - | no paired comparison | no verdict; on medians alone gopass is lower (7.98 vs 331.39 ms) |
| gopass.age-agent.get1 | fastsecrets.se-p256tag.get1 | 7.98 | 8.78 | -0.8268 | [-0.8972, -0.7255] | A faster | gopass faster by 0.83 ms (1.1x as fast) |
| gopass.age-agent.get1 | fastsecrets.se-tagv2.get1 | 7.98 | 8.81 | -0.8334 | [-0.9339, -0.7092] | A faster | gopass faster by 0.83 ms (1.1x as fast) |
| gopass.age-agent.get1big | fastsecrets.soft.get1big | 8.02 | 3.09 | 4.9603 | [4.9037, 5.0892] | B faster | fastsecrets faster by 4.96 ms (2.6x as fast) |
| gopass.age-agent.get1big | fastsecrets.se-tag.get1big | 8.02 | 8.82 | -0.7736 | [-0.8359, -0.6765] | A faster | gopass faster by 0.77 ms (1.1x as fast) |
| gopass.age-agent.get1big | fastsecrets.se-p256tag.get1big | 8.02 | 8.81 | -0.765 | [-0.8423, -0.6408] | A faster | gopass faster by 0.77 ms (1.1x as fast) |
| gopass.age-agent.get1big | fastsecrets.se-tagv2.get1big | 8.02 | 8.84 | -0.7714 | [-0.82, -0.6967] | A faster | gopass faster by 0.77 ms (1.1x as fast) |
| gopass.age-agent.get5 | fastsecrets.soft.get5 | 46.05 | 3.08 | 43.1054 | [42.6863, 43.907] | B faster | fastsecrets faster by 43.11 ms (14.9x as fast) |
| gopass.age-agent.get5 | fastsecrets.se-tag.get5 | 46.05 | 8.82 | 37.3904 | [36.9468, 38.1597] | B faster | fastsecrets faster by 37.39 ms (5.2x as fast) |
| gopass.age-agent.get5 | fastsecrets.se-p256tag.get5 | 46.05 | 8.86 | 37.4 | [36.9596, 38.2718] | B faster | fastsecrets faster by 37.40 ms (5.2x as fast) |
| gopass.age-agent.get5 | fastsecrets.se-tagv2.get5 | 46.05 | 8.86 | 37.3343 | [36.9886, 38.1083] | B faster | fastsecrets faster by 37.33 ms (5.2x as fast) |
| gopass.age-agent.run1 | fastsecrets.soft.run1 | 10.17 | 4.39 | 5.7876 | [5.7168, 5.9099] | B faster | fastsecrets faster by 5.79 ms (2.3x as fast) |
| gopass.age-agent.run1 | fastsecrets.se-tag.run1 | 10.17 | 10.25 | -0.0262 | [-0.0932, 0.105] | tied | too close to call |
| gopass.age-agent.run1 | fastsecrets.soft-shcomp.run1 | 10.17 | 9.21 | 1.0197 | [0.9372, 1.0892] | B faster | fastsecrets faster by 1.02 ms (1.1x as fast) |
| gopass.age-agent.run1 | fastsecrets.se-tag-shcomp.run1 | 10.17 | 15.0 | -4.7604 | [-4.83, -4.6694] | A faster | gopass faster by 4.76 ms (1.5x as fast) |
| gopass.age-agent.run1 | fastsecrets.se-p256tag.run1 | 10.17 | 10.32 | -0.0854 | [-0.138, 0.0068] | tied | too close to call |
| gopass.age-agent.run1 | fastsecrets.se-tagv2.run1 | 10.17 | 10.28 | -0.0698 | [-0.1525, 0.0115] | tied | too close to call |
| gopass.age-agent.miss | fastsecrets.soft.miss | 7.76 | 2.91 | 4.8643 | [4.775, 4.983] | B faster | fastsecrets faster by 4.86 ms (2.7x as fast) |
| gopass.age-agent.miss | fastsecrets.se-tag.miss | 7.76 | 2.91 | 4.846 | [4.7679, 4.9342] | B faster | fastsecrets faster by 4.85 ms (2.7x as fast) |
| gopass.age-agent.miss | fastsecrets.se-p256tag.miss | 7.76 | 2.94 | 4.8145 | [4.742, 4.9006] | B faster | fastsecrets faster by 4.81 ms (2.6x as fast) |
| gopass.age-agent.miss | fastsecrets.se-tagv2.miss | 7.76 | 2.93 | 4.825 | [4.7309, 4.9416] | B faster | fastsecrets faster by 4.83 ms (2.6x as fast) |
| gopass.age-noagent.get1 | fastsecrets.soft.get1 | 321.13 | 3.07 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (3.07 vs 321.13 ms) |
| gopass.age-noagent.get1 | fastsecrets.se-tag.get1 | 321.13 | 8.83 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (8.83 vs 321.13 ms) |
| gopass.age-noagent.get1 | fastsecrets.pwkey.get1 | 321.13 | 331.39 | -9.7928 | [-10.8762, -8.7961] | tied | too close to call |
| gopass.age-noagent.get1 | fastsecrets.se-p256tag.get1 | 321.13 | 8.78 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (8.78 vs 321.13 ms) |
| gopass.age-noagent.get1 | fastsecrets.se-tagv2.get1 | 321.13 | 8.81 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (8.81 vs 321.13 ms) |
| passage.soft.get1 | fastsecrets.soft.get1 | 27.93 | 3.07 | 24.8111 | [24.5718, 25.1492] | B faster | fastsecrets faster by 24.81 ms (9.1x as fast) |
| passage.soft.get1 | fastsecrets.se-tag.get1 | 27.93 | 8.83 | 19.0321 | [18.818, 19.3669] | B faster | fastsecrets faster by 19.03 ms (3.2x as fast) |
| passage.soft.get1 | fastsecrets.pwkey.get1 | 27.93 | 331.39 | - | - | no paired comparison | no verdict; on medians alone passage is lower (27.93 vs 331.39 ms) |
| passage.soft.get1 | fastsecrets.se-p256tag.get1 | 27.93 | 8.78 | 19.0565 | [18.8595, 19.407] | B faster | fastsecrets faster by 19.06 ms (3.2x as fast) |
| passage.soft.get1 | fastsecrets.se-tagv2.get1 | 27.93 | 8.81 | 19.0446 | [18.8146, 19.4413] | B faster | fastsecrets faster by 19.04 ms (3.2x as fast) |
| passage.soft.get5 | fastsecrets.soft.get5 | 144.7 | 3.08 | 141.7275 | [140.4303, 143.5865] | B faster | fastsecrets faster by 141.73 ms (46.9x as fast) |
| passage.soft.get5 | fastsecrets.se-tag.get5 | 144.7 | 8.82 | 135.9954 | [134.6149, 137.7873] | B faster | fastsecrets faster by 136.00 ms (16.4x as fast) |
| passage.soft.get5 | fastsecrets.se-p256tag.get5 | 144.7 | 8.86 | 135.9854 | [134.6567, 137.7194] | B faster | fastsecrets faster by 135.99 ms (16.3x as fast) |
| passage.soft.get5 | fastsecrets.se-tagv2.get5 | 144.7 | 8.86 | 135.9457 | [134.7247, 137.7247] | B faster | fastsecrets faster by 135.95 ms (16.3x as fast) |
| passage.soft.miss | fastsecrets.soft.miss | 16.6 | 2.91 | 13.7131 | [13.5631, 13.9222] | B faster | fastsecrets faster by 13.71 ms (5.7x as fast) |
| passage.soft.miss | fastsecrets.se-tag.miss | 16.6 | 2.91 | 13.6837 | [13.5092, 13.9304] | B faster | fastsecrets faster by 13.68 ms (5.7x as fast) |
| passage.soft.miss | fastsecrets.se-p256tag.miss | 16.6 | 2.94 | 13.66 | [13.4843, 13.9165] | B faster | fastsecrets faster by 13.66 ms (5.6x as fast) |
| passage.soft.miss | fastsecrets.se-tagv2.miss | 16.6 | 2.93 | 13.6842 | [13.5348, 13.8927] | B faster | fastsecrets faster by 13.68 ms (5.7x as fast) |
| pass.gpg.get1 | fastsecrets.soft.get1 | 39.77 | 3.07 | 36.7008 | [36.2622, 37.5433] | B faster | fastsecrets faster by 36.70 ms (13.0x as fast) |
| pass.gpg.get1 | fastsecrets.se-tag.get1 | 39.77 | 8.83 | 30.9178 | [30.4408, 31.7923] | B faster | fastsecrets faster by 30.92 ms (4.5x as fast) |
| pass.gpg.get1 | fastsecrets.pwkey.get1 | 39.77 | 331.39 | - | - | no paired comparison | no verdict; on medians alone pass is lower (39.77 vs 331.39 ms) |
| pass.gpg.get1 | fastsecrets.se-p256tag.get1 | 39.77 | 8.78 | 30.9915 | [30.4889, 31.7483] | B faster | fastsecrets faster by 30.99 ms (4.5x as fast) |
| pass.gpg.get1 | fastsecrets.se-tagv2.get1 | 39.77 | 8.81 | 30.9136 | [30.4514, 31.7955] | B faster | fastsecrets faster by 30.91 ms (4.5x as fast) |
| pass.gpg.get5 | fastsecrets.soft.get5 | 203.4 | 3.08 | 200.8922 | [198.8328, 206.0509] | B faster | fastsecrets faster by 200.89 ms (65.9x as fast) |
| pass.gpg.get5 | fastsecrets.se-tag.get5 | 203.4 | 8.82 | 195.083 | [193.0363, 200.3208] | B faster | fastsecrets faster by 195.08 ms (23.0x as fast) |
| pass.gpg.get5 | fastsecrets.se-p256tag.get5 | 203.4 | 8.86 | 195.1191 | [193.0647, 200.2037] | B faster | fastsecrets faster by 195.12 ms (23.0x as fast) |
| pass.gpg.get5 | fastsecrets.se-tagv2.get5 | 203.4 | 8.86 | 195.1015 | [192.9667, 200.3249] | B faster | fastsecrets faster by 195.10 ms (22.9x as fast) |
| dotenvx.file.get1 | fastsecrets.soft.get1 | 427.0 | 3.07 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (3.07 vs 427.00 ms) |
| dotenvx.file.get1 | fastsecrets.se-tag.get1 | 427.0 | 8.83 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (8.83 vs 427.00 ms) |
| dotenvx.file.get1 | fastsecrets.pwkey.get1 | 427.0 | 331.39 | 97.9888 | [95.419, 104.4193] | B faster | fastsecrets faster by 97.99 ms (1.3x as fast) |
| dotenvx.file.get1 | fastsecrets.se-p256tag.get1 | 427.0 | 8.78 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (8.78 vs 427.00 ms) |
| dotenvx.file.get1 | fastsecrets.se-tagv2.get1 | 427.0 | 8.81 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (8.81 vs 427.00 ms) |
| dotenvx.file.run1 | fastsecrets.soft.run1 | 127.66 | 4.39 | 123.5305 | [122.6533, 126.0237] | B faster | fastsecrets faster by 123.53 ms (29.1x as fast) |
| dotenvx.file.run1 | fastsecrets.se-tag.run1 | 127.66 | 10.25 | 117.735 | [116.848, 120.0407] | B faster | fastsecrets faster by 117.73 ms (12.5x as fast) |
| dotenvx.file.run1 | fastsecrets.soft-shcomp.run1 | 127.66 | 9.21 | 118.798 | [117.8829, 121.246] | B faster | fastsecrets faster by 118.80 ms (13.9x as fast) |
| dotenvx.file.run1 | fastsecrets.se-tag-shcomp.run1 | 127.66 | 15.0 | 113.0435 | [112.0846, 115.1651] | B faster | fastsecrets faster by 113.04 ms (8.5x as fast) |
| dotenvx.file.run1 | fastsecrets.se-p256tag.run1 | 127.66 | 10.32 | 117.7279 | [116.8089, 120.1068] | B faster | fastsecrets faster by 117.73 ms (12.4x as fast) |
| dotenvx.file.run1 | fastsecrets.se-tagv2.run1 | 127.66 | 10.28 | 117.6983 | [116.7903, 120.0005] | B faster | fastsecrets faster by 117.70 ms (12.4x as fast) |
| dotenvx.file.run1-masked | fastsecrets.soft.run1-masked | 128.32 | 5.5 | 122.8912 | [121.8322, 125.6703] | B faster | fastsecrets faster by 122.89 ms (23.3x as fast) |
| dotenvx.file.run1-masked | fastsecrets.se-tag.run1-masked | 128.32 | 11.42 | 116.94 | [115.8696, 119.5775] | B faster | fastsecrets faster by 116.94 ms (11.2x as fast) |
| dotenvx.file.run1-masked | fastsecrets.se-p256tag.run1-masked | 128.32 | 11.39 | 116.9526 | [115.9557, 119.6293] | B faster | fastsecrets faster by 116.95 ms (11.3x as fast) |
| dotenvx.file.run1-masked | fastsecrets.se-tagv2.run1-masked | 128.32 | 11.36 | 117.0397 | [116.0108, 119.6096] | B faster | fastsecrets faster by 117.04 ms (11.3x as fast) |
| dotenvx.npm-node.get1 | fastsecrets.soft.get1 | 497.51 | 3.07 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (3.07 vs 497.51 ms) |
| dotenvx.npm-node.get1 | fastsecrets.se-tag.get1 | 497.51 | 8.83 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (8.83 vs 497.51 ms) |
| dotenvx.npm-node.get1 | fastsecrets.pwkey.get1 | 497.51 | 331.39 | 169.1705 | [166.6306, 182.0412] | B faster | fastsecrets faster by 169.17 ms (1.5x as fast) |
| dotenvx.npm-node.get1 | fastsecrets.se-p256tag.get1 | 497.51 | 8.78 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (8.78 vs 497.51 ms) |
| dotenvx.npm-node.get1 | fastsecrets.se-tagv2.get1 | 497.51 | 8.81 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (8.81 vs 497.51 ms) |
| secretspec.sops.get1 | fastsecrets.soft.get1 | 17.53 | 3.07 | 14.4029 | [14.1286, 14.7602] | B faster | fastsecrets faster by 14.40 ms (5.7x as fast) |
| secretspec.sops.get1 | fastsecrets.se-tag.get1 | 17.53 | 8.83 | 8.6609 | [8.409, 8.9828] | B faster | fastsecrets faster by 8.66 ms (2.0x as fast) |
| secretspec.sops.get1 | fastsecrets.pwkey.get1 | 17.53 | 331.39 | - | - | no paired comparison | no verdict; on medians alone secretspec is lower (17.53 vs 331.39 ms) |
| secretspec.sops.get1 | fastsecrets.se-p256tag.get1 | 17.53 | 8.78 | 8.6757 | [8.371, 8.9866] | B faster | fastsecrets faster by 8.68 ms (2.0x as fast) |
| secretspec.sops.get1 | fastsecrets.se-tagv2.get1 | 17.53 | 8.81 | 8.6503 | [8.3852, 8.9633] | B faster | fastsecrets faster by 8.65 ms (2.0x as fast) |
| secretspec.sops.run1 | fastsecrets.soft.run1 | 19.08 | 4.39 | 14.6291 | [14.4177, 14.9675] | B faster | fastsecrets faster by 14.63 ms (4.4x as fast) |
| secretspec.sops.run1 | fastsecrets.se-tag.run1 | 19.08 | 10.25 | 8.8296 | [8.6005, 9.1203] | B faster | fastsecrets faster by 8.83 ms (1.9x as fast) |
| secretspec.sops.run1 | fastsecrets.soft-shcomp.run1 | 19.08 | 9.21 | 9.9317 | [9.7281, 10.214] | B faster | fastsecrets faster by 9.93 ms (2.1x as fast) |
| secretspec.sops.run1 | fastsecrets.se-tag-shcomp.run1 | 19.08 | 15.0 | 4.1614 | [3.9393, 4.4383] | B faster | fastsecrets faster by 4.16 ms (1.3x as fast) |
| secretspec.sops.run1 | fastsecrets.se-p256tag.run1 | 19.08 | 10.32 | 8.7906 | [8.5407, 9.0637] | B faster | fastsecrets faster by 8.79 ms (1.8x as fast) |
| secretspec.sops.run1 | fastsecrets.se-tagv2.run1 | 19.08 | 10.28 | 8.7939 | [8.5768, 9.1526] | B faster | fastsecrets faster by 8.79 ms (1.9x as fast) |
| secretspec.dotenv-plaintext.get1 | fastsecrets.soft.get1 | 4.84 | 3.07 | 1.7301 | [1.5523, 1.8331] | B faster | fastsecrets faster by 1.73 ms (1.6x as fast) |
| secretspec.dotenv-plaintext.get1 | fastsecrets.se-tag.get1 | 4.84 | 8.83 | -4.0427 | [-4.2094, -3.9349] | A faster | secretspec faster by 4.04 ms (1.8x as fast) |
| secretspec.dotenv-plaintext.get1 | fastsecrets.pwkey.get1 | 4.84 | 331.39 | - | - | no paired comparison | no verdict; on medians alone secretspec is lower (4.84 vs 331.39 ms) |
| secretspec.dotenv-plaintext.get1 | fastsecrets.se-p256tag.get1 | 4.84 | 8.78 | -4.0274 | [-4.2106, -3.9124] | A faster | secretspec faster by 4.03 ms (1.8x as fast) |
| secretspec.dotenv-plaintext.get1 | fastsecrets.se-tagv2.get1 | 4.84 | 8.81 | -4.0343 | [-4.1795, -3.91] | A faster | secretspec faster by 4.03 ms (1.8x as fast) |
| varlock.file.get1 | fastsecrets.soft.get1 | 21.29 | 3.07 | 18.1897 | [17.8544, 18.5968] | B faster | fastsecrets faster by 18.19 ms (6.9x as fast) |
| varlock.file.get1 | fastsecrets.se-tag.get1 | 21.29 | 8.83 | 12.4457 | [12.13, 12.8115] | B faster | fastsecrets faster by 12.45 ms (2.4x as fast) |
| varlock.file.get1 | fastsecrets.pwkey.get1 | 21.29 | 331.39 | - | - | no paired comparison | no verdict; on medians alone varlock is lower (21.29 vs 331.39 ms) |
| varlock.file.get1 | fastsecrets.se-p256tag.get1 | 21.29 | 8.78 | 12.4359 | [12.1292, 12.8979] | B faster | fastsecrets faster by 12.44 ms (2.4x as fast) |
| varlock.file.get1 | fastsecrets.se-tagv2.get1 | 21.29 | 8.81 | 12.4488 | [12.1527, 12.8541] | B faster | fastsecrets faster by 12.45 ms (2.4x as fast) |
| varlock.file.run1 | fastsecrets.soft.run1 | 24.32 | 4.39 | 19.8564 | [19.568, 20.1969] | B faster | fastsecrets faster by 19.86 ms (5.5x as fast) |
| varlock.file.run1 | fastsecrets.se-tag.run1 | 24.32 | 10.25 | 14.0558 | [13.7491, 14.4172] | B faster | fastsecrets faster by 14.06 ms (2.4x as fast) |
| varlock.file.run1 | fastsecrets.soft-shcomp.run1 | 24.32 | 9.21 | 15.1419 | [14.8357, 15.4658] | B faster | fastsecrets faster by 15.14 ms (2.6x as fast) |
| varlock.file.run1 | fastsecrets.se-tag-shcomp.run1 | 24.32 | 15.0 | 9.3353 | [9.0995, 9.7126] | B faster | fastsecrets faster by 9.34 ms (1.6x as fast) |
| varlock.file.run1 | fastsecrets.se-p256tag.run1 | 24.32 | 10.32 | 13.9583 | [13.6802, 14.3957] | B faster | fastsecrets faster by 13.96 ms (2.4x as fast) |
| varlock.file.run1 | fastsecrets.se-tagv2.run1 | 24.32 | 10.28 | 14.0274 | [13.7398, 14.3706] | B faster | fastsecrets faster by 14.03 ms (2.4x as fast) |
| varlock.file.run1-masked | fastsecrets.soft.run1-masked | 24.5 | 5.5 | 18.9737 | [18.6532, 19.3709] | B faster | fastsecrets faster by 18.97 ms (4.5x as fast) |
| varlock.file.run1-masked | fastsecrets.se-tag.run1-masked | 24.5 | 11.42 | 13.0718 | [12.7452, 13.4419] | B faster | fastsecrets faster by 13.07 ms (2.1x as fast) |
| varlock.file.run1-masked | fastsecrets.se-p256tag.run1-masked | 24.5 | 11.39 | 13.0813 | [12.8092, 13.4812] | B faster | fastsecrets faster by 13.08 ms (2.2x as fast) |
| varlock.file.run1-masked | fastsecrets.se-tagv2.run1-masked | 24.5 | 11.36 | 13.1164 | [12.7521, 13.4988] | B faster | fastsecrets faster by 13.12 ms (2.2x as fast) |
| psst.password.get1 | fastsecrets.soft.get1 | 16.46 | 3.07 | 13.2626 | [12.8985, 13.5384] | B faster | fastsecrets faster by 13.26 ms (5.4x as fast) |
| psst.password.get1 | fastsecrets.se-tag.get1 | 16.46 | 8.83 | 7.5074 | [7.1621, 7.7945] | B faster | fastsecrets faster by 7.51 ms (1.9x as fast) |
| psst.password.get1 | fastsecrets.pwkey.get1 | 16.46 | 331.39 | - | - | no paired comparison | no verdict; on medians alone psst is lower (16.46 vs 331.39 ms) |
| psst.password.get1 | fastsecrets.se-p256tag.get1 | 16.46 | 8.78 | 7.5025 | [7.1662, 7.8305] | B faster | fastsecrets faster by 7.50 ms (1.9x as fast) |
| psst.password.get1 | fastsecrets.se-tagv2.get1 | 16.46 | 8.81 | 7.5353 | [7.1813, 7.8287] | B faster | fastsecrets faster by 7.54 ms (1.9x as fast) |
| psst.password.run1 | fastsecrets.soft.run1 | 18.69 | 4.39 | 14.2169 | [13.8906, 14.476] | B faster | fastsecrets faster by 14.22 ms (4.3x as fast) |
| psst.password.run1 | fastsecrets.se-tag.run1 | 18.69 | 10.25 | 8.3578 | [7.992, 8.6977] | B faster | fastsecrets faster by 8.36 ms (1.8x as fast) |
| psst.password.run1 | fastsecrets.soft-shcomp.run1 | 18.69 | 9.21 | 9.4466 | [9.1208, 9.7172] | B faster | fastsecrets faster by 9.45 ms (2.0x as fast) |
| psst.password.run1 | fastsecrets.se-tag-shcomp.run1 | 18.69 | 15.0 | 3.6589 | [3.4286, 3.901] | B faster | fastsecrets faster by 3.66 ms (1.2x as fast) |
| psst.password.run1 | fastsecrets.se-p256tag.run1 | 18.69 | 10.32 | 8.314 | [7.9689, 8.5788] | B faster | fastsecrets faster by 8.31 ms (1.8x as fast) |
| psst.password.run1 | fastsecrets.se-tagv2.run1 | 18.69 | 10.28 | 8.3453 | [7.9912, 8.6089] | B faster | fastsecrets faster by 8.35 ms (1.8x as fast) |
| psst.password.run1-masked | fastsecrets.soft.run1-masked | 19.2 | 5.5 | 13.5374 | [13.1973, 13.8648] | B faster | fastsecrets faster by 13.54 ms (3.5x as fast) |
| psst.password.run1-masked | fastsecrets.se-tag.run1-masked | 19.2 | 11.42 | 7.6827 | [7.2962, 8.026] | B faster | fastsecrets faster by 7.68 ms (1.7x as fast) |
| psst.password.run1-masked | fastsecrets.se-p256tag.run1-masked | 19.2 | 11.39 | 7.6803 | [7.3149, 8.0471] | B faster | fastsecrets faster by 7.68 ms (1.7x as fast) |
| psst.password.run1-masked | fastsecrets.se-tagv2.run1-masked | 19.2 | 11.36 | 7.6937 | [7.3482, 7.9869] | B faster | fastsecrets faster by 7.69 ms (1.7x as fast) |
| vault.kv2-cli.get1 | fastsecrets.soft.get1 | 41.66 | 3.07 | 38.517 | [38.1792, 39.1331] | B faster | fastsecrets faster by 38.52 ms (13.6x as fast) |
| vault.kv2-cli.get1 | fastsecrets.se-tag.get1 | 41.66 | 8.83 | 32.7974 | [32.4506, 33.2991] | B faster | fastsecrets faster by 32.80 ms (4.7x as fast) |
| vault.kv2-cli.get1 | fastsecrets.pwkey.get1 | 41.66 | 331.39 | - | - | no paired comparison | no verdict; on medians alone vault is lower (41.66 vs 331.39 ms) |
| vault.kv2-cli.get1 | fastsecrets.se-p256tag.get1 | 41.66 | 8.78 | 32.8188 | [32.4355, 33.3836] | B faster | fastsecrets faster by 32.82 ms (4.7x as fast) |
| vault.kv2-cli.get1 | fastsecrets.se-tagv2.get1 | 41.66 | 8.81 | 32.7709 | [32.4212, 33.278] | B faster | fastsecrets faster by 32.77 ms (4.7x as fast) |
| vault.kv1-read.get1 | fastsecrets.soft.get1 | 41.44 | 3.07 | 38.3415 | [38.0375, 38.854] | B faster | fastsecrets faster by 38.34 ms (13.5x as fast) |
| vault.kv1-read.get1 | fastsecrets.se-tag.get1 | 41.44 | 8.83 | 32.6192 | [32.2544, 33.1468] | B faster | fastsecrets faster by 32.62 ms (4.7x as fast) |
| vault.kv1-read.get1 | fastsecrets.pwkey.get1 | 41.44 | 331.39 | - | - | no paired comparison | no verdict; on medians alone vault is lower (41.44 vs 331.39 ms) |
| vault.kv1-read.get1 | fastsecrets.se-p256tag.get1 | 41.44 | 8.78 | 32.5908 | [32.2786, 33.1997] | B faster | fastsecrets faster by 32.59 ms (4.7x as fast) |
| vault.kv1-read.get1 | fastsecrets.se-tagv2.get1 | 41.44 | 8.81 | 32.5865 | [32.2225, 33.1103] | B faster | fastsecrets faster by 32.59 ms (4.7x as fast) |
| vault.kv1-read.miss | fastsecrets.soft.miss | 41.35 | 2.91 | 38.4875 | [38.1671, 39.2839] | B faster | fastsecrets faster by 38.49 ms (14.2x as fast) |
| vault.kv1-read.miss | fastsecrets.se-tag.miss | 41.35 | 2.91 | 38.5345 | [38.1291, 39.2374] | B faster | fastsecrets faster by 38.53 ms (14.2x as fast) |
| vault.kv1-read.miss | fastsecrets.se-p256tag.miss | 41.35 | 2.94 | 38.5168 | [38.1737, 39.2009] | B faster | fastsecrets faster by 38.52 ms (14.1x as fast) |
| vault.kv1-read.miss | fastsecrets.se-tagv2.miss | 41.35 | 2.93 | 38.5141 | [38.1468, 39.2706] | B faster | fastsecrets faster by 38.51 ms (14.1x as fast) |
| openbao.kv2-cli.get1 | fastsecrets.soft.get1 | 66.03 | 3.07 | 63.138 | [62.7497, 64.3248] | B faster | fastsecrets faster by 63.14 ms (21.5x as fast) |
| openbao.kv2-cli.get1 | fastsecrets.se-tag.get1 | 66.03 | 8.83 | 57.4042 | [56.9604, 58.405] | B faster | fastsecrets faster by 57.40 ms (7.5x as fast) |
| openbao.kv2-cli.get1 | fastsecrets.pwkey.get1 | 66.03 | 331.39 | - | - | no paired comparison | no verdict; on medians alone openbao is lower (66.03 vs 331.39 ms) |
| openbao.kv2-cli.get1 | fastsecrets.se-p256tag.get1 | 66.03 | 8.78 | 57.4011 | [56.9912, 58.5842] | B faster | fastsecrets faster by 57.40 ms (7.5x as fast) |
| openbao.kv2-cli.get1 | fastsecrets.se-tagv2.get1 | 66.03 | 8.81 | 57.3793 | [56.9446, 58.5722] | B faster | fastsecrets faster by 57.38 ms (7.5x as fast) |
| openbao.kv1-read.get1 | fastsecrets.soft.get1 | 65.82 | 3.07 | 62.9011 | [62.486, 64.0812] | B faster | fastsecrets faster by 62.90 ms (21.5x as fast) |
| openbao.kv1-read.get1 | fastsecrets.se-tag.get1 | 65.82 | 8.83 | 57.1366 | [56.7541, 58.2883] | B faster | fastsecrets faster by 57.14 ms (7.5x as fast) |
| openbao.kv1-read.get1 | fastsecrets.pwkey.get1 | 65.82 | 331.39 | - | - | no paired comparison | no verdict; on medians alone openbao is lower (65.82 vs 331.39 ms) |
| openbao.kv1-read.get1 | fastsecrets.se-p256tag.get1 | 65.82 | 8.78 | 57.1465 | [56.7183, 58.3265] | B faster | fastsecrets faster by 57.15 ms (7.5x as fast) |
| openbao.kv1-read.get1 | fastsecrets.se-tagv2.get1 | 65.82 | 8.81 | 57.1823 | [56.7398, 58.4266] | B faster | fastsecrets faster by 57.18 ms (7.5x as fast) |
| openbao.kv1-read.miss | fastsecrets.soft.miss | 65.82 | 2.91 | 63.0341 | [62.5658, 64.201] | B faster | fastsecrets faster by 63.03 ms (22.6x as fast) |
| openbao.kv1-read.miss | fastsecrets.se-tag.miss | 65.82 | 2.91 | 62.9715 | [62.5871, 64.2006] | B faster | fastsecrets faster by 62.97 ms (22.6x as fast) |
| openbao.kv1-read.miss | fastsecrets.se-p256tag.miss | 65.82 | 2.94 | 62.9768 | [62.589, 64.2026] | B faster | fastsecrets faster by 62.98 ms (22.4x as fast) |
| openbao.kv1-read.miss | fastsecrets.se-tagv2.miss | 65.82 | 2.93 | 62.9948 | [62.562, 64.1358] | B faster | fastsecrets faster by 62.99 ms (22.4x as fast) |
| security.keychain-file.get1 | fastsecrets.soft.get1 | 6.32 | 3.07 | 3.2787 | [3.227, 3.3403] | B faster | fastsecrets faster by 3.28 ms (2.1x as fast) |
| security.keychain-file.get1 | fastsecrets.se-tag.get1 | 6.32 | 8.83 | -2.4793 | [-2.5693, -2.4172] | A faster | security faster by 2.48 ms (1.4x as fast) |
| security.keychain-file.get1 | fastsecrets.pwkey.get1 | 6.32 | 331.39 | - | - | no paired comparison | no verdict; on medians alone security is lower (6.32 vs 331.39 ms) |
| security.keychain-file.get1 | fastsecrets.se-p256tag.get1 | 6.32 | 8.78 | -2.4482 | [-2.4908, -2.4077] | A faster | security faster by 2.45 ms (1.4x as fast) |
| security.keychain-file.get1 | fastsecrets.se-tagv2.get1 | 6.32 | 8.81 | -2.4487 | [-2.4999, -2.3977] | A faster | security faster by 2.45 ms (1.4x as fast) |
| security.keychain-file.miss | fastsecrets.soft.miss | 7.79 | 2.91 | 4.8769 | [4.8012, 4.9822] | B faster | fastsecrets faster by 4.88 ms (2.7x as fast) |
| security.keychain-file.miss | fastsecrets.se-tag.miss | 7.79 | 2.91 | 4.8656 | [4.8109, 4.9634] | B faster | fastsecrets faster by 4.87 ms (2.7x as fast) |
| security.keychain-file.miss | fastsecrets.se-p256tag.miss | 7.79 | 2.94 | 4.8706 | [4.795, 4.982] | B faster | fastsecrets faster by 4.87 ms (2.6x as fast) |
| security.keychain-file.miss | fastsecrets.se-tagv2.miss | 7.79 | 2.93 | 4.8583 | [4.7878, 4.9835] | B faster | fastsecrets faster by 4.86 ms (2.7x as fast) |
| fnox.se-tagv2.get1 | fastsecrets.soft.get1 | 17.33 | 3.07 | 14.3236 | [14.1968, 14.5667] | B faster | fastsecrets faster by 14.32 ms (5.6x as fast) |
| fnox.se-tagv2.get1 | fastsecrets.se-tag.get1 | 17.33 | 8.83 | 8.5665 | [8.4419, 8.7724] | B faster | fastsecrets faster by 8.57 ms (2.0x as fast) |
| fnox.se-tagv2.get1 | fastsecrets.pwkey.get1 | 17.33 | 331.39 | - | - | no paired comparison | no verdict; on medians alone fnox is lower (17.33 vs 331.39 ms) |
| fnox.se-tagv2.get1 | fastsecrets.se-p256tag.get1 | 17.33 | 8.78 | 8.5609 | [8.4682, 8.7963] | B faster | fastsecrets faster by 8.56 ms (2.0x as fast) |
| fnox.se-tagv2.get1 | fastsecrets.se-tagv2.get1 | 17.33 | 8.81 | 8.5792 | [8.4333, 8.8344] | B faster | fastsecrets faster by 8.58 ms (2.0x as fast) |
| fnox.se-tagv2.get5 | fastsecrets.soft.get5 | 59.61 | 3.08 | 56.7841 | [56.3374, 57.5224] | B faster | fastsecrets faster by 56.78 ms (19.3x as fast) |
| fnox.se-tagv2.get5 | fastsecrets.se-tag.get5 | 59.61 | 8.82 | 51.025 | [50.5435, 51.8362] | B faster | fastsecrets faster by 51.02 ms (6.8x as fast) |
| fnox.se-tagv2.get5 | fastsecrets.se-p256tag.get5 | 59.61 | 8.86 | 51.0114 | [50.5236, 51.9073] | B faster | fastsecrets faster by 51.01 ms (6.7x as fast) |
| fnox.se-tagv2.get5 | fastsecrets.se-tagv2.get5 | 59.61 | 8.86 | 51.0037 | [50.5468, 51.8245] | B faster | fastsecrets faster by 51.00 ms (6.7x as fast) |
| fnox.se-tagv2.get1big | fastsecrets.soft.get1big | 17.31 | 3.09 | 14.2989 | [14.1909, 14.4479] | B faster | fastsecrets faster by 14.30 ms (5.6x as fast) |
| fnox.se-tagv2.get1big | fastsecrets.se-tag.get1big | 17.31 | 8.82 | 8.5556 | [8.409, 8.7829] | B faster | fastsecrets faster by 8.56 ms (2.0x as fast) |
| fnox.se-tagv2.get1big | fastsecrets.se-p256tag.get1big | 17.31 | 8.81 | 8.5768 | [8.4733, 8.7473] | B faster | fastsecrets faster by 8.58 ms (2.0x as fast) |
| fnox.se-tagv2.get1big | fastsecrets.se-tagv2.get1big | 17.31 | 8.84 | 8.5758 | [8.4498, 8.7563] | B faster | fastsecrets faster by 8.58 ms (2.0x as fast) |
| fnox.se-tagv2.miss | fastsecrets.soft.miss | 6.15 | 2.91 | 3.2842 | [3.2195, 3.3958] | B faster | fastsecrets faster by 3.28 ms (2.1x as fast) |
| fnox.se-tagv2.miss | fastsecrets.se-tag.miss | 6.15 | 2.91 | 3.2888 | [3.2235, 3.3658] | B faster | fastsecrets faster by 3.29 ms (2.1x as fast) |
| fnox.se-tagv2.miss | fastsecrets.se-p256tag.miss | 6.15 | 2.94 | 3.2785 | [3.2117, 3.359] | B faster | fastsecrets faster by 3.28 ms (2.1x as fast) |
| fnox.se-tagv2.miss | fastsecrets.se-tagv2.miss | 6.15 | 2.93 | 3.2927 | [3.2005, 3.3822] | B faster | fastsecrets faster by 3.29 ms (2.1x as fast) |
| fnox.se-tagv2.run1 | fastsecrets.soft.run1 | 19.03 | 4.39 | 14.6061 | [14.4559, 14.826] | B faster | fastsecrets faster by 14.61 ms (4.3x as fast) |
| fnox.se-tagv2.run1 | fastsecrets.se-tag.run1 | 19.03 | 10.25 | 8.7662 | [8.6053, 8.9696] | B faster | fastsecrets faster by 8.77 ms (1.9x as fast) |
| fnox.se-tagv2.run1 | fastsecrets.soft-shcomp.run1 | 19.03 | 9.21 | 9.8779 | [9.7348, 10.0633] | B faster | fastsecrets faster by 9.88 ms (2.1x as fast) |
| fnox.se-tagv2.run1 | fastsecrets.se-tag-shcomp.run1 | 19.03 | 15.0 | 4.1035 | [3.9943, 4.2419] | B faster | fastsecrets faster by 4.10 ms (1.3x as fast) |
| fnox.se-tagv2.run1 | fastsecrets.se-p256tag.run1 | 19.03 | 10.32 | 8.7648 | [8.5978, 8.9859] | B faster | fastsecrets faster by 8.76 ms (1.8x as fast) |
| fnox.se-tagv2.run1 | fastsecrets.se-tagv2.run1 | 19.03 | 10.28 | 8.7813 | [8.6297, 8.9747] | B faster | fastsecrets faster by 8.78 ms (1.9x as fast) |
| fnox.se-tagv2.run5 | fastsecrets.soft.run5 | 61.19 | 4.47 | 57.1374 | [56.6985, 57.9542] | B faster | fastsecrets faster by 57.14 ms (13.7x as fast) |
| fnox.se-tagv2.run5 | fastsecrets.se-tag.run5 | 61.19 | 10.32 | 51.23 | [50.8333, 52.0392] | B faster | fastsecrets faster by 51.23 ms (5.9x as fast) |
| fnox.se-tagv2.run5 | fastsecrets.se-p256tag.run5 | 61.19 | 10.26 | 51.2272 | [50.7496, 52.086] | B faster | fastsecrets faster by 51.23 ms (6.0x as fast) |
| fnox.se-tagv2.run5 | fastsecrets.se-tagv2.run5 | 61.19 | 10.32 | 51.2192 | [50.8175, 52.0962] | B faster | fastsecrets faster by 51.22 ms (5.9x as fast) |
| fnox.se-tagv2.run1-masked | fastsecrets.soft.run1-masked | 18.97 | 5.5 | 13.5403 | [13.4002, 13.756] | B faster | fastsecrets faster by 13.54 ms (3.4x as fast) |
| fnox.se-tagv2.run1-masked | fastsecrets.se-tag.run1-masked | 18.97 | 11.42 | 7.6542 | [7.5072, 7.8826] | B faster | fastsecrets faster by 7.65 ms (1.7x as fast) |
| fnox.se-tagv2.run1-masked | fastsecrets.se-p256tag.run1-masked | 18.97 | 11.39 | 7.7157 | [7.5546, 7.9417] | B faster | fastsecrets faster by 7.72 ms (1.7x as fast) |
| fnox.se-tagv2.run1-masked | fastsecrets.se-tagv2.run1-masked | 18.97 | 11.36 | 7.702 | [7.5444, 7.925] | B faster | fastsecrets faster by 7.70 ms (1.7x as fast) |
| sops.se-tagv2.get1 | fastsecrets.soft.get1 | 24.66 | 3.07 | 21.5363 | [21.3438, 21.7932] | B faster | fastsecrets faster by 21.54 ms (8.0x as fast) |
| sops.se-tagv2.get1 | fastsecrets.se-tag.get1 | 24.66 | 8.83 | 15.7799 | [15.6462, 16.0297] | B faster | fastsecrets faster by 15.78 ms (2.8x as fast) |
| sops.se-tagv2.get1 | fastsecrets.pwkey.get1 | 24.66 | 331.39 | - | - | no paired comparison | no verdict; on medians alone sops is lower (24.66 vs 331.39 ms) |
| sops.se-tagv2.get1 | fastsecrets.se-p256tag.get1 | 24.66 | 8.78 | 15.8029 | [15.6483, 15.9965] | B faster | fastsecrets faster by 15.80 ms (2.8x as fast) |
| sops.se-tagv2.get1 | fastsecrets.se-tagv2.get1 | 24.66 | 8.81 | 15.7828 | [15.6083, 16.0109] | B faster | fastsecrets faster by 15.78 ms (2.8x as fast) |
| sops.se-tagv2.get1big | fastsecrets.soft.get1big | 24.61 | 3.09 | 21.523 | [21.3855, 21.7125] | B faster | fastsecrets faster by 21.52 ms (8.0x as fast) |
| sops.se-tagv2.get1big | fastsecrets.se-tag.get1big | 24.61 | 8.82 | 15.8025 | [15.667, 15.9757] | B faster | fastsecrets faster by 15.80 ms (2.8x as fast) |
| sops.se-tagv2.get1big | fastsecrets.se-p256tag.get1big | 24.61 | 8.81 | 15.7798 | [15.6535, 15.9985] | B faster | fastsecrets faster by 15.78 ms (2.8x as fast) |
| sops.se-tagv2.get1big | fastsecrets.se-tagv2.get1big | 24.61 | 8.84 | 15.7798 | [15.6513, 15.9858] | B faster | fastsecrets faster by 15.78 ms (2.8x as fast) |
| sops.se-tagv2.run1 | fastsecrets.soft.run1 | 28.84 | 4.39 | 24.4022 | [24.2868, 24.5879] | B faster | fastsecrets faster by 24.40 ms (6.6x as fast) |
| sops.se-tagv2.run1 | fastsecrets.se-tag.run1 | 28.84 | 10.25 | 18.58 | [18.4238, 18.7958] | B faster | fastsecrets faster by 18.58 ms (2.8x as fast) |
| sops.se-tagv2.run1 | fastsecrets.soft-shcomp.run1 | 28.84 | 9.21 | 19.6854 | [19.5495, 19.8518] | B faster | fastsecrets faster by 19.69 ms (3.1x as fast) |
| sops.se-tagv2.run1 | fastsecrets.se-tag-shcomp.run1 | 28.84 | 15.0 | 13.8942 | [13.8009, 14.085] | B faster | fastsecrets faster by 13.89 ms (1.9x as fast) |
| sops.se-tagv2.run1 | fastsecrets.se-p256tag.run1 | 28.84 | 10.32 | 18.5485 | [18.4379, 18.6889] | B faster | fastsecrets faster by 18.55 ms (2.8x as fast) |
| sops.se-tagv2.run1 | fastsecrets.se-tagv2.run1 | 28.84 | 10.28 | 18.5404 | [18.4354, 18.7487] | B faster | fastsecrets faster by 18.54 ms (2.8x as fast) |
| sops.se-tagv2.miss | fastsecrets.soft.miss | 24.68 | 2.91 | 21.7645 | [21.6188, 22.0381] | B faster | fastsecrets faster by 21.76 ms (8.5x as fast) |
| sops.se-tagv2.miss | fastsecrets.se-tag.miss | 24.68 | 2.91 | 21.7391 | [21.6004, 21.9558] | B faster | fastsecrets faster by 21.74 ms (8.5x as fast) |
| sops.se-tagv2.miss | fastsecrets.se-p256tag.miss | 24.68 | 2.94 | 21.7238 | [21.55, 21.987] | B faster | fastsecrets faster by 21.72 ms (8.4x as fast) |
| sops.se-tagv2.miss | fastsecrets.se-tagv2.miss | 24.68 | 2.93 | 21.7393 | [21.5514, 21.9646] | B faster | fastsecrets faster by 21.74 ms (8.4x as fast) |
| bypass.session.get1 | fastsecrets.soft.get1 | 24.06 | 3.07 | 21.1458 | [20.693, 21.786] | B faster | fastsecrets faster by 21.15 ms (7.8x as fast) |
| bypass.session.get1 | fastsecrets.se-tag.get1 | 24.06 | 8.83 | 15.4275 | [15.0122, 15.981] | B faster | fastsecrets faster by 15.43 ms (2.7x as fast) |
| bypass.session.get1 | fastsecrets.pwkey.get1 | 24.06 | 331.39 | - | - | no paired comparison | no verdict; on medians alone bypass is lower (24.06 vs 331.39 ms) |
| bypass.session.get1 | fastsecrets.se-p256tag.get1 | 24.06 | 8.78 | 15.3966 | [15.0059, 16.023] | B faster | fastsecrets faster by 15.40 ms (2.7x as fast) |
| bypass.session.get1 | fastsecrets.se-tagv2.get1 | 24.06 | 8.81 | 15.3762 | [14.9112, 15.9906] | B faster | fastsecrets faster by 15.38 ms (2.7x as fast) |
| bypass.session.get5 | fastsecrets.soft.get5 | 24.18 | 3.08 | 21.1882 | [20.862, 21.6837] | B faster | fastsecrets faster by 21.19 ms (7.8x as fast) |
| bypass.session.get5 | fastsecrets.se-tag.get5 | 24.18 | 8.82 | 15.4157 | [15.0466, 15.8774] | B faster | fastsecrets faster by 15.42 ms (2.7x as fast) |
| bypass.session.get5 | fastsecrets.se-p256tag.get5 | 24.18 | 8.86 | 15.4326 | [15.1128, 15.9232] | B faster | fastsecrets faster by 15.43 ms (2.7x as fast) |
| bypass.session.get5 | fastsecrets.se-tagv2.get5 | 24.18 | 8.86 | 15.375 | [15.1113, 15.8962] | B faster | fastsecrets faster by 15.38 ms (2.7x as fast) |
| bypass.session.get1big | fastsecrets.soft.get1big | 24.08 | 3.09 | 21.1164 | [20.8608, 21.5613] | B faster | fastsecrets faster by 21.12 ms (7.8x as fast) |
| bypass.session.get1big | fastsecrets.se-tag.get1big | 24.08 | 8.82 | 15.3635 | [15.0493, 15.8579] | B faster | fastsecrets faster by 15.36 ms (2.7x as fast) |
| bypass.session.get1big | fastsecrets.se-p256tag.get1big | 24.08 | 8.81 | 15.3811 | [15.1003, 15.8417] | B faster | fastsecrets faster by 15.38 ms (2.7x as fast) |
| bypass.session.get1big | fastsecrets.se-tagv2.get1big | 24.08 | 8.84 | 15.4045 | [15.0499, 15.9038] | B faster | fastsecrets faster by 15.40 ms (2.7x as fast) |
| bypass.session.run1 | fastsecrets.soft.run1 | 24.62 | 4.39 | 20.2995 | [19.9004, 20.9436] | B faster | fastsecrets faster by 20.30 ms (5.6x as fast) |
| bypass.session.run1 | fastsecrets.se-tag.run1 | 24.62 | 10.25 | 14.5198 | [14.1206, 15.053] | B faster | fastsecrets faster by 14.52 ms (2.4x as fast) |
| bypass.session.run1 | fastsecrets.soft-shcomp.run1 | 24.62 | 9.21 | 15.5626 | [15.2139, 16.0895] | B faster | fastsecrets faster by 15.56 ms (2.7x as fast) |
| bypass.session.run1 | fastsecrets.se-tag-shcomp.run1 | 24.62 | 15.0 | 9.7842 | [9.4009, 10.2476] | B faster | fastsecrets faster by 9.78 ms (1.6x as fast) |
| bypass.session.run1 | fastsecrets.se-p256tag.run1 | 24.62 | 10.32 | 14.4253 | [14.0776, 15.0285] | B faster | fastsecrets faster by 14.43 ms (2.4x as fast) |
| bypass.session.run1 | fastsecrets.se-tagv2.run1 | 24.62 | 10.28 | 14.3941 | [14.0815, 15.0523] | B faster | fastsecrets faster by 14.39 ms (2.4x as fast) |
| bypass.session.run5 | fastsecrets.soft.run5 | 24.77 | 4.47 | 20.4114 | [20.1651, 20.771] | B faster | fastsecrets faster by 20.41 ms (5.5x as fast) |
| bypass.session.run5 | fastsecrets.se-tag.run5 | 24.77 | 10.32 | 14.5378 | [14.3035, 14.9209] | B faster | fastsecrets faster by 14.54 ms (2.4x as fast) |
| bypass.session.run5 | fastsecrets.se-p256tag.run5 | 24.77 | 10.26 | 14.5534 | [14.2983, 14.9642] | B faster | fastsecrets faster by 14.55 ms (2.4x as fast) |
| bypass.session.run5 | fastsecrets.se-tagv2.run5 | 24.77 | 10.32 | 14.5494 | [14.2922, 14.9265] | B faster | fastsecrets faster by 14.55 ms (2.4x as fast) |
| mise.sops-file.get1 | fastsecrets.soft.get1 | 9.91 | 3.07 | 6.8799 | [6.6751, 7.0521] | B faster | fastsecrets faster by 6.88 ms (3.2x as fast) |
| mise.sops-file.get1 | fastsecrets.se-tag.get1 | 9.91 | 8.83 | 1.1288 | [0.9507, 1.3058] | B faster | fastsecrets faster by 1.13 ms (1.1x as fast) |
| mise.sops-file.get1 | fastsecrets.pwkey.get1 | 9.91 | 331.39 | - | - | no paired comparison | no verdict; on medians alone mise is lower (9.91 vs 331.39 ms) |
| mise.sops-file.get1 | fastsecrets.se-p256tag.get1 | 9.91 | 8.78 | 1.1479 | [0.9316, 1.3614] | B faster | fastsecrets faster by 1.15 ms (1.1x as fast) |
| mise.sops-file.get1 | fastsecrets.se-tagv2.get1 | 9.91 | 8.81 | 1.1298 | [0.9059, 1.317] | B faster | fastsecrets faster by 1.13 ms (1.1x as fast) |
| mise.sops-file.get1big | fastsecrets.soft.get1big | 9.89 | 3.09 | 6.8045 | [6.64, 6.9977] | B faster | fastsecrets faster by 6.80 ms (3.2x as fast) |
| mise.sops-file.get1big | fastsecrets.se-tag.get1big | 9.89 | 8.82 | 1.0777 | [0.891, 1.3003] | B faster | fastsecrets faster by 1.08 ms (1.1x as fast) |
| mise.sops-file.get1big | fastsecrets.se-p256tag.get1big | 9.89 | 8.81 | 1.0882 | [0.8962, 1.2709] | B faster | fastsecrets faster by 1.09 ms (1.1x as fast) |
| mise.sops-file.get1big | fastsecrets.se-tagv2.get1big | 9.89 | 8.84 | 1.0787 | [0.8851, 1.2581] | B faster | fastsecrets faster by 1.08 ms (1.1x as fast) |
| mise.sops-file.wrongkey | fastsecrets.soft.wrongkey | 8.27 | 2.91 | 5.3908 | [5.1796, 5.6113] | B faster | fastsecrets faster by 5.39 ms (2.8x as fast) |
| mise.sops-file.wrongkey | fastsecrets.se-tag.wrongkey | 8.27 | 2.91 | 5.3799 | [5.1834, 5.5812] | B faster | fastsecrets faster by 5.38 ms (2.8x as fast) |
| mise.sops-file.run1 | fastsecrets.soft.run1 | 10.01 | 4.39 | 5.6614 | [5.4968, 5.8677] | B faster | fastsecrets faster by 5.66 ms (2.3x as fast) |
| mise.sops-file.run1 | fastsecrets.se-tag.run1 | 10.01 | 10.25 | -0.1716 | [-0.3446, 0.0207] | tied | too close to call |
| mise.sops-file.run1 | fastsecrets.soft-shcomp.run1 | 10.01 | 9.21 | 0.9143 | [0.7712, 1.0721] | B faster | fastsecrets faster by 0.91 ms (1.1x as fast) |
| mise.sops-file.run1 | fastsecrets.se-tag-shcomp.run1 | 10.01 | 15.0 | -4.8891 | [-5.0363, -4.6812] | A faster | mise faster by 4.89 ms (1.5x as fast) |
| mise.sops-file.run1 | fastsecrets.se-p256tag.run1 | 10.01 | 10.32 | -0.2079 | [-0.3856, -0.0038] | tied | too close to call |
| mise.sops-file.run1 | fastsecrets.se-tagv2.run1 | 10.01 | 10.28 | -0.182 | [-0.3642, -0.0007] | tied | too close to call |
| mise.sops-file.run5 | fastsecrets.soft.run5 | 10.07 | 4.47 | 5.6556 | [5.4525, 5.8295] | B faster | fastsecrets faster by 5.66 ms (2.3x as fast) |
| mise.sops-file.run5 | fastsecrets.se-tag.run5 | 10.07 | 10.32 | -0.2037 | [-0.4247, 0.019] | tied | too close to call |
| mise.sops-file.run5 | fastsecrets.se-p256tag.run5 | 10.07 | 10.26 | -0.195 | [-0.4128, 0.0388] | tied | too close to call |
| mise.sops-file.run5 | fastsecrets.se-tagv2.run5 | 10.07 | 10.32 | -0.1837 | [-0.3841, 0.0136] | tied | too close to call |
| dopbase.runner-token.run1 | fastsecrets.soft.run1 | 16.14 | 4.39 | 11.6254 | [10.9134, 11.8901] | B faster | fastsecrets faster by 11.63 ms (3.7x as fast) |
| dopbase.runner-token.run1 | fastsecrets.se-tag.run1 | 16.14 | 10.25 | 5.7734 | [5.111, 6.0518] | B faster | fastsecrets faster by 5.77 ms (1.6x as fast) |
| dopbase.runner-token.run1 | fastsecrets.soft-shcomp.run1 | 16.14 | 9.21 | 6.7981 | [6.1358, 7.1236] | B faster | fastsecrets faster by 6.80 ms (1.8x as fast) |
| dopbase.runner-token.run1 | fastsecrets.se-tag-shcomp.run1 | 16.14 | 15.0 | 1.0504 | [0.2496, 1.3679] | B faster | fastsecrets faster by 1.05 ms (1.1x as fast) |
| dopbase.runner-token.run1 | fastsecrets.se-p256tag.run1 | 16.14 | 10.32 | 5.7775 | [5.1217, 6.083] | B faster | fastsecrets faster by 5.78 ms (1.6x as fast) |
| dopbase.runner-token.run1 | fastsecrets.se-tagv2.run1 | 16.14 | 10.28 | 5.7199 | [5.0055, 6.0448] | B faster | fastsecrets faster by 5.72 ms (1.6x as fast) |
| dopbase.runner-token.run5 | fastsecrets.soft.run5 | 16.21 | 4.47 | 11.6317 | [10.8609, 11.9838] | B faster | fastsecrets faster by 11.63 ms (3.6x as fast) |
| dopbase.runner-token.run5 | fastsecrets.se-tag.run5 | 16.21 | 10.32 | 5.7493 | [5.1063, 6.0721] | B faster | fastsecrets faster by 5.75 ms (1.6x as fast) |
| dopbase.runner-token.run5 | fastsecrets.se-p256tag.run5 | 16.21 | 10.26 | 5.7115 | [5.0785, 6.0451] | B faster | fastsecrets faster by 5.71 ms (1.6x as fast) |
| dopbase.runner-token.run5 | fastsecrets.se-tagv2.run5 | 16.21 | 10.32 | 5.7302 | [5.0243, 6.0793] | B faster | fastsecrets faster by 5.73 ms (1.6x as fast) |
| dopbase.runner-token.wrongkey | fastsecrets.soft.wrongkey | 4.96 | 2.91 | 2.1015 | [2.0552, 2.1518] | B faster | fastsecrets faster by 2.10 ms (1.7x as fast) |
| dopbase.runner-token.wrongkey | fastsecrets.se-tag.wrongkey | 4.96 | 2.91 | 2.1031 | [2.0485, 2.1676] | B faster | fastsecrets faster by 2.10 ms (1.7x as fast) |
| dopbase.runner-token.miss | fastsecrets.soft.miss | 14.71 | 2.91 | 11.5976 | [10.9819, 11.889] | B faster | fastsecrets faster by 11.60 ms (5.0x as fast) |
| dopbase.runner-token.miss | fastsecrets.se-tag.miss | 14.71 | 2.91 | 11.5854 | [10.8643, 11.9438] | B faster | fastsecrets faster by 11.59 ms (5.1x as fast) |
| dopbase.runner-token.miss | fastsecrets.se-p256tag.miss | 14.71 | 2.94 | 11.5816 | [10.8694, 11.9271] | B faster | fastsecrets faster by 11.58 ms (5.0x as fast) |
| dopbase.runner-token.miss | fastsecrets.se-tagv2.miss | 14.71 | 2.93 | 11.5913 | [10.9143, 11.8688] | B faster | fastsecrets faster by 11.59 ms (5.0x as fast) |
| kyvault.file.get1 | fastsecrets.soft.get1 | 9.86 | 3.07 | 6.755 | [6.5982, 6.9068] | B faster | fastsecrets faster by 6.75 ms (3.2x as fast) |
| kyvault.file.get1 | fastsecrets.se-tag.get1 | 9.86 | 8.83 | 1.0086 | [0.8685, 1.1627] | B faster | fastsecrets faster by 1.01 ms (1.1x as fast) |
| kyvault.file.get1 | fastsecrets.pwkey.get1 | 9.86 | 331.39 | - | - | no paired comparison | no verdict; on medians alone kyvault is lower (9.86 vs 331.39 ms) |
| kyvault.file.get1 | fastsecrets.se-p256tag.get1 | 9.86 | 8.78 | 0.9758 | [0.8492, 1.1769] | B faster | fastsecrets faster by 0.98 ms (1.1x as fast) |
| kyvault.file.get1 | fastsecrets.se-tagv2.get1 | 9.86 | 8.81 | 1.007 | [0.8541, 1.1987] | B faster | fastsecrets faster by 1.01 ms (1.1x as fast) |
| kyvault.file.get1big | fastsecrets.soft.get1big | 9.94 | 3.09 | 6.8418 | [6.738, 7.004] | B faster | fastsecrets faster by 6.84 ms (3.2x as fast) |
| kyvault.file.get1big | fastsecrets.se-tag.get1big | 9.94 | 8.82 | 1.087 | [0.965, 1.291] | B faster | fastsecrets faster by 1.09 ms (1.1x as fast) |
| kyvault.file.get1big | fastsecrets.se-p256tag.get1big | 9.94 | 8.81 | 1.0985 | [0.9745, 1.2655] | B faster | fastsecrets faster by 1.10 ms (1.1x as fast) |
| kyvault.file.get1big | fastsecrets.se-tagv2.get1big | 9.94 | 8.84 | 1.0888 | [1.01, 1.2371] | B faster | fastsecrets faster by 1.09 ms (1.1x as fast) |
| kyvault.file.miss | fastsecrets.soft.miss | 9.77 | 2.91 | 6.8624 | [6.728, 7.1003] | B faster | fastsecrets faster by 6.86 ms (3.4x as fast) |
| kyvault.file.miss | fastsecrets.se-tag.miss | 9.77 | 2.91 | 6.8482 | [6.7124, 7.0415] | B faster | fastsecrets faster by 6.85 ms (3.4x as fast) |
| kyvault.file.miss | fastsecrets.se-p256tag.miss | 9.77 | 2.94 | 6.8154 | [6.6953, 7.05] | B faster | fastsecrets faster by 6.82 ms (3.3x as fast) |
| kyvault.file.miss | fastsecrets.se-tagv2.miss | 9.77 | 2.93 | 6.8372 | [6.6556, 7.0691] | B faster | fastsecrets faster by 6.84 ms (3.3x as fast) |
| kyvault.file.wrongkey | fastsecrets.soft.wrongkey | 9.61 | 2.91 | 6.7125 | [6.6254, 6.8549] | B faster | fastsecrets faster by 6.71 ms (3.3x as fast) |
| kyvault.file.wrongkey | fastsecrets.se-tag.wrongkey | 9.61 | 2.91 | 6.6949 | [6.5871, 6.87] | B faster | fastsecrets faster by 6.69 ms (3.3x as fast) |
| kyvault.file.run1 | fastsecrets.soft.run1 | 11.19 | 4.39 | 6.8551 | [6.7367, 7.0117] | B faster | fastsecrets faster by 6.86 ms (2.6x as fast) |
| kyvault.file.run1 | fastsecrets.se-tag.run1 | 11.19 | 10.25 | 0.9994 | [0.8865, 1.1827] | B faster | fastsecrets faster by 1.00 ms (1.1x as fast) |
| kyvault.file.run1 | fastsecrets.soft-shcomp.run1 | 11.19 | 9.21 | 2.083 | [1.9935, 2.2244] | B faster | fastsecrets faster by 2.08 ms (1.2x as fast) |
| kyvault.file.run1 | fastsecrets.se-tag-shcomp.run1 | 11.19 | 15.0 | -3.7084 | [-3.8174, -3.5755] | A faster | kyvault faster by 3.71 ms (1.3x as fast) |
| kyvault.file.run1 | fastsecrets.se-p256tag.run1 | 11.19 | 10.32 | 0.9779 | [0.8951, 1.123] | B faster | fastsecrets faster by 0.98 ms (1.1x as fast) |
| kyvault.file.run1 | fastsecrets.se-tagv2.run1 | 11.19 | 10.28 | 0.9805 | [0.8802, 1.1453] | B faster | fastsecrets faster by 0.98 ms (1.1x as fast) |
| kyvault.file.run5 | fastsecrets.soft.run5 | 11.71 | 4.47 | 7.2571 | [7.1274, 7.3827] | B faster | fastsecrets faster by 7.26 ms (2.6x as fast) |
| kyvault.file.run5 | fastsecrets.se-tag.run5 | 11.71 | 10.32 | 1.4012 | [1.2542, 1.6065] | B faster | fastsecrets faster by 1.40 ms (1.1x as fast) |
| kyvault.file.run5 | fastsecrets.se-p256tag.run5 | 11.71 | 10.26 | 1.4045 | [1.2629, 1.5623] | B faster | fastsecrets faster by 1.40 ms (1.1x as fast) |
| kyvault.file.run5 | fastsecrets.se-tagv2.run5 | 11.71 | 10.32 | 1.3999 | [1.2719, 1.5823] | B faster | fastsecrets faster by 1.40 ms (1.1x as fast) |
| envchain.sandbox-keychain.get1 | fastsecrets.soft.get1 | 42.91 | 3.07 | 39.748 | [39.2355, 40.0937] | B faster | fastsecrets faster by 39.75 ms (14.0x as fast) |
| envchain.sandbox-keychain.get1 | fastsecrets.se-tag.get1 | 42.91 | 8.83 | 33.9434 | [33.4243, 34.2673] | B faster | fastsecrets faster by 33.94 ms (4.9x as fast) |
| envchain.sandbox-keychain.get1 | fastsecrets.pwkey.get1 | 42.91 | 331.39 | - | - | no paired comparison | no verdict; on medians alone envchain is lower (42.91 vs 331.39 ms) |
| envchain.sandbox-keychain.get1 | fastsecrets.se-p256tag.get1 | 42.91 | 8.78 | 33.9375 | [33.4886, 34.3028] | B faster | fastsecrets faster by 33.94 ms (4.9x as fast) |
| envchain.sandbox-keychain.get1 | fastsecrets.se-tagv2.get1 | 42.91 | 8.81 | 33.9445 | [33.4819, 34.3345] | B faster | fastsecrets faster by 33.94 ms (4.9x as fast) |
| envchain.sandbox-keychain.get1big | fastsecrets.soft.get1big | 42.81 | 3.09 | 39.7132 | [39.0016, 40.0988] | B faster | fastsecrets faster by 39.71 ms (13.9x as fast) |
| envchain.sandbox-keychain.get1big | fastsecrets.se-tag.get1big | 42.81 | 8.82 | 33.9094 | [33.3535, 34.361] | B faster | fastsecrets faster by 33.91 ms (4.9x as fast) |
| envchain.sandbox-keychain.get1big | fastsecrets.se-p256tag.get1big | 42.81 | 8.81 | 33.9688 | [33.2875, 34.367] | B faster | fastsecrets faster by 33.97 ms (4.9x as fast) |
| envchain.sandbox-keychain.get1big | fastsecrets.se-tagv2.get1big | 42.81 | 8.84 | 33.9136 | [33.3236, 34.4491] | B faster | fastsecrets faster by 33.91 ms (4.8x as fast) |
| envchain.sandbox-keychain.run1 | fastsecrets.soft.run1 | 10.4 | 4.39 | 5.9683 | [5.7625, 6.163] | B faster | fastsecrets faster by 5.97 ms (2.4x as fast) |
| envchain.sandbox-keychain.run1 | fastsecrets.se-tag.run1 | 10.4 | 10.25 | 0.1354 | [-0.0749, 0.2896] | tied | too close to call |
| envchain.sandbox-keychain.run1 | fastsecrets.soft-shcomp.run1 | 10.4 | 9.21 | 1.1808 | [0.9769, 1.3471] | B faster | fastsecrets faster by 1.18 ms (1.1x as fast) |
| envchain.sandbox-keychain.run1 | fastsecrets.se-tag-shcomp.run1 | 10.4 | 15.0 | -4.6325 | [-4.8018, -4.4491] | A faster | envchain faster by 4.63 ms (1.4x as fast) |
| envchain.sandbox-keychain.run1 | fastsecrets.se-p256tag.run1 | 10.4 | 10.32 | 0.0914 | [-0.1161, 0.2507] | tied | too close to call |
| envchain.sandbox-keychain.run1 | fastsecrets.se-tagv2.run1 | 10.4 | 10.28 | 0.1174 | [-0.091, 0.2748] | tied | too close to call |
| envchain.sandbox-keychain.run5 | fastsecrets.soft.run5 | 14.45 | 4.47 | 9.8717 | [9.3995, 10.172] | B faster | fastsecrets faster by 9.87 ms (3.2x as fast) |
| envchain.sandbox-keychain.run5 | fastsecrets.se-tag.run5 | 14.45 | 10.32 | 4.0403 | [3.5528, 4.289] | B faster | fastsecrets faster by 4.04 ms (1.4x as fast) |
| envchain.sandbox-keychain.run5 | fastsecrets.se-p256tag.run5 | 14.45 | 10.26 | 4.0471 | [3.5639, 4.3231] | B faster | fastsecrets faster by 4.05 ms (1.4x as fast) |
| envchain.sandbox-keychain.run5 | fastsecrets.se-tagv2.run5 | 14.45 | 10.32 | 4.037 | [3.6304, 4.3624] | B faster | fastsecrets faster by 4.04 ms (1.4x as fast) |
| envio.passphrase.get1 | fastsecrets.soft.get1 | 81.24 | 3.07 | 78.0861 | [77.6167, 79.2453] | B faster | fastsecrets faster by 78.09 ms (26.5x as fast) |
| envio.passphrase.get1 | fastsecrets.se-tag.get1 | 81.24 | 8.83 | 72.3455 | [71.8435, 73.4903] | B faster | fastsecrets faster by 72.35 ms (9.2x as fast) |
| envio.passphrase.get1 | fastsecrets.pwkey.get1 | 81.24 | 331.39 | - | - | no paired comparison | no verdict; on medians alone envio is lower (81.24 vs 331.39 ms) |
| envio.passphrase.get1 | fastsecrets.se-p256tag.get1 | 81.24 | 8.78 | 72.3426 | [71.829, 73.5905] | B faster | fastsecrets faster by 72.34 ms (9.3x as fast) |
| envio.passphrase.get1 | fastsecrets.se-tagv2.get1 | 81.24 | 8.81 | 72.3335 | [71.7916, 73.431] | B faster | fastsecrets faster by 72.33 ms (9.2x as fast) |
| envio.passphrase.get1big | fastsecrets.soft.get1big | 81.32 | 3.09 | 78.0667 | [77.5412, 79.1695] | B faster | fastsecrets faster by 78.07 ms (26.3x as fast) |
| envio.passphrase.get1big | fastsecrets.se-tag.get1big | 81.32 | 8.82 | 72.3062 | [71.7093, 73.4681] | B faster | fastsecrets faster by 72.31 ms (9.2x as fast) |
| envio.passphrase.get1big | fastsecrets.se-p256tag.get1big | 81.32 | 8.81 | 72.3576 | [71.8366, 73.4546] | B faster | fastsecrets faster by 72.36 ms (9.2x as fast) |
| envio.passphrase.get1big | fastsecrets.se-tagv2.get1big | 81.32 | 8.84 | 72.3307 | [71.789, 73.4633] | B faster | fastsecrets faster by 72.33 ms (9.2x as fast) |
| envio.passphrase.run1 | fastsecrets.soft.run1 | 78.55 | 4.39 | 74.1883 | [73.7171, 75.2218] | B faster | fastsecrets faster by 74.19 ms (17.9x as fast) |
| envio.passphrase.run1 | fastsecrets.se-tag.run1 | 78.55 | 10.25 | 68.3839 | [67.8799, 69.349] | B faster | fastsecrets faster by 68.38 ms (7.7x as fast) |
| envio.passphrase.run1 | fastsecrets.soft-shcomp.run1 | 78.55 | 9.21 | 69.4641 | [68.892, 70.6226] | B faster | fastsecrets faster by 69.46 ms (8.5x as fast) |
| envio.passphrase.run1 | fastsecrets.se-tag-shcomp.run1 | 78.55 | 15.0 | 63.7092 | [63.1484, 64.6437] | B faster | fastsecrets faster by 63.71 ms (5.2x as fast) |
| envio.passphrase.run1 | fastsecrets.se-p256tag.run1 | 78.55 | 10.32 | 68.3075 | [67.8153, 69.3333] | B faster | fastsecrets faster by 68.31 ms (7.6x as fast) |
| envio.passphrase.run1 | fastsecrets.se-tagv2.run1 | 78.55 | 10.28 | 68.3361 | [67.8881, 69.2972] | B faster | fastsecrets faster by 68.34 ms (7.6x as fast) |
| envio.passphrase.run5 | fastsecrets.soft.run5 | 78.3 | 4.47 | 74.041 | [73.5392, 75.0945] | B faster | fastsecrets faster by 74.04 ms (17.5x as fast) |
| envio.passphrase.run5 | fastsecrets.se-tag.run5 | 78.3 | 10.32 | 68.2515 | [67.647, 69.3391] | B faster | fastsecrets faster by 68.25 ms (7.6x as fast) |
| envio.passphrase.run5 | fastsecrets.se-p256tag.run5 | 78.3 | 10.26 | 68.1842 | [67.752, 69.335] | B faster | fastsecrets faster by 68.18 ms (7.6x as fast) |
| envio.passphrase.run5 | fastsecrets.se-tagv2.run5 | 78.3 | 10.32 | 68.2116 | [67.6635, 69.2967] | B faster | fastsecrets faster by 68.21 ms (7.6x as fast) |
| tene.no-keychain.get1 | fastsecrets.soft.get1 | 112.33 | 3.07 | 109.6466 | [108.9227, 112.3197] | B faster | fastsecrets faster by 109.65 ms (36.6x as fast) |
| tene.no-keychain.get1 | fastsecrets.se-tag.get1 | 112.33 | 8.83 | 103.9305 | [103.1031, 106.659] | B faster | fastsecrets faster by 103.93 ms (12.7x as fast) |
| tene.no-keychain.get1 | fastsecrets.pwkey.get1 | 112.33 | 331.39 | - | - | no paired comparison | no verdict; on medians alone tene is lower (112.33 vs 331.39 ms) |
| tene.no-keychain.get1 | fastsecrets.se-p256tag.get1 | 112.33 | 8.78 | 103.942 | [103.1077, 106.604] | B faster | fastsecrets faster by 103.94 ms (12.8x as fast) |
| tene.no-keychain.get1 | fastsecrets.se-tagv2.get1 | 112.33 | 8.81 | 103.8874 | [103.0727, 106.4705] | B faster | fastsecrets faster by 103.89 ms (12.7x as fast) |
| tene.no-keychain.get1big | fastsecrets.soft.get1big | 112.66 | 3.09 | 109.4746 | [108.6903, 111.8045] | B faster | fastsecrets faster by 109.47 ms (36.5x as fast) |
| tene.no-keychain.get1big | fastsecrets.se-tag.get1big | 112.66 | 8.82 | 103.7708 | [102.8701, 105.8708] | B faster | fastsecrets faster by 103.77 ms (12.8x as fast) |
| tene.no-keychain.get1big | fastsecrets.se-p256tag.get1big | 112.66 | 8.81 | 103.8116 | [102.8546, 105.9436] | B faster | fastsecrets faster by 103.81 ms (12.8x as fast) |
| tene.no-keychain.get1big | fastsecrets.se-tagv2.get1big | 112.66 | 8.84 | 103.8277 | [102.8729, 106.0364] | B faster | fastsecrets faster by 103.83 ms (12.7x as fast) |
| tene.no-keychain.miss | fastsecrets.soft.miss | 112.25 | 2.91 | 109.3731 | [108.5416, 111.6088] | B faster | fastsecrets faster by 109.37 ms (38.5x as fast) |
| tene.no-keychain.miss | fastsecrets.se-tag.miss | 112.25 | 2.91 | 109.333 | [108.5777, 111.5758] | B faster | fastsecrets faster by 109.33 ms (38.6x as fast) |
| tene.no-keychain.miss | fastsecrets.se-p256tag.miss | 112.25 | 2.94 | 109.3876 | [108.597, 111.6877] | B faster | fastsecrets faster by 109.39 ms (38.2x as fast) |
| tene.no-keychain.miss | fastsecrets.se-tagv2.miss | 112.25 | 2.93 | 109.3452 | [108.5774, 111.5491] | B faster | fastsecrets faster by 109.35 ms (38.3x as fast) |
| tene.no-keychain.wrongkey | fastsecrets.soft.wrongkey | 112.19 | 2.91 | 109.359 | [108.3702, 111.9049] | B faster | fastsecrets faster by 109.36 ms (38.5x as fast) |
| tene.no-keychain.wrongkey | fastsecrets.se-tag.wrongkey | 112.19 | 2.91 | 109.3675 | [108.3603, 111.9058] | B faster | fastsecrets faster by 109.37 ms (38.6x as fast) |
| keypaste.ci-stdin.get1 | fastsecrets.soft.get1 | 43.65 | 3.07 | 40.429 | [40.088, 41.0631] | B faster | fastsecrets faster by 40.43 ms (14.2x as fast) |
| keypaste.ci-stdin.get1 | fastsecrets.se-tag.get1 | 43.65 | 8.83 | 34.6825 | [34.3066, 35.2952] | B faster | fastsecrets faster by 34.68 ms (4.9x as fast) |
| keypaste.ci-stdin.get1 | fastsecrets.pwkey.get1 | 43.65 | 331.39 | - | - | no paired comparison | no verdict; on medians alone keypaste is lower (43.65 vs 331.39 ms) |
| keypaste.ci-stdin.get1 | fastsecrets.se-p256tag.get1 | 43.65 | 8.78 | 34.6906 | [34.2817, 35.4177] | B faster | fastsecrets faster by 34.69 ms (5.0x as fast) |
| keypaste.ci-stdin.get1 | fastsecrets.se-tagv2.get1 | 43.65 | 8.81 | 34.7542 | [34.3562, 35.3207] | B faster | fastsecrets faster by 34.75 ms (5.0x as fast) |
| keypaste.ci-stdin.get1big | fastsecrets.soft.get1big | 43.86 | 3.09 | 40.5382 | [40.1267, 41.1951] | B faster | fastsecrets faster by 40.54 ms (14.2x as fast) |
| keypaste.ci-stdin.get1big | fastsecrets.se-tag.get1big | 43.86 | 8.82 | 34.8325 | [34.3264, 35.527] | B faster | fastsecrets faster by 34.83 ms (5.0x as fast) |
| keypaste.ci-stdin.get1big | fastsecrets.se-p256tag.get1big | 43.86 | 8.81 | 34.8405 | [34.3983, 35.4615] | B faster | fastsecrets faster by 34.84 ms (5.0x as fast) |
| keypaste.ci-stdin.get1big | fastsecrets.se-tagv2.get1big | 43.86 | 8.84 | 34.8478 | [34.446, 35.4181] | B faster | fastsecrets faster by 34.85 ms (5.0x as fast) |
| keypaste.ci-stdin.miss | fastsecrets.soft.miss | 43.58 | 2.91 | 40.6764 | [40.3113, 41.2498] | B faster | fastsecrets faster by 40.68 ms (15.0x as fast) |
| keypaste.ci-stdin.miss | fastsecrets.se-tag.miss | 43.58 | 2.91 | 40.652 | [40.301, 41.2782] | B faster | fastsecrets faster by 40.65 ms (15.0x as fast) |
| keypaste.ci-stdin.miss | fastsecrets.se-p256tag.miss | 43.58 | 2.94 | 40.6834 | [40.2857, 41.2037] | B faster | fastsecrets faster by 40.68 ms (14.8x as fast) |
| keypaste.ci-stdin.miss | fastsecrets.se-tagv2.miss | 43.58 | 2.93 | 40.6477 | [40.3106, 41.2362] | B faster | fastsecrets faster by 40.65 ms (14.9x as fast) |
| keypaste.ci-stdin.wrongkey | fastsecrets.soft.wrongkey | 43.35 | 2.91 | 40.367 | [39.9953, 40.8757] | B faster | fastsecrets faster by 40.37 ms (14.9x as fast) |
| keypaste.ci-stdin.wrongkey | fastsecrets.se-tag.wrongkey | 43.35 | 2.91 | 40.3413 | [40.0093, 40.8642] | B faster | fastsecrets faster by 40.34 ms (14.9x as fast) |
| keypaste.ci-stdin.run1 | fastsecrets.soft.run1 | 48.4 | 4.39 | 43.7216 | [43.3126, 44.3033] | B faster | fastsecrets faster by 43.72 ms (11.0x as fast) |
| keypaste.ci-stdin.run1 | fastsecrets.se-tag.run1 | 48.4 | 10.25 | 37.9261 | [37.4797, 38.5066] | B faster | fastsecrets faster by 37.93 ms (4.7x as fast) |
| keypaste.ci-stdin.run1 | fastsecrets.soft-shcomp.run1 | 48.4 | 9.21 | 38.9911 | [38.5955, 39.6143] | B faster | fastsecrets faster by 38.99 ms (5.3x as fast) |
| keypaste.ci-stdin.run1 | fastsecrets.se-tag-shcomp.run1 | 48.4 | 15.0 | 33.1969 | [32.7519, 33.8551] | B faster | fastsecrets faster by 33.20 ms (3.2x as fast) |
| keypaste.ci-stdin.run1 | fastsecrets.se-p256tag.run1 | 48.4 | 10.32 | 37.8464 | [37.447, 38.5495] | B faster | fastsecrets faster by 37.85 ms (4.7x as fast) |
| keypaste.ci-stdin.run1 | fastsecrets.se-tagv2.run1 | 48.4 | 10.28 | 37.8539 | [37.4778, 38.441] | B faster | fastsecrets faster by 37.85 ms (4.7x as fast) |
| keypaste.ci-stdin.run5 | fastsecrets.soft.run5 | 48.36 | 4.47 | 43.815 | [43.4407, 44.378] | B faster | fastsecrets faster by 43.81 ms (10.8x as fast) |
| keypaste.ci-stdin.run5 | fastsecrets.se-tag.run5 | 48.36 | 10.32 | 37.9422 | [37.5414, 38.5561] | B faster | fastsecrets faster by 37.94 ms (4.7x as fast) |
| keypaste.ci-stdin.run5 | fastsecrets.se-p256tag.run5 | 48.36 | 10.26 | 37.9478 | [37.5963, 38.5144] | B faster | fastsecrets faster by 37.95 ms (4.7x as fast) |
| keypaste.ci-stdin.run5 | fastsecrets.se-tagv2.run5 | 48.36 | 10.32 | 37.9351 | [37.5539, 38.5861] | B faster | fastsecrets faster by 37.94 ms (4.7x as fast) |
| kdbx.stdin-password.get1 | fastsecrets.soft.get1 | 9.78 | 3.07 | 6.6861 | [6.5887, 6.81] | B faster | fastsecrets faster by 6.69 ms (3.2x as fast) |
| kdbx.stdin-password.get1 | fastsecrets.se-tag.get1 | 9.78 | 8.83 | 0.9434 | [0.8702, 1.0213] | B faster | fastsecrets faster by 0.94 ms (1.1x as fast) |
| kdbx.stdin-password.get1 | fastsecrets.pwkey.get1 | 9.78 | 331.39 | - | - | no paired comparison | no verdict; on medians alone kdbx is lower (9.78 vs 331.39 ms) |
| kdbx.stdin-password.get1 | fastsecrets.se-p256tag.get1 | 9.78 | 8.78 | 0.9643 | [0.8854, 1.0506] | B faster | fastsecrets faster by 0.96 ms (1.1x as fast) |
| kdbx.stdin-password.get1 | fastsecrets.se-tagv2.get1 | 9.78 | 8.81 | 0.9546 | [0.8564, 1.07] | B faster | fastsecrets faster by 0.95 ms (1.1x as fast) |
| kdbx.stdin-password.get1big | fastsecrets.soft.get1big | 9.85 | 3.09 | 6.6948 | [6.6105, 6.7798] | B faster | fastsecrets faster by 6.69 ms (3.2x as fast) |
| kdbx.stdin-password.get1big | fastsecrets.se-tag.get1big | 9.85 | 8.82 | 0.9333 | [0.8579, 1.0465] | B faster | fastsecrets faster by 0.93 ms (1.1x as fast) |
| kdbx.stdin-password.get1big | fastsecrets.se-p256tag.get1big | 9.85 | 8.81 | 0.9705 | [0.8989, 1.0698] | B faster | fastsecrets faster by 0.97 ms (1.1x as fast) |
| kdbx.stdin-password.get1big | fastsecrets.se-tagv2.get1big | 9.85 | 8.84 | 0.9329 | [0.8596, 1.0369] | B faster | fastsecrets faster by 0.93 ms (1.1x as fast) |
| kdbx.stdin-password.miss | fastsecrets.soft.miss | 9.73 | 2.91 | 6.8519 | [6.7695, 6.9439] | B faster | fastsecrets faster by 6.85 ms (3.3x as fast) |
| kdbx.stdin-password.miss | fastsecrets.se-tag.miss | 9.73 | 2.91 | 6.8244 | [6.7708, 6.9121] | B faster | fastsecrets faster by 6.82 ms (3.3x as fast) |
| kdbx.stdin-password.miss | fastsecrets.se-p256tag.miss | 9.73 | 2.94 | 6.8345 | [6.7506, 6.9362] | B faster | fastsecrets faster by 6.83 ms (3.3x as fast) |
| kdbx.stdin-password.miss | fastsecrets.se-tagv2.miss | 9.73 | 2.93 | 6.8077 | [6.724, 6.9212] | B faster | fastsecrets faster by 6.81 ms (3.3x as fast) |
| kdbx.stdin-password.wrongkey | fastsecrets.soft.wrongkey | 9.22 | 2.91 | 6.2981 | [6.2115, 6.3742] | B faster | fastsecrets faster by 6.30 ms (3.2x as fast) |
| kdbx.stdin-password.wrongkey | fastsecrets.se-tag.wrongkey | 9.22 | 2.91 | 6.2843 | [6.1913, 6.4001] | B faster | fastsecrets faster by 6.28 ms (3.2x as fast) |
| fnox.soft.par20 | fastsecrets.soft.par20 | 15.87 | 8.16 | 7.152 | [6.7232, 8.1105] | B faster | fastsecrets faster by 7.15 ms (1.9x as fast) |
| fnox.soft.par20 | fastsecrets.se-tag.par20 | 15.87 | 93.3 | -77.9964 | [-78.3953, -77.1754] | A faster | fnox faster by 78.00 ms (5.9x as fast) |
| fnox.soft.par20 | fastsecrets.se-p256tag.par20 | 15.87 | 93.08 | -77.7433 | [-78.2408, -76.8068] | A faster | fnox faster by 77.74 ms (5.9x as fast) |
| fnox.soft.par20 | fastsecrets.se-tagv2.par20 | 15.87 | 93.46 | -77.9562 | [-78.4231, -77.1611] | A faster | fnox faster by 77.96 ms (5.9x as fast) |
| fnox.soft-daemon.par20 | fastsecrets.soft.par20 | 19.61 | 8.16 | 10.769 | [10.1604, 11.6996] | B faster | fastsecrets faster by 10.77 ms (2.4x as fast) |
| fnox.soft-daemon.par20 | fastsecrets.se-tag.par20 | 19.61 | 93.3 | -74.3396 | [-74.8619, -73.3763] | A faster | fnox faster by 74.34 ms (4.8x as fast) |
| fnox.soft-daemon.par20 | fastsecrets.se-p256tag.par20 | 19.61 | 93.08 | -74.113 | [-74.674, -73.2512] | A faster | fnox faster by 74.11 ms (4.7x as fast) |
| fnox.soft-daemon.par20 | fastsecrets.se-tagv2.par20 | 19.61 | 93.46 | -74.3931 | [-74.9143, -73.3568] | A faster | fnox faster by 74.39 ms (4.8x as fast) |
| fnox.se-tag.par20 | fastsecrets.soft.par20 | 120.43 | 8.16 | 110.6561 | [109.6343, 112.7175] | B faster | fastsecrets faster by 110.66 ms (14.8x as fast) |
| fnox.se-tag.par20 | fastsecrets.se-tag.par20 | 120.43 | 93.3 | 25.564 | [24.5587, 27.772] | B faster | fastsecrets faster by 25.56 ms (1.3x as fast) |
| fnox.se-tag.par20 | fastsecrets.se-p256tag.par20 | 120.43 | 93.08 | 25.808 | [24.7521, 27.848] | B faster | fastsecrets faster by 25.81 ms (1.3x as fast) |
| fnox.se-tag.par20 | fastsecrets.se-tagv2.par20 | 120.43 | 93.46 | 25.476 | [24.567, 27.8205] | B faster | fastsecrets faster by 25.48 ms (1.3x as fast) |
| fnox.se-tag-daemon.par20 | fastsecrets.soft.par20 | 19.54 | 8.16 | 10.6624 | [10.0089, 11.7684] | B faster | fastsecrets faster by 10.66 ms (2.4x as fast) |
| fnox.se-tag-daemon.par20 | fastsecrets.se-tag.par20 | 19.54 | 93.3 | -74.3973 | [-75.0228, -73.4606] | A faster | fnox faster by 74.40 ms (4.8x as fast) |
| fnox.se-tag-daemon.par20 | fastsecrets.se-p256tag.par20 | 19.54 | 93.08 | -74.3282 | [-74.8287, -73.4319] | A faster | fnox faster by 74.33 ms (4.8x as fast) |
| fnox.se-tag-daemon.par20 | fastsecrets.se-tagv2.par20 | 19.54 | 93.46 | -74.4874 | [-75.067, -73.4218] | A faster | fnox faster by 74.49 ms (4.8x as fast) |
| security.keychain-file.par20 | fastsecrets.soft.par20 | 25.11 | 8.16 | 15.4517 | [14.263, 17.9574] | B faster | fastsecrets faster by 15.45 ms (3.1x as fast) |
| security.keychain-file.par20 | fastsecrets.se-tag.par20 | 25.11 | 93.3 | -69.118 | [-70.6086, -66.186] | A faster | security faster by 69.12 ms (3.7x as fast) |
| security.keychain-file.par20 | fastsecrets.se-p256tag.par20 | 25.11 | 93.08 | -68.9771 | [-70.506, -66.3665] | A faster | security faster by 68.98 ms (3.7x as fast) |
| security.keychain-file.par20 | fastsecrets.se-tagv2.par20 | 25.11 | 93.46 | -69.2578 | [-70.8244, -66.4005] | A faster | security faster by 69.26 ms (3.7x as fast) |
| fnox.se-tagv2.par20 | fastsecrets.soft.par20 | 119.97 | 8.16 | 110.7101 | [109.7302, 112.6842] | B faster | fastsecrets faster by 110.71 ms (14.7x as fast) |
| fnox.se-tagv2.par20 | fastsecrets.se-tag.par20 | 119.97 | 93.3 | 25.6623 | [24.6286, 27.9446] | B faster | fastsecrets faster by 25.66 ms (1.3x as fast) |
| fnox.se-tagv2.par20 | fastsecrets.se-p256tag.par20 | 119.97 | 93.08 | 25.7807 | [24.8144, 27.9713] | B faster | fastsecrets faster by 25.78 ms (1.3x as fast) |
| fnox.se-tagv2.par20 | fastsecrets.se-tagv2.par20 | 119.97 | 93.46 | 25.6087 | [24.5742, 27.8101] | B faster | fastsecrets faster by 25.61 ms (1.3x as fast) |
| bypass.session.par20 | fastsecrets.soft.par20 | 171.49 | 8.16 | 164.9427 | [151.6964, 219.7581] | B faster | fastsecrets faster by 164.94 ms (21.0x as fast) |
| bypass.session.par20 | fastsecrets.se-tag.par20 | 171.49 | 93.3 | 80.489 | [66.5586, 139.4274] | B faster | fastsecrets faster by 80.49 ms (1.8x as fast) |
| bypass.session.par20 | fastsecrets.se-p256tag.par20 | 171.49 | 93.08 | 80.2331 | [66.7655, 138.2952] | B faster | fastsecrets faster by 80.23 ms (1.8x as fast) |
| bypass.session.par20 | fastsecrets.se-tagv2.par20 | 171.49 | 93.46 | 80.1631 | [66.7215, 139.66] | B faster | fastsecrets faster by 80.16 ms (1.8x as fast) |
| kyvault.file.par20 | fastsecrets.soft.par20 | 21.49 | 8.16 | 12.3716 | [11.7935, 13.7776] | B faster | fastsecrets faster by 12.37 ms (2.6x as fast) |
| kyvault.file.par20 | fastsecrets.se-tag.par20 | 21.49 | 93.3 | -72.6231 | [-73.259, -71.2555] | A faster | kyvault faster by 72.62 ms (4.3x as fast) |
| kyvault.file.par20 | fastsecrets.se-p256tag.par20 | 21.49 | 93.08 | -72.4448 | [-73.0509, -71.1408] | A faster | kyvault faster by 72.44 ms (4.3x as fast) |
| kyvault.file.par20 | fastsecrets.se-tagv2.par20 | 21.49 | 93.46 | -72.6107 | [-73.3058, -71.1496] | A faster | kyvault faster by 72.61 ms (4.3x as fast) |
| tene.no-keychain.par20 | fastsecrets.soft.par20 | 731.42 | 8.16 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (8.16 vs 731.42 ms) |
| tene.no-keychain.par20 | fastsecrets.se-tag.par20 | 731.42 | 93.3 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (93.30 vs 731.42 ms) |
| tene.no-keychain.par20 | fastsecrets.se-p256tag.par20 | 731.42 | 93.08 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (93.08 vs 731.42 ms) |
| tene.no-keychain.par20 | fastsecrets.se-tagv2.par20 | 731.42 | 93.46 | - | - | no paired comparison | no verdict; on medians alone fastsecrets is lower (93.46 vs 731.42 ms) |
| fnox.soft.cold | fastsecrets.soft.cold | 6.17 | 3.04 | 3.1241 | [3.0847, 3.1672] | B faster | fastsecrets faster by 3.12 ms (2.0x as fast) |
| fnox.soft.cold | fastsecrets.se-tag.cold | 6.17 | 8.79 | -2.5943 | [-2.6439, -2.5437] | A faster | fnox faster by 2.59 ms (1.4x as fast) |
| fnox.soft-daemon.cold | fastsecrets.soft.cold | 61.46 | 3.04 | 58.4002 | [58.2738, 58.5003] | B faster | fastsecrets faster by 58.40 ms (20.2x as fast) |
| fnox.soft-daemon.cold | fastsecrets.se-tag.cold | 61.46 | 8.79 | 52.657 | [52.5572, 52.782] | B faster | fastsecrets faster by 52.66 ms (7.0x as fast) |
| fnox.se-tag.cold | fastsecrets.soft.cold | 16.86 | 3.04 | 13.843 | [13.7339, 13.9761] | B faster | fastsecrets faster by 13.84 ms (5.5x as fast) |
| fnox.se-tag.cold | fastsecrets.se-tag.cold | 16.86 | 8.79 | 8.1262 | [7.9925, 8.2444] | B faster | fastsecrets faster by 8.13 ms (1.9x as fast) |
| fnox.se-tag-daemon.cold | fastsecrets.soft.cold | 72.76 | 3.04 | 69.6948 | [69.5947, 69.833] | B faster | fastsecrets faster by 69.69 ms (23.9x as fast) |
| fnox.se-tag-daemon.cold | fastsecrets.se-tag.cold | 72.76 | 8.79 | 63.9798 | [63.8572, 64.1031] | B faster | fastsecrets faster by 63.98 ms (8.3x as fast) |
| pass.gpg.cold | fastsecrets.soft.cold | 65.94 | 3.04 | 63.7873 | [62.6438, 64.9589] | B faster | fastsecrets faster by 63.79 ms (21.7x as fast) |
| pass.gpg.cold | fastsecrets.se-tag.cold | 65.94 | 8.79 | 58.0668 | [56.9348, 59.2202] | B faster | fastsecrets faster by 58.07 ms (7.5x as fast) |

## Rows of the other entrants

- secrets-bash.soft.get1: median 30.37 ms, 0/1500 failed, ranked
- secrets-bash.soft.get1big: median 30.85 ms, 0/1500 failed, ranked
- secrets-bash.soft.get5: median 157.87 ms, 0/1500 failed, not ranked: composition
- secrets-bash.soft.miss: median 19.25 ms, 0/1500 failed, ranked
- secrets-bash.soft.run1: median 43.55 ms, 0/1500 failed, ranked
- secrets-bash.soft.run5: median 167.4 ms, 0/1500 failed, ranked
- secrets-bash.soft.run1-masked: median 48.34 ms, 0/1500 failed, ranked
- secrets-bash.keychain-cache.get1: median 38.51 ms, 0/1500 failed, ranked
- age.soft.dump: median 3.59 ms, 0/1500 failed, ranked
- age.soft.wrongkey: median 3.55 ms, 0/1500 failed, ranked
- age.soft-sed.get1: median 8.03 ms, 0/1500 failed, not ranked: composition
- age.pwkey.dump: median 330.49 ms, 0/300 failed, not ranked: composition
- age.se-tag.dump: median 15.74 ms, 0/1500 failed, ranked
- rage.soft.dump: median 5.03 ms, 0/1500 failed, ranked
- fnox.soft.get1: median 6.37 ms, 0/1500 failed, ranked
- fnox.soft.get5: median 6.72 ms, 0/1500 failed, ranked
- fnox.soft.dump: median 9.81 ms, 0/1500 failed, ranked
- fnox.soft.get1big: median 6.31 ms, 0/1500 failed, ranked
- fnox.soft.miss: median 6.21 ms, 0/1500 failed, ranked
- fnox.soft.run1: median 7.94 ms, 0/1500 failed, ranked
- fnox.soft.run5: median 8.26 ms, 0/1500 failed, ranked
- fnox.soft.run1-masked: median 8.02 ms, 0/1500 failed, ranked
- fnox.soft-daemon.get1: median 7.62 ms, 0/1500 failed, ranked
- fnox.soft-daemon.get5: median 7.62 ms, 0/1500 failed, ranked
- fnox.soft-daemon.dump: median 7.8 ms, 0/1500 failed, ranked
- fnox.soft-daemon.get1big: median 7.66 ms, 0/1500 failed, ranked
- fnox.soft-daemon.miss: median 6.17 ms, 0/1500 failed, ranked
- fnox.soft-daemon.run1: median 9.11 ms, 0/1500 failed, ranked
- fnox.soft-daemon.run5: median 9.23 ms, 0/1500 failed, ranked
- fnox.soft-daemon.run1-masked: median 9.23 ms, 0/1500 failed, ranked
- fnox.soft.get1.s500: median 7.81 ms, 0/1500 failed, ranked
- fnox.soft.get1.s5000: median 22.26 ms, 0/1500 failed, ranked
- fnox.soft.get1.scope5: median 6.46 ms, 0/1500 failed, ranked
- fnox.se-tag.get1: median 17.34 ms, 0/1500 failed, ranked
- fnox.se-tag.get5: median 59.61 ms, 0/1500 failed, ranked
- fnox.se-tag.dump: median 533.01 ms, 0/300 failed, ranked
- fnox.se-tag.get1big: median 17.33 ms, 0/1500 failed, ranked
- fnox.se-tag.miss: median 6.19 ms, 0/1500 failed, ranked
- fnox.se-tag.run1: median 18.94 ms, 0/1500 failed, ranked
- fnox.se-tag.run5: median 61.26 ms, 0/1500 failed, ranked
- fnox.se-tag.run1-masked: median 18.97 ms, 0/1500 failed, ranked
- fnox.se-tag-daemon.get1: median 7.64 ms, 0/1500 failed, ranked
- fnox.se-tag-daemon.get5: median 7.67 ms, 0/1500 failed, ranked
- fnox.se-tag-daemon.dump: median 7.76 ms, 0/1500 failed, ranked
- fnox.se-tag-daemon.get1big: median 7.67 ms, 0/1500 failed, ranked
- fnox.se-tag-daemon.miss: median 6.2 ms, 0/1500 failed, ranked
- fnox.se-tag-daemon.run1: median 9.19 ms, 0/1500 failed, ranked
- fnox.se-tag-daemon.run5: median 9.2 ms, 0/1500 failed, ranked
- fnox.se-tag-daemon.run1-masked: median 9.18 ms, 0/1500 failed, ranked
- sops.soft.get1: median 12.3 ms, 0/1500 failed, ranked
- sops.soft.get1big: median 12.2 ms, 0/1500 failed, ranked
- sops.soft.dump: median 12.25 ms, 0/1500 failed, ranked
- sops.soft.run1: median 16.8 ms, 0/1500 failed, ranked
- sops.soft.miss: median 12.18 ms, 0/1500 failed, ranked
- sops.se-tag.get1: median 24.61 ms, 0/1500 failed, ranked
- sops.se-tag.get1big: median 24.53 ms, 0/1500 failed, ranked
- sops.se-tag.dump: median 24.66 ms, 0/1500 failed, ranked
- sops.se-tag.run1: median 28.78 ms, 0/1500 failed, ranked
- sops.se-tag.miss: median 24.64 ms, 0/1500 failed, ranked
- gopass.age-agent.get1: median 7.98 ms, 0/1500 failed, ranked
- gopass.age-agent.get1big: median 8.02 ms, 0/1500 failed, ranked
- gopass.age-agent.get5: median 46.05 ms, 0/1500 failed, not ranked: composition
- gopass.age-agent.run1: median 10.17 ms, 0/1500 failed, ranked
- gopass.age-agent.miss: median 7.76 ms, 0/1500 failed, ranked
- gopass.age-noagent.get1: median 321.13 ms, 0/300 failed, ranked
- passage.soft.get1: median 27.93 ms, 0/1500 failed, ranked
- passage.soft.get5: median 144.7 ms, 0/1500 failed, not ranked: composition
- passage.soft.miss: median 16.6 ms, 0/1500 failed, ranked
- pass.gpg.get1: median 39.77 ms, 0/1500 failed, ranked
- pass.gpg.get5: median 203.4 ms, 0/1500 failed, not ranked: composition
- dotenvx.file.get1: median 427.0 ms, 0/300 failed, ranked
- dotenvx.file.dump: median 426.99 ms, 0/300 failed, ranked
- dotenvx.file.run1: median 127.66 ms, 0/1500 failed, ranked
- dotenvx.file.run1-masked: median 128.32 ms, 0/1500 failed, ranked
- dotenvx.npm-node.get1: median 497.51 ms, 0/300 failed, ranked
- secretspec.sops.get1: median 17.53 ms, 0/1500 failed, ranked
- secretspec.sops.dump: median 18.04 ms, 0/1500 failed, ranked
- secretspec.sops.run1: median 19.08 ms, 0/1500 failed, ranked
- secretspec.dotenv-plaintext.get1: median 4.84 ms, 0/1500 failed, ranked
- varlock.file.get1: median 21.29 ms, 0/1500 failed, ranked
- varlock.file.dump: median 28.14 ms, 0/1500 failed, ranked
- varlock.file.run1: median 24.32 ms, 0/1500 failed, ranked
- varlock.file.run1-masked: median 24.5 ms, 0/1500 failed, ranked
- psst.password.get1: median 16.46 ms, 0/1500 failed, ranked
- psst.password.dump: median 17.98 ms, 0/1500 failed, ranked
- psst.password.run1: median 18.69 ms, 0/1500 failed, ranked
- psst.password.run1-masked: median 19.2 ms, 0/1500 failed, ranked
- vault.kv2-cli.get1: median 41.66 ms, 0/1500 failed, ranked
- vault.kv1-read.get1: median 41.44 ms, 0/1500 failed, ranked
- vault.kv2-cli.dump: median 41.6 ms, 0/1500 failed, ranked
- vault.http.dump: median 5.53 ms, 0/1500 failed, ranked
- vault.kv1-read.miss: median 41.35 ms, 0/1500 failed, ranked
- openbao.kv2-cli.get1: median 66.03 ms, 0/1500 failed, ranked
- openbao.kv1-read.get1: median 65.82 ms, 0/1500 failed, ranked
- openbao.kv2-cli.dump: median 66.18 ms, 0/1500 failed, ranked
- openbao.http.dump: median 5.56 ms, 0/1500 failed, ranked
- openbao.kv1-read.miss: median 65.82 ms, 0/1500 failed, ranked
- security.keychain-file.get1: median 6.32 ms, 0/1500 failed, ranked
- security.keychain-file.miss: median 7.79 ms, 0/1500 failed, ranked
- age.se-p256tag.dump: median 15.72 ms, 0/1500 failed, ranked
- age.se-tagv2.dump: median 15.84 ms, 0/1500 failed, ranked
- rage.se-p256tag.dump: median 15.8 ms, 0/1500 failed, ranked
- rage.se-tagv2.dump: median 15.93 ms, 0/1500 failed, ranked
- fnox.se-tagv2.get1: median 17.33 ms, 0/1500 failed, ranked
- fnox.se-tagv2.get5: median 59.61 ms, 0/1500 failed, ranked
- fnox.se-tagv2.dump: median 534.41 ms, 0/300 failed, ranked
- fnox.se-tagv2.get1big: median 17.31 ms, 0/1500 failed, ranked
- fnox.se-tagv2.miss: median 6.15 ms, 0/1500 failed, ranked
- fnox.se-tagv2.run1: median 19.03 ms, 0/1500 failed, ranked
- fnox.se-tagv2.run5: median 61.19 ms, 0/1500 failed, ranked
- fnox.se-tagv2.run1-masked: median 18.97 ms, 0/1500 failed, ranked
- sops.se-tagv2.get1: median 24.66 ms, 0/1500 failed, ranked
- sops.se-tagv2.get1big: median 24.61 ms, 0/1500 failed, ranked
- sops.se-tagv2.dump: median 24.58 ms, 0/1500 failed, ranked
- sops.se-tagv2.run1: median 28.84 ms, 0/1500 failed, ranked
- sops.se-tagv2.miss: median 24.68 ms, 0/1500 failed, ranked
- bypass.session.get1: median 24.06 ms, 0/1200 failed, not ranked: 4 sessions (< 5); composition; not complete in every session: failed validation (0 of 5 pilot attempts met the contract)
- bypass.session.get5: median 24.18 ms, 0/1200 failed, not ranked: 4 sessions (< 5); composition; not complete in every session: failed validation (0 of 5 pilot attempts met the contract)
- bypass.session.get1big: median 24.08 ms, 0/1200 failed, not ranked: 4 sessions (< 5); composition; not complete in every session: failed validation (0 of 5 pilot attempts met the contract)
- bypass.session.run1: median 24.62 ms, 0/1200 failed, not ranked: 4 sessions (< 5); not complete in every session: failed validation (0 of 5 pilot attempts met the contract)
- bypass.session.run5: median 24.77 ms, 0/1200 failed, not ranked: 4 sessions (< 5); not complete in every session: failed validation (0 of 5 pilot attempts met the contract)
- mise.sops-file.get1: median 9.91 ms, 0/1500 failed, not ranked: composition
- mise.sops-file.get1big: median 9.89 ms, 0/1500 failed, not ranked: composition
- mise.sops-file.dump: median 8.55 ms, 0/1500 failed, ranked
- mise.sops-file.wrongkey: median 8.27 ms, 0/1500 failed, ranked
- mise.sops-file.run1: median 10.01 ms, 0/1500 failed, ranked
- mise.sops-file.run5: median 10.07 ms, 0/1500 failed, ranked
- dopbase.runner-token.dump: median 6.25 ms, 0/1500 failed, ranked
- dopbase.runner-token.run1: median 16.14 ms, 0/1500 failed, ranked
- dopbase.runner-token.run5: median 16.21 ms, 0/1500 failed, ranked
- dopbase.runner-token.wrongkey: median 4.96 ms, 0/1500 failed, ranked
- dopbase.runner-token.miss: median 14.71 ms, 0/1500 failed, ranked
- kyvault.file.get1: median 9.86 ms, 0/1500 failed, ranked
- kyvault.file.get1big: median 9.94 ms, 0/1500 failed, ranked
- kyvault.file.miss: median 9.77 ms, 0/1500 failed, ranked
- kyvault.file.wrongkey: median 9.61 ms, 0/1500 failed, ranked
- kyvault.file.run1: median 11.19 ms, 0/1500 failed, ranked
- kyvault.file.run5: median 11.71 ms, 0/1500 failed, ranked
- envchain.sandbox-keychain.get1: median 42.91 ms, 0/1500 failed, not ranked: composition
- envchain.sandbox-keychain.get1big: median 42.81 ms, 0/1500 failed, not ranked: composition
- envchain.sandbox-keychain.run1: median 10.4 ms, 0/1500 failed, ranked
- envchain.sandbox-keychain.run5: median 14.45 ms, 0/1500 failed, ranked
- envio.passphrase.get1: median 81.24 ms, 0/1500 failed, not ranked: composition
- envio.passphrase.get1big: median 81.32 ms, 0/1500 failed, not ranked: composition
- envio.passphrase.dump: median 76.63 ms, 0/1500 failed, ranked
- envio.passphrase.run1: median 78.55 ms, 0/1500 failed, ranked
- envio.passphrase.run5: median 78.3 ms, 0/1500 failed, ranked
- tene.no-keychain.get1: median 112.33 ms, 0/1500 failed, ranked
- tene.no-keychain.get1big: median 112.66 ms, 0/1500 failed, ranked
- tene.no-keychain.dump: median 112.45 ms, 0/1500 failed, ranked
- tene.no-keychain.miss: median 112.25 ms, 0/1500 failed, ranked
- tene.no-keychain.wrongkey: median 112.19 ms, 0/1500 failed, ranked
- keypaste.ci-stdin.get1: median 43.65 ms, 0/1500 failed, not ranked: composition
- keypaste.ci-stdin.get1big: median 43.86 ms, 0/1500 failed, not ranked: composition
- keypaste.ci-stdin.dump: median 44.03 ms, 0/1500 failed, not ranked: composition
- keypaste.ci-stdin.miss: median 43.58 ms, 0/1500 failed, not ranked: composition
- keypaste.ci-stdin.wrongkey: median 43.35 ms, 0/1500 failed, not ranked: composition
- keypaste.ci-stdin.run1: median 48.4 ms, 0/1500 failed, not ranked: composition
- keypaste.ci-stdin.run5: median 48.36 ms, 0/1500 failed, not ranked: composition
- kdbx.stdin-password.get1: median 9.78 ms, 0/1500 failed, not ranked: composition
- kdbx.stdin-password.get1big: median 9.85 ms, 0/1500 failed, not ranked: composition
- kdbx.stdin-password.miss: median 9.73 ms, 0/1500 failed, not ranked: composition
- kdbx.stdin-password.wrongkey: median 9.22 ms, 0/1500 failed, not ranked: composition
- fnox.soft.par20: median 15.87 ms, 0/1500 failed, ranked
- fnox.soft-daemon.par20: median 19.61 ms, 0/1500 failed, ranked
- fnox.se-tag.par20: median 120.43 ms, 0/1500 failed, ranked
- fnox.se-tag-daemon.par20: median 19.54 ms, 0/1500 failed, ranked
- security.keychain-file.par20: median 25.11 ms, 0/1500 failed, ranked
- fnox.se-tagv2.par20: median 119.97 ms, 0/1500 failed, ranked
- bypass.session.par20: median 171.49 ms, 0/1200 failed, not ranked: 4 sessions (< 5); composition; not complete in every session: failed validation (0 of 5 pilot attempts met the contract)
- kyvault.file.par20: median 21.49 ms, 0/1500 failed, ranked
- tene.no-keychain.par20: median 731.42 ms, 0/300 failed, ranked
- fnox.soft.cold: median 6.17 ms, 0/1500 failed, ranked
- fnox.soft-daemon.cold: median 61.46 ms, 0/1500 failed, ranked
- fnox.se-tag.cold: median 16.86 ms, 0/1500 failed, ranked
- fnox.se-tag-daemon.cold: median 72.76 ms, 0/1500 failed, ranked
- pass.gpg.cold: median 65.94 ms, 0/1500 failed, ranked
