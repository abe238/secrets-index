#!/bin/sh
# prepare.sh   (secrets-index protocol v0.4 edition, M5 only; DUMMY DATA ONLY)
#
# Builds a fresh v0.4 harness copy H and run root R, stages every tool from its lock, writes the cases file, runs
# setup, and runs validate (5 attempts per row; validate is not timing). Every step that was manual in v0.3.1 is
# code here: rival download and staging, age 1.4.0 + age-plugin-se 0.3.0 in tools/age140 (GAPS.md 5), the Bypass
# vault, and the Bypass TUI unlock and session grant (bench-tui.sh, run by coord.py as the entrant's daemon).
# It never runs a timed session. Safe to re-run: R and H are rebuilt from scratch (set KEEP_R=1 to keep R's
# fixtures, keys and stores and only redo setup and validate).
#
# Paths (override by environment): H=/private/tmp/si-v04-h  R=/private/tmp/si-v04-run  S=/private/tmp/si-v04-src
# (rival downloads, rerun/mac/fetch_rivals.py layout)  DL=/private/tmp/si-v04-dl (edition downloads)
# PRODUCT_GIT (the author's bash tool repo, for the secrets-bash rows; default ~/Developer/Github/secrets)
# Exit status: 0 only if every row validated 5 of 5. It refuses to rebuild a run root that holds timed sessions.
set -u
REPO=$(cd "$(dirname "$0")/../.." && pwd -P)
E=$REPO/editions/v0.4
H=${H:-/private/tmp/si-v04-h}; R=${R:-/private/tmp/si-v04-run}; S=${S:-/private/tmp/si-v04-src}; DL=${DL:-/private/tmp/si-v04-dl}
PRODUCT_GIT=${PRODUCT_GIT:-$HOME/Developer/Github/secrets}; PRODUCT_REF=b2d45801
P=/opt/homebrew/bin/python3; [ -x $P ] || P=/usr/bin/python3
export PATH=$HOME/.cargo/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin
die() { echo "prepare: FAIL: $*" >&2; exit 1; }
step() { echo "== $(date '+%F %T') $*"; }
case "$R$H" in /private/tmp/*/private/tmp/*) ;; *) die "H and R must be under /private/tmp (coord.py init refuses \$HOME)";; esac

step "native helpers (harness/native, cargo build --release --locked --offline)"
(cd "$REPO/harness/native" && cargo build --release --locked --offline) || die "native build"

step "rivals (rerun/mac/fetch_rivals.py, sha256-checked against rerun/mac/tools.lock.json)"
$P -I "$REPO/rerun/mac/fetch_rivals.py" "$S" --product-git "$PRODUCT_GIT" --product-ref $PRODUCT_REF > "$S.fetch.log" 2>&1 \
  || { tail -20 "$S.fetch.log"; die "fetch_rivals.py (log $S.fetch.log)"; }
grep -q "^in place  age (system, Homebrew).* MATCH" "$S.fetch.log" || die "Homebrew age is not the pinned 1.3.2 (see $S.fetch.log)"
grep -q "^in place  age-plugin-se (system, Homebrew).* MATCH" "$S.fetch.log" || die "Homebrew age-plugin-se is not the pinned 0.2.1"

step "mkvault (editions/v0.4/bypass/mkvault, reproducible Go build)"
mkdir -p "$DL"
(cd "$E/bypass/mkvault" && CGO_ENABLED=0 GOFLAGS=-mod=readonly go build -trimpath -ldflags=-buildid= -o "$DL/mkvault" .) || die "mkvault build"
want=$($P -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["built"][0]["sha256"])' "$E/tools.lock.json")
got=$(shasum -a 256 "$DL/mkvault" | cut -d' ' -f1)
[ "$got" = "$want" ] || echo "prepare: WARNING mkvault sha256 $got differs from the lock $want (Go toolchain differs?); recorded in R/tools/bypass/BUILD"

step "harness copy H=$H"
if ls "$R"/private/results/session-* > /dev/null 2>&1; then
  die "$R already holds timed sessions; refusing to rebuild it (move them out, or set R to a new run root)"
fi
if [ "${KEEP_R:-0}" != 1 ]; then rm -rf "$H" "$R"; fi
mkdir -p "$H"
cp "$E/harness/coord.py" "$E/harness/stats.py" "$E/harness/drive-idle.sh" "$E/harness/edition_cases.py" "$H/"
cp "$REPO/data/v03/m5/cases-mac.json" "$H/cases-v031.json"
(cd "$H" && shasum -a 256 coord.py stats.py drive-idle.sh edition_cases.py cases-v031.json) | tee "$H/HASHES"

step "run root R=$R"
cd "$H" || die "cd $H"
$P -I coord.py init "$R" --bin "$REPO/harness/native/target/release" || die "coord.py init"
sh "$REPO/harness/stage_rivals.sh" "$R" "$S" > "$H/stage-rivals.sha" || die "stage_rivals.sh"
$P -I "$REPO/rerun/check_staged.py" "$R" "$REPO/data/v03/m5/session-20261202T015834-seed20-m5-v03-main/session.json" > "$H/check-staged.log" 2>&1
grep -c MATCH "$H/check-staged.log" | sed 's/^/rival binaries matching the published sessions: /'
$P -I "$E/fetch_edition.py" "$DL" "$R" || die "fetch_edition.py"
cp "$DL/mkvault" "$R/tools/bypass/mkvault"; cp "$E/bypass/bench-tui.sh" "$R/tools/bypass/bench-tui.sh"
chmod 755 "$R/tools/bypass/mkvault" "$R/tools/bypass/bench-tui.sh"
{ echo "mkvault $(shasum -a 256 "$R/tools/bypass/mkvault" | cut -d' ' -f1) built with $(go version)"
  echo "bench-tui.sh $(shasum -a 256 "$R/tools/bypass/bench-tui.sh" | cut -d' ' -f1)"
  echo "tmux $(/opt/homebrew/bin/tmux -V) $(shasum -a 256 "$(realpath /opt/homebrew/bin/tmux)" | cut -d' ' -f1)"; } > "$R/tools/bypass/BUILD"
cat "$R/tools/bypass/BUILD"
chmod -R a+rX "$R/tools"

step "cases: data/v03/m5/cases-mac.json + edition_cases.py -> cases-mac.json"
$P -I edition_cases.py cases-v031.json cases-mac.json "$R/tools/fastsecrets/fastsecrets" || die "edition_cases.py"
shasum -a 256 cases-mac.json | tee -a "$H/HASHES"

step "setup (every entrant; makes this run root's Secure Enclave keys, access control none)"
$P -I coord.py setup cases-mac.json "$R" > "$H/setup.log" 2>&1; src=$?
grep -c ': ok$' "$H/setup.log" | sed 's/^/setup steps ok: /'
grep FAIL "$H/setup.log"
[ $src -eq 0 ] || die "setup failed (see $H/setup.log)"

step "validate (5 attempts per row; not timing)"
$P -I coord.py validate cases-mac.json "$R" --attempts 5 > "$H/validate.log" 2>&1
echo "rows: $(grep -c '^validate ' "$H/validate.log"); not 5/5:"
grep '^validate ' "$H/validate.log" | grep -v ' 5/5 ok' | tee "$H/validate-failures.txt"
grep '^validate bypass' "$H/validate.log"
# v0.3.1 allowed one known failure (fastsecrets.pwkey.get1, the 0.3.1 product's is_file() check). 0.4.1 passes it
# (2026-12-03 validate: 5/5), so this edition allows none.
if grep -q . "$H/validate-failures.txt"; then
  die "$(wc -l < "$H/validate-failures.txt" | tr -d ' ') row(s) are not 5/5 (see $H/validate.log)"
fi
echo "prepare: OK. H=$H R=$R. Night runner: scripts/night-edition.sh"
