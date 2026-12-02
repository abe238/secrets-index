#!/bin/bash
# gopass with the age backend (own generated identity, scrypt-wrapped by gopass) and with the gpg backend.
set -eo pipefail
FX=/bench/fixture.env; ST=/bench/stores
unset PASSWORD_STORE_DIR
export GOPASS_NO_NOTIFY=true GOPASS_NO_REMINDER=true
# --- age backend
export GOPASS_HOMEDIR=$ST/gopass-age GOPASS_AGE_PASSWORD=bench-dummy-passphrase
mkdir -p $GOPASS_HOMEDIR
gopass --yes setup --crypto age --storage fs --name "fasb bench" --email bench@example.invalid >/dev/null 2>&1
gopass config core.autosync false >/dev/null; gopass config core.autopush false >/dev/null; gopass config core.notifications false >/dev/null
while IFS='=' read -r k v; do [ -n "$k" ] && printf '%s\n' "$v" | gopass insert -f "$k" >/dev/null 2>&1; done < $FX
gopass ls --flat | wc -l
unset GOPASS_AGE_PASSWORD
# --- gpg backend (same throwaway gpg key as pass)
export GOPASS_HOMEDIR=$ST/gopass-gpg GNUPGHOME=$ST/gnupg
mkdir -p $GOPASS_HOMEDIR
FPR=$(gpg --batch --list-keys --with-colons | awk -F: '/^fpr/{print $10; exit}')
gopass --yes setup --crypto gpgcli --storage fs --name "fasb bench" --email bench@example.invalid >/dev/null 2>&1 || gopass --yes init --crypto gpgcli --storage fs "$FPR" >/dev/null 2>&1
gopass config core.autosync false >/dev/null; gopass config core.autopush false >/dev/null; gopass config core.notifications false >/dev/null
while IFS='=' read -r k v; do [ -n "$k" ] && printf '%s\n' "$v" | gopass insert -f "$k" >/dev/null 2>&1; done < $FX
gopass ls --flat | wc -l
gpgconf --kill gpg-agent || true
echo gopass stores built
