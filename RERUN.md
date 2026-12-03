# RERUN: measure on your own machine

This is a best-effort kit. Read GAPS.md first: the measured product build (0.3.1) is not in the public history (the public 0.4.0 was
checked against it, see `checks/v0.4.0-ab/`), the Linux images were never
built from this kit (only the macOS download and staging steps were exercised end to end). Results from a rerun are
yours to publish as a new session set; they are not comparable across machines (the protocol forbids
cross-machine comparisons).

## Pins (check every copy before you start)

| file | sha256 | notes |
|---|---|---|
| `harness/coord.py` | `5added7b06eb3eb3766d9916eaabae171bded03ea4c92902a4b62df847fe53c5` | recorded in every `session.json` (`harness_sha256`) |
| `harness/gen_cases.py` | `17ed3f3dbf0230f85713b2d9c93ca09d0a24c17b2fa1c5719b023e1c3243419c` | |
| `harness/stats.py` | `c1fb7df20cc538998ea4bce8dcc9cd8db5f5476a35dd825278d79b14416ed24c` | made the published tables |
| `harness/drive-idle.sh` | `21d0ef1a32338889d3186c82eafba8662f5b319b6cd7ae43fea0f4cd269b1d57` | VPS runs; the Mac runs used `e12290d9...` (GAPS.md 9) |
| `harness/overlay_cases.py` | `cabeddcbe1d464a1a43bef47a9a141c779c2497d13586a302fc4b0df248d22be` | reproduces both shipped `cases-mac.json` byte for byte from their first 139 rows |

`shasum -a 256 harness/*.py harness/drive-idle.sh` (macOS) or `sha256sum` (Linux). `verify.py` checks the first three.

## Hardware and time

| | macOS | Linux |
|---|---|---|
| measured on | Apple M5 Pro (18 cores), Apple M4 MacBook Air (10 cores), macOS 27.2.1 | AMD EPYC 9354P VPS, 8 vCPU, Linux 6.8, shared host |
| needs | Apple silicon with a Secure Enclave for chip rows; Homebrew age 1.3.2 + age-plugin-se 0.2.1, gnupg, node, python3 | Docker with buildx; root inside a `--network none` container |
| one session (from `utc_start`/`utc_end` in the shipped data) | M5: main 22 to 24 min, par20 5 min, cold 2 min. Air: main 21 min, par20 5 min, cold 1 min | VPS: main 28 to 35 min, par20 2 min, cold 1 min |
| full set | 15 sessions: 151 min of session time on the M5 (2.6 h first start to last end), 138 min on the Air (2.4 h) | 21 sessions (11 main): 359 min of session time, 9.5 h first start to last end including gate waits |
| platform | arm64 macOS | x86_64 (linux/amd64) only: the images download x86_64 releases and build for x86_64-unknown-linux-musl |
| gates (drive-idle.sh) | user idle 600 s, 1-minute load below cores/2 - 2, local time 23:00 to 08:00, no other bench process | the same, inside the container |

The load rule needs a quiet machine: more than 5% of rounds with 1-minute load over cores/2 discards a main or cold
session. A shared VPS host may never qualify (PROTOCOL.md v0.3.1).

## macOS

```sh
git clone <this repo> secrets-index && cd secrets-index
P=python3; H=/private/tmp/si-h; R=/private/tmp/si-run; S=/private/tmp/si-src     # not under $HOME: coord.py init refuses it
# 1. build the native spawner and child (about 10 s; your hashes will differ from the recorded ones, GAPS.md 7)
(cd harness/native && cargo build --release --locked --offline)
# 2. product, two builds (GAPS.md 1). The published Mac rows ran fastsecrets 0.3.1 sha256 6563a1b9... (default
#    features) and a5aa40a8... (--no-default-features), built from the product's rust/secrets-fast with rustc 1.97.1,
#    MACOSX_DEPLOYMENT_TARGET=14.0, `cargo build --release --locked --offline [--no-default-features]` and RUSTFLAGS
#    --remap-path-prefix for the cargo home, source, target and toolchain dirs (with the remap, the build was
#    reported reproducible; without it the binary embeds build paths).
SF=/path/to/fastsecrets; SFND=/path/to/fastsecrets-no-default-features
# 3. rivals: download, sha256-check against the record, unpack (measured: 508 MB of downloads, 1.2 GB unpacked)
$P -I rerun/mac/fetch_rivals.py $S --product-git <PRODUCT_GIT_URL> --product-ref <REF>
# 4. harness copy and run root
mkdir -p $H && cp harness/coord.py harness/gen_cases.py harness/stats.py harness/overlay_cases.py harness/drive-idle.sh $H/
cd $H
$P -I coord.py init $R --bin <repo>/harness/native/target/release
$P -I coord.py stage $R fastsecrets/fastsecrets=$SF fastsecrets-nd/fastsecrets=$SFND
sh <repo>/harness/stage_rivals.sh $R $S
$P -I <repo>/rerun/check_staged.py $R <repo>/data/v03/m5/session-20261202T015834-seed20-m5-v03-main/session.json
#    every rival artifact should print MATCH (the packager got 13 of 13 rival MATCH from a fresh download)
# the se-tagv2 rows also need age 1.4.0 and age-plugin-se 0.3.0 in $R/tools/age140 (GAPS.md 5)
# 5. cases: generator, then the overlay (must print "139 base rows unchanged + 42 new rows")
$P -I gen_cases.py mac cases-base.json --fastsecrets $R/tools/fastsecrets/fastsecrets
$P -I overlay_cases.py cases-base.json cases-mac.json
# 6. setup and validate (validate makes Secure Enclave reads); read every row that is not 5/5
$P -I coord.py setup cases-mac.json $R
$P -I coord.py validate cases-mac.json $R --attempts 5 > validate.log 2>&1
#    known: fastsecrets.pwkey.get1 fails (product), dotenvx.npm-node.get1 fails if npm was not staged
# 7. the driver: MACHINE KEEP CAP SEED0 (keep 5 sessions per kind, start at most 8 per kind, seeds from 20)
H=$H R=$R P=$(command -v python3) nohup /bin/sh drive-idle.sh mymac 5 8 20 > drive-idle.out 2>&1 &
# 8. tables and claims
$P -I stats.py table $R/private/results/session-*-mymac-v03-*
$P -I -B <repo>/analysis/claims.py mymac $R/private/results /tmp/claims_mymac.json
#    claims.py asserts exactly 15 sessions (21 for the label vps); edit that assert for another session count
```

## Linux

```sh
sh rerun/linux/build.sh <PRODUCT_GIT_URL> <REF>          # never run: time unknown; needs network and an x86_64 Docker host
docker run -d --platform linux/amd64 --name si-bench --init --network none --user 0 --entrypoint /bin/sh -w /bench \
  -v "$PWD/out:/out" secrets-index-r2:local -c 'sleep infinity'
docker exec si-bench sh -c 'cd /opt/asb/harness-v03 && umask 022 &&
  python3 -I coord.py init /sbrun --bin /opt/asb/bin &&
  python3 -I coord.py stage /sbrun fastsecrets/fastsecrets=/opt/sf/fastsecrets &&
  python3 -I gen_cases.py linux cases-linux.json --fastsecrets /opt/sf/fastsecrets &&
  python3 -I coord.py setup cases-linux.json /sbrun > /out/setup.log 2>&1;
  python3 -I coord.py validate cases-linux.json /sbrun --attempts 5 > /out/validate.log 2>&1'
# read /out/validate.log: every row 5/5 except fastsecrets.pwkey.get1; rbw.agent.get1 must be 5/5 (GAPS.md 8)
docker exec -d si-bench sh -c 'cd /opt/asb/harness-v03 && H=/opt/asb/harness-v03 R=/sbrun COPY_TO=/out/results \
  sh drive-idle.sh mylinux 5 14 20 > /out/drive.out 2>&1'
python3 -I harness/stats.py table out/results/session-*-mylinux-v03-*
```

The container clock is UTC; add `TZ=...` inside `sh -c` for a local 23:00 to 08:00 window. Before launching, check the
host for any other bench process in any container: the driver only sees its own container.

## Self-tests (no rivals needed)

- `python3 -I harness/test_stats.py` (stats unit tests, seconds).
- `harness/selftest/selftest.py` with `harness/selftest/fake.sh`: fake entrants through the real harness. It needs the
  native helpers and a fastsecrets binary and runs for several minutes. Its development record (`harness/SELFTEST.md`)
  is not published (GAPS.md). Not run by the packager for this release.
- `bash rerun/linux/test_lib.sh`: the download check in `rerun/linux/base/install/lib.sh`, on the host with dummy
  files (no Docker, no network).

## Adding a tool

To ask for a tool instead, open a "Request a tool" issue at
https://github.com/abe238/secrets-index/issues/new?template=request-a-tool.yml. To add it yourself, follow the
steps below and open a pull request.

1. Add its install to `rerun/linux/base/install/` (pinned version) and its URL and sha256 to the `artifacts` list
   of `rerun/linux/base/tools.lock.json` (`install/lib.sh` refuses any download whose URL is not listed there or
   whose sha256 differs) and, on
   macOS, an artifact to `rerun/mac/tools.lock.json` plus a copy line in `harness/stage_rivals.sh`.
2. Add its entrant and rows in `harness/gen_cases.py`: documented default mode, exact argv, key at rest, resident
   process, version. A non-default mode is an extra row labeled with its setting (PROTOCOL.md "Eligibility").
3. `coord.py validate --attempts 5` must pass 5 of 5 for every new row before any session.
4. Changing `gen_cases.py` or `coord.py` changes their hashes: the new data is a new session set, never pooled with
   these (stats.py refuses mixed generations; record the new hashes next to your results).
