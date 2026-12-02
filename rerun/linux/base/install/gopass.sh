. /opt/fasb/install/lib.sh
f=$(fetch gopass 1.17.5 https://github.com/gopasspw/gopass/releases/download/v1.17.5/gopass-1.17.5-linux-amd64.tar.gz https://github.com/gopasspw/gopass/releases/download/v1.17.5/gopass_1.17.5_SHA256SUMS)
tar -xzf $f -C /opt/dl/gopass; install -m755 /opt/dl/gopass/gopass /opt/tools/bin/gopass; gopass version
f=$(fetch passage 1.7.4a0 https://github.com/FiloSottile/passage/archive/refs/tags/1.7.4a0.tar.gz)
tar -xzf $f -C /opt/dl/passage; install -m755 /opt/dl/passage/passage-1.7.4a0/src/password-store.sh /opt/tools/bin/passage
