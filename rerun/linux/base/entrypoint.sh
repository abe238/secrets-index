#!/bin/bash
# Starts every warm agent / dev server the rivals document, loads the dummy fixture into the in-memory servers,
# writes /bench/adapters.json, then runs the given command. Everything listens on 127.0.0.1 or a unix socket only.
set -euo pipefail
ST=/bench/stores; FX=/bench/fixture.env
export PATH=/opt/tools/bin:/usr/bin:/bin HOME=/bench/home LANG=C.UTF-8
log() { echo "[entrypoint] $*" >&2; }

# gpg-agent (pass, gopass-gpg, gpg baseline). The key has no passphrase, so there is nothing to cache but the agent itself.
GNUPGHOME=$ST/gnupg gpgconf --launch gpg-agent

# gopass age agent: copy of the age store with age.agent-enabled=true, agent started and unlocked.
if [ ! -d $ST/gopass-age-agent ]; then cp -a $ST/gopass-age $ST/gopass-age-agent; fi
( export GOPASS_HOMEDIR=$ST/gopass-age-agent GOPASS_NO_NOTIFY=true GOPASS_NO_REMINDER=true GOPASS_AGE_PASSWORD=bench-dummy-passphrase
  gopass config age.agent-enabled true >/dev/null
  setsid gopass age agent start >/tmp/gopass-agent.log 2>&1 &
  for i in $(seq 50); do gopass age agent status >/dev/null 2>&1 && break; sleep 0.1; done
  gopass age agent unlock >/dev/null 2>&1 ) || log "gopass agent failed"

# HashiCorp Vault and OpenBao dev servers (in-memory, unsealed, root token), KV v2 at secret/, one secret with 51 fields.
python3 -I -c 'import json,sys; print(json.dumps(dict(l.rstrip("\n").split("=",1) for l in open(sys.argv[1]) if "=" in l)))' $FX > /tmp/fx.json
mkdir -p $ST/vault $ST/bao
printf 'X-Vault-Token: bench-root-token\n' > $ST/vault/hdr; cp $ST/vault/hdr $ST/bao/hdr
HOME=$ST/vault setsid vault server -dev -dev-root-token-id=bench-root-token -dev-listen-address=127.0.0.1:8200 >/tmp/vault.log 2>&1 &
HOME=$ST/bao setsid bao server -dev -dev-root-token-id=bench-root-token -dev-listen-address=127.0.0.1:8300 >/tmp/bao.log 2>&1 &
for port in 8200 8300; do
  ok=0; for i in $(seq 100); do curl -sf -o /dev/null http://127.0.0.1:$port/v1/sys/health && { ok=1; break; }; sleep 0.1; done
  [ $ok = 1 ] || log "server on $port not healthy"
done
VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=bench-root-token HOME=$ST/vault vault kv put -mount=secret bench @/tmp/fx.json >/dev/null || log "vault load failed"
VAULT_ADDR=http://127.0.0.1:8300 VAULT_TOKEN=bench-root-token HOME=$ST/bao bao kv put -mount=secret bench @/tmp/fx.json >/dev/null || log "bao load failed"
rm -f /tmp/fx.json

# fnox daemon: started by the first read (config has [daemon] enabled = true); prewarm each command's cache.
( cd $ST/fnox-daemon; export FNOX_AGE_KEY_FILE=$ST/agekey/key.txt
  fnox get BENCH_TOKEN_01 >/dev/null; fnox get BENCH_BIG_4K >/dev/null; fnox export >/dev/null; fnox exec -- /usr/bin/true ) || log "fnox daemon warm failed"

[ -f /bench/extra-entrypoint.sh ] && . /bench/extra-entrypoint.sh
python3 -I /bench/gen_adapters.py /bench/adapters.json
exec "$@"
