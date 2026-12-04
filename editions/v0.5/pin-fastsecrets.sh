#!/bin/sh
# pin-fastsecrets.sh VERSION   (secrets-index edition v0.5; DUMMY DATA ONLY)
#
# Pins fastsecrets VERSION for edition v0.5: the ONE fastsecrets entry of editions/v0.5/tools.lock.json.
#   1. downloads fastsecrets-aarch64-apple-darwin.tar.gz and SHA256SUMS from the vVERSION release of abe238/fastsecrets;
#   2. refuses unless SHA256SUMS has exactly one line for that file and it equals the archive's sha256, the archive
#      holds exactly one bin/fastsecrets, and that binary's --version names VERSION;
#   3. rewrites the lock entry (version, URLs, archive sha256, staged path and sha256), keeping a backup;
#   4. re-runs editions/v0.5/prepare.sh (new run root, cases file with the new fastsecrets_sha256, validate of every
#      row). If prepare fails, it restores the previous lock, re-runs prepare.sh on it and exits 1;
#   5. commits the lock on the current branch (plain git commit, that file only).
# Already pinned to VERSION with the same hashes: prints so and exits 0 (nothing changes).
# Refuses while a night run holds the run root. Test switches: PIN_BASE_URL (release download base, e.g. file:///dir),
# PIN_LOCK (another lock file), PIN_NO_PREPARE=1 and PIN_NO_COMMIT=1 (skip steps 4 and 5).
set -u
V=${1:-}
case "$V" in [0-9]*.[0-9]*.[0-9]*) ;; *) echo "usage: $0 VERSION   (for example 0.5.0)" >&2; exit 2;; esac
case "$V" in *[!0-9A-Za-z.+-]*) echo "pin: bad version $V" >&2; exit 2;; esac
REPO=$(cd "$(dirname "$0")/../.." && pwd -P)
E=$REPO/editions/v0.5
LOCKF=${PIN_LOCK:-$E/tools.lock.json}
BASE=${PIN_BASE_URL:-https://github.com/abe238/fastsecrets/releases/download/v$V}
FILE=fastsecrets-aarch64-apple-darwin.tar.gz
P=/opt/homebrew/bin/python3; [ -x $P ] || P=/usr/bin/python3
export PATH=/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin
die() { echo "pin: REFUSED: $*" >&2; exit 1; }

L=/private/tmp/si-night-edition-v05.lock
if [ -f "$L/pid" ] && kill -0 "$(cat "$L/pid")" 2>/dev/null; then die "a night run (pid $(cat "$L/pid")) is running"; fi
if ls /private/tmp/si-v05-run/private/results/session-* > /dev/null 2>&1 && [ "${PIN_NO_PREPARE:-0}" != 1 ]; then
  die "/private/tmp/si-v05-run already holds timed sessions; a new pin would need a new edition run"
fi

T=$(mktemp -d /private/tmp/si-v05-pin.XXXXXX) || die "mktemp"
trap 'rm -rf "$T"' EXIT
curl -fsSL --retry 2 -o "$T/$FILE" "$BASE/$FILE" || die "download $BASE/$FILE"
curl -fsSL --retry 2 -o "$T/SHA256SUMS" "$BASE/SHA256SUMS" || die "download $BASE/SHA256SUMS"
got=$(shasum -a 256 "$T/$FILE" | cut -d' ' -f1)
n=$(awk -v f="$FILE" '{g=$2; sub(/^\*/, "", g)} g==f' "$T/SHA256SUMS" | wc -l | tr -d ' ')
[ "$n" = 1 ] || die "SHA256SUMS has $n lines for $FILE (exactly 1 expected)"
want=$(awk -v f="$FILE" '{g=$2; sub(/^\*/, "", g)} g==f {print tolower($1)}' "$T/SHA256SUMS")
[ "$got" = "$want" ] || die "archive sha256 $got differs from SHA256SUMS $want"
mkdir "$T/x" && tar -xzf "$T/$FILE" -C "$T/x" || die "unpack"
bins=$(cd "$T/x" && find . -type f -path '*/bin/fastsecrets' | sed 's|^\./||')
[ "$(printf '%s\n' "$bins" | grep -c .)" = 1 ] || die "the archive holds $(printf '%s\n' "$bins" | grep -c .) bin/fastsecrets files (exactly 1 expected): $bins"
xattr -dr com.apple.quarantine "$T/x" 2>/dev/null
ver=$("$T/x/$bins" --version 2>&1 | head -1)
case "$ver" in *"$V"*) ;; *) die "bin/fastsecrets --version says '$ver', not $V";; esac
staged=$(shasum -a 256 "$T/x/$bins" | cut -d' ' -f1)
echo "pin: fastsecrets $V: archive $got (matches SHA256SUMS), bin $bins $staged ('$ver')"

cp "$LOCKF" "$T/lock.before"
$P -I - "$LOCKF" "$V" "$BASE" "$FILE" "$got" "$bins" "$staged" <<'PY'
import json, sys
p, v, base, file, sha, frm, staged = sys.argv[1:]
lock = json.load(open(p))
fs = [a for a in lock["artifacts"] if a["name"] == "fastsecrets"]
assert len(fs) == 1, f"{len(fs)} fastsecrets entries in the lock (exactly 1 expected)"
a = fs[0]
new = {"version": v, "url": f"{base}/{file}", "file": file, "sha256": sha, "checksum_file": f"{base}/SHA256SUMS",
       "stage": {"fastsecrets/fastsecrets": {"from": frm, "sha256": staged}}}
if all(a.get(k) == x for k, x in new.items()):
    print("pin: already pinned; nothing changes")
    sys.exit(3)
a.update(new)
a["note"] = f"release build {v} (pinned by editions/v0.5/pin-fastsecrets.sh). get and run are native in the binary; libexec/ is not needed by any row."
json.dump(lock, open(p + ".new", "w"), indent=1)
PY
rc=$?
[ $rc -eq 3 ] && exit 0
[ $rc -eq 0 ] || die "lock update failed"
mv "$LOCKF.new" "$LOCKF"
mkdir -p /private/tmp/si-v05-logs && cp "$T/lock.before" "/private/tmp/si-v05-logs/tools.lock.json.before-$V.$(date +%Y%m%dT%H%M%S)"
echo "pin: lock updated: $(grep -A3 '"name": "fastsecrets"' "$LOCKF" | grep version)"

if [ "${PIN_NO_PREPARE:-0}" != 1 ]; then
  PL=/private/tmp/si-v05-logs/prepare-pin-$V.log; mkdir -p /private/tmp/si-v05-logs
  echo "pin: prepare.sh (log $PL)"
  if ! sh "$E/prepare.sh" > "$PL" 2>&1; then
    tail -5 "$PL"
    cp "$T/lock.before" "$LOCKF"
    echo "pin: prepare FAILED with $V; restored the previous lock; re-running prepare.sh on it" >&2
    sh "$E/prepare.sh" > "$PL.restore" 2>&1 && echo "pin: previous pin prepared again (log $PL.restore)" >&2 \
      || echo "pin: prepare FAILED on the previous pin too (log $PL.restore): the night run will fail its preflight" >&2
    exit 1
  fi
  tail -1 "$PL"
fi
if [ "${PIN_NO_COMMIT:-0}" != 1 ]; then
  git -C "$REPO" add "$LOCKF" && git -C "$REPO" commit -q -m "Edition v0.5: pin fastsecrets $V (release archive checked against its SHA256SUMS; validate 5/5)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01FoB2vRu3Fa93spa4ex2ozU" -- "$LOCKF" \
    || die "git commit of the lock failed (the lock is updated and prepared; commit it by hand)"
  echo "pin: committed $(git -C "$REPO" log --oneline -1)"
fi
echo "pin: OK fastsecrets $V"
