#!/bin/sh
# prepare.sh   (secrets-index edition v0.5, M5 only; DUMMY DATA ONLY)
#
# Builds a fresh v0.5 harness copy H and run root R, stages every tool from its pin, writes the cases file, runs setup,
# and runs validate (5 attempts per row; validate is not timing). It never runs a timed session.
# v0.5 = every v0.4 entrant and row (same steps as editions/v0.4/prepare.sh) plus the validated entrant files listed in
# editions/v0.5/ENTRANTS (kit/entrants/<tool>.json), staged by editions/v0.5/fetch_edition.py.
# Safe to re-run: R and H are rebuilt from scratch. It refuses to rebuild a run root that holds timed sessions.
#
# Paths (override by environment): H=/private/tmp/si-v05-h  R=/private/tmp/si-v05-run  S=/private/tmp/si-v05-src
# (rival downloads, rerun/mac/fetch_rivals.py layout)  DL=/private/tmp/si-v05-dl (edition and entrant downloads)
# PRODUCT_GIT (the author's bash tool repo, for the secrets-bash rows; default ~/Developer/Github/secrets)
# Exit status: 0 only if every row validated 5 of 5 and your own keychain search list and default keychain are
# unchanged (the envchain entrant makes a throwaway keychain under its sandbox HOME only).
set -u
REPO=$(cd "$(dirname "$0")/../.." && pwd -P)
E=$REPO/editions/v0.5
H=${H:-/private/tmp/si-v05-h}; R=${R:-/private/tmp/si-v05-run}; S=${S:-/private/tmp/si-v05-src}; DL=${DL:-/private/tmp/si-v05-dl}
PRODUCT_GIT=${PRODUCT_GIT:-$HOME/Developer/Github/secrets}; PRODUCT_REF=b2d45801
P=/opt/homebrew/bin/python3; [ -x $P ] || P=/usr/bin/python3
export PATH=$HOME/.cargo/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin
die() { echo "prepare: FAIL: $*" >&2; exit 1; }
step() { echo "== $(date '+%F %T') $*"; }
case "$R$H" in /private/tmp/*/private/tmp/*) ;; *) die "H and R must be under /private/tmp (coord.py init refuses \$HOME)";; esac
ENTS=""; for n in $(cat "$E/ENTRANTS"); do ENTS="$ENTS $REPO/kit/entrants/$n.json"; done
# metadata only (which keychain files are listed and which is default); never reads an item
kc_state() { /usr/bin/security list-keychains -d user; /usr/bin/security default-keychain -d user
  shasum -a 256 "$HOME/Library/Preferences/com.apple.security.plist" 2>/dev/null; }
KC_BEFORE=$(kc_state)

step "programs used in place (not pinned)"
for x in /opt/homebrew/bin/tmux /usr/bin/make /usr/bin/cc /usr/bin/script /usr/bin/curl /usr/bin/sandbox-exec; do
  [ -x "$x" ] || die "missing $x"
done
command -v go > /dev/null || die "Go is needed to build mkvault (Bypass and kdbx vault maker)"

step "native helpers (harness/native, cargo build --release --locked --offline)"
(cd "$REPO/harness/native" && cargo build --release --locked --offline) || die "native build"

step "rivals (rerun/mac/fetch_rivals.py, sha256-checked against rerun/mac/tools.lock.json)"
$P -I "$REPO/rerun/mac/fetch_rivals.py" "$S" --product-git "$PRODUCT_GIT" --product-ref $PRODUCT_REF > "$S.fetch.log" 2>&1 \
  || { tail -20 "$S.fetch.log"; die "fetch_rivals.py (log $S.fetch.log)"; }
grep -q "^in place  age (system, Homebrew).* MATCH" "$S.fetch.log" || die "Homebrew age is not the pinned 1.3.2 (see $S.fetch.log)"
grep -q "^in place  age-plugin-se (system, Homebrew).* MATCH" "$S.fetch.log" || die "Homebrew age-plugin-se is not the pinned 0.2.1"

step "mkvault (editions/v0.4/bypass/mkvault, reproducible Go build): bypass as in v0.4, kdbx as its entrant file says"
mkdir -p "$DL"
MK=$REPO/editions/v0.4/bypass/mkvault
(cd "$MK" && CGO_ENABLED=0 GOFLAGS=-mod=readonly go build -trimpath -ldflags=-buildid= -o "$DL/mkvault" .) || die "mkvault build"
(cd "$MK" && CGO_ENABLED=0 GOFLAGS=-mod=readonly go build -trimpath -buildvcs=false -ldflags=-buildid= -o "$DL/mkvault-kdbx" .) || die "mkvault (kdbx) build"
want=$($P -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["built"][0]["sha256"])' "$E/tools.lock.json")
got=$(shasum -a 256 "$DL/mkvault" | cut -d' ' -f1)
[ "$got" = "$want" ] || echo "prepare: WARNING mkvault sha256 $got differs from the lock $want (Go toolchain differs?); recorded in R/tools/bypass/BUILD"

step "harness copy H=$H"
if ls "$R"/private/results/session-* > /dev/null 2>&1; then
  die "$R already holds timed sessions; refusing to rebuild it (move them out, or set R to a new run root)"
fi
rm -rf "$H" "$R"
mkdir -p "$H"
cp "$E/harness/coord.py" "$E/harness/stats.py" "$E/harness/drive-idle.sh" "$E/harness/edition_cases.py" "$H/"
cp "$REPO/data/v04/m5/cases-mac.json" "$H/cases-v04.json"
(cd "$H" && shasum -a 256 coord.py stats.py drive-idle.sh edition_cases.py cases-v04.json) | tee "$H/HASHES"

step "run root R=$R"
cd "$H" || die "cd $H"
$P -I coord.py init "$R" --bin "$REPO/harness/native/target/release" || die "coord.py init"
sh "$REPO/harness/stage_rivals.sh" "$R" "$S" > "$H/stage-rivals.sha" || die "stage_rivals.sh"
$P -I "$REPO/rerun/check_staged.py" "$R" "$REPO/data/v03/m5/session-20261202T015834-seed20-m5-v03-main/session.json" > "$H/check-staged.log" 2>&1
grep -c MATCH "$H/check-staged.log" | sed 's/^/rival binaries matching the published sessions: /'
# shellcheck disable=SC2086
$P -I "$E/fetch_edition.py" "$DL" "$R" $ENTS > "$H/fetch-edition.log" 2>&1 || { cat "$H/fetch-edition.log"; die "fetch_edition.py"; }
tail -1 "$H/fetch-edition.log"
cp "$DL/mkvault" "$R/tools/bypass/mkvault"; cp "$REPO/editions/v0.4/bypass/bench-tui.sh" "$R/tools/bypass/bench-tui.sh"
mkdir -p "$R/tools/kdbx"; cp "$DL/mkvault-kdbx" "$R/tools/kdbx/mkvault"
chmod 755 "$R/tools/bypass/mkvault" "$R/tools/bypass/bench-tui.sh" "$R/tools/kdbx/mkvault"
kwant=$($P -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["extra_tools"][0]["sha256"])' "$REPO/kit/entrants/kdbx.json")
[ "$(shasum -a 256 "$R/tools/kdbx/mkvault" | cut -d' ' -f1)" = "$kwant" ] || echo "prepare: WARNING tools/kdbx/mkvault differs from kdbx.json ($kwant); recorded in R/tools/bypass/BUILD"
{ echo "mkvault $(shasum -a 256 "$R/tools/bypass/mkvault" | cut -d' ' -f1) built with $(go version)"
  echo "kdbx/mkvault $(shasum -a 256 "$R/tools/kdbx/mkvault" | cut -d' ' -f1) built with $(go version) -buildvcs=false"
  echo "bench-tui.sh $(shasum -a 256 "$R/tools/bypass/bench-tui.sh" | cut -d' ' -f1)"
  echo "tmux $(/opt/homebrew/bin/tmux -V) $(shasum -a 256 "$(realpath /opt/homebrew/bin/tmux)" | cut -d' ' -f1)"; } > "$R/tools/bypass/BUILD"
cat "$R/tools/bypass/BUILD"
chmod -R a+rX "$R/tools"

step "cases: data/v04/m5/cases-mac.json + edition_cases.py + entrant files -> cases-mac.json"
# shellcheck disable=SC2086
$P -I edition_cases.py cases-v04.json cases-mac.json "$R/tools/fastsecrets/fastsecrets" $ENTS || die "edition_cases.py"
shasum -a 256 cases-mac.json | tee -a "$H/HASHES"

step "setup (every entrant; makes this run root's Secure Enclave keys, access control none)"
$P -I coord.py setup cases-mac.json "$R" > "$H/setup.log" 2>&1; src=$?
grep -c ': ok$' "$H/setup.log" | sed 's/^/setup steps ok: /'
grep FAIL "$H/setup.log"
[ "$(kc_state)" = "$KC_BEFORE" ] || die "your keychain search list, default keychain or com.apple.security.plist changed during setup"
[ $src -eq 0 ] || die "setup failed (see $H/setup.log)"

step "validate (5 attempts per row; not timing)"
$P -I coord.py validate cases-mac.json "$R" --attempts 5 > "$H/validate.log" 2>&1
echo "rows: $(grep -c '^validate ' "$H/validate.log"); not 5/5:"
grep '^validate ' "$H/validate.log" | grep -v ' 5/5 ok' | tee "$H/validate-failures.txt"
[ "$(kc_state)" = "$KC_BEFORE" ] || die "your keychain search list, default keychain or com.apple.security.plist changed during validate"
if grep -q . "$H/validate-failures.txt"; then
  die "$(wc -l < "$H/validate-failures.txt" | tr -d ' ') row(s) are not 5/5 (see $H/validate.log)"
fi
[ "$(grep -c '^validate ' "$H/validate.log")" -eq "$($P -I -c 'import json,sys; print(len(json.load(open(sys.argv[1]))["cases"]))' cases-mac.json)" ] \
  || die "validate did not report every row"
echo "prepare: OK. H=$H R=$R. Night runner: scripts/night-edition-v05.sh"
