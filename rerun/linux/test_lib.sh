#!/bin/bash
# Self-check for base/install/lib.sh fetch(): runs on the host, no Docker, no network (file:// URLs, dummy files).
# lib.sh is copied with its /opt/ paths moved into a temp dir. Usage: bash rerun/linux/test_lib.sh  (exit 0 = pass)
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
T=$(mktemp -d "${TMPDIR:-/tmp}/secrets-index-libtest.XXXXXX")
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/src" "$T/opt/fasb/install"
sed "s#/opt/#$T/opt/#g" "$HERE/base/install/lib.sh" > "$T/lib.sh"
printf 'dummy artifact A\n' > "$T/src/a.tar.gz"
printf 'dummy artifact B\n' > "$T/src/b.tar.gz"
printf 'dummy artifact C\n' > "$T/src/c.tar.gz"
sa=$(sha256sum "$T/src/a.tar.gz" | cut -d' ' -f1)
sb=$(sha256sum "$T/src/b.tar.gz" | cut -d' ' -f1)
printf '%s  a.tar.gz\n' "$sa" > "$T/src/SUMS-good"
printf '%s  a.tar.gz\n' "$sb" > "$T/src/SUMS-bad"
cat > "$T/opt/fasb/install/tools.lock.json" <<EOF
{"artifacts": [
 {"url": "file://$T/src/a.tar.gz", "sha256": "$sa"},
 {"url": "file://$T/src/b.tar.gz", "sha256": "$sa"}
]}
EOF
fails=0
expect() {  # expect WANT_RC LABEL ARGS...  (runs fetch in the f=$(fetch ...) shape the installers use)
  local want="$1" label="$2"; shift 2
  bash -c '. "$1"; shift; f=$(fetch "$@") || exit 1; [ -f "$f" ] || exit 3' sh "$T/lib.sh" "$@" 2>"$T/err"
  local rc=$?
  if { [ "$want" = 0 ] && [ $rc -eq 0 ]; } || { [ "$want" != 0 ] && [ $rc -ne 0 ]; }; then
    echo "ok   $label"
  else
    echo "FAIL $label (rc=$rc): $(cat "$T/err")"; fails=$((fails + 1))
  fi
}
expect 0 "artifact matches the lock"            a 1 "file://$T/src/a.tar.gz"
expect 0 "lock and published SUMS both match"   a 1 "file://$T/src/a.tar.gz" "file://$T/src/SUMS-good"
expect 1 "artifact differs from the lock"       b 1 "file://$T/src/b.tar.gz"
expect 1 "URL not in the lock"                  c 1 "file://$T/src/c.tar.gz"
expect 1 "lock matches, published SUMS does not" a 1 "file://$T/src/a.tar.gz" "file://$T/src/SUMS-bad"
n=$(wc -l < "$T/opt/fasb/lock.jsonl" | tr -d ' ')
if [ "$n" = 2 ]; then echo "ok   only the 2 accepted downloads were recorded"; else echo "FAIL lock.jsonl has $n lines, expected 2"; fails=$((fails + 1)); fi
[ $fails -eq 0 ] && echo "PASS test_lib.sh" || { echo "FAILED: $fails"; exit 1; }
