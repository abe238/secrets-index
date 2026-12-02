
## VPS  (sessions kept: 21 of 21; buckets {'floor': 4, 'ours-soft': 14, 'author-other': 8, 'rival-soft': 52, 'rival-other': 25})

### Software mode (plaintext key file), every rival in that key mode incl. resident ones

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all software-mode rivals |
|---|---|---|---|---|---|
| cold | secrets-fast.soft.cold (1.49) | fnox.soft.cold (10.74) | -9.09 [-10.18, -8.52] | win | win vs all 3 |
| get1 | secrets-fast.soft.get1 (1.59) | age.soft-sed.get1 (unranked: composition) (7.65) | -6.01 [-6.42, -5.68] | win | no paired comparison vs dotenvx.file.get1 no pairing (secrets-fast.soft.get1 and dotenvx.file.get1 ran in different passes (fast vs slow); no paired comparison) |
| get1.s500 | secrets-fast.soft.get1.s500 (2.07) | fnox.soft.get1.s500 (18.04) | -15.64 [-16.46, -14.90] | win | win vs all 1 |
| get1.s5000 | secrets-fast.soft.get1.s5000 (6.61) | fnox.soft.get1.s5000 (83.47) | -76.78 [-79.30, -74.24] | win | win vs all 1 |
| get1.scope5 | secrets-fast.soft.get1.scope5 (2.27) | fnox.soft.get1.scope5 (12.22) | -9.75 [-10.24, -9.26] | win | win vs all 1 |
| get1big | secrets-fast.soft.get1big (1.64) | fnox.soft.get1big (11.66) | -10.02 [-10.57, -9.44] | win | win vs all 3 |
| get5 | secrets-fast.soft.get5 (1.63) | fnox.soft-daemon.get5 (daemon) (12.48) | -10.91 [-11.68, -10.34] | win | win vs all 4 |
| miss | secrets-fast.soft.miss (1.45) | fnox.soft.miss (10.79) | -9.23 [-9.81, -8.71] | win | win vs all 4 |
| par20 | secrets-fast.soft.par20 (7.85) | fnox.soft.par20 (35.45) | -27.00 [-28.82, -25.69] | win | win vs all 2 |
| run1 | secrets-fast.soft.run1 (1.95) | fnox-lite.soft.run1 (11.34) | -9.20 [-9.79, -8.74] | win | no paired comparison vs dotenvx.file.run1 no pairing (secrets-fast.soft.run1 and dotenvx.file.run1 ran in different passes (fast vs slow); no paired comparison) |
| run1-masked | secrets-fast.soft.run1-masked (2.95) | fnox.soft.run1-masked (13.08) | -9.96 [-10.46, -9.53] | win | no paired comparison vs dotenvx.file.run1-masked no pairing (secrets-fast.soft.run1-masked and dotenvx.file.run1-masked ran in different passes (fast vs slow); no paired comparison) |
| run5 | secrets-fast.soft.run5 (2.02) | fnox.soft.run5 (13.56) | -11.58 [-12.26, -10.96] | win | win vs all 2 |
| wrongkey | secrets-fast.soft.wrongkey (1.34) | age.soft.wrongkey (5.35) | -3.90 [-4.15, -3.71] | win | win vs all 1 |

### Software mode vs OS keychain rows (shown separately)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all keychain rivals |
|---|---|---|---|---|---|

### Software mode vs passphrase and server rows (informational, outside the claim)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all passphrase/server rivals |
|---|---|---|---|---|---|
| get1 | secrets-fast.soft.get1 (1.59) | gopass.age-agent.get1 (agent) (17.56) | -15.75 [-16.50, -15.01] | win | no paired comparison vs bw.cli.get1 (server, unranked: composition) no pairing (secrets-fast.soft.get1 and bw.cli.get1 ran in different passes (fast vs slow); no paired comparison) |
| get1big | secrets-fast.soft.get1big (1.64) | gopass.age-agent.get1big (agent) (18.23) | -16.12 [-16.81, -15.38] | win | win vs all 1 |
| get5 | secrets-fast.soft.get5 (1.63) | gopass.age-agent.get5 (agent, unranked: composition) (90.50) | -87.46 [-91.79, -82.66] | win | win vs all 1 |
| miss | secrets-fast.soft.miss (1.45) | gopass.age-agent.miss (agent) (16.79) | -14.91 [-15.54, -14.25] | win | win vs all 3 |
| run1 | secrets-fast.soft.run1 (1.95) | gopass.age-agent.run1 (agent) (18.57) | -16.32 [-17.09, -15.58] | win | win vs all 2 |
| run1-masked | secrets-fast.soft.run1-masked (2.95) | psst.password.run1-masked (57.75) | -53.70 [-55.34, -52.12] | win | win vs all 1 |

### Chip mode, cache-free field (same recipient type where one exists)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all cache-free chip (same type) rivals |
|---|---|---|---|---|---|

### Chip mode vs the cache row fnox.se-tag-daemon (shown separately)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all cache rivals |
|---|---|---|---|---|---|

### Every non-win (all sections)

- no paired comparison [soft] secrets-fast.soft.get1 (1.59) vs dotenvx.file.get1 (1501.39): no pairing (secrets-fast.soft.get1 and dotenvx.file.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft] secrets-fast.soft.run1 (1.95) vs dotenvx.file.run1 (353.40): no pairing (secrets-fast.soft.run1 and dotenvx.file.run1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft] secrets-fast.soft.run1-masked (2.95) vs dotenvx.file.run1-masked (350.44): no pairing (secrets-fast.soft.run1-masked and dotenvx.file.run1-masked ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft-vs-other] secrets-fast.soft.get1 (1.59) vs gopass.age-noagent.get1 (1005.48): no pairing (secrets-fast.soft.get1 and gopass.age-noagent.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft-vs-other] secrets-fast.soft.get1 (1.59) vs bw.cli.get1 (server, unranked: composition) (982.86): no pairing (secrets-fast.soft.get1 and bw.cli.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes

Cross-check (vps): 58 paired comparisons; max point delta 0.0000 ms (stats.py rounds to 4 dp); max CI-end delta 0.6655 ms; pair-count mismatches 0; verdict disagreements 0
