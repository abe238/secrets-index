. /opt/fasb/install/lib.sh
f=$(fetch fnox 1.50.0 https://github.com/jdx/fnox/releases/download/v1.50.0/fnox-x86_64-unknown-linux-gnu.tar.gz)
tar -xzf $f -C /opt/dl/fnox; install -m755 $(find /opt/dl/fnox -type f -name fnox | head -1) /opt/tools/bin/fnox; fnox --version
f=$(fetch secretspec 0.21.1 https://github.com/cachix/secretspec/releases/download/v0.21.1/secretspec-x86_64-unknown-linux-gnu.tar.xz https://github.com/cachix/secretspec/releases/download/v0.21.1/secretspec-x86_64-unknown-linux-gnu.tar.xz.sha256)
tar -xJf $f -C /opt/dl/secretspec; install -m755 $(find /opt/dl/secretspec -type f -name secretspec | head -1) /opt/tools/bin/secretspec; secretspec --version
f=$(fetch rbw 1.15.0 https://github.com/doy/rbw/releases/download/1.15.0/rbw_1.15.0_linux_amd64.tar.gz)
tar -xzf $f -C /opt/dl/rbw; install -m755 $(find /opt/dl/rbw -type f -name rbw | head -1) $(find /opt/dl/rbw -type f -name rbw-agent | head -1) /opt/tools/bin/; rbw --version
