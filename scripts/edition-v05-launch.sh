#!/bin/sh
# edition-v05-launch.sh   (secrets-index edition v0.5; started by launchd at 02:00 PT, see
# scripts/com.local.secrets-index-edition-v05.plist.example)
#
# Runs ONCE: it exits at once unless today is RUN_DATE (2026-12-04) and no DONE marker exists; it writes the DONE marker
# when it ends, whatever the outcome, so a reload or a later calendar match never runs it again. Under caffeinate (no
# idle or system sleep while it runs):
#   1. publish preflight (push auth, HF token, Playwright, Chrome, tg-send). A failed preflight is reported by
#      Telegram at once (publish not armed); the benchmark still runs, and publish then fails with the same reason.
#      No message is sent when all is well until the report (no 02:00 ping);
#   2. scripts/night-edition-v05.sh (the session set, summary, verify). A non-zero exit is reported with its REASON
#      line, and nothing is published;
#   3. scripts/publish-edition.sh (its own report or failure line by Telegram).
# Logs: ~/Library/Logs/secrets-index-v05-launch.log (this script), -night.log, -publish.log.
set -u
PATH=/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin; export PATH
umask 022
REPO=$(cd "$(dirname "$0")/.." && pwd -P)
RUN_DATE=${RUN_DATE:-2026-12-04}
ST=${LAUNCH_STATE:-$HOME/secrets-index-runs/v0.5}
LOG=${LAUNCH_LOG:-$HOME/Library/Logs/secrets-index-v05-launch.log}
NIGHT_LOG=${NIGHT_LOG:-$HOME/Library/Logs/secrets-index-v05-night.log}
TG_SEND=${TG_SEND:-$HOME/.local/bin/tg-send}
mkdir -p "$ST" "$(dirname "$LOG")" || exit 2
exec >> "$LOG" 2>&1
say() { echo "$(date '+%F %T %Z') launch-v05: $*"; }
tg() { if [ -n "${TG_STUB_FILE:-}" ]; then { echo "---- $(date '+%F %T')"; cat; } >> "$TG_STUB_FILE"; else "$TG_SEND" || say "telegram send FAILED"; fi; }

if [ "$(date +%F)" != "$RUN_DATE" ]; then say "today is $(date +%F), not $RUN_DATE: nothing to do"; exit 0; fi
if [ -f "$ST/DONE" ]; then say "DONE marker exists ($(cat "$ST/DONE")): never re-runs"; exit 0; fi
if [ -z "${SI_CAFFEINATED:-}" ]; then
  SI_CAFFEINATED=1 exec /usr/bin/caffeinate -i -s /bin/sh "$0" "$@"
fi
L=/private/tmp/si-edition-v05-launch.lock
if ! mkdir "$L" 2>/dev/null; then
  op=$(cat "$L/pid" 2>/dev/null)
  if [ -n "$op" ] && kill -0 "$op" 2>/dev/null; then say "already running (pid $op)"; exit 0; fi
fi
echo $$ > "$L/pid"
finish() { echo "$(date '+%F %T %Z') $1" > "$ST/DONE"; rm -f "$L/pid"; rmdir "$L" 2>/dev/null; say "end: $1"; exit "$2"; }
trap 'finish "stopped by a signal" 130' INT TERM HUP

say "start pid $$ repo $REPO"
H=${H:-/private/tmp/si-v05-h}
for m in "$H/EDITION_DONE" "$ST/publish/PUBLISHED"; do  # left by a test or an earlier run: tonight would be skipped
  if [ -e "$m" ]; then
    echo "secrets-index v0.5: NOT started: stale marker $m exists (an earlier run or a test). Nothing ran." | tg
    finish "stale marker $m" 2
  fi
done
if ! sh "$REPO/scripts/publish-edition.sh" --preflight; then
  why=$(grep 'FAIL at preflight' "${PUB_LOG:-$HOME/Library/Logs/secrets-index-v05-publish.log}" | tail -1 | sed 's/.*FAIL at preflight: //')
  echo "secrets-index v0.5: publish preflight FAILED: $why. The benchmark runs anyway; publish will fail until this is fixed (then run scripts/publish-edition.sh)." | tg
fi

sh "$REPO/scripts/night-edition-v05.sh"; nrc=$?
if [ $nrc -ne 0 ]; then
  why=$(grep 'REASON:' "$NIGHT_LOG" | tail -1 | sed 's/.*REASON: //')
  echo "secrets-index v0.5: night run FAILED (exit $nrc): $why. Nothing was published. Log: $NIGHT_LOG" | tg
  finish "night run failed, exit $nrc" $nrc
fi
sh "$REPO/scripts/publish-edition.sh"; prc=$?
[ $prc -eq 0 ] && finish "published" 0
finish "publish failed, exit $prc (its failure line went to Telegram)" $prc
