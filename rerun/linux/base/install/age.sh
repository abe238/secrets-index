. /opt/fasb/install/lib.sh
f=$(fetch age 1.4.0 https://github.com/FiloSottile/age/releases/download/v1.4.0/age-v1.4.0-linux-amd64.tar.gz)
tar -xzf $f -C /opt/dl/age; cp /opt/dl/age/age/age /opt/dl/age/age/age-keygen /opt/tools/bin/
f=$(fetch rage 0.13.0 https://github.com/str4d/rage/releases/download/v0.13.0/rage-v0.13.0-x86_64-linux.tar.gz)
tar -xzf $f -C /opt/dl/rage; find /opt/dl/rage -type f -name 'rage*' -perm -u+x -exec cp {} /opt/tools/bin/ \;
age --version; rage --version
