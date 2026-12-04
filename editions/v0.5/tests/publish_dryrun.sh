#!/bin/sh
# publish_dryrun.sh   (TEST ONLY: proves scripts/publish-edition.sh end to end without touching a real remote)
#
# Everything happens in a new temp dir: a bare repo made from the real remote's main (fetched) (the "remote"), a clone of
# branch edition-v05 holding a FAKE v0.5 edition (editions/v0.5/tests/make_fake_edition.py), a stub HF folder and a
# stub Telegram file. Four cases:
#   A. verify fails (a tampered SUMMARY.md): exit non-zero, a FAILED line, the bare main unchanged, no gh-pages;
#   B. success: exit 0; the bare main has the merge and the site commit, gh-pages has edition v0.5 and the CNAME, the
#      HF stub has edition v0.5 and its Space frontmatter, the report starts with the dry-run mark;
#   C. re-run: exit 0, "already published", no new message, nothing pushed;
#   D. resume: a fresh remote whose gh-pages push is refused once (a pre-receive hook): exit non-zero after main was
#      pushed; then the hook is removed and a re-run deploys gh-pages and HF without pushing main again.
# It checks before and after that the real remote's refs and this checkout's git status did not change.
# Usage: sh editions/v0.5/tests/publish_dryrun.sh [V05_CASES.json]   (default /private/tmp/si-v05-h/cases-mac.json)
set -u
PATH=/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin; export PATH
REPO=$(cd "$(dirname "$0")/../../.." && pwd -P)
CASES=${1:-/private/tmp/si-v05-h/cases-mac.json}
P=/opt/homebrew/bin/python3; [ -x $P ] || P=/usr/bin/python3
T=$(mktemp -d /private/tmp/si-v05-dryrun.XXXXXX)
echo "dry run in $T"
NFAIL=0
ok() { echo "ok   $*"; }
no() { echo "FAIL $*"; NFAIL=$((NFAIL + 1)); }
REAL_BEFORE=$(git ls-remote https://github.com/abe238/secrets-index.git | sort)
SRC_STATUS_BEFORE=$(git -C "$REPO" status --porcelain)

mkremote() {  # $1 = bare repo path: the published state (the real remote's main, as last fetched)
  git -C "$REPO" fetch -q origin main && git init -q --bare -b main "$1" && git -C "$REPO" push -q "$1" refs/remotes/origin/main:refs/heads/main
}
mksrc() {  # $1 = clone of edition-v05 with a fake, summarized edition; $2 = H dir
  git clone -q -b edition-v05 "$REPO" "$1"
  $P -I "$1/editions/v0.5/tests/make_fake_edition.py" "$CASES" "$T/res" > /dev/null
  D=$1/data/v05/m5; mkdir -p "$D"; cp "$CASES" "$D/cases-mac.json"
  for s in "$T"/res/session-*; do n=$(basename "$s"); mkdir -p "$D/$n"; cp "$s/session.json" "$D/$n/"; gzip -9 -n -c "$s/attempts.jsonl" > "$D/$n/attempts.jsonl.gz"; done
  mkdir -p "$1/editions/v0.5/run" && echo "fake driver log" > "$1/editions/v0.5/run/drive-idle.log"
  (cd "$1" && $P -I editions/v0.5/summarize.py expected-v0.5 "$T"/res/session-* > /dev/null 2>&1)
  mkdir -p "$2" && date > "$2/EDITION_DONE"
}
pub() {  # $1 src $2 h $3 origin $4 state; extra args to publish
  s=$1; h=$2; o=$3; st=$4; shift 4
  SRC=$s H=$h PUBLISH_DRYRUN=1 ORIGIN_URL=$o HF_STUB_DIR=$T/hf TG_STUB_FILE=$T/tg.txt PUB_STATE=$st PUB_LOG=$T/publish.log \
    sh "$s/scripts/publish-edition.sh" "$@"
}
ed_of() { $P -I -c "import json,sys; print(json.load(sys.stdin)['edition'])"; }

mkremote "$T/origin.git"; MAIN0=$(git --git-dir="$T/origin.git" rev-parse main)
rm -rf "$T/res"; mksrc "$T/src" "$T/h"

echo "== A. verify fails"
cp "$T/src/expected-v0.5/SUMMARY.md" "$T/summary.keep"; echo "tampered" >> "$T/src/expected-v0.5/SUMMARY.md"
pub "$T/src" "$T/h" "$T/origin.git" "$T/state"; rc=$?
[ $rc -ne 0 ] && ok "A exit $rc" || no "A exit 0"
[ "$(git --git-dir="$T/origin.git" rev-parse main)" = "$MAIN0" ] && ok "A remote main unchanged" || no "A remote main moved"
git --git-dir="$T/origin.git" rev-parse -q --verify gh-pages > /dev/null && no "A gh-pages exists" || ok "A no gh-pages"
grep -q 'publish FAILED at step "verify"' "$T/tg.txt" && ok "A failure line sent" || no "A no failure line"
cp "$T/summary.keep" "$T/src/expected-v0.5/SUMMARY.md"

echo "== B. success"
: > "$T/tg.txt"
pub "$T/src" "$T/h" "$T/origin.git" "$T/state"; rc=$?
[ $rc -eq 0 ] && ok "B exit 0" || { no "B exit $rc"; tail -5 "$T/publish.log"; }
M=$(git --git-dir="$T/origin.git" rev-parse main)
[ "$M" != "$MAIN0" ] && git --git-dir="$T/origin.git" merge-base --is-ancestor "$MAIN0" "$M" && ok "B main advanced (fast-forward of the old main)" || no "B main"
git --git-dir="$T/origin.git" log --format=%s "$MAIN0..$M" | grep -q "^Merge edition v0.5" && ok "B merge commit" || no "B no merge commit"
[ "$(git --git-dir="$T/origin.git" show "$M:site/data/index.json" | ed_of)" = v0.5 ] && ok "B main site data is v0.5" || no "B main site data"
git --git-dir="$T/origin.git" show "$M:README.md" | grep -q "## Edition v0.5 (M5 only" && ok "B README has the v0.5 section" || no "B README section"
[ "$(git --git-dir="$T/origin.git" show gh-pages:data/index.json | ed_of)" = v0.5 ] && ok "B gh-pages v0.5" || no "B gh-pages"
[ "$(git --git-dir="$T/origin.git" rev-list --count gh-pages)" = 1 ] && ok "B gh-pages is one orphan commit" || no "B gh-pages history"
[ "$(git --git-dir="$T/origin.git" show gh-pages:CNAME)" = secrets-index.abediaz.ai ] && ok "B CNAME" || no "B CNAME"
[ "$(ed_of < "$T/hf/data/index.json")" = v0.5 ] && ok "B HF stub v0.5" || no "B HF stub"
head -1 "$T/tg.txt" | grep -q -- '----' && sed -n 2p "$T/tg.txt" | grep -q '^\[DRY RUN' && ok "B report sent, dry-run marked" || no "B report"
grep -q "Rival faster than the FASTEST fastsecrets row: 1 (kyvault.file.get1" "$T/tg.txt" && ok "B report names the planted rival row first" || no "B report bad news"
cp "$T/tg.txt" "$T/tg-B.txt"

echo "== C. re-run"
: > "$T/tg.txt"
pub "$T/src" "$T/h" "$T/origin.git" "$T/state"; rc=$?
[ $rc -eq 0 ] && ok "C exit 0" || no "C exit $rc"
[ "$(git --git-dir="$T/origin.git" rev-parse main)" = "$M" ] && ok "C main unchanged" || no "C main moved"
[ -s "$T/tg.txt" ] && no "C sent a message" || ok "C no message"
tail -3 "$T/publish.log" | grep -q "already published" && ok "C says already published" || no "C log"

echo "== D. resume after main pushed, gh-pages refused once"
mkremote "$T/origin2.git"; MAIN2=$(git --git-dir="$T/origin2.git" rev-parse main)
printf '#!/bin/sh\nwhile read o n r; do [ "$r" = refs/heads/gh-pages ] && [ -f %s/refuse-pages ] && { echo refused; exit 1; }; done\nexit 0\n' "$T" > "$T/origin2.git/hooks/pre-receive"
chmod 755 "$T/origin2.git/hooks/pre-receive"; touch "$T/refuse-pages"
rm -rf "$T/hf"; : > "$T/tg.txt"
pub "$T/src" "$T/h" "$T/origin2.git" "$T/state2"; rc=$?
[ $rc -ne 0 ] && ok "D1 exit $rc" || no "D1 exit 0"
M2=$(git --git-dir="$T/origin2.git" rev-parse main)
[ "$M2" != "$MAIN2" ] && ok "D1 main was pushed" || no "D1 main not pushed"
grep -q 'FAILED at step "deploy gh-pages"' "$T/tg.txt" && grep -q "main pushed" "$T/tg.txt" && ok "D1 failure line says main was pushed" || no "D1 failure line"
[ -d "$T/hf" ] && no "D1 HF uploaded after a failed step" || ok "D1 HF not touched"
rm -f "$T/refuse-pages"; : > "$T/tg.txt"
pub "$T/src" "$T/h" "$T/origin2.git" "$T/state2"; rc=$?
[ $rc -eq 0 ] && ok "D2 exit 0" || { no "D2 exit $rc"; tail -5 "$T/publish.log"; }
[ "$(git --git-dir="$T/origin2.git" rev-parse main)" = "$M2" ] && ok "D2 main not pushed again" || no "D2 main moved"
[ "$(git --git-dir="$T/origin2.git" show gh-pages:data/index.json | ed_of)" = v0.5 ] && ok "D2 gh-pages deployed" || no "D2 gh-pages"
[ "$(ed_of < "$T/hf/data/index.json")" = v0.5 ] && ok "D2 HF stub" || no "D2 HF stub"

echo "== guards"
# Other sessions may push to the real remote meanwhile, so the check is: no real ref points at a commit this test made.
REAL_AFTER=$(git ls-remote https://github.com/abe238/secrets-index.git | sort)
[ "$REAL_AFTER" = "$REAL_BEFORE" ] && ok "real remote refs unchanged" || echo "note: the real remote's refs changed during the test (someone else pushed?)"
mine=0
for sha in $(echo "$REAL_AFTER" | cut -f1 | sort -u); do
  echo "$REAL_BEFORE" | grep -q "^$sha" && continue
  for b in "$T/origin.git" "$T/origin2.git"; do
    git --git-dir="$b" cat-file -e "$sha^{commit}" 2>/dev/null && ! git -C "$REPO" cat-file -e "$sha^{commit}" 2>/dev/null && mine=1
  done
done
[ $mine = 0 ] && ok "no real remote ref points at a commit made by this test" || no "A REAL REMOTE REF POINTS AT A TEST COMMIT"
[ "$(git -C "$REPO" status --porcelain)" = "$SRC_STATUS_BEFORE" ] && ok "this checkout's git status unchanged" || no "checkout status changed"
grep -q FAKE_TEST_DATA "$T"/src/data/v05/m5/session-*/session.json && ok "the fake sessions are marked FAKE_TEST_DATA" || no "fake marker"
# real mode (no stubs): preflight reads only (a dry-run push to GitHub, HF whoami); Telegram goes to a local file
printf '#!/bin/sh\ncat >> %s/tg-real.txt\n' "$T" > "$T/tg-real" && chmod 755 "$T/tg-real"
SRC=$T/src H=$T/h PUB_STATE=$T/state-real PUB_LOG=$T/publish-real.log TG_SEND=$T/tg-real sh "$T/src/scripts/publish-edition.sh" > /dev/null 2>&1
grep -q "fake test sessions" "$T/publish-real.log" && ok "a real publish refuses the fake sessions" || no "real publish did not refuse fake data"
echo "dry run: $NFAIL failure(s); files in $T"
[ $NFAIL -eq 0 ]
