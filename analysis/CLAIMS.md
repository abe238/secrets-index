# Mode-for-mode claim check, protocol v0.3 (M5 and Air)

Generated 2026-12-02 from the 15 v0.3 sessions per machine (5 main, 5 par20, 5 cold; all 15 kept on both). Verdicts come from `harness/stats.py compare` (imported, paired per-round differences, block bootstrap over sessions and 10-round blocks, 2000 resamples, seed 20261201) and were cross-checked by an independent pairing and bootstrap in `claims.py` (seed 777). Tie rule: a win needs the 95% interval to exclude 0 AND the median difference above both 0.5 ms and 5% of the faster row, with at least 5 kept sessions. "tied" and "inconclusive" both count as tie here.

## Bad news first

**Losses (21 per machine, all against the cache row `fnox.se-tag-daemon`; it keeps resolved values in memory, no expiry).** Each of our three chip rows (se-p256tag, se-tag, se-tagv2) loses on 7 ops. The figures below are for se-p256tag; the other two are within 0.05 ms (par20 within 0.3 ms). Full list per row is in the "Every non-win" sections below.

| op | M5: ours minus daemon, ms [95% CI] | Air: ours minus daemon, ms [95% CI] |
|---|---|---|
| get1 | +1.04 [+0.92, +1.12] (9.05 vs 8.00) | +1.48 [+1.41, +1.52] (8.54 vs 7.15) |
| get1big | +0.98 [+0.86, +1.07] | +1.45 [+1.39, +1.49] |
| get5 | +1.03 [+0.89, +1.15] | +1.49 [+1.43, +1.53] |
| run1 | +0.97 [+0.82, +1.09] | +1.38 [+1.32, +1.44] |
| run1-masked | +2.10 [+2.00, +2.17] | +2.10 [+2.04, +2.16] |
| run5 | +0.93 [+0.84, +1.04] | +1.38 [+1.31, +1.44] |
| par20 | +73.91 [+73.45, +74.20] (93.25 vs 19.83) | +72.46 [+72.26, +72.62] (95.98 vs 23.31) |

We beat the cache row only on `cold` (M5 -65.6 ms, Air -64.2 ms; per PROTOCOL.md:18 a cold sample is the first read after the tool's daemon is stopped and caches deleted; the pre steps themselves are not recorded in session.json) and `miss` (M5 -3.4, Air -2.9; our miss is answered from the names index with no chip read).

**Ties in the claim comparisons: none, on either machine.** The only tie computed is the internal check `secrets-fast.se-tag.get1` (piv-p256) vs `secrets-fast.se-p256tag.get1` (M5 -0.013 [-0.049, +0.030], Air -0.009 [-0.063, +0.037]), which matches FAIRNESS.md M2.

**Closest win (thin margin):** software `wrongkey` vs `age.soft.wrongkey`: M5 -0.67 [-0.70, -0.65], Air -0.60 [-0.62, -0.58], against a 0.5 ms margin. It passes the rule on both machines, but on the Air the point estimate clears the margin by only 0.10 ms.

**No paired comparison possible (protocol gives no verdict; stats.py refuses because the rows ran in different passes).** These rivals ran in the slow pass (pilot median over 250 ms), ours in the fast pass. Their session-median ranges do not overlap ours (60x to 200x slower), but this is NOT a protocol verdict and they are not counted as wins:
- M5 software: `dotenvx.file.get1` (sessions 433.47..704.45 ms vs ours 3.08..3.30), `dotenvx.npm-node.get1` (507.72..842.57), `pass.gpg.cold` (agent; 388.28..546.24 vs ours 3.16..4.22), `pass.gpg.get5` (composition; 206.02..219.04 vs ours 3.11..3.36; slow pass in seed23 only, fast in the other four sessions, so stats.py refuses the pair). Also informational: `gopass.age-noagent.get1` (333.70, passphrase).
- Air software: `dotenvx.file.get1` (475.81..476.37 vs ours 2.92..2.95), `dotenvx.npm-node.get1` (563.86..565.00). Informational: `gopass.age-noagent.get1` (330.85). On the Air `pass.gpg.cold` and `pass.gpg.get5` ran in the fast pass and are paired wins.

**Ops where a claim cannot be stated at all:**
- `dump`, both modes, both machines: there is no secrets-fast dump row. Rivals have one (fastest software dump `age.soft.dump` 3.79 ms M5; fastest chip dump `fnox.se-tag-daemon.dump` 8.15 ms, cache-free `age.se-tag.dump` 16.21 ms). The age and rage chip rows exist ONLY as dump rows, so they never meet us.
- Chip `wrongkey`: we have `secrets-fast.se-tag.wrongkey`, no chip rival has a wrongkey row.
- Chip scale shapes (get1.s500, s5000, scope5): no chip rows exist for anyone.
- Chip `cold`: our only cold chip row is `secrets-fast.se-tag.cold`, recipient type piv-p256, while `fnox.se-tag.cold` is p256tag. This breaks PROTOCOL.md:25 (same recipient type). Win is large (M5 -9.40, Air -7.39) and the piv-p256 vs p256tag effect measured on get1 is nil, but it is a cross-type comparison.

**Cross-check result:** stats.py and the independent code agree on every paired comparison: 0 verdict disagreements, 0 pair-count mismatches, point medians identical to 4 decimals (M5 205 paired comparisons, Air 208; each comparison pools up to 1500 paired rounds). Largest interval-end difference (different bootstrap seed): M5 0.16 ms on `se-tag.cold` vs `fnox.se-tag-daemon.cold` (interval about -67 to -65 ms), Air 0.05 ms. The stats.py CLI reproduced the imported results on three spot checks. FAIRNESS.md anchors reproduced exactly (soft get1 vs fnox.soft -3.46 [-3.55, -3.38]; se-p256tag vs daemon +1.04 [0.92, 1.12]). Margins come from stats.py's medians, which the earlier recomputes matched on all 181 rows per machine. Since every pair agreed, both are used as final; nothing is marked unresolved.

## Per machine, per mode: does the headline hold?

Summary: none of the four headlines holds as worded; none fails; all four **need a qualifier** (named below). Software: "fastest outright" cannot cover dump (no author row). Chip: it needs the named field (fnox and sops only), the cold cross-type footnote and the miss footnote, and the cache row shown beside it.

**M5, software mode ("secrets-fast is fastest outright"): NEEDS A QUALIFIER.** Of the 51 software-mode rival rows, 8 are dump rows that never meet us (no author dump row). Of the other 43, the default build (`secrets-fast.soft`) wins all 39 paired comparisons (incl. resident `fnox.soft-daemon` and `pass.gpg`, and the unencrypted-store `secretspec.dotenv-plaintext`), and 4 are unpaired slow-pass rows. Ops: cold, get1, get1.s500, get1.s5000, get1.scope5, get1big, get5, miss, par20, run1, run1-masked, run5, wrongkey. Qualifiers required: (1) "per measured op; dump not measured"; (2) name the build: default build wins, the `--no-default-features` build is a further ~1 ms faster; (3) four slow-pass rivals are not paired (dotenvx get1 x2, pass.gpg cold and get5), ahead only by median; (4) "software mode" = unencrypted key file at rest (the author has no working passphrase row); (5) we keep a names-only index file (FAIRNESS M4). OS keychain shown separately: wins vs `security.keychain-file` on get1 (-3.44), miss (-5.14), par20 (-15.86), the only ops it has.

**Air, software mode: NEEDS A QUALIFIER** (same qualifiers). Of 51 rival rows, 8 dump rows never meet us; of the other 43, 41 are paired wins and only the two dotenvx get1 rows are unpaired (pass.gpg paired and won). wrongkey margin is the thinnest anywhere (-0.60 vs 0.5). Keychain: wins on get1 (-3.36), miss (-4.83), par20 (-13.14). Extra Air caveat (FAIRNESS M1): the Air cases file (sha 1b180d98) was not readable, so Air rows' modes are taken from session.json metadata only, not from the file that ran.

**M5, chip mode ("fastest of the tools that use the chip on every read and keep no plaintext in memory"): NEEDS A QUALIFIER.** Against the cache-free field (fnox.se-tag, fnox.se-tagv2, sops.se-tag, sops.se-tagv2), same-recipient-type pairs, we win get1 (-8.74), get1big, get5 (-52.0), miss, par20 (-25.7), run1, run1-masked, run5; cross-type pairs also all win. Qualifiers required: (1) name the field: in the measured ops it is only fnox and sops (age/rage chip rows are dump-only; varlock, psst, secretspec keyring and dotenvx OS store were skipped); (2) "per measured op": no dump, no chip wrongkey rival, cold only via a cross-type (piv-p256) author row; (3) `miss` should be dropped or footnoted, because our miss is answered from the names index without using the chip, so it is not a chip read; (4) "keep no plaintext in memory" is true of values and keys, but we keep a names-only index on disk (M4); (5) use the se-p256tag rows (same recipient type as fnox and sops). The cache row `fnox.se-tag-daemon` must be shown next to it: it beats us on 7 of 9 ops (all losses above).

**Air, chip mode: NEEDS A QUALIFIER**, same qualifiers as the M5 (cache-free wins: get1 -7.74, get5 -47.2, par20 -31.7, cold -7.39 cross-type), plus the M1 caveat. The cache row beats us on the same 7 ops, by larger margins on single reads (+1.4 to +1.5 ms) than on the M5 (+0.9 to +1.0 ms).

**Would either chip headline hold WITHOUT the "keep no plaintext in memory" restriction?** No, on both machines: it fails against `fnox.se-tag-daemon` on get1, get1big, get5, run1, run1-masked, run5 and par20.

## Mode buckets used (181 rows per machine, every row in exactly one bucket)

ours-soft 22 (secrets-fast.soft*, incl. nodefault and the composition shcomp row, not compared), ours-chip 27 (secrets-fast.se-*), author-other 9 (secrets-bash.*, secrets-fast.pwkey; not rivals), rival-soft 51 (key at rest "plaintext file", any resident), rival-chip 34 (Secure Enclave, resident none), rival-chip-cache 10 (fnox.se-tag-daemon.*), rival-keychain 3 (security.keychain-file.*), rival-other 21 (passphrase-wrapped, server), floor 4. Recipient types (session.json notes): secrets-fast.se-tag piv-p256, se-p256tag p256tag, se-tagv2 p256tagv2; fnox.se-tag and sops.se-tag p256tag; fnox.se-tagv2 and sops.se-tagv2 p256tagv2; fnox.se-tag-daemon p256tag.

Rival composition rows (unranked) were compared too and all lost to us where paired: age.soft-sed.get1, passage.soft.get5, gopass.age-agent.get5, pass.gpg.get5 (Air only).

Not done: no new measurement was run. Nothing under `results/v03` or `harness/` changed (checked: `find results/v03 harness -newer v03/verify/claims.py` is empty; the pre-existing `harness/__pycache__` kept its earlier mtimes, scripts ran with `-I -B`). Ran no no coord.py, secrets tool, keychain or Secure Enclave command. Files: `claims.py` (computation), `claims_report.py` (tables), `claims_m5.json`, `claims_air.json`, `claims_m5.log`, `claims_air.log`, `claims_tables.md` (the tables below).

# Tables (generated by claims_report.py)

Columns: "our row" with its median of session medians; "best rival" is the lowest-median rival in that mode and shape; "worst verdict" is the worst result across every rival in that mode and shape (LOSS, then tie, then unpaired, then win).

## M5  (sessions kept: 15 of 15; buckets {'floor': 4, 'ours-soft': 22, 'ours-chip': 27, 'author-other': 9, 'rival-soft': 51, 'rival-other': 21, 'rival-chip': 34, 'rival-chip-cache': 10, 'rival-keychain': 3})

### Software mode (plaintext key file), every rival in that key mode incl. resident ones

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all software-mode rivals |
|---|---|---|---|---|---|
| cold | secrets-fast.soft.cold (3.69) | fnox.soft.cold (7.22) | -3.59 [-4.04, -3.26] | win | no paired comparison vs pass.gpg.cold (agent) no pairing (secrets-fast.soft.cold and pass.gpg.cold ran in different passes (fast vs slow); no paired comparison) |
| get1 | secrets-fast.soft-nodefault.get1 (2.13) | secretspec.dotenv-plaintext.get1 (5.14) | -3.01 [-3.11, -2.93] | win | no paired comparison vs dotenvx.file.get1 no pairing (secrets-fast.soft-nodefault.get1 and dotenvx.file.get1 ran in different passes (fast vs slow); no paired comparison) |
| get1 | secrets-fast.soft.get1 (3.24) | secretspec.dotenv-plaintext.get1 (5.14) | -1.93 [-2.01, -1.86] | win | no paired comparison vs dotenvx.file.get1 no pairing (secrets-fast.soft.get1 and dotenvx.file.get1 ran in different passes (fast vs slow); no paired comparison) |
| get1.s500 | secrets-fast.soft.get1.s500 (3.34) | fnox.soft.get1.s500 (8.07) | -4.80 [-4.95, -4.70] | win | win vs all 1 |
| get1.s5000 | secrets-fast.soft.get1.s5000 (4.56) | fnox.soft.get1.s5000 (23.11) | -18.56 [-18.98, -18.20] | win | win vs all 1 |
| get1.scope5 | secrets-fast.soft.get1.scope5 (3.27) | fnox.soft.get1.scope5 (6.76) | -3.51 [-3.61, -3.43] | win | win vs all 1 |
| get1big | secrets-fast.soft-nodefault.get1big (2.12) | fnox.soft.get1big (6.66) | -4.49 [-4.62, -4.38] | win | win vs all 3 |
| get1big | secrets-fast.soft.get1big (3.22) | fnox.soft.get1big (6.66) | -3.43 [-3.54, -3.33] | win | win vs all 3 |
| get5 | secrets-fast.soft-nodefault.get5 (2.13) | fnox.soft.get5 (6.92) | -4.79 [-4.93, -4.67] | win | no paired comparison vs pass.gpg.get5 (agent, unranked: composition) no pairing (secrets-fast.soft-nodefault.get5 and pass.gpg.get5 ran in different passes (fast vs slow); no paired comparison) |
| get5 | secrets-fast.soft.get5 (3.21) | fnox.soft.get5 (6.92) | -3.70 [-3.85, -3.61] | win | no paired comparison vs pass.gpg.get5 (agent, unranked: composition) no pairing (secrets-fast.soft.get5 and pass.gpg.get5 ran in different passes (fast vs slow); no paired comparison) |
| miss | secrets-fast.soft-nodefault.miss (1.97) | fnox.soft.miss (6.48) | -4.50 [-4.64, -4.40] | win | win vs all 4 |
| miss | secrets-fast.soft.miss (3.02) | fnox.soft.miss (6.48) | -3.42 [-3.57, -3.33] | win | win vs all 4 |
| par20 | secrets-fast.soft-nodefault.par20 (6.06) | fnox.soft.par20 (16.04) | -9.26 [-9.81, -8.74] | win | win vs all 2 |
| par20 | secrets-fast.soft.par20 (8.31) | fnox.soft.par20 (16.04) | -7.09 [-7.46, -6.51] | win | win vs all 2 |
| run1 | secrets-fast.soft-nodefault.run1 (3.58) | fnox.soft.run1 (8.28) | -4.73 [-4.88, -4.60] | win | win vs all 6 |
| run1 | secrets-fast.soft.run1 (4.70) | fnox.soft.run1 (8.28) | -3.65 [-3.79, -3.53] | win | win vs all 6 |
| run1-masked | secrets-fast.soft-nodefault.run1-masked (4.58) | fnox.soft.run1-masked (8.43) | -3.82 [-3.95, -3.69] | win | win vs all 4 |
| run1-masked | secrets-fast.soft.run1-masked (5.82) | fnox.soft.run1-masked (8.43) | -2.62 [-2.73, -2.53] | win | win vs all 4 |
| run5 | secrets-fast.soft-nodefault.run5 (3.59) | fnox.soft.run5 (8.63) | -4.99 [-5.13, -4.91] | win | win vs all 2 |
| run5 | secrets-fast.soft.run5 (4.75) | fnox.soft.run5 (8.63) | -3.91 [-4.02, -3.83] | win | win vs all 2 |
| wrongkey | secrets-fast.soft.wrongkey (3.04) | age.soft.wrongkey (3.69) | -0.67 [-0.70, -0.65] | win | win vs all 1 |

### Software mode vs OS keychain rows (shown separately)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all keychain rivals |
|---|---|---|---|---|---|
| get1 | secrets-fast.soft-nodefault.get1 (2.13) | security.keychain-file.get1 (daemon) (6.64) | -4.50 [-4.61, -4.43] | win | win vs all 1 |
| get1 | secrets-fast.soft.get1 (3.24) | security.keychain-file.get1 (daemon) (6.64) | -3.44 [-3.51, -3.38] | win | win vs all 1 |
| miss | secrets-fast.soft-nodefault.miss (1.97) | security.keychain-file.miss (daemon) (8.18) | -6.22 [-6.32, -6.10] | win | win vs all 1 |
| miss | secrets-fast.soft.miss (3.02) | security.keychain-file.miss (daemon) (8.18) | -5.14 [-5.26, -5.03] | win | win vs all 1 |
| par20 | secrets-fast.soft-nodefault.par20 (6.06) | security.keychain-file.par20 (daemon) (24.97) | -18.73 [-20.17, -16.77] | win | win vs all 1 |
| par20 | secrets-fast.soft.par20 (8.31) | security.keychain-file.par20 (daemon) (24.97) | -15.86 [-17.11, -14.52] | win | win vs all 1 |

### Software mode vs passphrase and server rows (informational, outside the claim)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all passphrase/server rivals |
|---|---|---|---|---|---|
| get1 | secrets-fast.soft-nodefault.get1 (2.13) | gopass.age-agent.get1 (agent) (8.32) | -6.17 [-6.35, -6.05] | win | no paired comparison vs gopass.age-noagent.get1 no pairing (secrets-fast.soft-nodefault.get1 and gopass.age-noagent.get1 ran in different passes (fast vs slow); no paired comparison) |
| get1 | secrets-fast.soft.get1 (3.24) | gopass.age-agent.get1 (agent) (8.32) | -5.14 [-5.27, -5.01] | win | no paired comparison vs gopass.age-noagent.get1 no pairing (secrets-fast.soft.get1 and gopass.age-noagent.get1 ran in different passes (fast vs slow); no paired comparison) |
| get1big | secrets-fast.soft-nodefault.get1big (2.12) | gopass.age-agent.get1big (agent) (8.37) | -6.29 [-6.46, -6.15] | win | win vs all 1 |
| get1big | secrets-fast.soft.get1big (3.22) | gopass.age-agent.get1big (agent) (8.37) | -5.22 [-5.36, -5.10] | win | win vs all 1 |
| get5 | secrets-fast.soft-nodefault.get5 (2.13) | gopass.age-agent.get5 (agent, unranked: composition) (48.48) | -46.14 [-47.50, -45.21] | win | win vs all 1 |
| get5 | secrets-fast.soft.get5 (3.21) | gopass.age-agent.get5 (agent, unranked: composition) (48.48) | -45.03 [-46.37, -44.15] | win | win vs all 1 |
| miss | secrets-fast.soft-nodefault.miss (1.97) | gopass.age-agent.miss (agent) (8.14) | -6.12 [-6.29, -5.98] | win | win vs all 3 |
| miss | secrets-fast.soft.miss (3.02) | gopass.age-agent.miss (agent) (8.14) | -5.07 [-5.26, -4.94] | win | win vs all 3 |
| run1 | secrets-fast.soft-nodefault.run1 (3.58) | gopass.age-agent.run1 (agent) (10.74) | -7.12 [-7.29, -6.97] | win | win vs all 2 |
| run1 | secrets-fast.soft.run1 (4.70) | gopass.age-agent.run1 (agent) (10.74) | -6.02 [-6.19, -5.89] | win | win vs all 2 |
| run1-masked | secrets-fast.soft-nodefault.run1-masked (4.58) | psst.password.run1-masked (20.30) | -15.66 [-16.23, -15.34] | win | win vs all 1 |
| run1-masked | secrets-fast.soft.run1-masked (5.82) | psst.password.run1-masked (20.30) | -14.51 [-15.02, -14.18] | win | win vs all 1 |

### Chip mode, cache-free field (same recipient type where one exists)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all cache-free chip (same type) rivals |
|---|---|---|---|---|---|
| cold | secrets-fast.se-tag.cold (9.49) | fnox.se-tag.cold [cross-type piv-p256 vs p256tag] (18.99) | -9.40 [-10.43, -8.56] | win | win vs all 1 |
| get1 | secrets-fast.se-p256tag.get1 (9.05) | fnox.se-tag.get1 (17.90) | -8.74 [-8.95, -8.56] | win | win vs all 2 |
| get1 | secrets-fast.se-tag.get1 (9.02) | fnox.se-tagv2.get1 [cross-type piv-p256 vs p256tagv2] (17.88) | -8.81 [-9.05, -8.57] | win | win vs all 4 |
| get1 | secrets-fast.se-tagv2.get1 (8.99) | fnox.se-tagv2.get1 (17.88) | -8.80 [-8.99, -8.56] | win | win vs all 2 |
| get1big | secrets-fast.se-p256tag.get1big (9.01) | fnox.se-tag.get1big (17.86) | -8.77 [-8.95, -8.56] | win | win vs all 2 |
| get1big | secrets-fast.se-tag.get1big (9.05) | fnox.se-tagv2.get1big [cross-type piv-p256 vs p256tagv2] (17.73) | -8.79 [-8.99, -8.63] | win | win vs all 4 |
| get1big | secrets-fast.se-tagv2.get1big (8.97) | fnox.se-tagv2.get1big (17.73) | -8.82 [-9.02, -8.61] | win | win vs all 2 |
| get5 | secrets-fast.se-p256tag.get5 (9.06) | fnox.se-tag.get5 (61.26) | -52.00 [-52.63, -51.43] | win | win vs all 1 |
| get5 | secrets-fast.se-tag.get5 (9.07) | fnox.se-tag.get5 [cross-type piv-p256 vs p256tag] (61.26) | -52.04 [-52.64, -51.47] | win | win vs all 2 |
| get5 | secrets-fast.se-tagv2.get5 (9.01) | fnox.se-tagv2.get5 (61.36) | -51.83 [-52.60, -51.34] | win | win vs all 1 |
| miss | secrets-fast.se-p256tag.miss (3.07) | fnox.se-tag.miss (6.53) | -3.42 [-3.52, -3.32] | win | win vs all 2 |
| miss | secrets-fast.se-tag.miss (3.06) | fnox.se-tagv2.miss [cross-type piv-p256 vs p256tagv2] (6.50) | -3.43 [-3.54, -3.32] | win | win vs all 4 |
| miss | secrets-fast.se-tagv2.miss (3.04) | fnox.se-tagv2.miss (6.50) | -3.43 [-3.55, -3.33] | win | win vs all 2 |
| par20 | secrets-fast.se-p256tag.par20 (93.25) | fnox.se-tag.par20 (119.56) | -25.72 [-27.02, -24.81] | win | win vs all 1 |
| par20 | secrets-fast.se-tag.par20 (93.11) | fnox.se-tagv2.par20 [cross-type piv-p256 vs p256tagv2] (118.68) | -25.32 [-26.42, -24.37] | win | win vs all 2 |
| par20 | secrets-fast.se-tagv2.par20 (93.32) | fnox.se-tagv2.par20 (118.68) | -25.08 [-26.32, -24.05] | win | win vs all 1 |
| run1 | secrets-fast.se-p256tag.run1 (10.53) | fnox.se-tag.run1 (19.36) | -8.91 [-9.09, -8.75] | win | win vs all 2 |
| run1 | secrets-fast.se-tag.run1 (10.52) | fnox.se-tag.run1 [cross-type piv-p256 vs p256tag] (19.36) | -8.92 [-9.11, -8.76] | win | win vs all 4 |
| run1 | secrets-fast.se-tagv2.run1 (10.55) | fnox.se-tagv2.run1 (19.62) | -8.93 [-9.16, -8.73] | win | win vs all 2 |
| run1-masked | secrets-fast.se-p256tag.run1-masked (11.77) | fnox.se-tag.run1-masked (19.66) | -7.80 [-7.98, -7.63] | win | win vs all 1 |
| run1-masked | secrets-fast.se-tag.run1-masked (11.76) | fnox.se-tagv2.run1-masked [cross-type piv-p256 vs p256tagv2] (19.59) | -7.87 [-8.05, -7.73] | win | win vs all 2 |
| run1-masked | secrets-fast.se-tagv2.run1-masked (11.87) | fnox.se-tagv2.run1-masked (19.59) | -7.81 [-7.96, -7.67] | win | win vs all 1 |
| run5 | secrets-fast.se-p256tag.run5 (10.61) | fnox.se-tag.run5 (62.86) | -51.99 [-52.63, -51.38] | win | win vs all 1 |
| run5 | secrets-fast.se-tag.run5 (10.61) | fnox.se-tagv2.run5 [cross-type piv-p256 vs p256tagv2] (62.85) | -51.92 [-52.51, -51.52] | win | win vs all 2 |
| run5 | secrets-fast.se-tagv2.run5 (10.53) | fnox.se-tagv2.run5 (62.85) | -52.03 [-52.71, -51.41] | win | win vs all 1 |

### Chip mode vs the cache row fnox.se-tag-daemon (shown separately)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all cache rivals |
|---|---|---|---|---|---|
| cold | secrets-fast.se-tag.cold (9.49) | fnox.se-tag-daemon.cold (daemon) (75.25) | -65.64 [-67.10, -64.61] | win | win vs all 1 |
| get1 | secrets-fast.se-p256tag.get1 (9.05) | fnox.se-tag-daemon.get1 (daemon) (8.00) | +1.04 [+0.92, +1.12] | LOSS | LOSS |
| get1 | secrets-fast.se-tag.get1 (9.02) | fnox.se-tag-daemon.get1 (daemon) (8.00) | +1.01 [+0.87, +1.12] | LOSS | LOSS |
| get1 | secrets-fast.se-tagv2.get1 (8.99) | fnox.se-tag-daemon.get1 (daemon) (8.00) | +1.01 [+0.88, +1.11] | LOSS | LOSS |
| get1big | secrets-fast.se-p256tag.get1big (9.01) | fnox.se-tag-daemon.get1big (daemon) (8.07) | +0.98 [+0.86, +1.07] | LOSS | LOSS |
| get1big | secrets-fast.se-tag.get1big (9.05) | fnox.se-tag-daemon.get1big (daemon) (8.07) | +1.00 [+0.89, +1.08] | LOSS | LOSS |
| get1big | secrets-fast.se-tagv2.get1big (8.97) | fnox.se-tag-daemon.get1big (daemon) (8.07) | +1.00 [+0.86, +1.13] | LOSS | LOSS |
| get5 | secrets-fast.se-p256tag.get5 (9.06) | fnox.se-tag-daemon.get5 (daemon) (8.00) | +1.03 [+0.89, +1.15] | LOSS | LOSS |
| get5 | secrets-fast.se-tag.get5 (9.07) | fnox.se-tag-daemon.get5 (daemon) (8.00) | +1.01 [+0.88, +1.11] | LOSS | LOSS |
| get5 | secrets-fast.se-tagv2.get5 (9.01) | fnox.se-tag-daemon.get5 (daemon) (8.00) | +1.03 [+0.86, +1.14] | LOSS | LOSS |
| miss | secrets-fast.se-p256tag.miss (3.07) | fnox.se-tag-daemon.miss (daemon) (6.47) | -3.39 [-3.51, -3.30] | win | win vs all 1 |
| miss | secrets-fast.se-tag.miss (3.06) | fnox.se-tag-daemon.miss (daemon) (6.47) | -3.43 [-3.57, -3.34] | win | win vs all 1 |
| miss | secrets-fast.se-tagv2.miss (3.04) | fnox.se-tag-daemon.miss (daemon) (6.47) | -3.41 [-3.53, -3.32] | win | win vs all 1 |
| par20 | secrets-fast.se-p256tag.par20 (93.25) | fnox.se-tag-daemon.par20 (daemon) (19.83) | +73.91 [+73.45, +74.20] | LOSS | LOSS |
| par20 | secrets-fast.se-tag.par20 (93.11) | fnox.se-tag-daemon.par20 (daemon) (19.83) | +73.63 [+73.21, +74.01] | LOSS | LOSS |
| par20 | secrets-fast.se-tagv2.par20 (93.32) | fnox.se-tag-daemon.par20 (daemon) (19.83) | +73.88 [+73.37, +74.35] | LOSS | LOSS |
| run1 | secrets-fast.se-p256tag.run1 (10.53) | fnox.se-tag-daemon.run1 (daemon) (9.57) | +0.97 [+0.82, +1.09] | LOSS | LOSS |
| run1 | secrets-fast.se-tag.run1 (10.52) | fnox.se-tag-daemon.run1 (daemon) (9.57) | +0.95 [+0.84, +1.09] | LOSS | LOSS |
| run1 | secrets-fast.se-tagv2.run1 (10.55) | fnox.se-tag-daemon.run1 (daemon) (9.57) | +0.93 [+0.84, +1.03] | LOSS | LOSS |
| run1-masked | secrets-fast.se-p256tag.run1-masked (11.77) | fnox.se-tag-daemon.run1-masked (daemon) (9.70) | +2.10 [+2.00, +2.17] | LOSS | LOSS |
| run1-masked | secrets-fast.se-tag.run1-masked (11.76) | fnox.se-tag-daemon.run1-masked (daemon) (9.70) | +2.07 [+1.96, +2.18] | LOSS | LOSS |
| run1-masked | secrets-fast.se-tagv2.run1-masked (11.87) | fnox.se-tag-daemon.run1-masked (daemon) (9.70) | +2.09 [+2.01, +2.18] | LOSS | LOSS |
| run5 | secrets-fast.se-p256tag.run5 (10.61) | fnox.se-tag-daemon.run5 (daemon) (9.64) | +0.93 [+0.84, +1.04] | LOSS | LOSS |
| run5 | secrets-fast.se-tag.run5 (10.61) | fnox.se-tag-daemon.run5 (daemon) (9.64) | +0.94 [+0.82, +1.01] | LOSS | LOSS |
| run5 | secrets-fast.se-tagv2.run5 (10.53) | fnox.se-tag-daemon.run5 (daemon) (9.64) | +0.95 [+0.82, +1.06] | LOSS | LOSS |

### Every non-win (all sections)

- LOSS [chip-vs-cache] secrets-fast.se-p256tag.get1 (9.05) vs fnox.se-tag-daemon.get1 (daemon) (8.00): +1.04 [+0.92, +1.12], margin 0.5; cross-check +1.041 [+0.924, +1.124] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-p256tag.get1big (9.01) vs fnox.se-tag-daemon.get1big (daemon) (8.07): +0.98 [+0.86, +1.07], margin 0.5; cross-check +0.977 [+0.852, +1.065] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-p256tag.get5 (9.06) vs fnox.se-tag-daemon.get5 (daemon) (8.00): +1.03 [+0.89, +1.15], margin 0.5; cross-check +1.033 [+0.892, +1.154] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-p256tag.par20 (93.25) vs fnox.se-tag-daemon.par20 (daemon) (19.83): +73.91 [+73.45, +74.20], margin 0.9916; cross-check +73.912 [+73.448, +74.198] B faster, margin 0.992
- LOSS [chip-vs-cache] secrets-fast.se-p256tag.run1 (10.53) vs fnox.se-tag-daemon.run1 (daemon) (9.57): +0.97 [+0.82, +1.09], margin 0.5; cross-check +0.967 [+0.816, +1.090] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-p256tag.run1-masked (11.77) vs fnox.se-tag-daemon.run1-masked (daemon) (9.70): +2.10 [+2.00, +2.17], margin 0.5; cross-check +2.101 [+1.994, +2.166] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-p256tag.run5 (10.61) vs fnox.se-tag-daemon.run5 (daemon) (9.64): +0.93 [+0.84, +1.04], margin 0.5; cross-check +0.930 [+0.836, +1.034] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tag.get1 (9.02) vs fnox.se-tag-daemon.get1 (daemon) (8.00): +1.01 [+0.87, +1.12], margin 0.5; cross-check +1.009 [+0.874, +1.120] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tag.get1big (9.05) vs fnox.se-tag-daemon.get1big (daemon) (8.07): +1.00 [+0.89, +1.08], margin 0.5; cross-check +0.997 [+0.887, +1.082] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tag.get5 (9.07) vs fnox.se-tag-daemon.get5 (daemon) (8.00): +1.01 [+0.88, +1.11], margin 0.5; cross-check +1.013 [+0.875, +1.113] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tag.par20 (93.11) vs fnox.se-tag-daemon.par20 (daemon) (19.83): +73.63 [+73.21, +74.01], margin 0.9916; cross-check +73.633 [+73.241, +74.006] B faster, margin 0.992
- LOSS [chip-vs-cache] secrets-fast.se-tag.run1 (10.52) vs fnox.se-tag-daemon.run1 (daemon) (9.57): +0.95 [+0.84, +1.09], margin 0.5; cross-check +0.946 [+0.832, +1.091] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tag.run1-masked (11.76) vs fnox.se-tag-daemon.run1-masked (daemon) (9.70): +2.07 [+1.96, +2.18], margin 0.5; cross-check +2.068 [+1.951, +2.181] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tag.run5 (10.61) vs fnox.se-tag-daemon.run5 (daemon) (9.64): +0.94 [+0.82, +1.01], margin 0.5; cross-check +0.943 [+0.833, +1.011] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tagv2.get1 (8.99) vs fnox.se-tag-daemon.get1 (daemon) (8.00): +1.01 [+0.88, +1.11], margin 0.5; cross-check +1.012 [+0.880, +1.114] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tagv2.get1big (8.97) vs fnox.se-tag-daemon.get1big (daemon) (8.07): +1.00 [+0.86, +1.13], margin 0.5; cross-check +1.001 [+0.875, +1.135] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tagv2.get5 (9.01) vs fnox.se-tag-daemon.get5 (daemon) (8.00): +1.03 [+0.86, +1.14], margin 0.5; cross-check +1.030 [+0.860, +1.142] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tagv2.par20 (93.32) vs fnox.se-tag-daemon.par20 (daemon) (19.83): +73.88 [+73.37, +74.35], margin 0.9916; cross-check +73.882 [+73.387, +74.337] B faster, margin 0.992
- LOSS [chip-vs-cache] secrets-fast.se-tagv2.run1 (10.55) vs fnox.se-tag-daemon.run1 (daemon) (9.57): +0.93 [+0.84, +1.03], margin 0.5; cross-check +0.929 [+0.829, +1.033] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tagv2.run1-masked (11.87) vs fnox.se-tag-daemon.run1-masked (daemon) (9.70): +2.09 [+2.01, +2.18], margin 0.5; cross-check +2.090 [+2.013, +2.178] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tagv2.run5 (10.53) vs fnox.se-tag-daemon.run5 (daemon) (9.64): +0.95 [+0.82, +1.06], margin 0.5; cross-check +0.949 [+0.818, +1.057] B faster, margin 0.500
- tie [anchor] secrets-fast.se-tag.get1 (9.02) vs secrets-fast.se-p256tag.get1 (9.05): -0.01 [-0.05, +0.03], margin 0.5; cross-check -0.013 [-0.049, +0.028] tied, margin 0.500
- no paired comparison [soft] secrets-fast.soft-nodefault.get1 (2.13) vs dotenvx.file.get1 (455.92): no pairing (secrets-fast.soft-nodefault.get1 and dotenvx.file.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft] secrets-fast.soft-nodefault.get1 (2.13) vs dotenvx.npm-node.get1 (531.84): no pairing (secrets-fast.soft-nodefault.get1 and dotenvx.npm-node.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft] secrets-fast.soft-nodefault.get5 (2.13) vs pass.gpg.get5 (agent, unranked: composition) (207.57): no pairing (secrets-fast.soft-nodefault.get5 and pass.gpg.get5 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft] secrets-fast.soft.cold (3.69) vs pass.gpg.cold (agent) (453.67): no pairing (secrets-fast.soft.cold and pass.gpg.cold ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft] secrets-fast.soft.get1 (3.24) vs dotenvx.file.get1 (455.92): no pairing (secrets-fast.soft.get1 and dotenvx.file.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft] secrets-fast.soft.get1 (3.24) vs dotenvx.npm-node.get1 (531.84): no pairing (secrets-fast.soft.get1 and dotenvx.npm-node.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft] secrets-fast.soft.get5 (3.21) vs pass.gpg.get5 (agent, unranked: composition) (207.57): no pairing (secrets-fast.soft.get5 and pass.gpg.get5 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft-vs-other] secrets-fast.soft-nodefault.get1 (2.13) vs gopass.age-noagent.get1 (333.70): no pairing (secrets-fast.soft-nodefault.get1 and gopass.age-noagent.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft-vs-other] secrets-fast.soft.get1 (3.24) vs gopass.age-noagent.get1 (333.70): no pairing (secrets-fast.soft.get1 and gopass.age-noagent.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes

Cross-check (m5): 205 paired comparisons; max point delta 0.0001 ms (stats.py rounds to 4 dp); max CI-end delta 0.1636 ms; pair-count mismatches 0; verdict disagreements 0

## AIR  (sessions kept: 15 of 15; buckets {'floor': 4, 'ours-soft': 22, 'ours-chip': 27, 'author-other': 9, 'rival-soft': 51, 'rival-other': 21, 'rival-chip': 34, 'rival-chip-cache': 10, 'rival-keychain': 3})

### Software mode (plaintext key file), every rival in that key mode incl. resident ones

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all software-mode rivals |
|---|---|---|---|---|---|
| cold | secrets-fast.soft.cold (2.94) | fnox.soft.cold (5.67) | -2.71 [-2.74, -2.68] | win | win vs all 3 |
| get1 | secrets-fast.soft-nodefault.get1 (1.98) | secretspec.dotenv-plaintext.get1 (4.51) | -2.49 [-2.56, -2.38] | win | no paired comparison vs dotenvx.file.get1 no pairing (secrets-fast.soft-nodefault.get1 and dotenvx.file.get1 ran in different passes (fast vs slow); no paired comparison) |
| get1 | secrets-fast.soft.get1 (2.92) | secretspec.dotenv-plaintext.get1 (4.51) | -1.56 [-1.63, -1.45] | win | no paired comparison vs dotenvx.file.get1 no pairing (secrets-fast.soft.get1 and dotenvx.file.get1 ran in different passes (fast vs slow); no paired comparison) |
| get1.s500 | secrets-fast.soft.get1.s500 (3.07) | fnox.soft.get1.s500 (7.38) | -4.30 [-4.33, -4.28] | win | win vs all 1 |
| get1.s5000 | secrets-fast.soft.get1.s5000 (4.31) | fnox.soft.get1.s5000 (22.64) | -18.34 [-18.38, -18.30] | win | win vs all 1 |
| get1.scope5 | secrets-fast.soft.get1.scope5 (3.01) | fnox.soft.get1.scope5 (6.00) | -2.97 [-3.00, -2.94] | win | win vs all 1 |
| get1big | secrets-fast.soft-nodefault.get1big (1.98) | fnox.soft.get1big (5.85) | -3.88 [-3.90, -3.85] | win | win vs all 3 |
| get1big | secrets-fast.soft.get1big (2.93) | fnox.soft.get1big (5.85) | -2.94 [-2.97, -2.90] | win | win vs all 3 |
| get5 | secrets-fast.soft-nodefault.get5 (2.00) | fnox.soft.get5 (6.24) | -4.23 [-4.26, -4.20] | win | win vs all 4 |
| get5 | secrets-fast.soft.get5 (2.95) | fnox.soft.get5 (6.24) | -3.28 [-3.31, -3.25] | win | win vs all 4 |
| miss | secrets-fast.soft-nodefault.miss (1.83) | fnox.soft.miss (5.70) | -3.86 [-3.89, -3.83] | win | win vs all 4 |
| miss | secrets-fast.soft.miss (2.74) | fnox.soft.miss (5.70) | -2.94 [-2.97, -2.91] | win | win vs all 4 |
| par20 | secrets-fast.soft-nodefault.par20 (7.03) | fnox.soft.par20 (20.62) | -13.58 [-13.70, -13.46] | win | win vs all 2 |
| par20 | secrets-fast.soft.par20 (10.18) | fnox.soft.par20 (20.62) | -10.45 [-10.52, -10.28] | win | win vs all 2 |
| run1 | secrets-fast.soft-nodefault.run1 (3.38) | fnox.soft.run1 (7.38) | -4.01 [-4.04, -3.97] | win | win vs all 6 |
| run1 | secrets-fast.soft.run1 (4.28) | fnox.soft.run1 (7.38) | -3.09 [-3.13, -3.06] | win | win vs all 6 |
| run1-masked | secrets-fast.soft-nodefault.run1-masked (4.02) | fnox.soft.run1-masked (7.44) | -3.39 [-3.42, -3.37] | win | win vs all 4 |
| run1-masked | secrets-fast.soft.run1-masked (5.03) | fnox.soft.run1-masked (7.44) | -2.42 [-2.44, -2.39] | win | win vs all 4 |
| run5 | secrets-fast.soft-nodefault.run5 (3.40) | fnox.soft.run5 (7.72) | -4.32 [-4.35, -4.29] | win | win vs all 2 |
| run5 | secrets-fast.soft.run5 (4.33) | fnox.soft.run5 (7.72) | -3.40 [-3.43, -3.37] | win | win vs all 2 |
| wrongkey | secrets-fast.soft.wrongkey (2.76) | age.soft.wrongkey (3.36) | -0.60 [-0.62, -0.58] | win | win vs all 1 |

### Software mode vs OS keychain rows (shown separately)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all keychain rivals |
|---|---|---|---|---|---|
| get1 | secrets-fast.soft-nodefault.get1 (1.98) | security.keychain-file.get1 (daemon) (6.31) | -4.29 [-4.32, -4.27] | win | win vs all 1 |
| get1 | secrets-fast.soft.get1 (2.92) | security.keychain-file.get1 (daemon) (6.31) | -3.36 [-3.41, -3.32] | win | win vs all 1 |
| miss | secrets-fast.soft-nodefault.miss (1.83) | security.keychain-file.miss (daemon) (7.61) | -5.76 [-5.79, -5.73] | win | win vs all 1 |
| miss | secrets-fast.soft.miss (2.74) | security.keychain-file.miss (daemon) (7.61) | -4.83 [-4.88, -4.77] | win | win vs all 1 |
| par20 | secrets-fast.soft-nodefault.par20 (7.03) | security.keychain-file.par20 (daemon) (23.36) | -16.27 [-16.34, -16.21] | win | win vs all 1 |
| par20 | secrets-fast.soft.par20 (10.18) | security.keychain-file.par20 (daemon) (23.36) | -13.14 [-13.19, -13.08] | win | win vs all 1 |

### Software mode vs passphrase and server rows (informational, outside the claim)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all passphrase/server rivals |
|---|---|---|---|---|---|
| get1 | secrets-fast.soft-nodefault.get1 (1.98) | gopass.age-agent.get1 (agent) (7.60) | -5.60 [-5.64, -5.58] | win | no paired comparison vs gopass.age-noagent.get1 no pairing (secrets-fast.soft-nodefault.get1 and gopass.age-noagent.get1 ran in different passes (fast vs slow); no paired comparison) |
| get1 | secrets-fast.soft.get1 (2.92) | gopass.age-agent.get1 (agent) (7.60) | -4.68 [-4.71, -4.64] | win | no paired comparison vs gopass.age-noagent.get1 no pairing (secrets-fast.soft.get1 and gopass.age-noagent.get1 ran in different passes (fast vs slow); no paired comparison) |
| get1big | secrets-fast.soft-nodefault.get1big (1.98) | gopass.age-agent.get1big (agent) (7.64) | -5.64 [-5.69, -5.60] | win | win vs all 1 |
| get1big | secrets-fast.soft.get1big (2.93) | gopass.age-agent.get1big (agent) (7.64) | -4.71 [-4.74, -4.67] | win | win vs all 1 |
| get5 | secrets-fast.soft-nodefault.get5 (2.00) | gopass.age-agent.get5 (agent, unranked: composition) (42.69) | -40.63 [-40.74, -40.50] | win | win vs all 1 |
| get5 | secrets-fast.soft.get5 (2.95) | gopass.age-agent.get5 (agent, unranked: composition) (42.69) | -39.69 [-39.80, -39.59] | win | win vs all 1 |
| miss | secrets-fast.soft-nodefault.miss (1.83) | gopass.age-agent.miss (agent) (7.36) | -5.53 [-5.55, -5.51] | win | win vs all 3 |
| miss | secrets-fast.soft.miss (2.74) | gopass.age-agent.miss (agent) (7.36) | -4.62 [-4.65, -4.60] | win | win vs all 3 |
| run1 | secrets-fast.soft-nodefault.run1 (3.38) | gopass.age-agent.run1 (agent) (9.71) | -6.32 [-6.34, -6.30] | win | win vs all 2 |
| run1 | secrets-fast.soft.run1 (4.28) | gopass.age-agent.run1 (agent) (9.71) | -5.40 [-5.44, -5.37] | win | win vs all 2 |
| run1-masked | secrets-fast.soft-nodefault.run1-masked (4.02) | psst.password.run1-masked (19.10) | -15.06 [-15.12, -15.02] | win | win vs all 1 |
| run1-masked | secrets-fast.soft.run1-masked (5.03) | psst.password.run1-masked (19.10) | -14.07 [-14.12, -14.01] | win | win vs all 1 |

### Chip mode, cache-free field (same recipient type where one exists)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all cache-free chip (same type) rivals |
|---|---|---|---|---|---|
| cold | secrets-fast.se-tag.cold (8.56) | fnox.se-tag.cold [cross-type piv-p256 vs p256tag] (16.03) | -7.39 [-7.50, -7.30] | win | win vs all 1 |
| get1 | secrets-fast.se-p256tag.get1 (8.54) | fnox.se-tag.get1 (16.27) | -7.74 [-7.79, -7.69] | win | win vs all 2 |
| get1 | secrets-fast.se-tag.get1 (8.52) | fnox.se-tag.get1 [cross-type piv-p256 vs p256tag] (16.27) | -7.74 [-7.78, -7.69] | win | win vs all 4 |
| get1 | secrets-fast.se-tagv2.get1 (8.56) | fnox.se-tagv2.get1 (16.28) | -7.76 [-7.81, -7.70] | win | win vs all 2 |
| get1big | secrets-fast.se-p256tag.get1big (8.51) | fnox.se-tag.get1big (16.31) | -7.78 [-7.84, -7.73] | win | win vs all 2 |
| get1big | secrets-fast.se-tag.get1big (8.53) | fnox.se-tag.get1big [cross-type piv-p256 vs p256tag] (16.31) | -7.79 [-7.85, -7.71] | win | win vs all 4 |
| get1big | secrets-fast.se-tagv2.get1big (8.54) | fnox.se-tagv2.get1big (16.32) | -7.76 [-7.82, -7.70] | win | win vs all 2 |
| get5 | secrets-fast.se-p256tag.get5 (8.55) | fnox.se-tag.get5 (55.99) | -47.18 [-47.32, -46.99] | win | win vs all 1 |
| get5 | secrets-fast.se-tag.get5 (8.59) | fnox.se-tagv2.get5 [cross-type piv-p256 vs p256tagv2] (55.96) | -47.12 [-47.30, -46.96] | win | win vs all 2 |
| get5 | secrets-fast.se-tagv2.get5 (8.50) | fnox.se-tagv2.get5 (55.96) | -47.18 [-47.34, -47.01] | win | win vs all 1 |
| miss | secrets-fast.se-p256tag.miss (2.77) | fnox.se-tag.miss (5.71) | -2.90 [-2.93, -2.88] | win | win vs all 2 |
| miss | secrets-fast.se-tag.miss (2.78) | fnox.se-tagv2.miss [cross-type piv-p256 vs p256tagv2] (5.71) | -2.92 [-2.95, -2.90] | win | win vs all 4 |
| miss | secrets-fast.se-tagv2.miss (2.78) | fnox.se-tagv2.miss (5.71) | -2.91 [-2.94, -2.88] | win | win vs all 2 |
| par20 | secrets-fast.se-p256tag.par20 (95.98) | fnox.se-tag.par20 (127.38) | -31.67 [-31.88, -31.47] | win | win vs all 1 |
| par20 | secrets-fast.se-tag.par20 (95.83) | fnox.se-tagv2.par20 [cross-type piv-p256 vs p256tagv2] (127.26) | -31.62 [-31.79, -31.41] | win | win vs all 2 |
| par20 | secrets-fast.se-tagv2.par20 (95.87) | fnox.se-tagv2.par20 (127.26) | -31.69 [-31.83, -31.51] | win | win vs all 1 |
| run1 | secrets-fast.se-p256tag.run1 (9.94) | fnox.se-tag.run1 (17.87) | -7.92 [-7.99, -7.85] | win | win vs all 2 |
| run1 | secrets-fast.se-tag.run1 (9.91) | fnox.se-tag.run1 [cross-type piv-p256 vs p256tag] (17.87) | -7.94 [-7.99, -7.88] | win | win vs all 4 |
| run1 | secrets-fast.se-tagv2.run1 (9.93) | fnox.se-tagv2.run1 (17.92) | -7.95 [-8.02, -7.90] | win | win vs all 2 |
| run1-masked | secrets-fast.se-p256tag.run1-masked (10.71) | fnox.se-tag.run1-masked (17.93) | -7.22 [-7.28, -7.15] | win | win vs all 1 |
| run1-masked | secrets-fast.se-tag.run1-masked (10.68) | fnox.se-tagv2.run1-masked [cross-type piv-p256 vs p256tagv2] (17.90) | -7.20 [-7.26, -7.12] | win | win vs all 2 |
| run1-masked | secrets-fast.se-tagv2.run1-masked (10.70) | fnox.se-tagv2.run1-masked (17.90) | -7.21 [-7.25, -7.16] | win | win vs all 1 |
| run5 | secrets-fast.se-p256tag.run5 (9.93) | fnox.se-tag.run5 (57.57) | -47.32 [-47.47, -47.11] | win | win vs all 1 |
| run5 | secrets-fast.se-tag.run5 (9.96) | fnox.se-tagv2.run5 [cross-type piv-p256 vs p256tagv2] (57.44) | -47.23 [-47.38, -47.10] | win | win vs all 2 |
| run5 | secrets-fast.se-tagv2.run5 (9.96) | fnox.se-tagv2.run5 (57.44) | -47.25 [-47.39, -47.04] | win | win vs all 1 |

### Chip mode vs the cache row fnox.se-tag-daemon (shown separately)

| shape | our row (med ms) | best rival by median (med ms) | ours minus best, ms [95% CI] | vs best | worst verdict over all cache rivals |
|---|---|---|---|---|---|
| cold | secrets-fast.se-tag.cold (8.56) | fnox.se-tag-daemon.cold (daemon) (73.53) | -64.21 [-64.71, -64.05] | win | win vs all 1 |
| get1 | secrets-fast.se-p256tag.get1 (8.54) | fnox.se-tag-daemon.get1 (daemon) (7.15) | +1.48 [+1.41, +1.52] | LOSS | LOSS |
| get1 | secrets-fast.se-tag.get1 (8.52) | fnox.se-tag-daemon.get1 (daemon) (7.15) | +1.46 [+1.40, +1.52] | LOSS | LOSS |
| get1 | secrets-fast.se-tagv2.get1 (8.56) | fnox.se-tag-daemon.get1 (daemon) (7.15) | +1.46 [+1.42, +1.50] | LOSS | LOSS |
| get1big | secrets-fast.se-p256tag.get1big (8.51) | fnox.se-tag-daemon.get1big (daemon) (7.17) | +1.45 [+1.39, +1.49] | LOSS | LOSS |
| get1big | secrets-fast.se-tag.get1big (8.53) | fnox.se-tag-daemon.get1big (daemon) (7.17) | +1.46 [+1.42, +1.51] | LOSS | LOSS |
| get1big | secrets-fast.se-tagv2.get1big (8.54) | fnox.se-tag-daemon.get1big (daemon) (7.17) | +1.49 [+1.40, +1.56] | LOSS | LOSS |
| get5 | secrets-fast.se-p256tag.get5 (8.55) | fnox.se-tag-daemon.get5 (daemon) (7.17) | +1.49 [+1.43, +1.53] | LOSS | LOSS |
| get5 | secrets-fast.se-tag.get5 (8.59) | fnox.se-tag-daemon.get5 (daemon) (7.17) | +1.48 [+1.43, +1.52] | LOSS | LOSS |
| get5 | secrets-fast.se-tagv2.get5 (8.50) | fnox.se-tag-daemon.get5 (daemon) (7.17) | +1.46 [+1.40, +1.51] | LOSS | LOSS |
| miss | secrets-fast.se-p256tag.miss (2.77) | fnox.se-tag-daemon.miss (daemon) (5.69) | -2.89 [-2.91, -2.87] | win | win vs all 1 |
| miss | secrets-fast.se-tag.miss (2.78) | fnox.se-tag-daemon.miss (daemon) (5.69) | -2.91 [-2.93, -2.88] | win | win vs all 1 |
| miss | secrets-fast.se-tagv2.miss (2.78) | fnox.se-tag-daemon.miss (daemon) (5.69) | -2.88 [-2.91, -2.85] | win | win vs all 1 |
| par20 | secrets-fast.se-p256tag.par20 (95.98) | fnox.se-tag-daemon.par20 (daemon) (23.31) | +72.46 [+72.26, +72.62] | LOSS | LOSS |
| par20 | secrets-fast.se-tag.par20 (95.83) | fnox.se-tag-daemon.par20 (daemon) (23.31) | +72.33 [+72.10, +72.52] | LOSS | LOSS |
| par20 | secrets-fast.se-tagv2.par20 (95.87) | fnox.se-tag-daemon.par20 (daemon) (23.31) | +72.39 [+72.19, +72.54] | LOSS | LOSS |
| run1 | secrets-fast.se-p256tag.run1 (9.94) | fnox.se-tag-daemon.run1 (daemon) (8.63) | +1.38 [+1.32, +1.44] | LOSS | LOSS |
| run1 | secrets-fast.se-tag.run1 (9.91) | fnox.se-tag-daemon.run1 (daemon) (8.63) | +1.37 [+1.26, +1.47] | LOSS | LOSS |
| run1 | secrets-fast.se-tagv2.run1 (9.93) | fnox.se-tag-daemon.run1 (daemon) (8.63) | +1.37 [+1.33, +1.43] | LOSS | LOSS |
| run1-masked | secrets-fast.se-p256tag.run1-masked (10.71) | fnox.se-tag-daemon.run1-masked (daemon) (8.69) | +2.10 [+2.04, +2.16] | LOSS | LOSS |
| run1-masked | secrets-fast.se-tag.run1-masked (10.68) | fnox.se-tag-daemon.run1-masked (daemon) (8.69) | +2.09 [+2.04, +2.15] | LOSS | LOSS |
| run1-masked | secrets-fast.se-tagv2.run1-masked (10.70) | fnox.se-tag-daemon.run1-masked (daemon) (8.69) | +2.10 [+2.05, +2.17] | LOSS | LOSS |
| run5 | secrets-fast.se-p256tag.run5 (9.93) | fnox.se-tag-daemon.run5 (daemon) (8.68) | +1.38 [+1.31, +1.44] | LOSS | LOSS |
| run5 | secrets-fast.se-tag.run5 (9.96) | fnox.se-tag-daemon.run5 (daemon) (8.68) | +1.38 [+1.32, +1.43] | LOSS | LOSS |
| run5 | secrets-fast.se-tagv2.run5 (9.96) | fnox.se-tag-daemon.run5 (daemon) (8.68) | +1.38 [+1.32, +1.46] | LOSS | LOSS |

### Every non-win (all sections)

- LOSS [chip-vs-cache] secrets-fast.se-p256tag.get1 (8.54) vs fnox.se-tag-daemon.get1 (daemon) (7.15): +1.48 [+1.41, +1.52], margin 0.5; cross-check +1.476 [+1.417, +1.517] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-p256tag.get1big (8.51) vs fnox.se-tag-daemon.get1big (daemon) (7.17): +1.45 [+1.39, +1.49], margin 0.5; cross-check +1.450 [+1.387, +1.489] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-p256tag.get5 (8.55) vs fnox.se-tag-daemon.get5 (daemon) (7.17): +1.49 [+1.43, +1.53], margin 0.5; cross-check +1.490 [+1.428, +1.531] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-p256tag.par20 (95.98) vs fnox.se-tag-daemon.par20 (daemon) (23.31): +72.46 [+72.26, +72.62], margin 1.1655; cross-check +72.464 [+72.264, +72.624] B faster, margin 1.165
- LOSS [chip-vs-cache] secrets-fast.se-p256tag.run1 (9.94) vs fnox.se-tag-daemon.run1 (daemon) (8.63): +1.38 [+1.32, +1.44], margin 0.5; cross-check +1.383 [+1.325, +1.444] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-p256tag.run1-masked (10.71) vs fnox.se-tag-daemon.run1-masked (daemon) (8.69): +2.10 [+2.04, +2.16], margin 0.5; cross-check +2.097 [+2.036, +2.158] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-p256tag.run5 (9.93) vs fnox.se-tag-daemon.run5 (daemon) (8.68): +1.38 [+1.31, +1.44], margin 0.5; cross-check +1.381 [+1.308, +1.438] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tag.get1 (8.52) vs fnox.se-tag-daemon.get1 (daemon) (7.15): +1.46 [+1.40, +1.52], margin 0.5; cross-check +1.465 [+1.405, +1.516] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tag.get1big (8.53) vs fnox.se-tag-daemon.get1big (daemon) (7.17): +1.46 [+1.42, +1.51], margin 0.5; cross-check +1.460 [+1.419, +1.506] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tag.get5 (8.59) vs fnox.se-tag-daemon.get5 (daemon) (7.17): +1.48 [+1.43, +1.52], margin 0.5; cross-check +1.476 [+1.427, +1.522] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tag.par20 (95.83) vs fnox.se-tag-daemon.par20 (daemon) (23.31): +72.33 [+72.10, +72.52], margin 1.1655; cross-check +72.332 [+72.119, +72.510] B faster, margin 1.165
- LOSS [chip-vs-cache] secrets-fast.se-tag.run1 (9.91) vs fnox.se-tag-daemon.run1 (daemon) (8.63): +1.37 [+1.26, +1.47], margin 0.5; cross-check +1.365 [+1.264, +1.464] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tag.run1-masked (10.68) vs fnox.se-tag-daemon.run1-masked (daemon) (8.69): +2.09 [+2.04, +2.15], margin 0.5; cross-check +2.092 [+2.039, +2.149] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tag.run5 (9.96) vs fnox.se-tag-daemon.run5 (daemon) (8.68): +1.38 [+1.32, +1.43], margin 0.5; cross-check +1.376 [+1.321, +1.429] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tagv2.get1 (8.56) vs fnox.se-tag-daemon.get1 (daemon) (7.15): +1.46 [+1.42, +1.50], margin 0.5; cross-check +1.455 [+1.416, +1.498] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tagv2.get1big (8.54) vs fnox.se-tag-daemon.get1big (daemon) (7.17): +1.49 [+1.40, +1.56], margin 0.5; cross-check +1.492 [+1.403, +1.564] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tagv2.get5 (8.50) vs fnox.se-tag-daemon.get5 (daemon) (7.17): +1.46 [+1.40, +1.51], margin 0.5; cross-check +1.461 [+1.403, +1.511] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tagv2.par20 (95.87) vs fnox.se-tag-daemon.par20 (daemon) (23.31): +72.39 [+72.19, +72.54], margin 1.1655; cross-check +72.388 [+72.194, +72.533] B faster, margin 1.165
- LOSS [chip-vs-cache] secrets-fast.se-tagv2.run1 (9.93) vs fnox.se-tag-daemon.run1 (daemon) (8.63): +1.37 [+1.33, +1.43], margin 0.5; cross-check +1.371 [+1.331, +1.434] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tagv2.run1-masked (10.70) vs fnox.se-tag-daemon.run1-masked (daemon) (8.69): +2.10 [+2.05, +2.17], margin 0.5; cross-check +2.096 [+2.051, +2.172] B faster, margin 0.500
- LOSS [chip-vs-cache] secrets-fast.se-tagv2.run5 (9.96) vs fnox.se-tag-daemon.run5 (daemon) (8.68): +1.38 [+1.32, +1.46], margin 0.5; cross-check +1.378 [+1.317, +1.457] B faster, margin 0.500
- tie [anchor] secrets-fast.se-tag.get1 (8.52) vs secrets-fast.se-p256tag.get1 (8.54): -0.01 [-0.06, +0.04], margin 0.5; cross-check -0.009 [-0.056, +0.036] tied, margin 0.500
- no paired comparison [soft] secrets-fast.soft-nodefault.get1 (1.98) vs dotenvx.file.get1 (476.08): no pairing (secrets-fast.soft-nodefault.get1 and dotenvx.file.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft] secrets-fast.soft-nodefault.get1 (1.98) vs dotenvx.npm-node.get1 (564.70): no pairing (secrets-fast.soft-nodefault.get1 and dotenvx.npm-node.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft] secrets-fast.soft.get1 (2.92) vs dotenvx.file.get1 (476.08): no pairing (secrets-fast.soft.get1 and dotenvx.file.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft] secrets-fast.soft.get1 (2.92) vs dotenvx.npm-node.get1 (564.70): no pairing (secrets-fast.soft.get1 and dotenvx.npm-node.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft-vs-other] secrets-fast.soft-nodefault.get1 (1.98) vs gopass.age-noagent.get1 (330.85): no pairing (secrets-fast.soft-nodefault.get1 and gopass.age-noagent.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes
- no paired comparison [soft-vs-other] secrets-fast.soft.get1 (2.92) vs gopass.age-noagent.get1 (330.85): no pairing (secrets-fast.soft.get1 and gopass.age-noagent.get1 ran in different passes (fast vs slow); no paired comparison), margin -; cross-check: different passes

Cross-check (air): 208 paired comparisons; max point delta 0.0000 ms (stats.py rounds to 4 dp); max CI-end delta 0.0502 ms; pair-count mismatches 0; verdict disagreements 0
