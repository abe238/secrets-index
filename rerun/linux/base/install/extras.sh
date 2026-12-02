. /opt/fasb/install/lib.sh
f=$(fetch fnox-lite 1.50.0 https://github.com/jdx/fnox/releases/download/v1.50.0/fnox-lite-x86_64-unknown-linux-gnu.tar.gz)
mkdir -p /opt/dl/fnox-lite/x; tar -xzf $f -C /opt/dl/fnox-lite/x; find /opt/dl/fnox-lite/x -type f | head; install -m755 $(find /opt/dl/fnox-lite/x -type f -name 'fnox*' | head -1) /opt/tools/bin/fnox-lite; fnox-lite --version
f=$(fetch bw 2026.11.1 https://github.com/bitwarden/clients/releases/download/cli-v2026.11.1/bw-oss-linux-2026.11.1.zip)
unzip -o -q $f -d /opt/dl/bw; install -m755 /opt/dl/bw/bw /opt/tools/bin/bw; ls -la /opt/tools/bin/bw
# Throwaway local CA + leaf certificate for the in-container Vaultwarden (the Bitwarden CLI refuses plain HTTP, rbw refuses a
# self-signed leaf). Trusted only inside this image; the CA key is deleted.
mkdir -p /opt/fasb/tls && cd /opt/fasb/tls
openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -keyout ca-key.pem -out ca.pem -subj "/CN=fasb local CA" \
  -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign" 2>/dev/null
openssl req -newkey rsa:2048 -nodes -keyout key.pem -out leaf.csr -subj "/CN=127.0.0.1" 2>/dev/null
printf 'subjectAltName=IP:127.0.0.1\nbasicConstraints=CA:FALSE\nkeyUsage=digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\n' > ext.cnf
openssl x509 -req -in leaf.csr -CA ca.pem -CAkey ca-key.pem -CAcreateserial -days 3650 -out cert.pem -extfile ext.cnf 2>/dev/null
rm -f ca-key.pem leaf.csr ext.cnf ca.srl; chmod 644 key.pem cert.pem ca.pem
cp ca.pem /usr/local/share/ca-certificates/fasb-local.crt && update-ca-certificates >/dev/null 2>&1
