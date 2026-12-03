#!/bin/sh
# Build the secrets-index Linux images: secrets-index-base:local (round-1 recipe) and secrets-index-r2:local.
# Usage: sh rerun/linux/build.sh PRODUCT_GIT_URL PRODUCT_REF
#   PRODUCT_GIT_URL  the public product repo (see GAPS.md: not yet published when this kit was written)
#   PRODUCT_REF      a commit or tag holding rust/secrets-fast, bin/ and VERSION
# Needs: docker with buildx, git, network for the base pulls, tool downloads (checksums verified by
# base/install/lib.sh where the upstream publishes one) and the crate fetch. x86_64 only (linux/amd64): the base
# image downloads x86_64 releases. Never run by the secrets-index packager, so its duration is unknown.
set -eu
[ $# -eq 2 ] || { echo "usage: sh rerun/linux/build.sh PRODUCT_GIT_URL PRODUCT_REF" >&2; exit 2; }
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../.." && pwd)
CTX=$(mktemp -d "${TMPDIR:-/tmp}/secrets-index-ctx.XXXXXX")
trap 'rm -rf "$CTX"' EXIT
sh "$HERE/fetch_product.sh" "$1" "$2" "$CTX/product"
# base context: round-1 recipe plus /opt/ours = the product's bash tool (bin/, VERSION, GIT_COMMIT)
cp -R "$HERE/base" "$CTX/base"
mkdir -p "$CTX/base/ours"
tar -xf "$CTX/product/product-src.tar" -C "$CTX/base/ours" bin VERSION
cp "$CTX/product/GIT_COMMIT" "$CTX/base/ours/GIT_COMMIT"
docker build --platform linux/amd64 -t secrets-index-base:local "$CTX/base"
# round-2 context: product source, native spawner source, v0.3 harness
mkdir -p "$CTX/r2"
cp "$HERE/r2/Dockerfile" "$CTX/r2/Dockerfile"
cp "$CTX/product/product-src.tar" "$CTX/r2/product-src.tar"
cp -R "$REPO/harness/native" "$CTX/r2/native"
rm -rf "$CTX/r2/native/target"
mkdir -p "$CTX/r2/harness"
cp "$REPO/harness/coord.py" "$REPO/harness/gen_cases.py" "$REPO/harness/stats.py" "$REPO/harness/test_stats.py" \
   "$REPO/harness/drive-idle.sh" "$CTX/r2/harness/"
cp -R "$REPO/harness/selftest" "$CTX/r2/harness/selftest"
docker build --platform linux/amd64 -t secrets-index-r2:local "$CTX/r2"
docker run --rm --platform linux/amd64 --network none --entrypoint /bin/sh secrets-index-r2:local -c \
  'cat /opt/asb/build/SHA256SUMS; echo "native tests rc=$(cat /opt/asb/build/native-test.rc) product tests rc=$(cat /opt/asb/build/sf-test.rc)"'
