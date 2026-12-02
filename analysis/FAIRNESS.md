# Fairness audit, protocol v0.3 run, M5 and Air (2026-12-02)

Scope: 30 sessions (`results/v03/{m5,air}/session-*-v03-*`: 5 main, 5 par20 and 5 cold per machine). Raw data was only read. No coord.py, secrets tool, keychain or Secure Enclave command was run. Scripts and their raw output: `v03/verify/scripts/` (`meta.py`, `rows.py`, `audit.py` to `audit4.py`, `tables.out`, `audit4.out`). Verdicts come from `harness/stats.py compare` (the protocol tie rule). Confirmed = shown by a file line or a raw value. Plausible = inferred and not measured.

## Bad news first

1. **"Fastest in chip mode" is false unless it says "cache-free".** `fnox.se-tag-daemon` beats every author chip row on both machines. That row keeps decrypted values in memory and is labeled correctly. (H1)
2. **The repo's `harness/cases-mac.json` is not the file that ran.** On the Air, the run's env, cwd, pre and setup steps cannot be verified from the data. (M1)
3. **The author's base chip rows use a different Secure Enclave recipient type (piv-p256) than fnox and sops (p256tag).** This breaks PROTOCOL.md line 25. The only author cold chip row is of that type. The measured effect is nil. (M2)
4. The fastest software row is a non-default author build. The stats table prints neither mode nor store-encryption columns. (M3)
5. The author keeps an on-disk index of secret names (no values) that persists between samples. The rows' "fresh per case" note is wrong: the state dirs were carried over from the v0.2 run. (M4)
6. `secrets-fast.pwkey.get1` fails 0/5 in all 10 main sessions. It hides nothing for the two claims. The author has no measured passphrase-wrapped row, and the table prints its failures as "0/0". (M5)
7. Unfinished: the Air's cases file was not read (it is not on this machine). The fnox default was checked against current online docs, not the 1.50.0 docs. Nothing is still running.

None of the findings below favors the author's rows in a way that changes a verdict. Every author-vs-rival verdict below excludes zero by a wide margin.

## Verdicts the claims rest on (stats.py compare, 95% block bootstrap)

| machine | A vs B | median A-B (ms) | 95% CI | verdict |
|---|---|---|---|---|
| M5 | secrets-fast.soft.get1 vs fnox.soft.get1 | -3.46 | [-3.55, -3.38] | A faster |
| Air | secrets-fast.soft.get1 vs fnox.soft.get1 | -2.94 | [-2.97, -2.90] | A faster |
| M5 / Air | secrets-fast.soft.get1 vs security.keychain-file.get1 | -3.44 / -3.36 | excl. 0 | A faster |
| M5 / Air | secrets-fast.soft-nodefault.get1 vs secrets-fast.soft.get1 | -1.09 / -0.93 | excl. 0 | A faster |
| M5 | secrets-fast.se-p256tag.get1 vs fnox.se-tag.get1 | -8.74 | [-8.95, -8.56] | A faster |
| Air | secrets-fast.se-p256tag.get1 vs fnox.se-tag.get1 | -7.74 | [-7.79, -7.69] | A faster |
| M5 | secrets-fast.se-p256tag.get1 vs **fnox.se-tag-daemon.get1** | **+1.04** | [0.92, 1.12] | **B faster** |
| Air | secrets-fast.se-p256tag.get1 vs **fnox.se-tag-daemon.get1** | **+1.48** | [1.41, 1.52] | **B faster** |
| M5 / Air | secrets-fast.se-p256tag.par20 vs fnox.se-tag-daemon.par20 | +73.9 / +72.5 | excl. 0 | **B faster** |
| M5 / Air | secrets-fast.se-p256tag.par20 vs fnox.se-tag.par20 | -25.7 / -31.7 | excl. 0 | A faster |
| M5 / Air | secrets-fast.se-tag.get1 (piv-p256) vs secrets-fast.se-p256tag.get1 | -0.013 / -0.009 | incl. 0 | tied |
| M5 / Air | secrets-fast.se-tag.cold vs fnox.se-tag.cold | -9.40 / -7.39 | excl. 0 | A faster (recipient types differ, see M2) |

## Findings by severity

### HIGH

**H1. The chip claim must be "cache-free chip mode"; the daemon row is correctly placed against us (confirmed).**
- `fnox.se-tag-daemon` beats every `secrets-fast.se-*` row:
  - get1: M5 8.00 vs 9.05 ms, Air 7.15 vs 8.54 ms.
  - par20: M5 19.8 vs 93.3 ms, Air 23.3 vs 96.0 ms.
- The same holds on get5, get1big, run1, run1-masked and run5 (`scripts/tables.out`).
- It is a value cache:
  - `fnox.se-tag-daemon.dump` equals `fnox.soft-daemon.dump` (M5 8.15 vs 8.16 ms), against 542 ms for `fnox.se-tag.dump` without the daemon.
  - fnox docs: "The daemon keeps resolved values in memory" and "`[daemon] enabled` ... default `false`" (fnox.jdx.dev/reference/configuration.html, fnox.jdx.dev/guide/daemon). So the label "default (daemon off)" (gen_cases.py:336) is right per current docs; the 1.50.0 docs were not checked.
- Rows faster than our chip get1 that are not chip rows: `security.keychain-file.get1` (6.6 ms, OS keychain plus securityd) and `gopass.age-agent.get1` (8.3 ms, agent holds the unwrapped key). Their labels are right.
- Verdict: "fastest cache-free chip mode" holds on get1, get5, get1big, run1, run5, run1-masked, par20 and cold, on both machines. Without "cache-free" the claim is wrong.
- The cache-free chip field is only fnox, sops, age and rage. varlock (Secure Enclave helper), psst, secretspec keyring and the dotenvx OS store were skipped (cases `skipped`: GUI prompt or login keychain). The claim must name that field.

### MEDIUM

**M1. The cases file in the repo is not what ran; the Air conditions cannot be fully verified (confirmed gap).**
- `harness/cases-mac.json`: 139 rows, sha `bcac6c9c...`. Its secrets-fast sha is `f3ba9d26` (the round-1 binary).
- The M5 sessions ran `/private/tmp/asb-h/cases-mac.json` (sha `cc6f99b1`, 181 rows). That file is `cases-base.json` plus `overlay_cases.py`, which added 42 rows and 6 entrants.
- The Air sessions ran a file with sha `1b180d98`. It is not on this machine.
- `session.json` records argv, mode, labels and artifact sha, but not env, cwd, pre or setup (coord.py:744-745).
- Across all kinds (main 163, par20 11, cold 7 rows), the M5 and Air metadata match field for field (`audit4.out`). Air env and setup equality is plausible, not confirmed.
- Artifact shas differ between machines for `age` (`dceadbf3` vs `5e5d756f`), though both are labeled "1.3.2 pinned", and for the dotenvx npm row. secrets-fast is the same build on both (`6563a1b9` default, `a5aa40a8` no-default-features, matching `bin/BUILD.md`).

**M2. Recipient type differs on the base chip rows (confirmed; measured effect nil).**
- Age headers, stanza type only:
  - `entrants/secrets-fast/se/store/all.env.age` = piv-p256
  - `entrants/age/se.env.age` = piv-p256
  - `secrets-fast-p256tag` and `age-se/se.env.age` = p256tag
  - `secrets-fast-tagv2` = p256tagv2
- fnox and sops se-tag stores are written with `age -r age1tag1...`, which gives p256tag (overlay_cases.py:8-12 and the fnox/sops setup argv).
- So `secrets-fast.se-tag.*` and `age.se-tag.dump` against `fnox.se-tag.*` and `sops.se-tag.*` break PROTOCOL.md:25 ("same recipient type").
- The fair pairs are `se-p256tag` (and `se-tagv2`) rows. The only author cold and wrongkey chip rows are the piv-p256 ones, so the cold chip claim has no same-type author row.
- Measured effect: piv-p256 vs p256tag on secrets-fast get1 is tied (-0.013 ms M5, -0.009 ms Air). The cold claim holds by 9.4 / 7.4 ms. Still, publish chip claims from the se-p256tag rows and footnote the cold row.

**M3. The fastest software row is a non-default author build, and the table hides mode (confirmed).**
- `secrets-fast.soft-nodefault.*` (mode "non-default build: --no-default-features") is the fastest software row on every op: get1 2.13 ms (M5) and 1.99 ms (Air). That is about 1 ms faster than the default build (verdict A faster).
- PROTOCOL.md:23 allows a labeled non-default row. Rivals got no build-flag tuning.
- The default build alone still wins (3.24 vs 6.74 M5, 2.92 vs 5.88 Air vs fnox.soft). The claim must name which build.
- That build presets `__CF_USER_TEXT_ENCODING` itself (se_macos.rs:161-171 at 15b0658). It is neutral now, because v0.3 gives every entrant the same value.
- `stats.py print_table` (stats.py:195-205) prints key_at_rest and resident, but not mode or store_encrypted. Consequences:
  - `secretspec.dotenv-plaintext.get1` (store not encrypted at all, `store_encrypted: false`) shows as "plaintext file" next to encrypted stores. It does not beat us (A faster by 1.93 / 1.56 ms).
  - `pass.gpg` ("plaintext file" plus agent) looks like the no-agent rows unless the resident column is read.
- There is no secrets-fast dump row, so the claim is per op (get1, get5, get1big, miss, run1, run5, run1-masked, par20, cold). `age.soft.dump` (3.79 ms M5) is another op.

**M4. On-disk names index; state carried over (confirmed; small effect, mostly against us).**
- secrets-fast keeps `$SECRETS_STATE_DIR/fast-index`: names only, no values or key material (DESIGN.md section 5 at 15b0658; `index_header`, lib.rs:542-553, macOS only, every key type).
- A warm index answers a miss with zero decrypts and decrypts only the indexed scope. Effects:
  - The `miss` rows (3.0 ms, chip miss equal to soft miss) and `get1.scope5` (1 decrypt instead of 3) benefit.
  - fnox also answers a miss without decrypting (names are plaintext in fnox.toml: 6.5 ms soft and chip alike), so the comparison is like for like.
- Bound on get1: cold minus warm = 3.69 - 3.24 = 0.45 ms on the M5 and 2.94 - 2.92 = 0.02 ms on the Air. These come from different session kinds, so they are rough.
- The rows' note says "fresh access.log and index per case". The run root was reused: `entrants/secrets-fast/state/secrets-fast.soft.get1/fast-index` has mtime Dec 1 19:16 (v0.2 run), and its access.log is 179 KB. The 5 pilot and 20 warmup rounds would warm it anyway.
- Cold rows are biased against us:
  - `secrets-fast.*.cold` deletes the index, and the timed sample then rebuilds and writes it.
  - `fnox.*.cold` deletes `{home}/.cache`, which is empty (`entrants/fnox/home` has no entries), so the non-daemon fnox cold row is effectively warm.
- Every author read also appends to `access.log`, a cost rivals do not pay.
- Disclosure for any "cache-free" claim: "no value or key cache, no resident process; a names-only index file".

**M5. `secrets-fast.pwkey.get1` failure (confirmed).**
- The cause is the product: `if !cfg.age_key.is_file()` gives "no age identity at /dev/stdin" (`secrets` repo, 15b0658:rust/secrets-fast/src/lib.rs:425-426). Pilot stderr in all 10 main sessions shows exactly this.
- The row is a composition (`sh -c 'age -d -j batchpass ... | AGE_KEY=/dev/stdin exec secrets-fast get'`), so it would never be ranked anyway.
- It hides nothing for the plaintext-key software claim or the chip claim.
- What it hides:
  - The author has no measured passphrase-wrapped row. The same scrypt unwrap costs 343 / 339 ms in `age.pwkey.dump` (plausible: a working row would be about 345 ms).
  - That would lose to `psst.password.get1` (17 ms) and `gopass.age-agent.get1` (8.3 ms) and be near `gopass.age-noagent.get1` (334 ms).
- So "software mode" must mean "unencrypted key file at rest", never passphrase-wrapped.
- Reporting: because the row stops after the pilot, `stats.py` prints "fail 0/0" (`tables.out` line 68). The 25 pilot failures per machine are visible only in session status.

### LOW

**L1. Environment equal; TMPDIR is not (env confirmed equal; TMPDIR effect plausible, unmeasured).**
- `__CF_USER_TEXT_ENCODING=0x1F5:0x0:0x0` is in `spawn_env_added` in all 30 sessions. It is merged into every request (run, pre, setup, daemon, ready) with `{**env, **SPAWN_ENV}` (coord.py:51, 245). No case sets it.
- The spawner clears the environment (`env_clear`, native/src/bin/sb-spawner.rs:123).
- TMPDIR is set for secrets-fast, secrets-bash, fnox, age and rage. It is absent for sops, gopass, passage, pass, dotenvx, secretspec, varlock, psst, vault, openbao and security.
- The sandbox denies writes outside the entrant dir, /dev and /private/var/folders (coord.py:128-129).
- No rival's passing attempts show a sandbox or temp-dir warning (stderr scan: only age and rage PQ warnings, the dotenvx injection banner and the gopass env warning). Any timing effect is unmeasured.

**L2. Isolation, warmup, order and deadline are equal (confirmed).**
- Every session is "sandbox-exec per entrant helper". The profile is one template per entrant (coord.py:122-138).
- Every fast row got 5 pilot + 20 warmup + 300 timed; every slow row got 5 + 3 + 60 (`audit.py`).
- Order is shuffled per round (coord.py:787). Mean position in round ranges 0.48 to 0.52 for every row.
- Deadline is 10,000 ms in every session. There are 0 timeouts and 0 failed timed attempts on any row (`recompute_m5.md`).
- Only rivals ran in the slow pass, with 3 warmups instead of 20: dotenvx, gopass-noagent, fnox.se-tag(v2).dump and age.pwkey. These are all over 250 ms (a documented harness policy, README:140-142). `pass.gpg.get5` ran in different passes across M5 sessions (fast in 4, slow in seed 23).

**L3. Daemon start and ready handling.**
- Daemons start before the pilot. The ready loop gives up silently after 30 s (coord.py:619-625).
- fnox and pass have no ready check.
- Every daemon row passed 5/5 in the pilot in every session, so no rival lost time to a late daemon (confirmed). The silent give-up would hurt a rival, not us, if it ever fired.

**L4. par20 rule and pacing are applied identically; the post-probe effect is opposite to the PROTOCOL note (confirmed).**
- All 10 par20 sessions:
  - 31 quiet probes, all `edges_ok`, 300 judged rounds, 0 over, kept.
  - Outside load: M5 1.2 to 7.8 cores (threshold 9), Air 0.6 to 2.5 (threshold 5). Bench-tree share at most 0.02 cores.
- The rule judges whole sessions, never rows (coord.py:784-833). All 11 par20 rows share each session.
- On the M5, the round right after a probe is faster, not slower (PROTOCOL.md:82 says slower). The speedup is unequal:
  - security.keychain-file 0.86, fnox.soft 0.89, fnox daemons 0.90-0.91
  - secrets-fast.soft 0.92, soft-nodefault 0.93, author chip rows 0.99
- On the Air the ratio is 1.00-1.02.
- First-in-a-post-probe-round counts range 8 to 18 per row (same seeds on both machines).
- Pacing helps rivals slightly more than us. No verdict flips: margins are 7 to 74 ms.
- Under the v0.2 1-minute-load rule, 18 to 247 rounds per par20 session would have been over. The v0.3 rule was adopted after data was seen. It is documented and approved by the benchmark author (PROTOCOL.md:50).

**L5. Fixture size and value counts (confirmed).**
- Every get, dump and run row reads the 51-value store, except the two with 1-value files: `dotenvx.file.run1`/`run1-masked` (setup `grep '^BENCH_TOKEN_01='`) and `sops.*.run1`.
- The 1-value file favors dotenvx, not us: dotenvx run1 takes 131 ms (M5) and 137 ms (Air), against 456 and 476 ms for its own get1 on the 51-value file. sops gets a smaller benefit the same way.
- The keychain stores hold 50 values (the 4 KB value is skipped; no get1big row).
- fnox stores 51 per-value ciphertexts (its own layout). So get5 costs it 5 Secure Enclave operations against our 1 (61 vs 9 ms). That is a product design difference, not a harness one.

**L6. Mode table (list below).** Label issues, none of which moves a rival into a mode against us:
- (a) `secretspec.dotenv-plaintext.get1` key_at_rest "plaintext file" but the store is unencrypted. It should read "none (plaintext store)".
- (b) `secrets-bash.keychain-cache.get1` resident "none". securityd is resident, and `security.*` rows say "daemon". It is also a plaintext value cache.
- (c) The `secrets-bash.*` rows say `author: true` while entrant `secrets-bash` says `author: false`.
- (d) `varlock.file.*` uses `_VARLOCK_FORCE_FILE_ENCRYPTION_FALLBACK=1`, an undocumented internal variable. This is against PROTOCOL.md:23 ("documented headless mode"). The row may not represent varlock; it is slow either way (22 ms).

**L7. Unexplained rival anomaly (plausible harness effect, not our class).** `pass.gpg.cold` takes 453 ms on the M5 (slow pass) against 56 ms on the Air (fast pass). Cause not traced.

**L8. Stale document line.** PROTOCOL.md:118 says `dotenvx.npm-node.get1` fails on the M5. In v0.3 it passed 0/300 failures on both machines.

## Mode table (cases file that ran, 181 rows; floors omitted)

Columns: rows | mode | resident process | plaintext cache | label OK?

**Software key, plaintext key file at rest, no resident process**
- secrets-fast.soft.* (get1, get5, get1big, miss, par20, cold, wrongkey, run1, run5, run1-masked, get1.s500/.s5000/.scope5) | software | none | names-only index file, no values | OK
- secrets-fast.soft-nodefault.* (8 ops) | software, non-default build | none | names-only index | OK
- secrets-fast.soft-shcomp.run1 | software, composition | none | index | OK (unranked)
- secrets-bash.soft.* (get1, get1big, get5 comp, miss, run1, run5, run1-masked) | software | none | no | OK
- age.soft.dump, age.soft.wrongkey, age.soft-sed.get1 (comp), rage.soft.dump | software | none | no | OK
- fnox.soft.* (get1, get5, dump, get1big, miss, run1, run5, run1-masked, par20, cold, get1.s500/.s5000/.scope5) | software, default daemon off | none | no | OK (default confirmed in current fnox docs)
- sops.soft.* (get1, get1big, dump, run1, miss) | software (run1: 1-value file) | none | no | OK
- passage.soft.* (get1, get5 comp, miss) | software | none | no | OK
- dotenvx.file.* (get1, dump, run1, run1-masked), dotenvx.npm-node.get1 | software, non-default flags (run rows: 1-value file) | none | no | OK
- secretspec.sops.* (get1, dump, run1) | software | none | no | OK
- secretspec.dotenv-plaintext.get1 | **other: no encryption** | none | the store is plaintext | **mislabeled** "plaintext file" key (L6a)
- varlock.file.* (get1, dump, run1, run1-masked) | software via undocumented variable | none | no | label OK, mode questionable (L6d)

**Software key with a resident process (key or value held in memory)**
- fnox.soft-daemon.* (10 ops) | software plus daemon | daemon | yes, resolved values in memory | OK
- pass.gpg.* (get1, get5 comp, cold) | software (gpg key without passphrase) plus gpg-agent | agent | key in agent | OK

**Passphrase-wrapped software key**
- secrets-fast.pwkey.get1 | passphrase, composition | none | no | OK; fails because of the product (M5)
- age.pwkey.dump (comp), gopass.age-noagent.get1, psst.password.* (get1, dump, run1, run1-masked) | passphrase | none | no | OK
- gopass.age-agent.* (get1, get1big, get5 comp, run1, miss) | passphrase plus agent | agent | unwrapped key in agent | OK

**Secure Enclave chip, no resident process, no value cache**
- secrets-fast.se-tag.* (10 ops, **piv-p256**), secrets-fast.se-p256tag.* (8, p256tag), secrets-fast.se-tagv2.* (8, p256tagv2), secrets-fast.se-tag-shcomp.run1 (comp) | chip | none | names-only index | OK; se-tag type mismatch (M2)
- age.se-tag.dump (**piv-p256**), age.se-p256tag.dump, age.se-tagv2.dump, rage.se-p256tag.dump, rage.se-tagv2.dump | chip | none (plugin process per call) | no | OK
- fnox.se-tag.* (10 ops), fnox.se-tagv2.* (9) | chip, default daemon off | none | no | OK
- sops.se-tag.* (5), sops.se-tagv2.* (5) | chip (run1: 1-value file) | none | no | OK

**Secure Enclave chip with a value cache**
- fnox.se-tag-daemon.* (10 ops) | chip plus daemon | daemon | yes, resolved values in memory | OK; must stay out of any "cache-free" comparison (H1)

**OS keychain**
- security.keychain-file.* (get1, miss, par20) | OS keychain | securityd | keychain item cache in securityd | OK
- secrets-bash.keychain-cache.get1 | OS keychain (value cache of the bash tool) | **labeled none, really securityd** | yes, values in the keychain | mislabeled resident (L6b)

**Other: server**
- vault.* and openbao.* (kv2-cli.get1, kv1-read.get1, kv2-cli.dump, http.dump, kv1-read.miss) | dev server, in memory, unsealed | server | yes, the server holds plaintext | OK

## Answers to the five questions

1. **Same conditions:**
   - Confirmed equal on the M5: CF variable, sandbox, pilot and warmup, per-round shuffle, deadline and daemon start order.
   - Not equal: TMPDIR (L1); the slow pass gets 3 warmups and holds only rivals (L2).
   - Air env and setup: plausible only (M1).
   - The dotenvx run1 1-value file favors dotenvx, not us (L5).
2. **Mode labels:** see the table. Two labels are wrong and one mode is questionable (L6). None puts a rival in a worse mode against us. The fnox daemon rows are correctly in the cache modes.
3. **Author rows:**
   - No preset env, argv or warmup that rivals lack. The CF preset is neutral now.
   - Advantages that do exist: a names-only on-disk index carried over from v0.2 (M4), and a non-default build row (M3).
   - Costs to us: an access.log write per read, and index deletion in cold rows.
   - The pwkey failure hides only the passphrase mode, where we would most likely lose (M5).
4. **par20:** the rule and cadence are applied identically, session-wide. Pacing helps rivals slightly more on the M5 (L4).
5. **Other risks to the claims:**
   - The chip claim needs "cache-free" (H1).
   - Use the p256tag rows, because of the type mismatch (M2).
   - Name the build (M3).
   - "Software mode" means an unencrypted key file and is per op (M3, M5).
   - The chip field is only fnox, sops, age and rage (H1).
