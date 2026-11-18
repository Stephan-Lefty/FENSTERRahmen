#!/usr/bin/env bash
# Unbeaufsichtigte Arch-Installation mit KDE Plasma - Testumgebung fuer
# FENSTERWechsel.
#
# WICHTIG: Wegwerf-VM. Das Passwort steht im Klartext darunter und ist
# absichtlich kein Geheimnis. Nichts davon gehoert auf einen echten
# Rechner.
#
# Wird von der Arch-Live-Umgebung ueber den Boot-Parameter
#
#     script=http://192.168.122.1:<port>/arch-kde-setup.sh
#
# geladen und ausgefuehrt. Der Mechanismus steckt in archisos
# configs/releng/airootfs/root/.automated_script.sh: Der Parameter wird
# aus /proc/cmdline gelesen, bei http/https/ftp/tftp per curl geholt,
# ausfuehrbar gemacht und gestartet.
#
# DIE FALLE, die dort ausdruecklich im Kommentar steht: Das Skript
# laeuft los, WAEHREND andere Dienste noch arbeiten - insbesondere
# pacman-init, das den Signatur-Schluesselbund erst aufbaut. Ohne das
# Warten unten scheitert pacstrap an "unknown trust" bei jedem Paket.
# Deshalb ist die erste echte Zeile ein is-system-running --wait.

set -euo pipefail

PLATTE=/dev/vda
BENUTZER=test
PASSWORT=fenster
RECHNERNAME=arch-kde
MELDEZIEL="${MELDEZIEL:-http://192.168.122.1:8099}"

# Fortschritt zurueckmelden. Der Host sieht die Zeile im Zugriffslog
# seines HTTP-Servers - das ist der einzige Weg, ohne Konsolenzugriff
# zu erkennen, wo eine unbeaufsichtigte Installation steht (oder haengt).
melde() {
    printf '\n=== %s ===\n' "$1" > /dev/ttyS0 2>/dev/null || true
    printf '\n=== %s ===\n' "$1"
    curl -s --max-time 5 "${MELDEZIEL}/fortschritt/$(printf '%s' "$1" | tr ' ' '-')" \
        >/dev/null 2>&1 || true
}

stolperstein() {
    melde "FEHLER in Zeile $1"
    # Nicht neu starten. Eine haengende VM kann man ansehen, eine
    # neu gestartete nicht mehr.
    sleep infinity
}
trap 'stolperstein $LINENO' ERR

melde "warte auf fertige Live-Umgebung"
# Liefert 'running' oder 'degraded'; beides ist brauchbar. Der
# Rueckgabewert ist bei 'degraded' ungleich 0, deshalb das || true -
# sonst bricht set -e hier ab, obwohl alles in Ordnung ist.
systemctl is-system-running --wait >/dev/null 2>&1 || true

melde "Uhr stellen"
timedatectl set-ntp true || true

melde "Platte partitionieren"
# GPT mit EFI-Partition: systemd-boot braucht UEFI, und UEFI ist
# weniger Skriptarbeit als GRUB auf BIOS. Die VM wird deshalb mit
# --boot uefi angelegt (siehe vm-anlegen.sh).
sgdisk --zap-all "$PLATTE"
sgdisk --new=1:0:+512M --typecode=1:ef00 --change-name=1:EFI "$PLATTE"
sgdisk --new=2:0:0     --typecode=2:8300 --change-name=2:arch "$PLATTE"
partprobe "$PLATTE"
sleep 2

mkfs.fat -F32 -n EFI "${PLATTE}1"
mkfs.ext4 -F -L arch "${PLATTE}2"

mount "${PLATTE}2" /mnt
mount --mkdir "${PLATTE}1" /mnt/boot

melde "Grundsystem und Plasma installieren"
# plasma-meta statt plasma: Letzteres ist eine Paketgruppe, bei der
# pacstrap interaktiv nach der Auswahl fragt - das haengt eine
# unbeaufsichtigte Installation auf.
#
# Die Werkzeuge, die FENSTERWechsel zum Pruefen braucht, sind gleich
# dabei: kreadconfig6/kwriteconfig6 kommen aus kconfig,
# qdbus6 aus qt6-tools.
pacstrap -K /mnt \
    base linux linux-firmware \
    plasma-meta sddm \
    konsole dolphin kate \
    networkmanager \
    sudo nano git \
    python python-pytest \
    kconfig qt6-tools \
    qemu-guest-agent spice-vdagent \
    noto-fonts

melde "Dateisystemtabelle schreiben"
genfstab -U /mnt >> /mnt/etc/fstab

melde "System einrichten"
arch-chroot /mnt /bin/bash -euo pipefail <<CHROOT
ln -sf /usr/share/zoneinfo/Europe/Berlin /etc/localtime
hwclock --systohc

# Deutsch UND Englisch: Fehlermeldungen auf Englisch sind leichter zu
# suchen, die Oberflaeche soll aber deutsch sein - so wie auf einem
# echten Rechner von Stephan.
sed -i 's/^#de_DE.UTF-8/de_DE.UTF-8/; s/^#en_US.UTF-8/en_US.UTF-8/' /etc/locale.gen
locale-gen
printf 'LANG=de_DE.UTF-8\n' > /etc/locale.conf
printf 'KEYMAP=de-latin1\n' > /etc/vconsole.conf

printf '%s\n' "$RECHNERNAME" > /etc/hostname
printf '127.0.0.1 localhost\n::1 localhost\n127.0.1.1 %s.lokal %s\n' \
    "$RECHNERNAME" "$RECHNERNAME" > /etc/hosts

# Konto. Kein Root-Passwort - Zugang laeuft ueber sudo, wie bei der
# Debian-VM, damit beide Testumgebungen sich gleich verhalten.
useradd -m -G wheel -s /bin/bash "$BENUTZER"
printf '%s:%s\n' "$BENUTZER" "$PASSWORT" | chpasswd
passwd -l root
printf '%s ALL=(ALL) NOPASSWD: ALL\n' "$BENUTZER" > /etc/sudoers.d/90-test
chmod 0440 /etc/sudoers.d/90-test

systemctl enable NetworkManager sddm qemu-guest-agent

# Automatische Anmeldung. Ohne sie fragt jeder Testlauf zuerst nach
# dem Passwort, und Plasma-Einstellungen lassen sich nur in einer
# angemeldeten Sitzung pruefen.
mkdir -p /etc/sddm.conf.d
printf '[Autologin]\nUser=%s\nSession=plasma\n' "$BENUTZER" \
    > /etc/sddm.conf.d/10-autologin.conf

# systemd-boot. Zwei Zeilen, kein GRUB.
bootctl install
KERNELPARAM="root=LABEL=arch rw console=ttyS0,115200n8"
printf 'default arch.conf\ntimeout 1\nconsole-mode max\n' > /boot/loader/loader.conf
printf 'title Arch Linux\nlinux /vmlinuz-linux\ninitrd /initramfs-linux.img\noptions %s\n' \
    "\$KERNELPARAM" > /boot/loader/entries/arch.conf
CHROOT

melde "fertig - starte neu"
umount -R /mnt
systemctl reboot
