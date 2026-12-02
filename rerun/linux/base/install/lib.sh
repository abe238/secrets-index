#!/bin/bash
# fetch NAME VERSION URL [SUMS_URL]  -> prints local path; appends one JSON line to /opt/fasb/lock.jsonl
# If SUMS_URL is given, the artifact's sha256 must appear in that published file or the build fails.
set -euo pipefail
export PATH=/opt/tools/bin:$PATH
mkdir -p /opt/dl /opt/tools/bin /opt/fasb
fetch() {
  local name="$1" ver="$2" url="$3" sums="${4:-}" d f sha verified="no published checksum file used"
  d="/opt/dl/$name"; mkdir -p "$d"; f="$d/$(basename "$url")"
  curl -fsSL --retry 3 -A "secretsindex-bench" -o "$f" "$url"
  sha="$(sha256sum "$f" | cut -d' ' -f1)"
  if [ -n "$sums" ]; then
    curl -fsSL --retry 3 -A "secretsindex-bench" -o "$d/SUMS" "$sums"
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
