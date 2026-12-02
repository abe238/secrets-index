. /opt/fasb/install/lib.sh
f=$(fetch dotenvx 2.38.2 https://github.com/dotenvx/dotenvx/releases/download/v2.38.2/dotenvx-2.38.2-linux-x86_64.tar.gz https://github.com/dotenvx/dotenvx/releases/download/v2.38.2/checksums.txt)
tar -xzf $f -C /opt/dl/dotenvx; install -m755 $(find /opt/dl/dotenvx -type f -name dotenvx | head -1) /opt/tools/bin/dotenvx; dotenvx --version
f=$(fetch varlock 1.25.0 https://github.com/dmno-dev/varlock/releases/download/varlock%401.25.0/varlock-linux-x64.tar.gz https://github.com/dmno-dev/varlock/releases/download/varlock%401.25.0/checksums.txt)
mkdir -p /opt/tools/varlock; tar -xzf $f -C /opt/tools/varlock; ls -la /opt/tools/varlock; ln -sf $(find /opt/tools/varlock -type f -name varlock | head -1) /opt/tools/bin/varlock; varlock --version
