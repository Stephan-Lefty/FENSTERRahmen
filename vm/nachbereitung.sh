#!/bin/sh
# Wird vom Preseed als letzter Schritt im fertigen System ausgefuehrt.
set -e

# Automatische Anmeldung. Debian legt GDMs Konfiguration nach
# /etc/gdm3/daemon.conf (nicht custom.conf - das ist Fedora/Ubuntu).
printf '\n[daemon]\nAutomaticLoginEnable=true\nAutomaticLogin=test\n' \
    >> /etc/gdm3/daemon.conf

# sudo ohne Passwort - Wegwerf-VM, siehe Kopf der Preseed-Datei.
printf 'test ALL=(ALL) NOPASSWD: ALL\n' > /etc/sudoers.d/90-test
chmod 0440 /etc/sudoers.d/90-test

# Der Gast-Agent macht die VM von aussen steuerbar (vm/in-vm.sh) -
# ohne SSH-Dienst mit offenem Passwort.
apt-get install -y --no-install-recommends qemu-guest-agent || true
systemctl enable qemu-guest-agent || true
