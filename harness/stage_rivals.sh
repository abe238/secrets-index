#!/bin/sh
# stage_rivals.sh RUNROOT SRC   (macOS only; Linux rows use the bench image's own /opt/tools install)
# Copies the rival tools into RUNROOT/tools in the layout gen_cases.py names, then prints the sha256 of every file
# it staged. Copies only: nothing is executed here.
# SRC is a round-1 Mac bench directory: SRC/tools (unpacked official releases, see its tools.lock.json),
# SRC/npm/node_modules (psst-cli 0.7.1, @dotenvx/dotenvx 2.38.2, varlock 1.25.0) and SRC/ours (the author's bash tool,
# code only, from `git archive`). Homebrew age 1.3.2, age-plugin-se 0.2.1, gnupg and node are used in place.
set -eu
R=$1; S=$2; T=$R/tools
c() { mkdir -p "$(dirname "$T/$2")"; cp "$S/$1" "$T/$2"; chmod 755 "$T/$2"; }
c tools/rage/rage/rage rage/rage
c tools/fnox/fnox fnox/fnox
c tools/sops/sops sops/sops
c tools/gopass/gopass gopass/gopass
c tools/dotenvx/dotenvx dotenvx/dotenvx
c tools/secretspec/secretspec-aarch64-apple-darwin/secretspec secretspec/secretspec
c tools/varlock-standalone/varlock varlock/varlock
c tools/bun/bun-darwin-aarch64/bun bun/bun
c tools/vault/vault vault/vault
c tools/openbao/bao openbao/bao
# passage and pass: the script plus its platform dir. darwin.sh's GETOPT line runs `brew --prefix gnu-getopt` on every
# call; it is replaced by plain "getopt", found first on the row's PATH in getopt-bin (GNU getopt 2.42.4 from the
# Homebrew bottle). The diff is kept next to the script and is part of the row's mode label.
for t in passage:passage-1.7.4a0 pass:password-store-1.7.4; do
  n=${t%%:*}; src=$S/tools/$n/${t#*:}/src
  mkdir -p "$T/$n/platform" "$T/$n/getopt-bin"
  cp "$src/password-store.sh" "$T/$n/$n"; chmod 755 "$T/$n/$n"
  /usr/bin/sed 's|^GETOPT=.*|GETOPT="getopt"|' "$src/platform/darwin.sh" > "$T/$n/platform/darwin.sh"
  /usr/bin/diff "$src/platform/darwin.sh" "$T/$n/platform/darwin.sh" > "$T/$n/getopt.diff" || true
  cp "$S/tools/gnu-getopt/gnu-getopt/2.42.4/bin/getopt" "$T/$n/getopt-bin/getopt"; chmod 755 "$T/$n/getopt-bin/getopt"
done
mkdir -p "$T/psst" "$T/dotenvx-npm"
cp -R "$S/npm/node_modules" "$T/psst/"
cp -R "$S/npm/node_modules" "$T/dotenvx-npm/"
mkdir -p "$T/secrets-bash"
cp -R "$S/ours/bin" "$T/secrets-bash/"
cp "$S/ours/VERSION" "$T/secrets-bash/VERSION"
/usr/bin/xattr -dr com.apple.quarantine "$T" 2>/dev/null || true
chmod -R a+rX "$T"
cd "$T" && /usr/bin/find . -type f -not -path '*/node_modules/*' | /usr/bin/sort | while read -r f; do /usr/bin/shasum -a 256 "$f"; done
