<p align="center">
  <a href="https://secrets-index.abediaz.ai">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/charts/banner-dark.svg">
      <img src=".github/assets/charts/banner-light.svg" width="880" alt="secrets-index: How fast can an agent read a secret? 29 tools, 14 operations, 3 machines, editions v0.5 and v0.4 (M5) and v0.3.1, every attempt published.">
    </picture>
  </a>
</p>

<p align="center">
  <strong>A benchmark of how fast AI agents and command-line tools can read secrets on macOS and Linux.</strong><br>
  Every tool is timed and ranked, task by task. All raw timings are public, and one command rechecks every number.
</p>

<p align="center">
  <a href="https://secrets-index.abediaz.ai"><img src="https://img.shields.io/badge/leaderboard-live-1f5fbf" alt="Live leaderboard"></a>
  <a href="https://huggingface.co/spaces/abe238/secrets-index"><img src="https://img.shields.io/badge/Hugging%20Face-mirror-ffcc4d?logo=huggingface&logoColor=black" alt="Hugging Face mirror"></a>
  <a href="https://huggingface.co/datasets/abe238/secrets-index"><img src="https://img.shields.io/badge/Hugging%20Face-dataset-ffcc4d?logo=huggingface&logoColor=black" alt="Hugging Face dataset"></a>
  <a href="editions/v0.5/README.md"><img src="https://img.shields.io/badge/latest%20edition-v0.5%20(M5%2C%202026--12--04)-1f5fbf" alt="Latest edition: v0.5, M5 only, 2026-12-04"></a>
  <a href="editions/v0.4/README.md"><img src="https://img.shields.io/badge/edition-v0.4%20(M5%2C%202026--12--03)-5f5b53" alt="Edition v0.4: M5 only, 2026-12-03"></a>
  <a href="site/data/editions/v0.3.1.json"><img src="https://img.shields.io/badge/edition-v0.3.1%20(M5%2C%20Air%2C%20Linux%2C%202026--12--02)-5f5b53" alt="Edition v0.3.1: M5, Air and Linux, 2026-12-02"></a>
  <a href="PROTOCOL.md"><img src="https://img.shields.io/badge/protocol-v0.3.1%20%2B%20v0.4%20amendment-5f5b53" alt="Protocol v0.3.1 with the v0.4 amendment"></a>
  <a href="#verify-the-published-numbers"><img src="https://img.shields.io/badge/verify-python3%20verify.py-5c8f6b" alt="Verify with python3 verify.py"></a>
  <a href="LICENSE-APACHE"><img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="License: Apache-2.0"></a>
</p>

<p align="center">
  <a href="https://secrets-index.abediaz.ai"><strong>Leaderboard</strong></a> ·
  <a href="https://huggingface.co/spaces/abe238/secrets-index">Hugging Face mirror</a> ·
  <a href="https://huggingface.co/datasets/abe238/secrets-index">Dataset</a> ·
  <a href="PROTOCOL.md">Protocol</a> ·
  <a href="RERUN.md">Rerun it</a> ·
  <a href="https://github.com/abe238/secrets-index/issues/new?template=request-a-tool.yml"><strong>Request a tool</strong></a>
</p>

<p align="center">
  <sub>From the author of <a href="https://fastsecrets.abediaz.ai">fastsecrets</a>, one of the entrants, tagged <code>[author]</code> in every table and chart.</sub>
</p>

<p align="center">
  <a href="https://secrets-index.abediaz.ai/#machine=m5&op=get1&mode=software&ed=v0.4">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/leaderboard-dark.webp">
      <img src=".github/assets/leaderboard-light.webp" width="880" alt="The live leaderboard on edition v0.4, Apple M5 Pro, get1, software key. fastsecrets.soft 3.20 ms (tagged author), secretspec.dotenv-plaintext 5.08, fnox.soft 6.53, fnox.soft-daemon 7.89, age.soft-sed 8.35 (not ranked: composition), sops.soft 12.64, secretspec.sops 18.23, varlock.file 21.87, with session medians, p90, p99 and failures for each row, and the note that this edition ran in the daytime with the owner using the Mac.">
    </picture>
  </a>
</p>

A public benchmark of how fast AI agents and command-line tools can read secrets on macOS and Linux. It times
reading one secret, five secrets and a 4 KB secret, and starting a program with secrets in its environment, using
tools that keep the key on the same machine (a key file, a Secure Enclave key, the OS keychain, a local server).
Every timed attempt is published, so anyone can recheck every table and verdict below with one command and Python 3.

**Conflict of interest:** the benchmark's author also wrote one entrant, `fastsecrets`. It is tagged `[author]`
in every table. The protocol (PROTOCOL.md) was frozen before the round-2 product changes were measured; every later
change is dated in its change log, including two made after data was seen (v0.3 and v0.3.1) and the v0.4
amendment for edition v0.4 (approved after its sessions ran).

<!-- edition-v0.5:start -->
## Edition v0.5 (M5 only, 2026-12-04): eight entrants join

Edition v0.5 adds [mise](https://github.com/jdx/mise) 2026.12.2, [dopbase](https://github.com/dophq/dopbase) 0.2.2, [kyvault](https://github.com/webkubor/kyvault) 2.8.4, [envchain](https://github.com/sorah/envchain) 1.1.0, [envio](https://github.com/humblepenguinn/envio) 0.8.0, [tene](https://github.com/tene-ai/tene) 1.0.16, [keypaste](https://github.com/notinferred/keypaste) 1.0.0, [kdbx](https://github.com/daxartio/kdbx) 0.14.0, each from a validated entrant file (`kit/entrants/`), to every v0.4 row, and measures fastsecrets 0.5.0. The edition number belongs to the benchmark and is unrelated to fastsecrets versions. It is its own session set: its rows are never ranked or pooled with v0.4 or v0.3.1. The leaderboard opens on it for the M5 (the edition switcher shows the others).

Read these with the result:

1. **Run.** 15 sessions ran on the M5 from 2026-12-04 02:01 to 2026-12-04 05:34 PT (main 5 of 5 kept, par20 5 of 5, cold 5 of 5). Every session ran inside the protocol's 23:00 to 08:00 window. The user-idle gate (600 s), the load gate and the protocol's load rule stayed on; no session was discarded.
2. **Faster than every fastsecrets configuration:** no other entrant is faster than the fastest fastsecrets row of any operation and store shape.
3. **Same key storage:** on 23 pair(s) another entrant is faster than a fastsecrets row with the same key at rest, and on 7 more it may be: `fnox.soft.run1` 7.94 ms vs `fastsecrets.soft-shcomp.run1` 9.21 ms; `fnox.se-tag-daemon.get1` 7.64 ms vs `fastsecrets.se-tag.get1` 8.83 ms; `fnox.se-tag-daemon.get1` 7.64 ms vs `fastsecrets.se-p256tag.get1` 8.78 ms; `fnox.se-tag-daemon.get1` 7.64 ms vs `fastsecrets.se-tagv2.get1` 8.81 ms; `fnox.se-tag-daemon.get5` 7.67 ms vs `fastsecrets.se-tag.get5` 8.82 ms; `fnox.se-tag-daemon.get5` 7.67 ms vs `fastsecrets.se-p256tag.get5` 8.86 ms; `fnox.se-tag-daemon.get5` 7.67 ms vs `fastsecrets.se-tagv2.get5` 8.86 ms; `fnox.se-tag-daemon.get1big` 7.67 ms vs `fastsecrets.se-tag.get1big` 8.82 ms; `fnox.se-tag-daemon.get1big` 7.67 ms vs `fastsecrets.se-p256tag.get1big` 8.81 ms; `fnox.se-tag-daemon.get1big` 7.67 ms vs `fastsecrets.se-tagv2.get1big` 8.84 ms; and 20 more (expected-v0.5/SUMMARY.md).
4. **Different key storage:** on 70 pair(s) (and 24 possibly) another entrant is faster than a fastsecrets row that keeps its key differently, for example a software-key row against a chip-key row. Listed in expected-v0.5/SUMMARY.md.
5. **Unresolved:** 47 of 635 pairs have no paired verdict (for example rows that ran in different passes). They are never counted as a win, a loss or a tie.
6. **Failures:** bypass.session.get1: not complete in every session: failed validation (0 of 5 pilot attempts met the contract); bypass.session.get5: not complete in every session: failed validation (0 of 5 pilot attempts met the contract); bypass.session.get1big: not complete in every session: failed validation (0 of 5 pilot attempts met the contract); bypass.session.run1: not complete in every session: failed validation (0 of 5 pilot attempts met the contract); bypass.session.run5: not complete in every session: failed validation (0 of 5 pilot attempts met the contract); bypass.session.par20: not complete in every session: failed validation (0 of 5 pilot attempts met the contract).
7. **Modes.** mise 2026.12.2: default mode (env._.file with a sops+age file, built-in rops, key at ~/.config/mise/age.txt); dopbase 0.2.2: default mode (local server, runner token saved with `login --token`); kyvault 2.8.4: labeled non-default mode (KYVAULT_NO_TELEMETRY=1 (documented opt-out of the default usage telemetry)); envchain 1.1.0: labeled non-default mode (throwaway keychain made default under the sandbox HOME); envio 0.8.0: labeled non-default mode (passphrase cipher, key from ENVIO_KEY (documented automation env var), keyring declined); tene 1.0.16: labeled non-default mode (--no-keychain with TENE_MASTER_PASSWORD, TENE_ALLOW_STDOUT_SECRETS=1 (documented CI mode and stdout opt-in)); keypaste 1.0.0: default mode (default with stdin piped: master password on stdin, no app or approver (CI path)); kdbx 0.14.0: default mode (default with stdin piped: database password as one stdin line, stdout a pipe). keypaste and kdbx read their password on stdin, so every one of their rows is a composition and none is ranked. tene has no run rows (its run ignores --no-keychain). KeePassXC (macOS) was not run.

**Result (get1 medians):** `fastsecrets.soft.get1` 3.07 ms (rank 1); `mise.sops-file.get1` 9.91 ms (not ranked: composition); `kyvault.file.get1` 9.86 ms (rank 11); `envchain.sandbox-keychain.get1` 42.91 ms (not ranked: composition); `envio.passphrase.get1` 81.24 ms (not ranked: composition); `tene.no-keychain.get1` 112.33 ms (rank 28); `keypaste.ci-stdin.get1` 43.65 ms (not ranked: composition); `kdbx.stdin-password.get1` 9.78 ms (not ranked: composition). **run1:** `fastsecrets.soft.run1` 4.39 ms (rank 1); `mise.sops-file.run1` 10.01 ms (rank 5); `dopbase.runner-token.run1` 16.14 ms (rank 12); `kyvault.file.run1` 11.19 ms (rank 11); `envchain.sandbox-keychain.run1` 10.40 ms (rank 10); `envio.passphrase.run1` 78.55 ms (rank 22); `keypaste.ci-stdin.run1` 48.40 ms (not ranked: composition). Paired verdicts: A faster 93, B faster 480, no paired comparison 47, tied 15.

<p align="center">
  <a href="https://secrets-index.abediaz.ai/#machine=m5&op=get1&mode=all&ed=v0.5">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/charts/added-m5-v05-dark.svg">
      <img src=".github/assets/charts/added-m5-v05-light.svg" width="880" alt="Edition v0.5 on the Apple M5 Pro: every ranked row of the eight added entrants beside the fastest ranked fastsecrets row, for get1 and run1. get1: fastsecrets.soft.get1 3.07 ms; kyvault.file.get1 9.86 ms; tene.no-keychain.get1 112.33 ms.">
    </picture>
  </a>
</p>

Details, pins and modes: `editions/v0.5/README.md`. Every comparison: `expected-v0.5/SUMMARY.md`. Check it: `python3 editions/v0.5/verify_edition.py` re-derives `expected-v0.5/` from `data/v05/m5` and re-runs `verify.py` for v0.3.1.
<!-- edition-v0.5:end -->

## Edition v0.4 (M5 only, 2026-12-03): Bypass joins

Edition v0.4 adds the first outside entrant, [Bypass](https://github.com/yaroshevych/bypass) 0.5.0, and measures
the fastsecrets 0.4.1 release build, on the Apple M5 Pro only. It is its own session set: its rows are never ranked
or pooled with v0.3.1. The edition switcher shows it (the leaderboard opens on the newest edition, v0.5). Everything under
"Results" below is edition v0.3.1 and is unchanged.

Read these with the result:

1. **Daytime run.** The 18 sessions ran on 2026-12-03 from 11:51 to 15:59 PT, while the owner used the Mac. The
   benchmark author overrode the driver's night-window (23:00 to 08:00) and user-idle gates. The load gate and the
   protocol's load rule stayed on; the load rule discarded 3 sessions, and they were replaced (main 5 of 7 kept,
   par20 5 of 6, cold 5 of 5). The v0.3.1 M5 sessions ran at night.
2. **One pair has no verdict, and there Bypass is faster on the median:** `bypass.session.get1` 25.37 ms vs
   `fastsecrets.pwkey.get1` 333.56 ms (passphrase-wrapped key). The two rows ran in different passes, so there is
   no paired comparison.
3. **Bypass runs with two sandbox exceptions,** approved as the v0.4 amendment in PROTOCOL.md: it writes its IPC
   socket under `/private/tmp/bypass-*` and runs the setuid `/bin/ps` outside the sandbox. It is measured in its
   non-default "approve for this session" mode (by default a person approves every request), with a resident
   daemon and a passphrase-wrapped vault. Its get1, get5, get1big and par20 rows are compositions (a second program
   prints the value), so they are not ranked.
4. The 8 `fastsecrets.soft-nodefault` rows are dropped: the 0.4.1 release has no such build.

**Result:** in 29 of the 30 Bypass vs fastsecrets comparisons, fastsecrets is faster (paired verdicts, same rule as
below); the 30th is the pair in item 2. get1 medians: `fastsecrets.soft` 3.20 ms, the fastsecrets chip rows 8.98
to 9.06 ms, `bypass.session` 25.37 ms. Bypass's own operation, run1 and run5, is ranked: 25.86 ms (15th of 19) and
25.75 ms (8th of 11). `fastsecrets.pwkey.get1`, which failed validation in v0.3.1, is now measured: 333.56 ms.

<p align="center">
  <a href="https://secrets-index.abediaz.ai/#machine=m5&op=get1&mode=all&ed=v0.4">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/charts/bypass-m5-v04-dark.svg">
      <img src=".github/assets/charts/bypass-m5-v04-light.svg" width="880" alt="Edition v0.4 on the Apple M5 Pro: every Bypass row beside the fastsecrets rows it was compared with. get1: fastsecrets.soft 3.20 ms, fastsecrets chip rows 8.98 to 9.06 ms, bypass.session 25.37 ms (not ranked). run1: fastsecrets.soft 4.65 ms, bypass.session 25.86 ms. par20: fastsecrets.soft 8.58 ms, fastsecrets chip rows 93.65 to 94.01 ms, bypass.session 183.44 ms (not ranked). A last panel shows the pair with no paired verdict: bypass.session.get1 25.37 ms and fastsecrets.pwkey.get1 333.56 ms.">
    </picture>
  </a>
</p>

Details, pins and how the Bypass daemon is driven: `editions/v0.4/README.md`. Every comparison:
`expected-v0.4/SUMMARY.md`. Check it: `python3 editions/v0.4/verify_edition.py` re-derives `expected-v0.4/` from
`data/v04/m5` and re-runs `verify.py` for v0.3.1.

## Results (protocol v0.3.1)

Read these with their qualifiers; they are part of the result, not footnotes:

1. **Per measured op, no dump row, default build named.** Verdicts are per operation (get1, get5, get1big, miss,
   wrongkey, run1, run5, run1-masked, par20, cold and the scale variants); there is no blended score.
   `fastsecrets` has no dump op, so it has no dump row. Counts below are for the default build (`fastsecrets`);
   the `--no-default-features` build has its own rows in the full tables.
2. **Software mode = an unencrypted key file at rest plus a names-only index.** Anyone who can read the key file can
   read every secret. That is the same key-at-rest class as the rivals it is compared with.
3. **Chip mode is compared with the cache-free field, fnox and sops.** (The age and rage chip rows exist only as dump
   rows, which have no fastsecrets counterpart.) fnox's daemon row `fnox.se-tag-daemon`, which keeps resolved values
   in memory as plaintext with no expiry, is shown beside it, and `fastsecrets` loses to it on 7 ops per machine.
4. **Linux: the load rule was waived on a shared VPS.** 9 of 11 Linux main sessions broke the protocol's load rule
   (CPU steal by other tenants of the host). The published Linux numbers count them anyway; the strict result
   (2 sessions, nothing in main sessions rankable) is shown next to it. See PROTOCOL.md v0.3.1.

A verdict is "win" only if the 95% bootstrap interval of the paired median difference excludes zero and the
difference exceeds both 0.5 ms and 5% of the faster row; otherwise "tie". Medians are milliseconds, median of
session medians. No cross-machine comparisons.

### Charts

Drawn from `site/data/` by `scripts/readme-charts.py` (standard library only; rerun it for each edition). The
charts in this section are edition v0.3.1, named in each footer; the v0.4 chart is above. Each chart states which
rows it shows. Bars show the median, the thin line runs to the p90, and each panel has its own
scale. Rows that were not ranked are left out; a row that was not measured (for example `fastsecrets.pwkey.get1`,
which failed validation) is labeled "not measured", never drawn as zero. Click a chart for the interactive
leaderboard with every row.

<p align="center">
  <a href="https://secrets-index.abediaz.ai/#machine=m5&op=get1&mode=software&ed=v0.3.1">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/charts/reads-m5-dark.svg">
      <img src=".github/assets/charts/reads-m5-light.svg" width="880" alt="Reading secrets with a software key on the Apple M5 Pro: for get1, get5, get1big and miss, the five fastest ranked rows with median and p90 in milliseconds. fastsecrets.soft-nodefault and fastsecrets.soft (author) are the two fastest rows in each. get1: 2.13 and 3.24 ms, then secretspec.dotenv-plaintext 5.14, fnox.soft 6.74, fnox.soft-daemon 7.93; fastsecrets.pwkey.get1 is labeled not measured (failed validation).">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://secrets-index.abediaz.ai/#machine=m5&op=run1&mode=software&ed=v0.3.1">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/charts/runs-m5-dark.svg">
      <img src=".github/assets/charts/runs-m5-light.svg" width="880" alt="Starting programs, parallel and cold reads with a software key on the Apple M5 Pro: for run1, run5, par20 and cold, the five fastest ranked rows with median and p90 in milliseconds.">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://secrets-index.abediaz.ai/#machine=m5&op=par20&mode=all&ed=v0.3.1">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/charts/key-modes-m5-dark.svg">
      <img src=".github/assets/charts/key-modes-m5-light.svg" width="880" alt="Key modes side by side on the Apple M5 Pro for get1 and par20: the four fastest software-key rows, every ranked Secure Enclave chip row and every ranked OS keychain row. fnox's daemon with a plaintext cache (8.00 ms get1) and the keychain file row (6.64 ms get1, 24.97 ms par20) are faster than the fastsecrets chip rows (8.99 to 9.05 ms get1, 93.11 to 93.32 ms par20); the cache-free chip rows of fnox and sops are slower.">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://secrets-index.abediaz.ai/#machine=vps&op=get1&mode=software&ed=v0.3.1">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/charts/machines-get1-dark.svg">
      <img src=".github/assets/charts/machines-get1-light.svg" width="880" alt="get1 with a software key on three machines, each on its own scale, the six fastest ranked rows per machine. Apple M5 Pro: fastsecrets.soft-nodefault 2.13 ms, fastsecrets.soft 3.24, fnox.soft 6.74, sops.soft 12.82. MacBook Air M4: 1.98, 2.92, fnox.soft 5.88, sops.soft 11.62. Linux VPS as published (load rule waived): fastsecrets.soft 1.59, fnox.soft 11.59, passage.soft 23.97. fastsecrets.pwkey.get1 is labeled not measured on each machine.">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://secrets-index.abediaz.ai/#machine=m5&op=par20&mode=all&ed=v0.3.1">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/charts/parallel-m5-dark.svg">
      <img src=".github/assets/charts/parallel-m5-light.svg" width="880" alt="One read (get1) vs 20 reads at once (par20) on the Apple M5 Pro, every ranked par20 row with its get1 row, one scale. fastsecrets.soft-nodefault 2.13 vs 6.06 ms, fastsecrets.soft 3.24 vs 8.31, fnox.soft 6.74 vs 16.04, fnox.se-tag-daemon (plaintext cache) 8.00 vs 19.83, fnox.soft-daemon 7.93 vs 20.21, security.keychain-file 6.64 vs 24.97, fastsecrets chip rows 8.99 to 9.05 vs 93.11 to 93.32, fnox chip rows 17.88 to 17.90 vs 118.68 to 119.56.">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://secrets-index.abediaz.ai/#machine=m5&op=get1.s5000&mode=software&ed=v0.3.1">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/charts/store-size-dark.svg">
      <img src=".github/assets/charts/store-size-light.svg" width="880" alt="Store size on three machines, each on its own scale: one read from 51, 500 and 5000 values and from a 5-scope store, for fastsecrets.soft and fnox.soft. Apple M5 Pro: fastsecrets 3.24, 3.34, 4.56, 3.27 ms; fnox 6.74, 8.07, 23.11, 6.76. MacBook Air M4: fastsecrets 2.92, 3.07, 4.31, 3.01; fnox 5.88, 7.38, 22.64, 6.00. Linux VPS as published: fastsecrets 1.59, 2.07, 6.61, 2.27; fnox 11.59, 18.04, 83.47, 12.22.">
    </picture>
  </a>
</p>

<details>
<summary><strong>Per-machine charts: MacBook Air M4 and Linux VPS</strong> (reads, program starts, parallel and cold reads)</summary>

<p align="center">
  <a href="https://secrets-index.abediaz.ai/#machine=air&op=get1&mode=software&ed=v0.3.1">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/charts/reads-air-dark.svg">
      <img src=".github/assets/charts/reads-air-light.svg" width="880" alt="Reading secrets with a software key on the MacBook Air M4: for get1, get5, get1big and miss, the five fastest ranked rows with median and p90 in milliseconds.">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://secrets-index.abediaz.ai/#machine=air&op=run1&mode=software&ed=v0.3.1">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/charts/runs-air-dark.svg">
      <img src=".github/assets/charts/runs-air-light.svg" width="880" alt="Starting programs, parallel and cold reads with a software key on the MacBook Air M4: for run1, run5, par20 and cold, the five fastest ranked rows with median and p90 in milliseconds.">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://secrets-index.abediaz.ai/#machine=vps&op=get1&mode=software&ed=v0.3.1">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/charts/reads-vps-dark.svg">
      <img src=".github/assets/charts/reads-vps-light.svg" width="880" alt="Reading secrets with a software key on the Linux VPS, as published with the load rule waived: for get1, get5, get1big and miss, the five fastest ranked rows with median and p90 in milliseconds.">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://secrets-index.abediaz.ai/#machine=vps&op=run1&mode=software&ed=v0.3.1">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/charts/runs-vps-dark.svg">
      <img src=".github/assets/charts/runs-vps-light.svg" width="880" alt="Starting programs, parallel and cold reads with a software key on the Linux VPS, as published with the load rule waived: run1, run5, par20 and cold, the five fastest ranked rows. fastsecrets.soft 1.95, 2.02, 7.85 and 1.49 ms.">
    </picture>
  </a>
</p>

</details>

Headline counts per machine, generated from `expected/claims_*.json`:

<!-- headline:start -->
<!-- generated by analysis/headline.py from expected/claims_*.json; verify.py checks it -->

### macOS, Apple M5 Pro (18 cores)

- **Software mode** (unencrypted key file at rest plus a names-only index), default build `fastsecrets` vs every rival row with a plaintext key file, per measured op (13 ops; fastsecrets has no dump row): 39 win, 4 no paired comparison out of 43 comparisons. get1 median: fastsecrets 3.24 ms, fnox 6.74 ms, fnox daemon 7.93 ms, sops 12.82 ms. 4 not paired because the two rows ran in different passes (rows with a median over 250 ms run in a separate slow pass; pass.gpg.get5 fell in different passes in different sessions): dotenvx.file.get1 (455.92 ms), dotenvx.npm-node.get1 (531.84 ms), pass.gpg.cold (453.67 ms), pass.gpg.get5 (207.57 ms).
- **Chip mode** (Secure Enclave key, no prompt), default build vs the cache-free field (fnox and sops chip rows): 25 win out of 25 comparisons. Beside it, vs fnox's plaintext-cache daemon row `fnox.se-tag-daemon`: 2 win, 7 LOSS out of 9. get1 median: fastsecrets 9.02 ms, fnox 17.90 ms, sops 25.68 ms, fnox daemon (cache) 8.00 ms.
- Sessions used: 15 of 15.

### macOS, MacBook Air, Apple M4 (10 cores)

- **Software mode** (unencrypted key file at rest plus a names-only index), default build `fastsecrets` vs every rival row with a plaintext key file, per measured op (13 ops; fastsecrets has no dump row): 41 win, 2 no paired comparison out of 43 comparisons. get1 median: fastsecrets 2.92 ms, fnox 5.88 ms, fnox daemon 7.18 ms, sops 11.62 ms. 2 not paired because the two rows ran in different passes (rows with a median over 250 ms run in a separate slow pass; pass.gpg.get5 fell in different passes in different sessions): dotenvx.file.get1 (476.08 ms), dotenvx.npm-node.get1 (564.70 ms).
- **Chip mode** (Secure Enclave key, no prompt), default build vs the cache-free field (fnox and sops chip rows): 25 win out of 25 comparisons. Beside it, vs fnox's plaintext-cache daemon row `fnox.se-tag-daemon`: 2 win, 7 LOSS out of 9. get1 median: fastsecrets 8.52 ms, fnox 16.27 ms, sops 23.61 ms, fnox daemon (cache) 7.15 ms.
- Sessions used: 15 of 15.

### Linux VPS, AMD EPYC 9354P (8 cores), as published: load rule waived on a shared VPS (all 11 main sessions)

- **Software mode** (unencrypted key file at rest plus a names-only index), default build `fastsecrets` vs every rival row with a plaintext key file, per measured op (13 ops; fastsecrets has no dump row): 41 win, 3 no paired comparison out of 44 comparisons. get1 median: fastsecrets 1.59 ms, fnox 11.59 ms, fnox daemon 12.77 ms, sops 36.64 ms. 3 not paired because the two rows ran in different passes (rows with a median over 250 ms run in a separate slow pass; pass.gpg.get5 fell in different passes in different sessions): dotenvx.file.get1 (1501.39 ms), dotenvx.file.run1 (353.40 ms), dotenvx.file.run1-masked (350.44 ms).
- **Chip mode**: not measured (no Secure Enclave on Linux).
- Sessions used: 21 of 21.

### Linux VPS, strict protocol: load rule applied (2 of 11 main sessions kept, so main-session rows cannot be ranked; the wins are the par20 and cold rows, which come from their own sessions)

- **Software mode** (unencrypted key file at rest plus a names-only index), default build `fastsecrets` vs every rival row with a plaintext key file, per measured op (13 ops; fastsecrets has no dump row): 5 win, 36 unresolved, 3 no paired comparison out of 44 comparisons. get1 median: fastsecrets 1.44 ms, fnox 10.47 ms, fnox daemon 11.34 ms, sops 33.06 ms. 3 not paired because the two rows ran in different passes (rows with a median over 250 ms run in a separate slow pass; pass.gpg.get5 fell in different passes in different sessions): dotenvx.file.get1 (1420.83 ms), dotenvx.file.run1 (324.75 ms), dotenvx.file.run1-masked (333.49 ms).
- **Chip mode**: not measured (no Secure Enclave on Linux).
- Sessions used: 12 of 21 (dropped by the load rule: 9).
<!-- headline:end -->

Full tables: `expected/stats_*.txt` (every row, ranked or not, with p90, p99 and failures),
`expected/claims_tables*.md` (every comparison, every non-win), `analysis/CLAIMS.md` and `analysis/FAIRNESS.md`
(how the claim set was chosen and audited). Known gaps and what is not proven: GAPS.md.

### OS keychain reference rows

Shown separately, outside the headline claim. `security.keychain-file` reads a throwaway keychain file through
`/usr/bin/security` (served by the resident `securityd`), not the login keychain, to avoid GUI prompts; rivals that
need the login keychain were skipped (`analysis/FAIRNESS.md`). Software mode wins every keychain comparison on both
Macs (`expected/claims_tables.md`). Medians, ms:

| row | M5 | Air |
|---|---|---|
| `security.keychain-file` get1 / miss / par20 | 6.64 / 8.18 / 24.97 | 6.31 / 7.61 / 23.36 |
| `fastsecrets.soft` get1 / miss / par20 `[author]` | 3.24 / 3.02 / 8.31 | 2.92 / 2.74 / 10.18 |
| `fastsecrets.se-p256tag.get1` (chip) `[author]` | 9.05 | 8.54 |
| `secrets-bash.keychain-cache.get1` `[author]` | 40.53 | 33.38 |

The keychain row has a lower get1 median than the chip rows (not a paired verdict): `securityd` holds the keychain
unlocked, while every chip read goes to the Secure Enclave. `secrets-bash.keychain-cache` is labeled resident
"none" in the stats tables, but `securityd` is resident (FAIRNESS.md L6(b)); its time over `security.keychain-file` is the
bash tool itself (shell start and script loading, not separately timed). The login keychain was not measured: reasoning says it can be no faster than a keychain file, and it can
show an access or password prompt, which a session with no screen cannot answer.

## Verify the published numbers

<p align="center">
  <a href="PROTOCOL.md">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/benchmark-setup-dark.webp">
      <img src=".github/assets/benchmark-setup-light.webp" width="880" alt="How secrets-index measures. Fixtures of 51 dummy values go by stdin to coord.py, the coordinator and judge, which runs seeded rounds through sb-spawner, one sandboxed helper per entrant, against the pinned entrant tool and the sb-child program that prints names and a digest. On macOS each helper has its own sandbox-exec profile; on Linux each entrant has its own uid in a container with no network. Every attempt goes into the session data of 300 timed rounds; the load rule discards sessions over cores/2. stats.py computes paired, bootstrapped comparisons per op, verdicts are win or tie, and expected/ holds the published tables. verify.py checks the sha256 manifest, recomputes and diffs byte for byte.">
    </picture>
  </a>
</p>

```sh
git clone <this repo> secrets-index && cd secrets-index
python3 verify.py            # 4 to 7 minutes on an Apple M5 Pro (241 s on Python 3.14.4, 393 s on 3.9.6)
python3 verify.py --quick    # about 10 s: everything except the claim bootstraps and the headline check
python3 editions/v0.4/verify_edition.py   # edition v0.4: re-derives expected-v0.4/, then runs verify.py
```

`verify.py` checks the data manifest (sha256 of every file), the harness pins recorded in every session, recomputes
every stats table with the same `harness/stats.py` that produced them, runs two independent recomputes that do not
import stats.py, checks that the waived Linux copy differs from the raw one only by the waiver, reruns every claim
verdict, and diffs everything byte for byte against `expected/`. It writes nothing inside the repo and exits
non-zero on any mismatch.

Data: `data/v03/<machine>/session-*/{session.json, attempts.jsonl.gz}` (edition v0.4: `data/v04/m5/`, same format) and the machine's cases file. Each line of
`attempts.jsonl` is one attempt (`c` case id, `p` phase, `r` round, `ns` wall time spawn to exit, `ok` contract met,
`why` failure reason, `load` 1-minute load before the round). The whole repository is about 48 MB as a git pack (45 MB checked out, measured 2026-12-03); the waived and raw Linux
attempts are byte-identical and stored once. Tested with Python 3.9.6 and 3.14.4, standard library only.

The same data is on Hugging Face as the dataset
[abe238/secrets-index](https://huggingface.co/datasets/abe238/secrets-index): five tables (`leaderboard`,
`comparisons`, `attempts`, `sessions`, `cases`), one split per edition, with every attempt joined to its case and
session. `python3 scripts/export-hf-dataset.py OUT_DIR` rebuilds it byte for byte from this repository (standard
library only), and `--check` compares a downloaded copy with a fresh export. `scripts/publish-hf.sh dataset|space|all`
uploads the dataset and the Space (needs the `hf` CLI and a write token). Both also update themselves: the "Sync Hugging Face dataset" workflow re-exports and uploads on every push to
main that changes the data or the card, and the Space follows each site deploy.

## Rerun it

RERUN.md has the exact commands, time estimates and hardware notes for macOS and Linux; GAPS.md lists what still
blocks a stranger (most importantly: the measured product build, 0.3.1, is not in the public history, and the Linux
image was never built from this kit). `checks/v0.4.0-ab/` shows the public 0.4.0 reads as fast as the measured build.

## Add a tool

> **[Request a tool](https://github.com/abe238/secrets-index/issues/new?template=request-a-tool.yml)**: the form asks for its name, its install command, its documented default mode and how it reads one secret.

To request a tool, open a "Request a tool" issue at
https://github.com/abe238/secrets-index/issues/new?template=request-a-tool.yml. To add it yourself, follow "Adding a
tool" in RERUN.md (a pinned install, a generator entry with its documented default mode and exact argv, 5 of 5 on
validate, and a new session set; new harness hashes are never pooled with these) and open a pull request.

## Layout

| path | what |
|---|---|
| `PROTOCOL.md` | the rules, with a dated change log (v0.2, v0.3, v0.3.1, the v0.4 amendment) |
| `verify.py` | the one-command check |
| `data/v03/` | raw sessions: `m5`, `air`, `vps` (waived, as published), `vps-raw` (as recorded) |
| `data/v04/m5/` | raw sessions of edition v0.4 (M5 only) |
| `expected/` | published outputs, plus the packaging-time strict-Linux and Linux claim tables |
| `expected-v0.4/` | edition v0.4 outputs: tables, the Bypass vs fastsecrets comparisons, `SUMMARY.md` |
| `editions/v0.4/` | edition v0.4: its harness, Bypass setup, validate logs, the run's driver log and `verify_edition.py` |
| `site/`, `scripts/` | the leaderboard (built from `expected/` and `expected-v0.4/` by `scripts/build-index-data.py`), the chart scripts, and the Hugging Face export and publish scripts |
| `harness/` | stats.py (byte-identical to the measured runs), coord.py, gen_cases.py, test_stats.py, overlay_cases.py, drive-idle.sh, stage_rivals.sh, native spawner source, selftest |
| `analysis/` | claims, independent recomputes, waiver diff, headline generator, VPS steal investigation |
| `rerun/` | Linux Docker build contexts, the macOS download-and-verify script, and `check_staged.py` |

## License

Apache-2.0 (LICENSE-APACHE), for the code, the data (`data/`) and the published outputs (`expected/`).
