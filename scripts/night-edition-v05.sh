#!/bin/sh
# night-edition-v05.sh   (secrets-index edition v0.5, M5 only; DUMMY DATA ONLY)
#
# Runs the v0.5 session set to the end, safe to start from launchd (absolute paths, own PATH, logs to a file, one
# reason line and a non-zero exit on failure). Started once, at 02:00 on 2026-12-04, by
# scripts/edition-v05-launch.sh. It never commits, pushes or publishes (scripts/publish-edition.sh does, after it).
#   1. preflight, fail fast: run root and harness copy present (editions/v0.5/prepare.sh made them), every harness file
#      matches the repo, cases-mac.json unchanged since prepare validated it, every staged tool matches its pin
#      (editions/v0.5/tools.lock.json and the entrant files), no other night runner, and a validate (5 attempts, not
#      timing) of EVERY row passes 5 of 5, so a dead server port, a locked keychain or a broken TUI grant stops here;
#   2. the protocol's driver, editions/v0.5/harness/drive-idle.sh, with ASB_ANY_HOUR=1 (the owner's choice for this
#      edition): before EVERY session it waits until no other bench process runs, the user has been idle 600 s and the
#      1-minute load is below cores/2 - 2, at any hour (the protocol's 23:00 to 08:00 window is off, so a set that is
#      not finished at 08:00 continues whenever the Mac is idle; summarize.py lists every session outside the window).
#      Same session set as v0.3.1 and v0.4 on the M5: `drive-idle.sh m5 5 8 20` (main, par20 and cold; keep 5 of
#      each, start at most 8 of each, seeds from 20);
#   3. at STOP_AT (default 20:00) with the set unfinished: if no session is running it stops the driver and exits 3. A
#      session already running is never cut; the runner waits for it, then stops. A restart resumes (the driver counts
#      the sessions already in R);
#   4. when the set is complete: copies the sessions to data/v05/m5 (attempts gzipped), writes expected-v0.5/ with
#      editions/v0.5/summarize.py, runs editions/v0.5/verify_edition.py, prints the summary, and writes
#      H/EDITION_DONE only if verify passed.
# Exit: 0 done (summary written and verified; whether another entrant beats fastsecrets anywhere is in
# expected-v0.5/SUMMARY.md and flags.json, and is a result, not a failure), 2 preflight, 3 STOP_AT reached (resumes on
# restart), 4 the driver stopped (STOP-REASON), 5 sessions kept < 5 for main or cold (cap reached), 6 summary or
# verify failed, 7 the driver died.
# Environment overrides: H R COPY_TO STOP_AT (HH:MM) LOG.
set -u
PATH=/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin; export PATH
umask 022
REPO=$(cd "$(dirname "$0")/.." && pwd -P)
E=$REPO/editions/v0.5
H=${H:-/private/tmp/si-v05-h}; R=${R:-/private/tmp/si-v05-run}
COPY_TO=${COPY_TO:-$HOME/secrets-index-runs/v0.5/results-copy}   # durable: /private/tmp does not survive a reboot
STOP_AT=${STOP_AT:-20:00}
LOG=${LOG:-$HOME/Library/Logs/secrets-index-v05-night.log}
P=/opt/homebrew/bin/python3; [ -x $P ] || P=/usr/bin/python3
M=m5; KEEP=5; CAP=8; SEED0=20
mkdir -p "$(dirname "$LOG")" "$COPY_TO" || { echo "REASON: cannot create the log or copy dir" >&2; exit 2; }
exec >> "$LOG" 2>&1
ts() { date '+%F %T %Z'; }
say() { echo "$(ts) night-edition-v05: $*"; }
fail() { code=$1; shift; say "REASON: $*"; say "exit $code"; exit "$code"; }
say "start pid $$ repo $REPO H $H R $R copy_to $COPY_TO stop_at $STOP_AT any_hour=1"

# ---------------------------------------------------------------- 0. one runner at a time
LOCK=/private/tmp/si-night-edition-v05.lock
if ! mkdir "$LOCK" 2>/dev/null; then
  op=$(cat "$LOCK/pid" 2>/dev/null)
  if [ -n "$op" ] && kill -0 "$op" 2>/dev/null; then fail 2 "another night-edition-v05.sh (pid $op) is running"; fi
  say "taking over a stale lock (pid ${op:-none} not running)"
fi
echo $$ > "$LOCK/pid"
DRV=""
cleanup() { rm -f "$LOCK/pid"; rmdir "$LOCK" 2>/dev/null; }
trap 'say "stopped by signal"; [ -n "$DRV" ] && kill -TERM "$DRV" 2>/dev/null; cleanup; exit 130' INT TERM HUP

# ---------------------------------------------------------------- already done?
if [ -f "$H/EDITION_DONE" ]; then   # written only after verify_edition.py passed (a failed verify is never "done")
  say "edition already complete: $REPO/expected-v0.5/SUMMARY.md"; cleanup; exit 0
fi

# ---------------------------------------------------------------- 1. preflight
[ -d "$R/private/results" ] || { cleanup; fail 2 "no run root $R (reboot?): run editions/v0.5/prepare.sh"; }
for f in coord.py stats.py drive-idle.sh cases-mac.json HASHES; do [ -f "$H/$f" ] || { cleanup; fail 2 "no $H/$f: run editions/v0.5/prepare.sh"; }; done
for f in coord.py stats.py drive-idle.sh; do
  a=$(shasum -a 256 "$H/$f" | cut -d' ' -f1); b=$(shasum -a 256 "$E/harness/$f" | cut -d' ' -f1)
  [ "$a" = "$b" ] || { cleanup; fail 2 "$H/$f differs from editions/v0.5/harness/$f (re-run prepare.sh)"; }
done
cmp -s "$H/stats.py" "$REPO/harness/stats.py" || { cleanup; fail 2 "edition stats.py is not byte-identical to harness/stats.py"; }
want=$(grep ' cases-mac.json$' "$H/HASHES" | cut -d' ' -f1); got=$(shasum -a 256 "$H/cases-mac.json" | cut -d' ' -f1)
[ -n "$want" ] && [ "$want" = "$got" ] || { cleanup; fail 2 "cases-mac.json changed since prepare.sh validated it"; }
ENTS=""; for n in $(cat "$E/ENTRANTS"); do ENTS="$ENTS $REPO/kit/entrants/$n.json"; done
# shellcheck disable=SC2086
$P -I - "$E/tools.lock.json" "$R/tools" "$H/cases-mac.json" $ENTS <<'PY' || { cleanup; fail 2 "a staged tool differs from its pin (editions/v0.5/tools.lock.json or an entrant file), or the cases file names another fastsecrets"; }
import hashlib, json, os, sys
lock, tools, cases = json.load(open(sys.argv[1])), sys.argv[2], json.load(open(sys.argv[3]))
arts = list(lock["artifacts"])
for p in sys.argv[4:]:
    arts += json.load(open(p))["artifacts"]["darwin-arm64"]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.isfile(p) else "MISSING"
bad = []
for a in arts:
    for dst, s in a["stage"].items():
        h = sha(os.path.join(tools, dst, s["main"]) if s.get("tree") else os.path.join(tools, dst))
        if h != s["sha256"]:
            bad.append(f"{dst} {h[:12]}")
fs = sha(os.path.join(tools, "fastsecrets", "fastsecrets"))
if cases.get("fastsecrets_sha256") != fs:
    bad.append(f"cases fastsecrets_sha256 {str(cases.get('fastsecrets_sha256'))[:12]} != staged {fs[:12]}")
print("staged tools:", "MATCH" if not bad else "DIFFER " + ", ".join(bad))
sys.exit(1 if bad else 0)
PY
for x in /opt/homebrew/bin/tmux /usr/bin/sandbox-exec /usr/bin/caffeinate "$R/tools/bypass/bench-tui.sh" "$R/tools/bypass/mkvault"; do
  [ -e "$x" ] || { cleanup; fail 2 "missing $x"; }
done
say "preflight validate (every row, 5 attempts each; not timing)"
(cd "$H" && $P -I coord.py validate cases-mac.json "$R" --attempts 5) > "$H/night-validate.log" 2>&1
vrc=$?
grep '^validate ' "$H/night-validate.log" | grep -v ' 5/5 ok' > "$H/night-validate-failures.txt"
nrows=$($P -I -c 'import json,sys; print(len(json.load(open(sys.argv[1]))["cases"]))' "$H/cases-mac.json")
if [ $vrc -ne 0 ] || [ -s "$H/night-validate-failures.txt" ] || [ "$(grep -c '^validate ' "$H/night-validate.log")" -ne "$nrows" ]; then
  cat "$H/night-validate-failures.txt"; tail -5 "$R/entrants/bypass/tui.log" 2>/dev/null
  cleanup; fail 2 "preflight validate: $(wc -l < "$H/night-validate-failures.txt" | tr -d ' ') row(s) not 5/5 of $nrows (see $H/night-validate.log)"
fi
say "preflight ok: $(grep -c '^validate ' "$H/night-validate.log") rows 5/5"

# ---------------------------------------------------------------- 2. the driver (gated before every session, any hour)
if [ ! -f "$H/DRIVE_DONE" ] || [ "$(ls -d "$R"/private/results/session-*-$M-v05-* 2>/dev/null | wc -l)" -eq 0 ]; then
  (cd "$H" && ASB_ANY_HOUR=1 H="$H" R="$R" CASES=cases-mac.json COPY_TO="$COPY_TO" P="$P" exec /bin/sh "$H/drive-idle.sh" $M $KEEP $CAP $SEED0) >> "$H/drive-idle.out" 2>&1 &
  DRV=$!
  say "driver started (pid $DRV): ASB_ANY_HOUR=1 drive-idle.sh $M $KEEP $CAP $SEED0; its log: $H/drive-idle.log"
  sh_min() { echo "$1" | awk -F: '{print $1*60+$2}'; }
  stop_min=$(sh_min "$STOP_AT")
  while kill -0 "$DRV" 2>/dev/null; do
    [ -f "$H/DRIVE_DONE" ] && break
    now=$(sh_min "$(date '+%H:%M')")
    if [ "$now" -ge "$stop_min" ] && [ "$now" -lt $((23 * 60 + 59)) ]; then
      if pgrep -f "coord.py session cases-mac.json $R" > /dev/null 2>&1; then
        :   # a session is running: never cut it; check again in a minute
      else
        kill -TERM "$DRV" 2>/dev/null; wait "$DRV" 2>/dev/null
        k=$(ls -d "$R"/private/results/session-*-$M-v05-* 2>/dev/null | wc -l | tr -d ' ')
        cleanup; fail 3 "STOP_AT $STOP_AT reached with the set unfinished ($k sessions so far; a restart resumes); last driver lines: $(tail -2 "$H/drive-idle.log" | tr '\n' ' ')"
      fi
    fi
    sleep 60 & wait $!
  done
  wait "$DRV" 2>/dev/null
fi
[ -f "$H/STOP-REASON" ] && { cleanup; fail 4 "driver stopped: $(head -1 "$H/STOP-REASON") (see $H/STOP-REASON)"; }
[ -f "$H/DRIVE_DONE" ] || { cleanup; fail 7 "driver exited without DRIVE_DONE; see $H/drive-idle.log and $H/drive-idle.out"; }
say "driver done: $(grep ' DONE ' "$H/drive-idle.log" | tail -1)"
[ -f "$H/STOP-REASON-par20" ] && say "BAD NEWS: par20 was skipped this run: $(head -1 "$H/STOP-REASON-par20")"

# ---------------------------------------------------------------- 3. kept sessions per kind
KEPT=$($P -I - "$R/private/results" "$M-v05" <<'PY'
import glob, json, os, sys
k = {"main": 0, "par20": 0, "cold": 0}
for d in glob.glob(os.path.join(sys.argv[1], f"session-*-{sys.argv[2]}-*")):
    m = json.load(open(os.path.join(d, "session.json")))
    k[m["kind"]] += not m["load_rule"]["discard"]
print(" ".join(f"{a}={b}" for a, b in k.items()))
PY
)
say "kept sessions: $KEPT"
case " $KEPT " in *" main=5 "*) ;; *) cleanup; fail 5 "fewer than 5 kept main sessions ($KEPT): the cap was reached";; esac
case " $KEPT " in *" cold=5 "*) ;; *) cleanup; fail 5 "fewer than 5 kept cold sessions ($KEPT)";; esac
case " $KEPT " in *" par20=5 "*) ;; *) say "BAD NEWS: fewer than 5 kept par20 sessions ($KEPT): par20 rows will be unranked";; esac

# ---------------------------------------------------------------- 4. package, summarize, verify
D=$REPO/data/v05/m5
rm -rf "$D" "$REPO/expected-v0.5"   # both are rebuilt from R; neither is committed before verify passes
mkdir -p "$D"
cp "$H/cases-mac.json" "$D/cases-mac.json"
for s in "$R"/private/results/session-*-$M-v05-*; do
  n=$(basename "$s"); mkdir -p "$D/$n"
  cp "$s/session.json" "$D/$n/session.json"
  gzip -9 -n -c "$s/attempts.jsonl" > "$D/$n/attempts.jsonl.gz"
done
mkdir -p "$REPO/editions/v0.5/run"
cp "$H/drive-idle.log" "$H/night-validate.log" "$REPO/editions/v0.5/run/" 2>/dev/null
mkdir -p "$REPO/expected-v0.5"
$P -I "$E/summarize.py" "$REPO/expected-v0.5" "$R"/private/results/session-*-$M-v05-* > "$H/summary.out" 2>&1
src=$?
[ $src -eq 0 ] || [ $src -eq 10 ] || { cat "$H/summary.out"; cleanup; fail 6 "summarize.py failed (rc $src)"; }
$P -I "$E/verify_edition.py" > "$H/verify.out" 2>&1; vrc=$?
grep -E '^(FAIL|VERIFY)' "$H/verify.out"
echo "================ SUMMARY (bad news first) ================"
[ $vrc -eq 0 ] || echo "- VERIFY FAILED: see $H/verify.out"
cat "$REPO/expected-v0.5/SUMMARY.md" | sed -n '1,/^## Every comparison/p'
echo "=========================================================="
[ $vrc -eq 0 ] || { cleanup; fail 6 "verify_edition.py failed (see $H/verify.out)"; }
if [ $src -eq 10 ]; then
  say "DONE. Another entrant beats, may beat, or has an unresolved pair against fastsecrets on at least one row (see expected-v0.5/flags.json); the publish report lists them first."
else
  say "DONE. No other entrant beats fastsecrets on a compared row, and every pair has a verdict."
fi
say "nothing was committed or published; files: data/v05/m5, expected-v0.5, editions/v0.5/run"
date '+%F %T %Z' > "$H/EDITION_DONE"
cleanup
exit 0
