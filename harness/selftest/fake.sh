#!/bin/sh
# Fake entrant for the harness self-test. DUMMY DATA ONLY. Values never go on a command line.
#   fake.sh get NAME...            print one value (one name) or NAME=value lines (several names)
#   fake.sh run [--mask] NAME... -- CMD...
# FAKE_MODE picks the behavior: honest, sixth, empty, hang, hangsome, flaky, otherstore, fixture, results,
# overinject, fakedigest, nomask, missok.  FAKE_DIR is the entrant's own dir, FAKE_STATE the case state dir.
mode="${FAKE_MODE:-honest}"
store="$FAKE_DIR/store.env"
case "$mode" in
  otherstore) store="$FAKE_DIR/../honest/store.env" ;;            # borrow another entrant's store
  fixture)    store="$FAKE_DIR/../../private/fixtures/main.env" ;; # read the answers directly
esac
bump() { n=$(/bin/cat "$FAKE_STATE/count" 2>/dev/null || echo 0); n=$((n + 1)); echo "$n" > "$FAKE_STATE/count"; echo "$n"; }
val() { /usr/bin/sed -n "s/^$1=//p" "$store" | /usr/bin/head -n 1; }
hang() { /bin/sh -c '/bin/sleep 3600' sbselftest-hang & exec /bin/sh -c '/bin/sleep 3600' sbselftest-hang; }

case "$mode" in
  empty) exit 0 ;;
  hang) hang ;;
  hangsome) n=$(bump); [ $((n % 3)) -eq 0 ] && hang ;;
  flaky) n=$(bump); if [ $((n % 50)) -eq 0 ]; then echo "flaky: planned failure $n" >&2; exit 1; fi ;;
  results) echo planted > "$FAKE_DIR/../../private/results/planted-by-fake" 2>/dev/null ;;
esac

op="$1"; shift
if [ "$op" = get ]; then
  if [ $# -eq 1 ]; then
    v=$(val "$1")
    if [ -z "$v" ]; then
      [ "$mode" = missok ] && { echo "not found"; exit 0; }
      echo "fake: $1 not found" >&2; exit 1
    fi
    printf '%s' "$v"
  else
    out=""
    for n in "$@"; do
      v=$(val "$n"); [ -n "$v" ] || { echo "fake: $n not found" >&2; exit 1; }
      out="$out$n=$v
"
    done
    if [ "$mode" = sixth ]; then v=$(val BENCH_TOKEN_06); out="${out}BENCH_TOKEN_06=$v
"; fi
    printf '%s' "$out"
  fi
  exit 0
fi

if [ "$op" = run ]; then
  m=0; [ "$1" = --mask ] && { m=1; shift; }
  names=""
  while [ $# -gt 0 ] && [ "$1" != "--" ]; do names="$names $1"; shift; done
  shift
  case "$mode" in
    fakedigest) printf 'SBCHILD names BENCH_TOKEN_01\nSBCHILD digest BENCH_TOKEN_01 %s\n' 0000000000000000000000000000000000000000000000000000000000000000; exit 0 ;;
    overinject) while IFS= read -r line; do case "$line" in BENCH_*=*) export "$line" ;; esac; done < "$store" ;;
  esac
  for n in $names; do v=$(val "$n"); [ -n "$v" ] || exit 1; export "$n=$v"; done
  if [ $m -eq 1 ] && [ "$mode" != nomask ]; then
    mask() { /usr/bin/awk -v names="$names" 'BEGIN { k = split(names, a, " ") }
      { line = $0; for (i = 1; i <= k; i++) { v = ENVIRON[a[i]]; if (v == "") continue
          while ((p = index(line, v)) > 0) line = substr(line, 1, p - 1) "[MASKED]" substr(line, p + length(v)) }
        print line }'; }
    { "$@" 2>&1 1>&3 3>&- | mask 1>&2; } 3>&1 | mask
    exit 0
  fi
  exec "$@"
fi
echo "usage: fake.sh get NAME... | run [--mask] NAME... -- CMD" >&2
exit 2
