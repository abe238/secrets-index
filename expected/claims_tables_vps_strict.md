
## VPS_STRICT  (sessions kept: 12 of 21; buckets {'floor': 4, 'ours-soft': 14, 'author-other': 8, 'rival-soft': 52, 'rival-other': 25})

### Software mode (plaintext key file), every rival in that key mode incl. resident ones

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all software-mode rivals |
|---|---|---|---|---|---|
| cold | secrets-fast.soft.cold (1.49) | fnox.soft.cold (10.74) | -9.09 [-10.18, -8.52] | win | win vs all 3 |
| get1 | secrets-fast.soft.get1 (1.44) | age.soft-sed.get1 (unranked: 2 sessions (< 5); composition) (6.82) | -5.33 [-5.44, -5.18] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |
| get1.s500 | secrets-fast.soft.get1.s500 (1.90) | fnox.soft.get1.s500 (unranked: 2 sessions (< 5)) (16.41) | -14.46 [-14.78, -14.11] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |
| get1.s5000 | secrets-fast.soft.get1.s5000 (5.93) | fnox.soft.get1.s5000 (unranked: 2 sessions (< 5)) (78.43) | -72.56 [-73.71, -70.46] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |
| get1.scope5 | secrets-fast.soft.get1.scope5 (2.07) | fnox.soft.get1.scope5 (unranked: 2 sessions (< 5)) (11.00) | -8.81 [-9.11, -8.55] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |
| get1big | secrets-fast.soft.get1big (1.51) | fnox.soft.get1big (unranked: 2 sessions (< 5)) (10.76) | -9.15 [-9.34, -8.94] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |
| get5 | secrets-fast.soft.get5 (1.50) | fnox.soft-daemon.get5 (daemon, unranked: 2 sessions (< 5)) (11.44) | -9.82 [-10.14, -9.63] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |
| miss | secrets-fast.soft.miss (1.32) | fnox.soft.miss (unranked: 2 sessions (< 5)) (9.70) | -8.39 [-8.55, -8.16] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |
| par20 | secrets-fast.soft.par20 (7.85) | fnox.soft.par20 (35.45) | -27.00 [-28.82, -25.69] | win | win vs all 2 |
| run1 | secrets-fast.soft.run1 (1.79) | fnox-lite.soft.run1 (unranked: 2 sessions (< 5)) (10.18) | -8.38 [-8.52, -8.13] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |
| run1-masked | secrets-fast.soft.run1-masked (2.64) | fnox.soft.run1-masked (unranked: 2 sessions (< 5)) (11.88) | -9.16 [-9.57, -8.87] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |
| run5 | secrets-fast.soft.run5 (1.87) | fnox.soft-daemon.run5 (daemon, unranked: 2 sessions (< 5)) (12.33) | -10.46 [-10.67, -10.10] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |
| wrongkey | secrets-fast.soft.wrongkey (1.21) | age.soft.wrongkey (unranked: 2 sessions (< 5)) (4.77) | -3.55 [-3.63, -3.43] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |

### Software mode vs OS keychain rows (shown separately)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all keychain rivals |
|---|---|---|---|---|---|

### Software mode vs passphrase and server rows (informational, outside the claim)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all passphrase/server rivals |
|---|---|---|---|---|---|
| get1 | secrets-fast.soft.get1 (1.44) | gopass.age-agent.get1 (agent, unranked: 2 sessions (< 5)) (16.06) | -14.54 [-14.75, -14.23] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |
| get1big | secrets-fast.soft.get1big (1.51) | gopass.age-agent.get1big (agent, unranked: 2 sessions (< 5)) (16.39) | -14.81 [-15.09, -14.44] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |
| get5 | secrets-fast.soft.get5 (1.50) | gopass.age-agent.get5 (agent, unranked: 2 sessions (< 5); composition) (80.97) | -79.36 [-80.28, -78.61] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |
| miss | secrets-fast.soft.miss (1.32) | gopass.age-agent.miss (agent, unranked: 2 sessions (< 5)) (15.13) | -13.78 [-13.97, -13.59] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |
| run1 | secrets-fast.soft.run1 (1.79) | gopass.age-agent.run1 (agent, unranked: 2 sessions (< 5)) (16.93) | -15.03 [-15.30, -14.71] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |
| run1-masked | secrets-fast.soft.run1-masked (2.64) | psst.password.run1-masked (unranked: 2 sessions (< 5)) (53.38) | -50.89 [-51.37, -49.94] | unresolved: fewer than 5 sessions | unresolved: fewer than 5 sessions |

### Chip mode, cache-free field (same recipient type where one exists)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all cache-free chip (same type) rivals |
|---|---|---|---|---|---|

### Chip mode vs the cache row fnox.se-tag-daemon (shown separately)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all cache rivals |
|---|---|---|---|---|---|

### Every non-win (all sections)

- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1 (1.44) vs age.soft-sed.get1 (unranked: 2 sessions (< 5); composition) (6.82): -5.33 [-5.44, -5.18], margin 0.5; cross-check -5.334 [-5.448, -5.170] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1 (1.44) vs fnox.soft.get1 (unranked: 2 sessions (< 5)) (10.47): -8.99 [-9.24, -8.73], margin 0.5; cross-check -8.993 [-9.231, -8.705] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1 (1.44) vs fnox.soft-daemon.get1 (daemon, unranked: 2 sessions (< 5)) (11.34): -9.87 [-10.13, -9.59], margin 0.5; cross-check -9.873 [-10.116, -9.556] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1 (1.44) vs fnox-lite.soft.get1 (unranked: 2 sessions (< 5)) (9.21): -7.77 [-7.98, -7.54], margin 0.5; cross-check -7.767 [-7.985, -7.531] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1 (1.44) vs sops.soft.get1 (unranked: 2 sessions (< 5)) (33.06): -31.49 [-32.05, -31.01], margin 0.5; cross-check -31.492 [-32.042, -31.005] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1 (1.44) vs passage.soft.get1 (unranked: 2 sessions (< 5)) (21.41): -19.94 [-20.48, -19.41], margin 0.5; cross-check -19.943 [-20.480, -19.396] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1 (1.44) vs pass.gpg.get1 (agent, unranked: 2 sessions (< 5)) (28.48): -27.02 [-27.51, -26.29], margin 0.5; cross-check -27.020 [-27.525, -26.272] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1 (1.44) vs secretspec.sops.get1 (unranked: 2 sessions (< 5)) (43.26): -41.62 [-42.33, -41.34], margin 0.5; cross-check -41.621 [-42.331, -41.326] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1 (1.44) vs secretspec.dotenv-plaintext.get1 (unranked: 2 sessions (< 5)) (7.27): -5.81 [-5.93, -5.64], margin 0.5; cross-check -5.814 [-5.926, -5.618] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1 (1.44) vs varlock.file.get1 (unranked: 2 sessions (< 5)) (77.94): -76.44 [-77.59, -75.21], margin 0.5; cross-check -76.441 [-77.592, -75.120] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1.s500 (1.90) vs fnox.soft.get1.s500 (unranked: 2 sessions (< 5)) (16.41): -14.46 [-14.78, -14.11], margin 0.5; cross-check -14.458 [-14.785, -14.090] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1.s5000 (5.93) vs fnox.soft.get1.s5000 (unranked: 2 sessions (< 5)) (78.43): -72.56 [-73.71, -70.46], margin 0.5; cross-check -72.564 [-73.677, -70.377] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1.scope5 (2.07) vs fnox.soft.get1.scope5 (unranked: 2 sessions (< 5)) (11.00): -8.81 [-9.11, -8.55], margin 0.5; cross-check -8.812 [-9.108, -8.555] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1big (1.51) vs fnox.soft.get1big (unranked: 2 sessions (< 5)) (10.76): -9.15 [-9.34, -8.94], margin 0.5; cross-check -9.150 [-9.356, -8.925] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1big (1.51) vs fnox.soft-daemon.get1big (daemon, unranked: 2 sessions (< 5)) (11.46): -9.92 [-10.27, -9.58], margin 0.5; cross-check -9.919 [-10.283, -9.552] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get1big (1.51) vs sops.soft.get1big (unranked: 2 sessions (< 5)) (33.58): -32.08 [-32.40, -31.41], margin 0.5; cross-check -32.081 [-32.404, -31.399] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get5 (1.50) vs fnox.soft.get5 (unranked: 2 sessions (< 5)) (11.59): -10.11 [-10.32, -9.72], margin 0.5; cross-check -10.108 [-10.342, -9.713] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get5 (1.50) vs fnox.soft-daemon.get5 (daemon, unranked: 2 sessions (< 5)) (11.44): -9.82 [-10.14, -9.63], margin 0.5; cross-check -9.816 [-10.144, -9.632] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get5 (1.50) vs passage.soft.get5 (unranked: 2 sessions (< 5); composition) (107.09): -106.00 [-108.76, -101.80], margin 0.5; cross-check -105.996 [-108.763, -101.661] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.get5 (1.50) vs pass.gpg.get5 (agent, unranked: 2 sessions (< 5); composition) (143.10): -142.42 [-145.80, -136.86], margin 0.5; cross-check -142.419 [-145.742, -136.860] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.miss (1.32) vs fnox.soft.miss (unranked: 2 sessions (< 5)) (9.70): -8.39 [-8.55, -8.16], margin 0.5; cross-check -8.389 [-8.556, -8.165] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.miss (1.32) vs fnox.soft-daemon.miss (daemon, unranked: 2 sessions (< 5)) (9.82): -8.41 [-8.64, -8.27], margin 0.5; cross-check -8.413 [-8.639, -8.244] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.miss (1.32) vs sops.soft.miss (unranked: 2 sessions (< 5)) (33.21): -31.88 [-32.40, -31.19], margin 0.5; cross-check -31.883 [-32.401, -31.186] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.miss (1.32) vs passage.soft.miss (unranked: 2 sessions (< 5)) (12.42): -11.07 [-11.26, -10.87], margin 0.5; cross-check -11.073 [-11.267, -10.865] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.run1 (1.79) vs fnox.soft.run1 (unranked: 2 sessions (< 5)) (11.66): -9.82 [-10.15, -9.49], margin 0.5; cross-check -9.820 [-10.151, -9.506] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.run1 (1.79) vs fnox.soft-daemon.run1 (daemon, unranked: 2 sessions (< 5)) (12.15): -10.29 [-10.54, -10.00], margin 0.5; cross-check -10.295 [-10.541, -9.993] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.run1 (1.79) vs fnox-lite.soft.run1 (unranked: 2 sessions (< 5)) (10.18): -8.38 [-8.52, -8.13], margin 0.5; cross-check -8.380 [-8.522, -8.127] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.run1 (1.79) vs sops.soft.run1 (unranked: 2 sessions (< 5)) (30.80): -28.92 [-29.36, -28.63], margin 0.5; cross-check -28.922 [-29.383, -28.612] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.run1 (1.79) vs secretspec.sops.run1 (unranked: 2 sessions (< 5)) (43.98): -42.18 [-42.80, -41.42], margin 0.5; cross-check -42.176 [-42.901, -41.416] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.run1 (1.79) vs varlock.file.run1 (unranked: 2 sessions (< 5)) (83.70): -81.98 [-83.68, -80.11], margin 0.5; cross-check -81.981 [-83.683, -80.104] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.run1-masked (2.64) vs fnox.soft.run1-masked (unranked: 2 sessions (< 5)) (11.88): -9.16 [-9.57, -8.87], margin 0.5; cross-check -9.157 [-9.568, -8.862] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.run1-masked (2.64) vs fnox.soft-daemon.run1-masked (daemon, unranked: 2 sessions (< 5)) (12.54): -9.90 [-10.08, -9.70], margin 0.5; cross-check -9.898 [-10.085, -9.699] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.run1-masked (2.64) vs varlock.file.run1-masked (unranked: 2 sessions (< 5)) (84.74): -82.01 [-83.86, -80.58], margin 0.5; cross-check -82.006 [-83.880, -80.578] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.run5 (1.87) vs fnox.soft.run5 (unranked: 2 sessions (< 5)) (12.47): -10.55 [-10.82, -10.18], margin 0.5; cross-check -10.550 [-10.831, -10.185] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.run5 (1.87) vs fnox.soft-daemon.run5 (daemon, unranked: 2 sessions (< 5)) (12.33): -10.46 [-10.67, -10.10], margin 0.5; cross-check -10.457 [-10.678, -10.102] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft] secrets-fast.soft.wrongkey (1.21) vs age.soft.wrongkey (unranked: 2 sessions (< 5)) (4.77): -3.55 [-3.63, -3.43], margin 0.5; cross-check -3.553 [-3.629, -3.430] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.get1 (1.44) vs gopass.age-agent.get1 (agent, unranked: 2 sessions (< 5)) (16.06): -14.54 [-14.75, -14.23], margin 0.5; cross-check -14.538 [-14.740, -14.232] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.get1 (1.44) vs psst.password.get1 (unranked: 2 sessions (< 5)) (46.27): -44.95 [-45.46, -44.11], margin 0.5; cross-check -44.952 [-45.433, -44.088] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.get1 (1.44) vs vault.kv2-cli.get1 (server, unranked: 2 sessions (< 5)) (82.53): -81.12 [-82.44, -79.46], margin 0.5; cross-check -81.124 [-82.441, -79.509] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.get1 (1.44) vs vault.kv1-read.get1 (server, unranked: 2 sessions (< 5)) (81.75): -80.37 [-81.69, -78.88], margin 0.5; cross-check -80.372 [-81.637, -78.916] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.get1 (1.44) vs openbao.kv2-cli.get1 (server, unranked: 2 sessions (< 5)) (106.76): -105.30 [-106.26, -104.47], margin 0.5; cross-check -105.298 [-106.308, -104.432] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.get1 (1.44) vs openbao.kv1-read.get1 (server, unranked: 2 sessions (< 5)) (105.67): -104.07 [-105.19, -102.94], margin 0.5; cross-check -104.068 [-105.186, -102.939] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.get1 (1.44) vs keepassxc.default.get1 (unranked: 2 sessions (< 5)) (63.27): -61.83 [-62.56, -61.06], margin 0.5; cross-check -61.832 [-62.563, -60.951] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.get1 (1.44) vs rbw.agent.get1 (agent, unranked: 2 sessions (< 5)) (25.37): -24.08 [-25.43, -22.06], margin 0.5; cross-check -24.080 [-25.430, -22.104] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.get1 (1.44) vs bw.serve.get1 (server, unranked: 2 sessions (< 5); composition) (20.04): -18.61 [-18.94, -18.19], margin 0.5; cross-check -18.611 [-18.938, -18.189] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.get1big (1.51) vs gopass.age-agent.get1big (agent, unranked: 2 sessions (< 5)) (16.39): -14.81 [-15.09, -14.44], margin 0.5; cross-check -14.808 [-15.094, -14.434] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.get5 (1.50) vs gopass.age-agent.get5 (agent, unranked: 2 sessions (< 5); composition) (80.97): -79.36 [-80.28, -78.61], margin 0.5; cross-check -79.361 [-80.238, -78.589] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.miss (1.32) vs gopass.age-agent.miss (agent, unranked: 2 sessions (< 5)) (15.13): -13.78 [-13.97, -13.59], margin 0.5; cross-check -13.781 [-13.962, -13.576] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.miss (1.32) vs vault.kv1-read.miss (server, unranked: 2 sessions (< 5)) (80.94): -79.58 [-81.29, -77.72], margin 0.5; cross-check -79.577 [-81.289, -77.717] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.miss (1.32) vs openbao.kv1-read.miss (server, unranked: 2 sessions (< 5)) (106.44): -104.94 [-106.24, -103.79], margin 0.5; cross-check -104.936 [-106.244, -103.795] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.run1 (1.79) vs gopass.age-agent.run1 (agent, unranked: 2 sessions (< 5)) (16.93): -15.03 [-15.30, -14.71], margin 0.5; cross-check -15.033 [-15.279, -14.695] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.run1 (1.79) vs psst.password.run1 (unranked: 2 sessions (< 5)) (49.70): -47.91 [-48.34, -47.33], margin 0.5; cross-check -47.909 [-48.308, -47.297] A faster, margin 0.500
- unresolved: fewer than 5 sessions [soft-vs-other] secrets-fast.soft.run1-masked (2.64) vs psst.password.run1-masked (unranked: 2 sessions (< 5)) (53.38): -50.89 [-51.37, -49.94], margin 0.5; cross-check -50.891 [-51.458, -49.918] A faster, margin 0.500
- no paired comparison [soft] secrets-fast.soft.get1 (1.44) vs dotenvx.file.get1 (unranked: 2 sessions (< 5)) (1420.83): no pairing (secrets-fast.soft.get1 and dotenvx.file.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft] secrets-fast.soft.run1 (1.79) vs dotenvx.file.run1 (unranked: 2 sessions (< 5)) (324.75): no pairing (secrets-fast.soft.run1 and dotenvx.file.run1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft] secrets-fast.soft.run1-masked (2.64) vs dotenvx.file.run1-masked (unranked: 2 sessions (< 5)) (333.49): no pairing (secrets-fast.soft.run1-masked and dotenvx.file.run1-masked ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft-vs-other] secrets-fast.soft.get1 (1.44) vs gopass.age-noagent.get1 (unranked: 2 sessions (< 5)) (968.28): no pairing (secrets-fast.soft.get1 and gopass.age-noagent.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft-vs-other] secrets-fast.soft.get1 (1.44) vs bw.cli.get1 (server, unranked: 2 sessions (< 5); composition) (917.55): no pairing (secrets-fast.soft.get1 and bw.cli.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes

Cross-check (vps_strict): 58 paired comparisons; max point delta 0.0001 ms (stats.py rounds to 4 dp); max CI-end delta 0.1366 ms; pair-count mismatches 0; verdict disagreements 0
