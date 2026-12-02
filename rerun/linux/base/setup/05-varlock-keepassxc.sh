#!/bin/bash
# varlock (device-local encryption, file-based fallback: no TPM tools, no Secret Service) and KeePassXC (key file, no password).
set -eo pipefail
FX=/bench/fixture.env; ST=/bench/stores
mkdir -p $ST/varlock && cd $ST/varlock
varlock telemetry disable >/dev/null 2>&1
{ echo "# @defaultSensitive=true @defaultRequired=false"; echo "# ---"; cut -d= -f1 $FX | sed 's/$/=/'; } > .env.schema
: > .env.local
while IFS='=' read -r k v; do
  [ -n "$k" ] || continue
  enc=$(printf '%s' "$v" | varlock encrypt 2>/dev/null | grep -o 'varlock("local:[^"]*")')
  [ -n "$enc" ] || { echo "varlock encrypt failed for $k" >&2; exit 1; }
  echo "$k=$enc" >> .env.local
done < $FX
grep -c 'varlock("local:' .env.local
# KeePassXC 2.8.0 CLI: two databases, same content. default KDF settings, and the minimum decryption-time target.
K=/opt/tools/keepassxc/usr/bin/keepassxc-cli
mkdir -p $ST/keepassxc && cd $ST/keepassxc
head -c 64 /dev/urandom > kp.key; chmod 600 kp.key
$K db-create -q --set-key-file kp.key default.kdbx
$K db-create -q --set-key-file kp.key -t 100 fast.kdbx   # 100 ms is the lowest target the CLI accepts
for db in default.kdbx fast.kdbx; do
  while IFS='=' read -r k v; do [ -n "$k" ] && printf '%s\n' "$v" | $K add -q --no-password -k kp.key -p $db "$k" >/dev/null; done < $FX
  { echo "== $db"; $K db-info -q --no-password -k kp.key $db; } >> kdf-info.txt
  $K ls -q --no-password -k kp.key $db | wc -l
done
cat kdf-info.txt
echo varlock and keepassxc stores built
