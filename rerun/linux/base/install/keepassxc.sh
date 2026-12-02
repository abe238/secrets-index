. /opt/fasb/install/lib.sh
f=$(fetch keepassxc 2.8.0 https://github.com/keepassxreboot/keepassxc/releases/download/2.8.0/KeePassXC-2.8.0-1-x86_64.AppImage https://github.com/keepassxreboot/keepassxc/releases/download/2.8.0/KeePassXC-2.8.0-1-x86_64.AppImage.DIGEST)
chmod +x $f; cd /opt/tools; $f --appimage-extract >/dev/null; mv squashfs-root keepassxc; chmod -R a+rX keepassxc; ls keepassxc keepassxc/usr/bin
