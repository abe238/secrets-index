#!/bin/sh
# bench-tui.sh BYPASS TMUX VAULT GRANT_ENV READY LOG       (secrets-index protocol v0.4, Bypass entrant; DUMMY DATA ONLY)
#
# The Bypass entrant's daemon, run by coord.py inside the entrant's sandbox (like the fnox and gopass supervisors).
# Every step a person would do by hand is done here with tmux, the way Bypass's own evals drive its TUI
# (evals/tmux_integration_test.go: new-session -d, send-keys -l, capture-pane):
#   1. start the Bypass TUI on VAULT in a detached tmux session (private tmux socket in $TMUX_TMPDIR, the entrant's tmp);
#   2. wait for "UNLOCK VAULT", type the dummy master password ($BYPASS_BENCH_PASSWORD), Enter, wait for the entries;
#   3. send ONE batch request for every entry and field the bench rows use (GRANT_ENV), as the bench identity
#      ($BYPASS_IDENTITY_TOKEN), wait for the review dialog, press "s" (Approve for this session);
#   4. check: that request exits 0, and a second request for the same batch exits 0 with no key pressed;
#   5. write READY (coord.py's ready check), then idle. On TERM: kill the tmux server, remove READY.
# Any step that does not complete in its time limit writes LOG, never writes READY, and exits 1: the bench rows
# then fail their contract (the request times out), so a failed grant is visible, never silently timed.
# Values never reach argv, the screen or LOG: the requests run /usr/bin/true. The master password is a dummy and
# goes through `tmux send-keys -l` (argv of a short-lived tmux client, inside the entrant's sandbox).
set -u
[ $# -eq 6 ] || { echo "usage: bench-tui.sh BYPASS TMUX VAULT GRANT_ENV READY LOG" >&2; exit 2; }
B=$1; TM=$2; V=$3; G=$4; READY=$5; LOG=$6
S=bench
/bin/rm -f "$READY"
log() { echo "$(/bin/date '+%F %T') $*" >> "$LOG"; }
t() { "$TM" -f /dev/null "$@"; }
screen() { t capture-pane -p -t "$S" 2>/dev/null; }
wait_for() {  # wait_for TEXT TENTHS -> 0 when TEXT is on screen
  n=0
  while [ $n -lt "$2" ]; do
    screen | /usr/bin/grep -q -- "$1" && return 0
    /bin/sleep 0.1; n=$((n + 1))
  done
  return 1
}
fail() {
  log "FAIL: $*"
  screen | /usr/bin/grep -v '^[[:space:]]*$' | /usr/bin/tail -12 >> "$LOG" 2>/dev/null
  t kill-server 2>/dev/null
  exit 1
}
trap 't kill-server 2>/dev/null; /bin/rm -f "$READY"; exit 0' TERM INT HUP
log "start: $("$B" --version 2>&1), tmux $("$TM" -V 2>&1)"
t kill-server 2>/dev/null   # a server left by an earlier start in this entrant's private socket dir
t new-session -d -x 120 -y 35 -s "$S" "exec /usr/bin/env TERM=xterm-256color LANG=en_US.UTF-8 '$B' --idle-timeout 24h '$V'" \
  || fail "tmux new-session"
wait_for "UNLOCK VAULT" 200 || fail "no unlock screen in 20 s"
t send-keys -t "$S" -l "$BYPASS_BENCH_PASSWORD" || fail "send password"
t send-keys -t "$S" Enter
wait_for "BENCH_TOKEN_01" 300 || fail "vault did not unlock in 30 s"
log "unlocked"
"$B" run --env-file "$G" -- /usr/bin/true > /dev/null 2>> "$LOG" &
req=$!
wait_for "Approve for this session" 200 || fail "no review dialog for the grant request in 20 s"
t send-keys -t "$S" s
n=0
while kill -0 $req 2>/dev/null; do
  [ $n -ge 200 ] && { kill $req 2>/dev/null; fail "grant request still running 20 s after approval"; }
  /bin/sleep 0.1; n=$((n + 1))
done
wait $req || fail "grant request exited non-zero"
"$B" run --timeout 5s --env-file "$G" -- /usr/bin/true > /dev/null 2>&1 || fail "repeat request was not authorized by the session grant"
screen | /usr/bin/grep -q "pending" && fail "a request is still pending after the grant"
log "session grant ok for $(/usr/bin/grep -c '=bypass://' "$G") references; ready"
: > "$READY"
while :; do /bin/sleep 1 & wait $!; done
