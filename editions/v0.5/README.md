# Edition v0.5 (M5 only): eight entrants join

Edition v0.5 is a benchmark edition. Its number belongs to secrets-index's edition numbering and is unrelated to
fastsecrets versions (fastsecrets is one entrant; its version is named below and in every summary).

<!-- results:start -->
Status: prepared and validated, not run yet. This block is replaced from the data by `editions/v0.5/readme_results.py`
when the edition is published.
<!-- results:end -->

## What changed from v0.4

- **Every v0.4 entrant and all 179 v0.4 rows run again, unchanged.** `editions/v0.5/harness/edition_cases.py` starts from
  the exact cases file the published v0.4 sessions ran (`data/v04/m5/cases-mac.json`, sha256 `71373b85...`) and asserts
  that every v0.4 row and entrant is byte-identical in the v0.5 file. Only the record of which fastsecrets binary is
  staged (`fastsecrets_source`, `fastsecrets_sha256`) is rewritten: the fastsecrets rows read their version from
  `--version` at session start.
- **Eight entrants are added, 44 rows,** each from an entrant file that passed `sik validate` 5/5 on every row and a
  quick run (2026-12-03, `kit/entrants/<tool>.json`, format in the entrant kit). The rows are filled by the same rules
  as `kit/sik` (checked once against `kit/sik build_cases`: identical rows and entrant entries). No added entrant declares
  a sandbox exception, so the protocol is unchanged (cases `protocol` stays `v0.4`).
- **Result: 223 rows.** Same session set as v0.3.1 and v0.4 on the M5: `drive-idle.sh m5 5 8 20` (main, par20, cold;
  5 kept of each, at most 8 started of each, seeds from 20).
- **Comparisons cover every entrant.** `editions/v0.5/summarize.py` compares every row of every other entrant (A) with
  every fastsecrets row (B) of the same operation and the same store shape (the stats table it is printed under), with
  stats.py's paired test and tie rule. v0.4 compared Bypass only, and also against fastsecrets' store-size variants
  (`get1.s500`, `get1.s5000`, `get1.scope5`); v0.5 does not pair rows of different store shapes. On the v0.4 data the
  generalized script gives byte-identical results for the 27 Bypass pairs it keeps (the other 3 were store-size pairs). SUMMARY.md and `flags.json` sort the
  pairs where another entrant is or may be faster into three groups: faster than the fastest fastsecrets row of that
  table; faster than a fastsecrets row with the same key at rest; faster than a fastsecrets row that keeps its key
  differently (for example a software-key rival against a fastsecrets chip-key row).

| entrant | version | license | key at rest | resident | mode measured | rows |
|---|---|---|---|---|---|---|
| mise | 2026.12.2 | MIT | plaintext file | none | default: `env._.file` with a sops+age file (built-in rops), key at `~/.config/mise/age.txt` | get1 and get1big (compositions), dump, wrongkey, run1, run5 |
| dopbase | 0.2.2 | Apache-2.0 | server | server | default: local server on 127.0.0.1 (port 28840) as the entrant's daemon, runner token saved with `login --token` | dump, run1, run5, wrongkey, miss |
| kyvault | 2.8.4 | MIT | plaintext file | none | non-default: `KYVAULT_NO_TELEMETRY=1` (its default sends usage telemetry over HTTPS after every command) | get1, get1big, miss, wrongkey, run1, run5, par20 |
| envchain | 1.1.0 | MIT | OS keychain | daemon | non-default: a throwaway keychain made the default under the entrant's sandbox HOME (its default is the login keychain); built from the pinned source tarball | get1 and get1big (compositions), run1, run5 |
| envio | 0.8.0 | MIT/Apache-2.0 | passphrase-wrapped | none | non-default: passphrase cipher, key from `ENVIO_KEY`, keyring declined (its default keeps the key in the login keychain) | get1 and get1big (compositions), dump, run1, run5 |
| tene | 1.0.16 | MIT | passphrase-wrapped | none | non-default: `--no-keychain` with `TENE_MASTER_PASSWORD`, `TENE_ALLOW_STDOUT_SECRETS=1` (CI mode) | get1, get1big, dump, miss, wrongkey, par20; no run rows (its run ignores `--no-keychain` and uses the OS keychain) |
| keypaste | 1.0.0 | AGPL-3.0 | passphrase-wrapped | none | default with stdin piped (the CI path: master password on stdin) | get1, get1big, dump, miss, wrongkey, run1, run5: all compositions, never ranked |
| kdbx | 0.14.0 | MIT | passphrase-wrapped | none | default with stdin piped (database password on stdin) | get1, get1big, miss, wrongkey: all compositions, never ranked |

Not run: KeePassXC (macOS): its release is a `.dmg`, and macOS refused to mount it for a process without a person's
approval during preparation, so it has no validated entrant file. No credential proxies are entrants. Each entrant
file's `skipped` list (copied into the cases file) gives the reason for every operation or mode not measured.

## Pins

- `editions/v0.5/tools.lock.json`: the v0.4 edition pins (Bypass 0.5.0, fastsecrets, age 1.4.0 and age-plugin-se
  0.3.0 at `tools/age140`), plus age 1.4.0 at `tools/age` (the same archive: the added entrants' untimed setup steps
  use it). **The fastsecrets pin is the lock's one `fastsecrets` entry**; nothing else names a fastsecrets version or
  hash. `editions/v0.5/pin-fastsecrets.sh VERSION` is the only way to change it (below).
- The added entrants' downloads are pinned in their entrant files (archive sha256, the publisher's checksum file where
  one exists, and the sha256 of every staged file). `editions/v0.5/fetch_edition.py` stages the lock and the entrant
  files with the same checks. Every other rival is unchanged from `rerun/mac/tools.lock.json`.
- mkvault (the KDBX vault maker for Bypass and kdbx) is built from `editions/v0.4/bypass/mkvault`. The kdbx copy is
  built with `-buildvcs=false` and matches its entrant file (`072a8218...`). The Bypass copy is built exactly as in
  v0.4 (`go build -trimpath -ldflags=-buildid=`), which stamps the checkout's git state, so its hash differs from the
  v0.4 lock (prepare prints a warning and records the hash in `R/tools/bypass/BUILD`). It only builds the dummy vault in
  an untimed setup step.

### Changing the fastsecrets pin (`pin-fastsecrets.sh VERSION`)

It downloads `fastsecrets-aarch64-apple-darwin.tar.gz` and `SHA256SUMS` from the `vVERSION` release of
abe238/fastsecrets, refuses unless the archive's sha256 equals the SHA256SUMS line for that file and the archive holds
exactly one `bin/fastsecrets` that reports `VERSION`, then rewrites the lock's fastsecrets entry and re-runs
`prepare.sh` (new run root, cases file and validate). If validate fails, it restores the previous lock, re-runs
`prepare.sh` on it, and exits 1. It refuses to run while a night run holds the run root.

## Night run and publish

- `scripts/night-edition-v05.sh`: preflight (every harness file, every staged tool, the cases hash, and a validate of
  all 223 rows), then the driver with `ASB_ANY_HOUR=1`: the protocol's 23:00 to 08:00 window is off (the owner's
  choice for this edition), so a set that is not finished at 08:00 continues whenever the Mac has been idle for 600 s
  and the load is low. The user-idle gate, the load gate and the load rule stay on. `STOP_AT` (default 20:00) stops it
  between sessions if the set is still unfinished then. summarize.py names every session that ran outside the window.
- `scripts/publish-edition.sh`: runs only after `verify_edition.py` passes. It commits the data on this branch, merges
  it into `main` in a temporary clone, rebuilds the leaderboard data, charts and README text, runs the browser check,
  pushes `main`, deploys the site (gh-pages) and the Hugging Face Space, checks both live, and sends a report, bad news
  first. Any failure stops it before the next step and sends the failure line.
- `scripts/edition-v05-launch.sh` and `scripts/com.local.secrets-index-edition-v05.plist.example` start both once, at
  02:00 PT on 2026-12-04.

## Time estimate (M5)

- v0.4 per kept session (daytime, 2026-12-03): main 23 to 33 min, par20 about 6 min, cold about 2 min; v0.3.1 at
  night: main 22 to 24 min.
- The 42 added main-session rows add 1.7 s per round (kit quick-run medians; 2.1 s in the busier 2026-12-03 validate),
  so about 9 to 11 min per main session (320 rounds). No added row is slow enough (over 250 ms) for the slow pass.
  par20 sessions add kyvault.file.par20 (about 20 ms) and tene.no-keychain.par20 (about 310 ms, slow pass): under
  1 min. Cold sessions add nothing.
- Total: about 5 x 34 + 5 x 7 + 5 x 2 = 215 min of session time, about **3 h 35 min** with no discard, plus the
  preflight validate (about 2 min), summarize and verify (about 6 min) and publish (about 10 min). Each discarded main
  session adds about 35 min. Starting at 02:00 with every gate open: done about 05:45 to 06:15 PT.

## Validate (2026-12-03, `validate/`; 5 attempts per row, not timing)

- `prepare.sh` on 2026-12-03 19:16 to 19:19 PT: setup 86 steps ok, **223 of 223 rows passed 5/5**; the keychain search
  list and default keychain were unchanged. Validate medians come from a busy machine and are not results.
