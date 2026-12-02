# Sourced by entrypoint.sh: Vaultwarden on loopback, rbw agent unlocked, Bitwarden CLI unlocked (session key in a file).
bash $ST/vaultwarden/start.sh || log "vaultwarden failed"
( export HOME=$ST/rbw/home; rbw unlock && rbw sync ) >/tmp/rbw.log 2>&1 || log "rbw unlock failed"
( export HOME=$ST/bw/home BITWARDENCLI_APPDATA_DIR=$ST/bw/data NODE_EXTRA_CA_CERTS=/opt/fasb/tls/ca.pem BW_PASSWORD=bench-dummy-passphrase
  bw unlock --passwordenv BW_PASSWORD --raw > $ST/bw/session 2>/tmp/bw.log && bw sync --session "$(cat $ST/bw/session)" >/dev/null 2>&1 ) || log "bw unlock failed"
