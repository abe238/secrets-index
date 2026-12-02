#!/bin/bash
# dotenvx (encrypted .env plus .env.keys next to it) and psst (SQLite vault, PSST_PASSWORD fallback: no OS keychain here).
set -eo pipefail
FX=/bench/fixture.env; ST=/bench/stores
mkdir -p $ST/dotenvx && cd $ST/dotenvx && cp $FX .env && dotenvx encrypt -f .env >/dev/null 2>&1
grep -c 'encrypted:' .env
mkdir -p $ST/psst && cd $ST/psst
export PSST_PASSWORD=bench-dummy-passphrase
psst init >/dev/null && psst import $FX
echo js stores built
