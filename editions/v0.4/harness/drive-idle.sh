#!/bin/sh
# drive-idle.sh MACHINE KEEP CAP SEED0      (protocol v0.4 edition copy: only the session label (<M>-v04-<kind>) and the default H and R differ from harness/drive-idle.sh; based on results/mac/scripts/drive.sh, which is unchanged)
#
# Runs coord.py sessions of three kinds, main, par20 and cold, each counted on its own: a kind stops when KEEP of its
# sessions were kept by coord.py's load rule or CAP of them were started. Seeds per kind: SEED0, SEED0+1, ...
# Before EVERY session it waits, indefinitely, until all gates pass at the same moment:
#   1. no process of another bench run: an interpreter (python, sh, bash, dash, zsh) running coord.py, drive.sh,
#      drive_helper.sh, drive-idle.sh, diag.sh, phase2b.sh or selftest.py (as the first non-option argument; option
#      values of -X, -W and -o are skipped, so `python3 -X dev coord.py` counts), or `python -m coord|selftest` (this run's own process tree is excluded, so
#      the caffeinate wrapper, the sampler and our subshells never block us). Only this machine (or this container's
#      PID namespace) is visible; a second drive-idle.sh on the same machine is refused by a lock (/tmp/asb-drive-idle.lock);
#   2. macOS only: user idle time (ioreg HIDIdleTime) at least IDLE_MIN seconds (600);
#   3. 1-minute load below cores/2 - 2;
#   4. local time between 23:00 and 08:00; otherwise it sleeps until 23:00.
# On macOS the whole loop runs under `caffeinate -i` (prevents idle sleep only; closes nothing). Linux: no ioreg, no
# caffeinate; gates 1, 3 and 4 still apply (local time = the TZ the process sees; the bench container is UTC).
# If the FIRST main session is discarded although every gate passed, it stops and writes STOP-REASON with that
# session's load samples, so the cap is not burned on a machine that cannot meet the rule. If the FIRST par20 session
# is discarded, it writes STOP-REASON-par20 (with the judged outside-the-bench samples) and skips par20 for the rest of
# this run; main and cold continue. Caveat: a restart counts that par20 session as started and runs par20 again.
# Keep/discard is read from the session's session.json (load_rule.discard), not from the log line.
# Sessions are labeled <MACHINE>-v04-<kind>. A restart RESUMES: per kind it counts the session dirs already in
# R/private/results with that label (started, and kept per session.json), continues after the highest seed used, and
# applies the first-session stop rule only to a kind with no session yet. An old STOP-REASON is renamed, never deleted.
# Harness logic is not changed: this only calls `coord.py session` with --seed --label --kind --only.
#
# Paths (override by environment): H harness copy (default /private/tmp/si-v04-h), R run root (/private/tmp/si-v04-run),
# CASES cases file inside H (cases-mac.json on macOS, cases-linux.json elsewhere), P python3, COPY_TO durable copy of
# R/private/results after each session (macOS default $HOME/asb-bench/results-copy if $HOME/asb-bench exists;
# Linux default /out/results-copy if /out exists), IDLE_MIN (600), POLL (60 s between gate checks).
set -u
[ $# -eq 4 ] || { echo "usage: drive-idle.sh MACHINE KEEP CAP SEED0" >&2; exit 2; }
M=$1; KEEP=$2; CAP=$3; SEED0=$4
OS=$(uname -s)
if [ "$OS" = Darwin ] && [ "${ASB_CAFFEINATED:-}" != 1 ]; then
  ASB_CAFFEINATED=1 exec /usr/bin/caffeinate -i /bin/sh "$0" "$@"
fi
H=${H:-/private/tmp/si-v04-h}; R=${R:-/private/tmp/si-v04-run}
if [ -z "${P:-}" ]; then P=/opt/homebrew/bin/python3; [ -x $P ] || P=/usr/bin/python3; fi
if [ "$OS" = Darwin ]; then CASES=${CASES:-cases-mac.json}; else CASES=${CASES:-cases-linux.json}; fi
if [ -z "${COPY_TO:-}" ]; then
  if [ "$OS" = Darwin ] && [ -d "$HOME/asb-bench" ]; then COPY_TO=$HOME/asb-bench/results-copy
  elif [ "$OS" != Darwin ] && [ -d /out ]; then COPY_TO=/out/results-copy
  else COPY_TO=; fi
fi
IDLE_MIN=${IDLE_MIN:-600}; POLL=${POLL:-60}
cd "$H" || exit 1
[ -f "$CASES" ] || { echo "no $H/$CASES" >&2; exit 1; }
LOG=$H/drive-idle.log
SELF=$$
ts() { date '+%F %T %Z'; }
ids_of() {  # ids_of KIND -> comma list of the case ids that kind runs
  $P -I - "$CASES" "$1" <<'PY'
import json, sys
cases = json.load(open(sys.argv[1]))["cases"]
k = sys.argv[2]
pick = {"main": lambda op: op not in ("cold", "par20"), "par20": lambda op: op == "par20", "cold": lambda op: op == "cold"}[k]
print(",".join(c["id"] for c in cases if pick(c["op"])))
PY
}
gate() {  # prints OK, or WAIT <seconds> <reason>
  $P -I - "$SELF" "$IDLE_MIN" "$POLL" <<'PY'
import os, re, subprocess, sys, time
me, idle_min, poll = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
SCRIPTS = {"coord.py", "drive.sh", "drive_helper.sh", "drive-idle.sh", "diag.sh", "phase2b.sh", "selftest.py"}
MODULES = {"coord", "selftest"}
INTERP = re.compile(r"(?i)^(python[\d.]*|sh|bash|dash|zsh)$")


class Pat:
    """Matches a process that RUNS one of the scripts: an interpreter whose first non-option argument is one of the
    script files (the values of python's -X/-W and sh's -o are skipped, so `python3 -X dev coord.py` counts), or
    `-m coord|selftest`. A command line that merely mentions the name does not match: `pgrep -f coord.py` (not an
    interpreter), `sh -c '... coord.py'` or `bash -lc ...` (stops at a -c), `sh watch.sh coord.py` (not the script)."""
    def search(self, cmd):
        t = cmd.split()
        if not t or not INTERP.match(os.path.basename(t[0])):
            return None
        skip = False
        for j, a in enumerate(t[1:], 1):
            if skip:
                skip = False
                continue
            if a.startswith("-") and len(a) > 1:
                if a == "-c" or (not a.startswith("--") and "c" in a[1:]):
                    return None
                if a == "-m":
                    return re.match(".*", "-m " + t[j + 1]) if j + 1 < len(t) and t[j + 1] in MODULES else None
                skip = a in ("-X", "-W", "-o")
                continue
            b = os.path.basename(a)
            return re.match(re.escape(b), b) if b in SCRIPTS else None
        return None


pat = Pat()
procs = {}  # pid -> (ppid, command)
if os.path.isdir("/proc/self"):
    for p in os.listdir("/proc"):
        if p.isdigit():
            try:
                cmd = open(f"/proc/{p}/cmdline", "rb").read().replace(b"\0", b" ").decode(errors="replace")
                ppid = int(open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[1])
                procs[int(p)] = (ppid, cmd)
            except (OSError, IndexError, ValueError):
                pass
else:
    out = subprocess.run(["/bin/ps", "-axo", "pid=,ppid=,command="], capture_output=True, text=True).stdout
    for line in out.splitlines():
        f = line.split(None, 2)
        if len(f) == 3:
            procs[int(f[0])] = (int(f[1]), f[2])
# this run = our ancestors (caffeinate wrapper, launcher) + the script and all its descendants (sampler, subshells)
mine, p = set(), os.getpid()
while p > 1 and p not in mine:
    mine.add(p)
    p = procs.get(p, (0, ""))[0]
todo = [me]
while todo:
    q = todo.pop()
    mine.add(q)
    todo += [c for c, (pp, _) in procs.items() if pp == q and c not in mine]
others = [f"pid {p} {pat.search(c).group(0)}" for p, (_, c) in procs.items() if p not in mine and pat.search(c)]
lt = time.localtime()
sec = lt.tm_hour * 3600 + lt.tm_min * 60 + lt.tm_sec
# ASB_ANY_HOUR=1 (owner's choice, logged at start and in the edition README): run outside 23:00-08:00.
if os.environ.get("ASB_ANY_HOUR") != "1" and not (lt.tm_hour >= 23 or lt.tm_hour < 8):
    print(f"WAIT {max(60, 23 * 3600 - sec)} outside 23:00-08:00 (local {time.strftime('%H:%M %Z', lt)})"); sys.exit()
if others:
    print(f"WAIT {poll} other bench process: {', '.join(others[:4])}"); sys.exit()
cores = os.cpu_count()
l1 = os.getloadavg()[0]
if not l1 < cores / 2 - 2:
    print(f"WAIT {poll} load1 {l1:.2f} not below {cores / 2 - 2:g}"); sys.exit()
if sys.platform == "darwin":
    out = subprocess.run(["/usr/sbin/ioreg", "-c", "IOHIDSystem", "-d", "4"], capture_output=True, text=True).stdout
    m = re.search(r'"HIDIdleTime" = (\d+)', out)
    idle = int(m.group(1)) // 1_000_000_000 if m else -1
    if idle < idle_min:
        print(f"WAIT {poll} user idle {idle} s, need {idle_min} s" + (" (HIDIdleTime unreadable)" if idle < 0 else "")); sys.exit()
print(f"OK load1={l1:.2f} cores={cores}")
PY
}
verdict() {  # verdict SESSION_DIR -> kept | discard | unknown, from session.json
  $P -I - "$1/session.json" <<'PY'
import json, sys
try:
    m = json.load(open(sys.argv[1]))
    print("discard" if m["load_rule"]["discard"] else "kept")
except Exception:
    print("unknown")
PY
}

CORES=$($P -I -c 'import os; print(os.cpu_count())')
echo "$(ts) start v0.4 machine=$M keep=$KEEP cap=$CAP seed0=$SEED0 cores=$CORES load_gate=<cores/2-2 idle_min=$IDLE_MIN any_hour=${ASB_ANY_HOUR:-0} os=$OS cases=$CASES pid=$SELF copy_to=${COPY_TO:-none}" >> "$LOG"
LOCK=/tmp/asb-drive-idle.lock
if ! mkdir "$LOCK" 2>/dev/null; then
  op=$(cat "$LOCK/pid" 2>/dev/null)
  if [ -n "$op" ] && kill -0 "$op" 2>/dev/null; then echo "another drive-idle.sh (pid $op) holds $LOCK; not starting" >&2; exit 3; fi
  echo "$(ts) taking over a stale lock $LOCK (pid ${op:-none} not running)" >> "$LOG"
fi
echo $SELF > "$LOCK/pid"
rm -f "$H/DRIVE_DONE"
for f in STOP-REASON STOP-REASON-par20; do [ -f "$H/$f" ] && mv "$H/$f" "$H/$f.$(date '+%Y%m%dT%H%M%S')"; done
# load-cause sampler (from drive.sh): every 30 s the 1-minute load and the 6 busiest processes (names only)
( while [ ! -f "$H/DRIVE_DONE" ]; do
    { date '+%F %T'
      if [ "$OS" = Darwin ]; then /usr/sbin/sysctl -n vm.loadavg; /bin/ps -Ao pcpu,comm -r | /usr/bin/head -7
      else cat /proc/loadavg; ps -eo pcpu,comm --sort=-pcpu 2>/dev/null | head -7; fi; } >> "$H/psamp-$M-v04.log" 2>&1
    sleep 30
  done ) &
SAMP=$!
trap 'echo "$(ts) stopped by signal" >> "$LOG"; kill $SAMP 2>/dev/null; rm -f "$LOCK/pid"; rmdir "$LOCK" 2>/dev/null; exit 130' INT TERM HUP

resume() {  # resume KIND -> "kept started next_seed" from this machine's v0.3 session dirs of that kind
  $P -I - "$R/private/results" "$M-v04-$1" "$SEED0" <<'PY'
import glob, json, os, re, sys
res, label, seed0 = sys.argv[1], sys.argv[2], int(sys.argv[3])
k = s = 0
seeds = []
for d in glob.glob(os.path.join(res, "session-*-seed*-" + label)):
    m = re.search(r"-seed(\d+)-" + re.escape(label) + "$", d)
    if not m:
        continue
    s += 1
    seeds.append(int(m.group(1)))
    try:
        k += not json.load(open(os.path.join(d, "session.json")))["load_rule"]["discard"]
    except Exception:
        pass
print(k, s, max(max(seeds) + 1, seed0) if seeds else seed0)
PY
}
stop=0
for kind in main par20 cold; do
  set -- $(resume $kind)
  eval "k_$kind=${1:-0}; s_$kind=${2:-0}; seed_$kind=${3:-$SEED0}"
  if [ "${2:-0}" -gt 0 ]; then eval "first_done_$kind=1"; else eval "first_done_$kind=0"; fi
  echo "$(ts) resume $kind: kept=${1:-0} started=${2:-0} next_seed=${3:-$SEED0}" >> "$LOG"
done
while [ $stop -eq 0 ]; do
  progressed=0
  for kind in main par20 cold; do
    eval "k=\$k_$kind; s=\$s_$kind"
    { [ "$k" -ge "$KEEP" ] || [ "$s" -ge "$CAP" ]; } && continue
    progressed=1
    ids=$(ids_of $kind)
    [ -n "$ids" ] || { echo "$(ts) $kind: no rows in $CASES, kind skipped" >> "$LOG"; eval "s_$kind=$CAP"; continue; }
    waited=0; last=""
    while :; do
      g=$(gate)
      case "$g" in OK*) break ;; esac
      reason=${g#WAIT * }
      [ -n "$g" ] || reason="gate check failed (no output)"
      # log a change of gate kind at once (numbers ignored), an unchanged one about every 10 minutes
      key=$(echo "$reason" | tr -d '0-9.')
      if [ "$key" != "$last" ] || [ $((waited % 600)) -lt "$POLL" ]; then echo "$(ts) $kind gate: $reason" >> "$LOG"; fi
      last=$key
      secs=$(echo "$g" | cut -d' ' -f2)
      case "$secs" in ''|*[!0-9]*) secs=$POLL ;; esac
      sleep "$secs" & wait $!   # wait, not a foreground sleep, so a TERM stops the driver at once
      waited=$((waited + secs))
    done
    eval "seed=\$seed_$kind"; eval "s_$kind=$((s + 1)); seed_$kind=$((seed + 1))"
    echo "$(ts) $kind seed=$seed start, gates passed: $g" >> "$LOG"
    slog="$H/session-$M-v04-$kind-$seed.log"
    $P -I coord.py session "$CASES" "$R" --seed $seed --label "$M-v04-$kind" --kind $kind --only "$ids" > "$slog" 2>&1
    rc=$?
    line=$(grep '^session ' "$slog" | head -1)
    sdir=$(echo "$line" | sed -n 's/.*results in //p')
    line=$(echo "$line" | cut -c1-300)
    v=unknown; [ -n "$sdir" ] && v=$(verdict "$sdir")
    echo "$(ts) $kind seed=$seed rc=$rc verdict=$v $line" >> "$LOG"
    # durable copy between sessions (/private/tmp does not survive a reboot)
    if [ -n "$COPY_TO" ]; then
      mkdir -p "$COPY_TO"
      if command -v rsync >/dev/null 2>&1; then rsync -a "$R/private/results/" "$COPY_TO/"; else cp -R "$R/private/results/." "$COPY_TO/"; fi
    fi
    [ "$v" = kept ] && eval "k_$kind=$((k + 1))"
    eval "fd=\$first_done_$kind"
    if [ $kind != cold ] && [ "$fd" -eq 0 ]; then
      eval "first_done_$kind=1"
      if [ "$v" != kept ]; then
        { echo "first $kind session not kept although every gate passed before it ($g); stopping, cap not burned"
          echo "session: $line"
          [ -n "$sdir" ] && $P -I - "$sdir/session.json" <<'PY'
import json, sys
m = json.load(open(sys.argv[1]))
print("load_rule:", json.dumps(m.get("load_rule")))
for k in ("fast", "slow"):
    if "outside_load" in m:  # par20 sessions (v0.3): the judged sample
        print(f"outside-the-bench busy cores (judged), {k} pass:", m["outside_load"].get(k, []))
        print(f"quiet probes (outside cores, tree cores), {k} pass:",
              [(p["outside"], p["tree"]) for p in m.get("outside_probes", {}).get(k, [])])
    print(f"pre-round 1-minute load, {k} pass:", [round(x, 2) for x in m.get("load", {}).get(k, [])])
    print(f"end-of-round 1-minute load, {k} pass:", [round(x, 2) for x in m.get("load_end_of_round", {}).get(k, [])])
PY
          echo "load-cause sampler: $H/psamp-$M-v04.log"; } > "$H/STOP-REASON$( [ $kind = par20 ] && echo -par20)" 2>&1
        # A discarded first par20 session (chip/keychain daemon CPU may count as outside load) skips only par20 for
        # this run, so main and cold still run tonight; a discarded first main session stops everything.
        if [ $kind = par20 ]; then
          echo "$(ts) par20 SKIPPED for this run, main and cold continue: see $H/STOP-REASON-par20" >> "$LOG"
          s_par20=$CAP; continue
        fi
        echo "$(ts) STOP: see $H/STOP-REASON" >> "$LOG"
        stop=1; break
      fi
    fi
  done
  [ $progressed -eq 0 ] && stop=1
done
echo "$(ts) DONE main kept=$k_main started=$s_main par20 kept=$k_par20 started=$s_par20 cold kept=$k_cold started=$s_cold" >> "$LOG"
: > "$H/DRIVE_DONE"
kill $SAMP 2>/dev/null
rm -f "$LOCK/pid"; rmdir "$LOCK" 2>/dev/null
