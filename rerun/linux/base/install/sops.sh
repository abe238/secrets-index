. /opt/fasb/install/lib.sh
f=$(fetch sops 3.13.3 https://github.com/getsops/sops/releases/download/v3.13.3/sops-v3.13.3.linux.amd64 https://github.com/getsops/sops/releases/download/v3.13.3/sops-v3.13.3.checksums.txt)
install -m755 $f /opt/tools/bin/sops; sops --version --disable-version-check || sops --version
