#!/bin/bash
# fetch NAME VERSION URL [SUMS_URL]  -> prints local path; appends one JSON line to /opt/fasb/lock.jsonl
# If SUMS_URL is given, the artifact's sha256 must appear in that published file or the build fails.
set -euo pipefail
export PATH=/opt/tools/bin:$PATH
mkdir -p /opt/dl /opt/tools/bin /opt/fasb
fetch() {
  local name="$1" ver="$2" url="$3" sums="${4:-}" d f sha verified="no published checksum file used"
  d="/opt/dl/$name"; mkdir -p "$d"; f="$d/$(basename "$url")"
  curl -fsSL --retry 3 -A "secrets-index-bench" -o "$f" "$url"
  sha="$(sha256sum "$f" | cut -d' ' -f1)"
  # secrets-index: every artifact must also match the sha256 recorded for its URL in tools.lock.json (copied in by
  # the Dockerfile). This is the only check for tools with no published checksum file. An unlisted URL fails.
  # Explicit exits: callers use f=$(fetch ...), where bash does not apply set -e.
  local want
  want="$(python3 -I - /opt/fasb/install/tools.lock.json "$url" <<'PY'
import json, sys
print(next((a["sha256"] for a in json.load(open(sys.argv[1]))["artifacts"] if a["url"] == sys.argv[2]), ""))
PY
)" || { echo "cannot read /opt/fasb/install/tools.lock.json" >&2; exit 1; }
  [ -n "$want" ] || { echo "NOT IN LOCK: $url has no sha256 in tools.lock.json" >&2; exit 1; }
  [ "$sha" = "$want" ] || { echo "SHA256 MISMATCH for $f: got $sha, tools.lock.json records $want" >&2; exit 1; }
  if [ -n "$sums" ]; then
    curl -fsSL --retry 3 -A "secrets-index-bench" -o "$d/SUMS" "$sums"
    grep -qi "$sha" "$d/SUMS" || { echo "CHECKSUM MISMATCH for $f against $sums" >&2; exit 1; }
    verified="sha256 matched published $sums"
  fi
  python3 -I - "$name" "$ver" "$url" "$sha" "$verified" "$(basename "$f")" >> /opt/fasb/lock.jsonl <<'PY'
import json, sys
k = ("tool", "version", "url", "sha256", "checksum", "artifact")
print(json.dumps(dict(zip(k, sys.argv[1:]))))
PY
  echo "$f"
}
