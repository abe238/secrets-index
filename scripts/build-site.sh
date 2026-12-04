#!/usr/bin/env bash
# Copy the static leaderboard (site/) into OUT_DIR, ready to serve.
#   scripts/build-site.sh OUT_DIR          GitHub Pages: adds CNAME (secrets-index.abediaz.ai) and .nojekyll
#   scripts/build-site.sh OUT_DIR --hf     Hugging Face static Space: adds README.md with Space frontmatter, no CNAME,
#                                          leaves out the abediaz.ai nav and opens off-site links in a new tab
# Refuses to run if site/data is stale against expected/ (scripts/build-index-data.py --check).
set -euo pipefail

usage() { echo "usage: $0 OUT_DIR [--hf]" >&2; exit 2; }
[ $# -ge 1 ] && [ $# -le 2 ] || usage
OUT=$1
HF=0
if [ $# -eq 2 ]; then [ "$2" = "--hf" ] || usage; HF=1; fi

REPO=$(cd "$(dirname "$0")/.." && pwd)
python3 -I "$REPO/scripts/build-index-data.py" --check

if [ -e "$OUT" ] && [ -n "$(ls -A "$OUT" 2>/dev/null)" ]; then
  echo "refusing to write into a non-empty directory: $OUT" >&2
  exit 1
fi
mkdir -p "$OUT"
cp -R "$REPO/site/." "$OUT/"

if [ "$HF" -eq 1 ]; then
  python3 -I "$REPO/scripts/hf-space-html.py" "$OUT"
  cat > "$OUT/README.md" <<'EOF'
---
title: secrets-index
emoji: 🔐
colorFrom: gray
colorTo: blue
sdk: static
pinned: false
header: mini
license: apache-2.0
short_description: Benchmark of local secrets tools for agents
datasets:
- abe238/secrets-index
---

# secrets-index

A benchmark of how fast AI agents and command-line tools can read secrets on macOS and Linux, with every tool
timed and ranked. Source, raw data and the one-command check: https://github.com/abe238/secrets-index
Every attempt as a dataset: https://huggingface.co/datasets/abe238/secrets-index
EOF
else
  printf 'secrets-index.abediaz.ai\n' > "$OUT/CNAME"
  : > "$OUT/.nojekyll"
fi
echo "site written to $OUT"
