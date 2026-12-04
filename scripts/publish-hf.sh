#!/usr/bin/env bash
# Publish to Hugging Face: the dataset (huggingface.co/datasets/abe238/secrets-index), the Space
# (huggingface.co/spaces/abe238/secrets-index), or both.
#   scripts/publish-hf.sh dataset     export with scripts/export-hf-dataset.py, check it, upload it
#   scripts/publish-hf.sh space       build the static Space with scripts/build-site.sh --hf, sync it with
#                                     scripts/sync-hf-space.py (CI also does this after every Pages deploy)
#   scripts/publish-hf.sh all         both, dataset first (the Space's card links to it)
# Needs the Hugging Face CLI (pip install -U huggingface_hub, which installs `hf`) and a token with write access:
# run `hf auth login` once, or set HF_TOKEN. The first dataset upload creates the repo, public.
# Each upload is one commit; files on the Hub under data/ that the export no longer writes are deleted.
set -euo pipefail

usage() { echo "usage: $0 dataset|space|all" >&2; exit 2; }
[ $# -eq 1 ] || usage
case "$1" in dataset|space|all) ;; *) usage ;; esac
command -v hf >/dev/null || { echo "the hf CLI is missing: pip install -U huggingface_hub" >&2; exit 1; }

REPO=$(cd "$(dirname "$0")/.." && pwd)
HF_REPO=abe238/secrets-index
COMMIT=$(git -C "$REPO" rev-parse --short HEAD)
if [ -n "$(git -C "$REPO" status --porcelain)" ]; then
  echo "the working tree has uncommitted changes; publish from a clean checkout so the card names a real commit" >&2
  exit 1
fi
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

if [ "$1" = dataset ] || [ "$1" = all ]; then
  python3 -I "$REPO/scripts/export-hf-dataset.py" "$TMP/dataset"
  python3 -I "$REPO/scripts/export-hf-dataset.py" "$TMP/dataset" --check
  hf upload "$HF_REPO" "$TMP/dataset" . --repo-type dataset --delete 'data/**' \
    --commit-message "Export from secrets-index $COMMIT"
fi

if [ "$1" = space ] || [ "$1" = all ]; then
  # Not `hf upload`: it calls create_repo first, which Hugging Face now answers with 402 for an existing static
  # Space. scripts/sync-hf-space.py (the same script CI runs after each Pages deploy) commits only the difference
  # and re-downloads the Space to prove it matches. It runs on the Python that the hf CLI is installed in.
  "$REPO/scripts/build-site.sh" "$TMP/space" --hf
  HFPY=$(sed -n '1s/^#! *//p' "$(command -v hf)")
  "$HFPY" -c 'import huggingface_hub' 2>/dev/null || HFPY=python3
  HF_TOKEN=${HF_TOKEN:-$("$HFPY" -c 'from huggingface_hub import get_token; print(get_token() or "")')} \
    "$HFPY" -I "$REPO/scripts/sync-hf-space.py" "$TMP/space" --message "Site from secrets-index $COMMIT"
fi
