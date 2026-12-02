#!/bin/bash
# fnox (age provider, one ciphertext per value inside fnox.toml) and secretspec (dotenv provider and kdbx provider).
set -eo pipefail
FX=/bench/fixture.env; ST=/bench/stores
mkdir -p $ST/fnox && cd $ST/fnox
cat > fnox.toml <<T
[providers.age]
type = "age"
recipients = ["$(cat $ST/agekey/pub.txt)"]
T
fnox import -i $FX -p age --force env >/dev/null
grep -c '^BENCH_' fnox.toml
# second copy with the in-memory daemon enabled in config
mkdir -p $ST/fnox-daemon && cp fnox.toml $ST/fnox-daemon/fnox.toml
cat >> $ST/fnox-daemon/fnox.toml <<T

[daemon]
enabled = true
T
# secretspec
mkdir -p $ST/secretspec && cd $ST/secretspec
cp $FX .env
secretspec init --from dotenv://.env >/dev/null
head -c 64 /dev/urandom > kdbx.key; chmod 600 kdbx.key
KP="kdbx:$ST/secretspec/secrets.kdbx?keyfile=$ST/secretspec/kdbx.key"
while IFS='=' read -r k v; do [ -n "$k" ] && secretspec set "$k" "$v" --provider "$KP" >/dev/null; done < $FX
echo rust stores built
