#!/bin/sh
# publish-edition.sh [--preflight]   (secrets-index edition v0.5, M5 only)
#
# Publishes edition v0.5 after scripts/night-edition-v05.sh finished and verify passed. Safe from launchd (absolute
# paths, own PATH, logs to a file, git identity from the owner's normal config: plain `git commit`, never -c user.*).
# Every step checks its result before the next one starts. On ANY failure it stops, sends the failure line by
# Telegram (what was already done, what was not) and exits non-zero. Re-running it resumes: finished steps are
# detected and skipped, and a published edition is never published twice.
#   1. refuse: no H/EDITION_DONE, fake test sessions in a real publish, or uncommitted changes in SRC outside the
#      edition's data; re-run editions/v0.5/verify_edition.py in SRC (must pass);
#   2. commit data/v05, expected-v0.5 and editions/v0.5/run on SRC's branch edition-v05 (if not committed yet);
#   3. in a TEMPORARY clone of the remote: merge edition-v05 into main (--no-ff; a conflict stops it), rebuild the site
#      data (scripts/build-index-data.py, with its asserts, then --check), the README charts (scripts/readme-charts.py)
#      and the README text (editions/v0.5/readme_results.py), commit, and run scripts/check-site.py in Chrome;
#   4. push main (never forced); deploy gh-pages as one orphan commit (CNAME secrets-index.abediaz.ai, forced: the
#      branch is a build output); upload the Hugging Face Space (huggingface_hub HfApi().upload_folder, repo
#      abe238/secrets-index, repo_type space);
#   5. verify live: the remote main is the pushed commit; the site answers 200 and its data/index.json says edition v0.5;
#      the HF static page answers 200 and its data/index.json says v0.5 (polled up to 20 min for the deploys);
#   6. send the report by Telegram (stdin of ~/.local/bin/tg-send), bad news first: discards, protocol deviations,
#      unresolved pairs, every row where another entrant beats or may beat fastsecrets.
# --preflight: check every external precondition (push auth with a dry-run push, HF token, Playwright and Chrome,
#   tg-send and its settings, the Python with huggingface_hub, and that the branch still merges cleanly into the remote
#   main) and exit 0 or 1; changes nothing on any remote, sends nothing.
#
# DRY RUN (PUBLISH_DRYRUN=1): all three stubs at once or none. ORIGIN_URL must be a local bare repo path (never
# github.com), HF_STUB_DIR receives the Space files, TG_STUB_FILE receives the report text; the live check reads the
# bare repo and the stub dir. A real run refuses if any stub variable is set.
# Environment: SRC (default: this repo) H (/private/tmp/si-v05-h) PUB_STATE (~/secrets-index-runs/v0.5/publish)
# PUB_LOG (~/Library/Logs/secrets-index-v05-publish.log) PW_PY (a Python with Playwright) HF_PY (a Python with
# huggingface_hub) TG_SEND (~/.local/bin/tg-send) LIVE_WAIT_S (1200).
set -u
PATH=/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin; export PATH
umask 022
SRC=${SRC:-$(cd "$(dirname "$0")/.." && pwd -P)}
ED=v0.5; BRANCH=edition-v05; DOMAIN=secrets-index.abediaz.ai
H=${H:-/private/tmp/si-v05-h}
DRY=${PUBLISH_DRYRUN:-0}
REAL_ORIGIN=https://github.com/abe238/secrets-index.git
ORIGIN=${ORIGIN_URL:-$REAL_ORIGIN}
HF_REPO=abe238/secrets-index
SITE_URL=https://$DOMAIN
HF_URL=https://abe238-secrets-index.static.hf.space
PW_PY=${PW_PY:-/private/tmp/claude-501/fs-site-work/venv/bin/python}
HF_PY=${HF_PY:-/Library/Frameworks/Python.framework/Versions/3.14/bin/python3}
TG_SEND=${TG_SEND:-$HOME/.local/bin/tg-send}
P=/opt/homebrew/bin/python3; [ -x $P ] || P=/usr/bin/python3
STATE=${PUB_STATE:-$HOME/secrets-index-runs/v0.5/publish}
LOG=${PUB_LOG:-$HOME/Library/Logs/secrets-index-v05-publish.log}
LIVE_WAIT_S=${LIVE_WAIT_S:-1200}
PRE=0; [ "${1:-}" = "--preflight" ] && PRE=1
mkdir -p "$STATE" "$(dirname "$LOG")" || { echo "publish: cannot create $STATE or the log dir" >&2; exit 2; }
exec >> "$LOG" 2>&1
ts() { date '+%F %T %Z'; }
say() { echo "$(ts) publish-edition: $*"; }
STEP=start; DONE_LIST=""
tg() {  # stdin: the message
  if [ "$DRY" = 1 ]; then { echo "---- $(ts)"; cat; } >> "$TG_STUB_FILE"; return 0; fi
  "$TG_SEND" || { say "telegram send FAILED"; return 1; }
}
fail() {
  say "FAIL at $STEP: $*"
  [ "$PRE" = 1 ] && exit 1
  printf 'secrets-index %s publish FAILED at step "%s": %s\nDone before the failure: %s\nNot done: everything after that step. Log: %s\n' \
    "$ED" "$STEP" "$*" "${DONE_LIST:-nothing}" "$LOG" | tg
  cleanup; exit 1
}
W0=""; LOCKD=/private/tmp/si-publish-edition-v05.lock
cleanup() { [ -n "$W0" ] && rm -rf "$W0"; rm -f "$LOCKD/pid"; rmdir "$LOCKD" 2>/dev/null; }
did() { DONE_LIST="${DONE_LIST:+$DONE_LIST; }$*"; say "done: $*"; }

say "start pid $$ src $SRC origin $ORIGIN dry_run $DRY preflight $PRE"
# ---------------------------------------------------------------- stub switches: all or nothing
STEP="mode check"
if [ "$DRY" = 1 ]; then
  [ -n "${ORIGIN_URL:-}" ] && [ -n "${HF_STUB_DIR:-}" ] && [ -n "${TG_STUB_FILE:-}" ] || { echo "dry run needs ORIGIN_URL, HF_STUB_DIR and TG_STUB_FILE" >&2; exit 2; }
  case "$ORIGIN" in /*) ;; *) echo "dry run: ORIGIN_URL must be a local path" >&2; exit 2;; esac
  case "$ORIGIN" in *github.com*|*huggingface*) echo "dry run: ORIGIN_URL points at a real remote" >&2; exit 2;; esac
  [ "$(git --git-dir="$ORIGIN" rev-parse --is-bare-repository 2>/dev/null)" = true ] || { echo "dry run: $ORIGIN is not a bare repo" >&2; exit 2; }
else
  [ -z "${HF_STUB_DIR:-}${TG_STUB_FILE:-}" ] || { echo "real run with a stub variable set; refusing" >&2; exit 2; }
  [ "$ORIGIN" = "$REAL_ORIGIN" ] || { echo "real run: ORIGIN_URL must be $REAL_ORIGIN" >&2; exit 2; }
fi

# ---------------------------------------------------------------- preflight (also run at the start of every publish)
STEP=preflight
[ -x "$TG_SEND" ] || [ "$DRY" = 1 ] || fail "no $TG_SEND"
[ -x "$PW_PY" ] && "$PW_PY" -c "import playwright.sync_api" 2>/dev/null || fail "no Python with Playwright at $PW_PY"
[ -d "/Applications/Google Chrome.app" ] || fail "Google Chrome is not installed (check-site.py uses channel chrome)"
if [ "$DRY" != 1 ]; then
  "$HF_PY" -c "from huggingface_hub import HfApi; n = HfApi().whoami()['name']; assert n == 'abe238', n" 2>/dev/null \
    || fail "huggingface_hub at $HF_PY cannot authenticate as abe238"
  git -C "$SRC" push --dry-run "$ORIGIN" "$(git -C "$SRC" rev-parse HEAD):refs/heads/si-publish-preflight" > /dev/null 2>&1 \
    || fail "git push auth to $ORIGIN failed (dry-run push; credential helper under launchd?)"
fi
if [ "$DRY" != 1 ]; then  # tg-send is a python3 script that imports a module from another repo: check it runs here
  /usr/bin/env python3 -c "import sys; from pathlib import Path; sys.path.insert(0, str(Path.home() / 'Developer/Github/decision-tune-web-ops')); import hourly_report as H; e = H.load_env(H.ENVF); assert e['TELEGRAM_BOT_TOKEN'] and e['TELEGRAM_HOME_CHANNEL']" 2>/dev/null \
    || fail "tg-send cannot load its Telegram settings under this PATH"
fi
git -C "$SRC" fetch -q "$ORIGIN" main 2>/dev/null || fail "cannot fetch main from $ORIGIN"
git -C "$SRC" merge-tree --write-tree FETCH_HEAD HEAD > /dev/null 2>&1 || fail "$BRANCH no longer merges cleanly into the remote main (someone changed main): merge origin/main into $BRANCH"
[ "$PRE" = 1 ] && { say "preflight ok"; exit 0; }

if ! mkdir "$LOCKD" 2>/dev/null; then
  op=$(cat "$LOCKD/pid" 2>/dev/null)
  if [ -n "$op" ] && kill -0 "$op" 2>/dev/null; then say "another publish (pid $op) is running"; exit 2; fi
fi
echo $$ > "$LOCKD/pid"
trap 'STEP="signal"; fail "stopped by a signal"' INT TERM HUP

# ---------------------------------------------------------------- 1. refuse early
STEP="checks"
[ -f "$H/EDITION_DONE" ] || fail "no $H/EDITION_DONE: the night run did not finish and verify"
[ "$(git -C "$SRC" rev-parse --abbrev-ref HEAD)" = "$BRANCH" ] || fail "$SRC is not on $BRANCH"
if [ "$DRY" != 1 ] && grep -l '"FAKE_TEST_DATA"' "$SRC"/data/v05/m5/session-*/session.json > /dev/null 2>&1; then
  fail "fake test sessions in $SRC/data/v05/m5; refusing to publish"
fi
[ -f "$SRC/expected-$ED/SUMMARY.md" ] || fail "no expected-$ED/SUMMARY.md"
PUBID=$(shasum -a 256 "$SRC/expected-$ED/SUMMARY.md" | cut -d' ' -f1)
if [ "$(cat "$STATE/PUBLISHED" 2>/dev/null)" = "$PUBID" ]; then
  say "already published (result $PUBID); nothing to do"; cleanup; exit 0
fi
dirty=$(git -C "$SRC" status --porcelain --untracked-files=all | awk '{print $2}' | grep -v -E "^(data/v05/|expected-$ED/|editions/v0\.5/run/)")
[ -z "$dirty" ] || fail "uncommitted changes in $SRC outside the edition data: $(echo $dirty | cut -c1-200)"
STEP="verify"
(cd "$SRC" && $P -I editions/v0.5/verify_edition.py) > "$STATE/verify.out" 2>&1 || fail "verify_edition.py failed: $(grep FAIL "$STATE/verify.out" | head -3 | tr '\n' ' ')"
did "verify_edition.py passed"

# ---------------------------------------------------------------- 2. commit the data on edition-v05
STEP="commit data"
git -C "$SRC" add -A -- data/v05 "expected-$ED" editions/v0.5/run || fail "git add"
if ! git -C "$SRC" diff --cached --quiet; then
  git -C "$SRC" commit -q -m "Edition $ED (M5): the run, verified

Sessions in data/v05/m5, tables and comparisons in expected-$ED/ (editions/v0.5/summarize.py), checked by
editions/v0.5/verify_edition.py.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01FoB2vRu3Fa93spa4ex2ozU" || fail "git commit on $BRANCH"
fi
EHEAD=$(git -C "$SRC" rev-parse HEAD)
did "data committed on $BRANCH ($(echo "$EHEAD" | cut -c1-12))"

# ---------------------------------------------------------------- 3. merge in a temporary clone, rebuild, check
STEP="merge"
W0=$(mktemp -d /private/tmp/si-publish-v05.XXXXXX) || fail "mktemp"
W=$W0/repo
git clone -q "$ORIGIN" "$W" || fail "git clone $ORIGIN"
git -C "$W" checkout -q main || fail "no main on $ORIGIN"
git -C "$W" fetch -q "$SRC" "$BRANCH" || fail "fetch $BRANCH from $SRC"
if git -C "$W" merge-base --is-ancestor FETCH_HEAD HEAD; then
  say "main already contains $BRANCH $(echo "$EHEAD" | cut -c1-12)"
else
  git -C "$W" merge -q --no-ff -m "Merge edition $ED (M5): eight entrants join

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01FoB2vRu3Fa93spa4ex2ozU" FETCH_HEAD \
    || { git -C "$W" merge --abort 2>/dev/null; fail "merge of $BRANCH into main conflicts"; }
fi
STEP="rebuild site data, charts, README"
(cd "$W" && $P -I scripts/build-index-data.py) > "$STATE/build-index-data.out" 2>&1 || fail "build-index-data.py: $(tail -2 "$STATE/build-index-data.out" | tr '\n' ' ')"
(cd "$W" && $P -I scripts/build-index-data.py --check) >> "$STATE/build-index-data.out" 2>&1 || fail "build-index-data.py --check after writing"
$P -I -c "import json,sys; d=json.load(open(sys.argv[1])); assert d['edition']==sys.argv[2], d['edition']; assert [m['edition'] for m in d['machines'] if m['id']=='m5'][0]==sys.argv[2]" \
  "$W/site/data/index.json" "$ED" || fail "site/data/index.json does not make $ED the newest edition for the M5"
(cd "$W" && $P -I -B scripts/readme-charts.py) > "$STATE/readme-charts.out" 2>&1 || fail "readme-charts.py: $(tail -2 "$STATE/readme-charts.out" | tr '\n' ' ')"
(cd "$W" && $P -I editions/v0.5/readme_results.py) > "$STATE/readme-results.out" 2>&1 || fail "readme_results.py: $(tail -2 "$STATE/readme-results.out" | tr '\n' ' ')"
git -C "$W" add -A -- site/data .github/assets/charts README.md editions/v0.5/README.md || fail "git add (site)"
if ! git -C "$W" diff --cached --quiet; then
  git -C "$W" commit -q -m "Leaderboard and README: edition $ED (M5)

site/data rebuilt by scripts/build-index-data.py, charts by scripts/readme-charts.py, the edition text by
editions/v0.5/readme_results.py; scripts/check-site.py passed in Chrome before the push.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01FoB2vRu3Fa93spa4ex2ozU" || fail "git commit (site)"
fi
[ -z "$(git -C "$W" status --porcelain)" ] || fail "the clone has files no step committed: $(git -C "$W" status --porcelain | head -3 | tr '\n' ' ')"
STEP="site check (Chrome)"
(cd "$W" && "$PW_PY" scripts/check-site.py --browsers chrome) > "$STATE/check-site.out" 2>&1 || fail "check-site.py: $(grep FAIL "$STATE/check-site.out" | head -3 | tr '\n' ' ')"
did "merged, rebuilt and checked in a temporary clone"
MAIN=$(git -C "$W" rev-parse HEAD)

# ---------------------------------------------------------------- 4. push main, gh-pages, HF
STEP="push main"
if [ "$(git -C "$W" rev-parse origin/main)" != "$MAIN" ]; then
  git -C "$W" push -q origin "HEAD:refs/heads/main" || fail "git push main (not forced; did the remote move?)"
fi
echo "$MAIN" > "$STATE/MAIN"
did "main pushed ($(echo "$MAIN" | cut -c1-12))"

STEP="deploy gh-pages"
if [ "$(cat "$STATE/PAGES" 2>/dev/null)" != "$MAIN" ]; then
  PG=$W0/pages
  (cd "$W" && bash scripts/build-site.sh "$PG") > "$STATE/build-pages.out" 2>&1 || fail "build-site.sh (pages)"
  [ "$(cat "$PG/CNAME")" = "$DOMAIN" ] || fail "pages CNAME is not $DOMAIN"
  git -C "$PG" init -q -b gh-pages && git -C "$PG" add -A && \
    git -C "$PG" commit -q -m "secrets-index leaderboard (edition $ED, main $(echo "$MAIN" | cut -c1-12))" || fail "gh-pages commit"
  git -C "$PG" push -q -f "$ORIGIN" gh-pages:gh-pages || fail "git push gh-pages"
  echo "$MAIN" > "$STATE/PAGES"
fi
did "gh-pages deployed"

STEP="upload the Hugging Face Space"
if [ "$(cat "$STATE/HF" 2>/dev/null)" != "$MAIN" ]; then
  HFD=$W0/hf
  (cd "$W" && bash scripts/build-site.sh "$HFD" --hf) > "$STATE/build-hf.out" 2>&1 || fail "build-site.sh --hf"
  if [ "$DRY" = 1 ]; then
    rm -rf "$HF_STUB_DIR" && mkdir -p "$HF_STUB_DIR" && cp -R "$HFD/." "$HF_STUB_DIR/" || fail "HF stub copy"
  else
    "$HF_PY" -I - "$HFD" "$HF_REPO" "$ED" "$MAIN" > "$STATE/hf-upload.out" 2>&1 <<'PY' || fail "HF upload_folder: $(tail -2 "$STATE/hf-upload.out" | tr '\n' ' ')"
import sys
from huggingface_hub import HfApi
d, repo, ed, main = sys.argv[1:]
c = HfApi().upload_folder(folder_path=d, repo_id=repo, repo_type="space",
                          commit_message=f"secrets-index leaderboard (edition {ed}, main {main[:12]})")
print("uploaded", c)
PY
  fi
  echo "$MAIN" > "$STATE/HF"
fi
did "Hugging Face Space uploaded"

# ---------------------------------------------------------------- 5. verify live
STEP="verify live"
got=$(git ls-remote "$ORIGIN" refs/heads/main | cut -f1)
[ "$got" = "$MAIN" ] || fail "remote main is $got, not the pushed $MAIN"
edition_of() { $P -I -c "import json,sys; print(json.load(sys.stdin)['edition'])" 2>/dev/null; }
if [ "$DRY" = 1 ]; then
  [ "$(git --git-dir="$ORIGIN" show gh-pages:data/index.json | edition_of)" = "$ED" ] || fail "bare gh-pages data/index.json is not $ED"
  [ "$(git --git-dir="$ORIGIN" show gh-pages:CNAME)" = "$DOMAIN" ] || fail "bare gh-pages CNAME"
  [ "$(edition_of < "$HF_STUB_DIR/data/index.json")" = "$ED" ] || fail "HF stub data/index.json is not $ED"
  [ -f "$HF_STUB_DIR/README.md" ] && grep -q '^sdk: static' "$HF_STUB_DIR/README.md" || fail "HF stub README.md has no static Space frontmatter"
else
  t0=$(date +%s); ok=0
  while [ $(( $(date +%s) - t0 )) -lt "$LIVE_WAIT_S" ]; do
    a=$(curl -s -o /dev/null -w '%{http_code}' "$SITE_URL/")
    b=$(curl -fsS "$SITE_URL/data/index.json?v=$MAIN" 2>/dev/null | edition_of)
    c=$(curl -sL -o /dev/null -w '%{http_code}' "$HF_URL/")
    d=$(curl -fsSL "$HF_URL/data/index.json?v=$MAIN" 2>/dev/null | edition_of)
    if [ "$a" = 200 ] && [ "$b" = "$ED" ] && [ "$c" = 200 ] && [ "$d" = "$ED" ]; then ok=1; break; fi
    say "waiting for the deploys: site $a edition ${b:-?}; HF $c edition ${d:-?}"
    sleep 30
  done
  [ $ok = 1 ] || fail "after $LIVE_WAIT_S s: site $a edition ${b:-?}; HF $c edition ${d:-?}"
fi
did "live: site and HF serve edition $ED"

# ---------------------------------------------------------------- 6. report
STEP="report"
$P -I - "$W" "$ED" "$MAIN" "$SITE_URL" "$DRY" > "$STATE/report.txt" <<'PY' || fail "report text"
import json, os, sys
w, ed, main, site, dry = sys.argv[1:]
f = json.load(open(os.path.join(w, "expected-" + ed, "flags.json")))
s = json.load(open(os.path.join(w, "expected-" + ed, "sessions.json")))["sessions"]
rows = {r["id"]: r for r in json.load(open(os.path.join(w, "site", "data", "editions", ed + ".json")))["rows"]}
med = lambda i: "-" if rows.get(i, {}).get("median_ms") is None else f"{rows[i]['median_ms']:.2f}"
L = [("[DRY RUN, nothing real was published] " if dry == "1" else "") + f"secrets-index {ed} published. Bad news first:"]
g = f["groups"]
def pl(xs, n=8):
    return "; ".join(f"{a} {med(a)} vs {b} {med(b)} ms" for a, b in xs[:n]) + (f"; +{len(xs) - n} more" if len(xs) > n else "")
L.append(f"- Rival faster than the FASTEST fastsecrets row: {len(g['best']['faster'])}" + (f" ({pl(g['best']['faster'])})" if g['best']['faster'] else "")
         + f"; possibly {len(g['best']['possibly'])}" + (f" ({pl(g['best']['possibly'])})" if g['best']['possibly'] else ""))
L.append(f"- Rival faster than a fastsecrets row with the same key at rest: {len(g['same key']['faster'])}" + (f" ({pl(g['same key']['faster'])})" if g['same key']['faster'] else "")
         + f"; possibly {len(g['same key']['possibly'])}")
L.append(f"- Rival faster than a fastsecrets row with a different key at rest: {len(g['other']['faster'])}; possibly {len(g['other']['possibly'])}")
L.append(f"- Unresolved pairs (no paired verdict): {len(f['unresolved'])} of {f['pairs']}")
L.append(f"- Discarded sessions: {len(f['discarded'])}" + (f" ({', '.join(f['discarded'])})" if f['discarded'] else ""))
for d in f["deviations"]:
    L.append("- Deviation: " + (d[:300] + "..." if len(d) > 300 else d))
for b in f["bad_news"]:
    if "discarded by the load rule" not in b:
        L.append("- " + (b[:200] + "..." if len(b) > 200 else b))
L.append(f"Sessions: {len(s)}, {min(x['pt_start'] for x in s)} to {max(x['pt_end'] for x in s)} PT. Verdicts: " + ", ".join(f"{k} {v}" for k, v in f["verdicts"].items()) + ".")
L.append(f"Live: {site}/ (data edition {ed}), https://huggingface.co/spaces/abe238/secrets-index, main {main[:12]}.")
print("\n".join(L))
PY
tg < "$STATE/report.txt" || fail "telegram report not sent (the edition IS published: main, gh-pages and HF are live)"
echo "$PUBID" > "$STATE/PUBLISHED"
did "report sent"
say "PUBLISHED $ED main $MAIN"
cleanup
exit 0
