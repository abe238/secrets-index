. /opt/fasb/install/lib.sh
f=$(fetch openbao 2.7.3 https://github.com/openbao/openbao/releases/download/v2.7.3/openbao_2.7.3_linux_amd64.tar.gz https://github.com/openbao/openbao/releases/download/v2.7.3/checksums.txt)
tar -xzf $f -C /opt/dl/openbao; install -m755 /opt/dl/openbao/bao /opt/tools/bin/bao; bao version
f=$(fetch vault 2.2.2 https://releases.hashicorp.com/vault/2.2.2/vault_2.2.2_linux_amd64.zip https://releases.hashicorp.com/vault/2.2.2/vault_2.2.2_SHA256SUMS)
unzip -o -q $f -d /opt/dl/vault; install -m755 /opt/dl/vault/vault /opt/tools/bin/vault; vault version
