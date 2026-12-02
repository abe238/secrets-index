. /opt/fasb/install/lib.sh
f=$(fetch bun 1.4.5 https://github.com/oven-sh/bun/releases/download/bun-v1.4.5/bun-linux-x64.zip https://github.com/oven-sh/bun/releases/download/bun-v1.4.5/SHASUMS256.txt)
unzip -o -q $f -d /opt/dl/bun; install -m755 /opt/dl/bun/bun-linux-x64/bun /opt/tools/bin/bun; bun --version
fetch psst 0.7.1 https://registry.npmjs.org/psst-cli/-/psst-cli-0.7.1.tgz >/dev/null
export BUN_INSTALL=/opt/tools/bun
bun install -g --ignore-scripts psst-cli@0.7.1
ls -la /opt/tools/bun/bin; ln -sf /opt/tools/bun/bin/psst /opt/tools/bin/psst
head -3 /opt/tools/bun/bin/psst | cut -c1-200 || true
psst --version || true
