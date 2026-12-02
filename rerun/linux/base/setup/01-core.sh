#!/bin/bash
# Stores for: ours, age, rage, sops, pass (gpg), passage, gpg baseline. Runs as uid 1000 at build time.
set -euo pipefail
FX=/bench/fixture.env; ST=/bench/stores
# --- one X25519 identity shared by every age-based tool (ours, age, rage, sops, passage, fnox, gopass-age)
# age 1.4.0 defaults to a post-quantum hybrid key; the author's real Linux key is classic X25519, so force that.
mkdir -p $ST/agekey && age-keygen -pq=false -o $ST/agekey/key.txt 2>/dev/null && chmod 600 $ST/agekey/key.txt
PUB=$(age-keygen -y $ST/agekey/key.txt); echo "$PUB" > $ST/agekey/pub.txt
# --- ours: SECRETS_DIR/store/all.env.age, one scope, binary age file as written by our tools (age -r)
mkdir -p $ST/ours/sdir/store $ST/ours/state
age -r "$PUB" -o $ST/ours/sdir/store/all.env.age $FX
# --- extra: the same store encrypted to a post-quantum hybrid key (age 1.4.0 default keygen)
mkdir -p $ST/pq/sdir/store $ST/pq/state && age-keygen -o $ST/pq/key.txt 2>/dev/null && chmod 600 $ST/pq/key.txt
age -R <(age-keygen -y $ST/pq/key.txt) -o $ST/pq/sdir/store/all.env.age $FX
# --- age / rage baselines: same ciphertext style, whole file
mkdir -p $ST/age && age -r "$PUB" -o $ST/age/all.env.age $FX
mkdir -p $ST/rage && rage -r "$PUB" -o $ST/rage/all.env.age $FX
# --- sops: dotenv file, age recipient; also a JSON variant for --extract
mkdir -p $ST/sops && cp $FX $ST/sops/plain.env
( cd $ST/sops && sops encrypt --age "$PUB" --input-type dotenv --output-type dotenv plain.env > secrets.env \
  && python3 -I -c 'import json,sys; print(json.dumps(dict(l.rstrip("\n").split("=",1) for l in open("plain.env") if "=" in l)))' > plain.json \
  && sops encrypt --age "$PUB" plain.json > secrets.json && rm plain.env plain.json )
# --- gpg throwaway key, no passphrase
export GNUPGHOME=$ST/gnupg; mkdir -m 700 -p $GNUPGHOME
cat > /tmp/keyparams <<P
%no-protection
Key-Type: EDDSA
Key-Curve: ed25519
Subkey-Type: ECDH
Subkey-Curve: cv25519
Name-Real: fasb bench
Name-Email: bench@example.invalid
Expire-Date: 0
%commit
P
gpg --batch --quiet --generate-key /tmp/keyparams; rm /tmp/keyparams
FPR=$(gpg --batch --list-keys --with-colons | awk -F: '/^fpr/{print $10; exit}')
echo "$FPR:6:" | gpg --batch --import-ownertrust
mkdir -p $ST/gpg && gpg --batch --quiet -r "$FPR" -o $ST/gpg/all.env.gpg -e $FX
# --- pass: one entry per secret (pass convention)
export PASSWORD_STORE_DIR=$ST/pass
pass init "$FPR" >/dev/null
while IFS='=' read -r k v; do [ -n "$k" ] && printf '%s\n' "$v" | pass insert -m -f "$k" >/dev/null; done < $FX
# --- passage: same layout with age
export PASSAGE_DIR=$ST/passage/store PASSAGE_IDENTITIES_FILE=$ST/agekey/key.txt
mkdir -p $PASSAGE_DIR
while IFS='=' read -r k v; do [ -n "$k" ] && printf '%s\n' "$v" | passage insert -m -f "$k" >/dev/null; done < $FX
gpgconf --kill gpg-agent || true
echo core stores built
