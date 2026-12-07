#!/usr/bin/env bash
# Unbeaufsichtigte Arch-Installation mit GNOME - Testumgebung fuer
# FENSTERRahmen.
#
# WICHTIG: Wegwerf-VM. Das Passwort steht im Klartext darunter und ist
# absichtlich kein Geheimnis. Nichts davon gehoert auf einen echten
# Rechner.
#
# Wird ueber cloud-init in die Live-Umgebung gebracht: vm-anlegen.sh
# baut daraus eine Seed-ISO nach der NoCloud-Spezifikation (Volume-Name
# CIDATA, darin meta-data und user-data) und haengt sie als zweites
# CD-Laufwerk an. cloud-init 26.2 liegt in der releng-ISO, es braucht
# also weder HTTP-Server noch Netzzugang von aussen.
#
# Der zweite Weg waere der Boot-Parameter script=<URL>, den archiso in
# configs/releng/airootfs/root/.automated_script.sh auswertet. Er
# braucht aber zwingend eine erreichbare URL - cloud-init kommt mit
# einem lokalen Datentraeger aus und ist deshalb hier der Weg.
#
# ACHTUNG, DIE FALLE: Ueber cloud-init laeuft dieses Skript in
# cloud-final.service, und das ist SELBST Teil des Boots. Alles, was
# hier auf das Ende des Boots wartet (systemctl is-system-running
# --wait), ist ein Deadlock - siehe die ausfuehrliche Begruendung bei
# warte_auf_pacman_init() weiter unten.

set -euo pipefail

PLATTE=/dev/vda

# WARUM HIER EIN WEGWERF-PASSWORT STEHT UND NICHT DAS ECHTE.
#
# Diese Datei liegt in einem oeffentlichen Repository. Ein echtes
# Passwort hier einzutragen hiesse, es zu veroeffentlichen - und
# zwar dauerhaft, denn die Git-Historie vergisst nichts.
#
# Wer andere Werte will, gibt sie beim Anlegen mit:
#
#     BENUTZER=meiner PASSWORT=geheim ./vm-anlegen.sh arch-gnome
#
# vm-anlegen.sh setzt sie beim Erzeugen der Seed-ISO ein. Sie
# stehen dann in der ISO unter /mnt/raid/VMs/bereitstellung/ und
# in der VM - also auf dem eigenen Rechner, nicht im Repo.
BENUTZER=test
PASSWORT=fenster
RECHNERNAME=arch-gnome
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

# Abbruch mit eigener Begruendung. Die Meldung landet ueber melde()
# auch auf dem Bildschirm - und genau dort sucht man sie, wenn eine
# unbeaufsichtigte Installation nicht weitergeht.
fehler() {
    melde "ABBRUCH: $1"
    sleep infinity
}

melde "warte auf den Signatur-Schluesselbund"
# Hier lag ein selbstgebauter Deadlock (19.11.2026): Zuerst stand an
# dieser Stelle
#
#     systemctl is-system-running --wait
#
# weil archiso in .automated_script.sh ausdruecklich dazu raet. Dieser
# Rat gilt aber nur fuer den script=-Weg. Ueber cloud-init laeuft das
# Skript in cloud-final.service - und das ist SELBST Teil des Boots.
# Das Skript wartete also auf das Ende des Boots, und der Boot wartete
# auf das Ende des Skripts. Die VM blieb bei "warte auf fertige
# Live-Umgebung" stehen, ohne Fehlermeldung, ohne Zeitlimit.
#
# Gewartet wird deshalb gezielt auf den einen Dienst, auf den es
# ankommt: pacman-init baut den Signatur-Schluesselbund auf, und ohne
# ihn scheitert pacstrap an "unknown trust" bei jedem Paket.
# pacman-init ist ein oneshot - nach Erfolg steht er auf inactive/dead
# mit Result=success, nicht auf active. Deshalb wird Result abgefragt
# und nicht is-active.
warte_auf_pacman_init() {
    local versuche=0
    while [ "$versuche" -lt 150 ]; do
        case "$(systemctl show pacman-init.service -p Result --value 2>/dev/null)" in
            success) return 0 ;;
            exit-code|signal|core-dump|timeout)
                fehler "pacman-init ist fehlgeschlagen - ohne Schlüsselbund kein pacstrap."
                ;;
        esac
        sleep 2
        versuche=$((versuche + 1))
    done
    fehler "pacman-init wurde nach fünf Minuten nicht fertig."
}
warte_auf_pacman_init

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

melde "Grundsystem und GNOME installieren"
# EINZELPAKETE STATT DER GRUPPE "gnome". Bei einer Paketgruppe fragt
# pacstrap interaktiv nach der Auswahl, und das haengt eine
# unbeaufsichtigte Installation auf.
#
# Bewusst knapp gehalten: Diese VM soll FENSTERRahmen pruefen, nicht
# GNOME vollstaendig abbilden. Was fehlt, faellt beim Pruefen auf und
# laesst sich nachinstallieren - was zu viel da ist, verlaengert nur
# jede Installation.
#
# Dabei sind die Dinge, die FENSTERRahmen braucht oder nennt:
# gnome-shell-extensions fuer die Erweiterungsverwaltung,
# python-nautilus fuer die Ordnerfarbe im Kontextmenue,
# xdg-desktop-portal-gnome fuer das Bildschirmfoto.
pacstrap -K /mnt \
    base linux linux-firmware \
    gnome-shell gdm \
    gnome-control-center nautilus gnome-terminal gnome-text-editor \
    gnome-shell-extensions gnome-backgrounds \
    xdg-desktop-portal-gnome xdg-user-dirs-gtk \
    python-nautilus \
    networkmanager \
    sudo nano git \
    python python-pytest python-pip \
    dconf glib2 desktop-file-utils appstream \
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

# DREI Stellen fuer die Tastatur, nicht eine (gefunden am 19.11.2026,
# Stephan meldete "Tastaturbelegung ist nicht deutsch"):
#
#   1. /etc/vconsole.conf     nur die TEXTKONSOLE
#   2. /etc/X11/xorg.conf.d/  X11 und XWayland
#   3. ~/.config/kxkbrc       GNOME selbst - und DAS ist die, die
#                             unter Wayland tatsaechlich zaehlt
#
# Nur vconsole.conf zu setzen (mein erster Versuch) sieht richtig aus
# und laesst die grafische Sitzung trotzdem auf us stehen. Genau die
# Sorte Fehler, die dieses Projekt an anderer Stelle schon dreimal
# hatte: Eine Einstellung, die gesetzt ist und nicht dort wirkt, wo
# man hinsieht.
printf 'KEYMAP=de-latin1\n' > /etc/vconsole.conf

mkdir -p /etc/X11/xorg.conf.d
cat > /etc/X11/xorg.conf.d/00-keyboard.conf <<'TASTATUR'
Section "InputClass"
        Identifier "system-keyboard"
        MatchIsKeyboard "on"
        Option "XkbLayout" "de"
        Option "XkbModel" "pc105"
EndSection
TASTATUR

# GNOMEs eigene Tastatureinstellung, in die Vorlage fuer neue
# Benutzer. /etc/skel wird beim Anlegen des Kontos kopiert - deshalb
# steht das hier VOR dem useradd weiter unten.
mkdir -p /etc/skel/.config
cat > /etc/skel/.config/kxkbrc <<'KXKB'
[Layout]
LayoutList=de
Model=pc105
Use=true
KXKB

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

systemctl enable NetworkManager gdm qemu-guest-agent

# Automatische Anmeldung. Ohne sie fragt jeder Testlauf zuerst nach
# dem Passwort, und GNOME-Einstellungen lassen sich nur in einer
# angemeldeten Sitzung pruefen.
#
# GDM liest das aus /etc/gdm/custom.conf, nicht aus einem
# conf.d-Verzeichnis wie SDDM. Die Datei gehoert zum Paket und wird
# hier ueberschrieben - beim Pruefen stoert das nicht.
mkdir -p /etc/gdm
printf '[daemon]\nAutomaticLoginEnable=True\nAutomaticLogin=%s\nWaylandEnable=true\n' \
    "$BENUTZER" > /etc/gdm/custom.conf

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
