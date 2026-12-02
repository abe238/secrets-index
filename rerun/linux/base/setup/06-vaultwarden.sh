#!/bin/bash
# Local Vaultwarden (SQLite, 127.0.0.1:8222) + rbw + official Bitwarden CLI, one dummy account, 51 login items.
set -eo pipefail
FX=/bench/fixture.env; ST=/bench/stores
EMAIL=bench@example.invalid; PW=bench-dummy-passphrase
mkdir -p $ST/vaultwarden/data $ST/rbw/home $ST/bw/home $ST/bw/data
cat > $ST/vaultwarden/start.sh <<'S'
#!/bin/bash
# Vaultwarden bound to loopback only, no web vault, SQLite in /bench/stores/vaultwarden/data.
export DATA_FOLDER=/bench/stores/vaultwarden/data ROCKET_ADDRESS=127.0.0.1 ROCKET_PORT=8222 WEB_VAULT_ENABLED=false \
  SIGNUPS_ALLOWED=true I_REALLY_WANT_VOLATILE_STORAGE=true ENABLE_WEBSOCKET=false ROCKET_TLS='{certs="/opt/fasb/tls/cert.pem",key="/opt/fasb/tls/key.pem"}' DOMAIN=https://127.0.0.1:8222 LOG_LEVEL=warn
cd /bench/stores/vaultwarden
setsid /opt/tools/bin/vaultwarden > /tmp/vaultwarden.log 2>&1 &
for i in $(seq 100); do curl -sf -o /dev/null https://127.0.0.1:8222/alive && exit 0; sleep 0.1; done
echo "vaultwarden did not start" >&2; tail -5 /tmp/vaultwarden.log >&2; exit 1
S
cat > $ST/rbw/pinentry.sh <<'S'
#!/bin/sh
# Minimal pinentry: answers every GETPIN with the dummy master password. Dummy data only.
echo "OK Pleased to meet you"
while IFS= read -r line; do
  case "$line" in
    GETPIN*) echo "D bench-dummy-passphrase"; echo "OK" ;;
    BYE*) echo "OK"; exit 0 ;;
    *) echo "OK" ;;
  esac
done
S
cat > $ST/rbw/editor.sh <<'S'
#!/bin/sh
printf '%s\n' "$RBW_VALUE" > "$1"
S
chmod +x $ST/vaultwarden/start.sh $ST/rbw/pinentry.sh $ST/rbw/editor.sh
bash $ST/vaultwarden/start.sh
python3 -I /bench/setup/vw_register.py https://127.0.0.1:8222 $EMAIL $PW
# official Bitwarden CLI: logs in and creates the 51 login items (rbw 1.15.0 'rbw add' is answered 422 by Vaultwarden 1.37.5)
export HOME=$ST/bw/home BITWARDENCLI_APPDATA_DIR=$ST/bw/data NODE_EXTRA_CA_CERTS=/opt/fasb/tls/ca.pem
bw config server https://127.0.0.1:8222 >/dev/null
BW_SESSION=$(BW_PASSWORD=$PW bw login $EMAIL --passwordenv BW_PASSWORD --raw); export BW_SESSION
: > $ST/bw/create-failures.txt
while IFS='=' read -r k v; do
  [ -n "$k" ] || continue
  item=$(python3 -I -c 'import json,sys,base64; print(base64.b64encode(json.dumps({"type":1,"name":sys.argv[1],"notes":None,"favorite":False,"reprompt":0,"organizationId":None,"folderId":None,"collectionIds":None,"login":{"username":None,"password":sys.argv[2],"totp":None,"uris":[]}}).encode()).decode())' "$k" "$v")
  bw create item "$item" >/dev/null 2>/tmp/bw-create.err || { echo "$k: $(head -c 200 /tmp/bw-create.err)" >> $ST/bw/create-failures.txt; }
done < $FX
echo "bw create failures:"; cat $ST/bw/create-failures.txt
bw sync >/dev/null; bw list items | python3 -I -c 'import json,sys; print(len(json.load(sys.stdin)), "items via bw")'
unset BW_SESSION
bw lock >/dev/null 2>&1 || true
# rbw: log in, sync the items down, stop the agent (it is restarted and unlocked by the entrypoint)
export HOME=$ST/rbw/home
rbw config set email $EMAIL; rbw config set base_url https://127.0.0.1:8222; rbw config set pinentry $ST/rbw/pinentry.sh
rbw config set lock_timeout 86400
rbw login; rbw unlock; rbw sync
rbw ls | wc -l
rbw stop-agent || true
pkill -u 1000 vaultwarden || true
echo vaultwarden stores built
