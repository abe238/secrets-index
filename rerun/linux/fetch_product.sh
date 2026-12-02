#!/bin/sh
# Make product-src.tar (rust/, bin/, tests/, VERSION) and GIT_COMMIT from the public product repo at one ref.
# Usage: sh fetch_product.sh PRODUCT_GIT_URL PRODUCT_REF OUT_DIR
# The published Linux runs used secrets-fast 0.3.1 from a commit that is not public (GAPS.md); record the commit
# you build from next to your results.
set -eu
[ $# -eq 3 ] || { echo "usage: sh fetch_product.sh PRODUCT_GIT_URL PRODUCT_REF OUT_DIR" >&2; exit 2; }
URL=$1 REF=$2 OUT=$3
mkdir -p "$OUT"
SRC=$(mktemp -d "${TMPDIR:-/tmp}/secretsindex-product.XXXXXX")
trap 'rm -rf "$SRC"' EXIT
git clone --quiet --no-checkout "$URL" "$SRC/repo"
git -C "$SRC/repo" rev-parse --verify "$REF^{commit}" > "$OUT/GIT_COMMIT"
for p in rust/secrets-fast bin VERSION; do
  git -C "$SRC/repo" cat-file -e "$REF:$p" 2>/dev/null || { echo "product ref $REF has no $p" >&2; exit 1; }
done
# tests/ is optional (the published build archived it when present)
PATHS="rust bin VERSION"
git -C "$SRC/repo" cat-file -e "$REF:tests" 2>/dev/null && PATHS="$PATHS tests"
# shellcheck disable=SC2086
git -C "$SRC/repo" archive --format=tar -o "$OUT/product-src.tar" "$REF" $PATHS
echo "product $(cat "$OUT/GIT_COMMIT") -> $OUT/product-src.tar ($(wc -c < "$OUT/product-src.tar") bytes)"
