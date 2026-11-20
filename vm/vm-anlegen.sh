#!/usr/bin/env bash
# Legt die beiden Testumgebungen fuer FENSTERRahmen an.
#
#     ./vm-anlegen.sh debian    Debian 13 mit GNOME
#     ./vm-anlegen.sh arch      Arch Linux mit KDE Plasma
#     ./vm-anlegen.sh arch-gnome  Arch Linux mit GNOME (aktuelle Fassung)
#
# Beide installieren unbeaufsichtigt. Wegwerf-VMs: Passwort "fenster",
# Benutzer "test", automatische Anmeldung. Nichts davon gehoert auf
# einen echten Rechner.
#
# Vorher: Die ISOs muessen in $ISO_ORDNER liegen.

# ----------------------------------------------------------------------
# WARNUNG ZUM AUFRAEUMEN (teuer gelernt am 19.11.2026)
#
#     virsh undefine <vm> --remove-all-storage
#
# loescht ALLE angehaengten Datentraeger - auch die Installations-ISO
# und die Seed-ISO, obwohl beide nur lesend eingebunden sind. Die
# 1,3 GB grosse Arch-ISO war damit weg und musste neu geladen werden.
#
# Zum Wegraeumen einer VM deshalb lieber:
#
#     virsh destroy <vm>                      # erst ausschalten!
#     virsh undefine <vm> --nvram             # Definition weg
#     rm /mnt/raid/VMs/<vm>.qcow2             # nur die eigene Platte
#
# Das --nvram braucht nur die Arch-VM (UEFI), sonst bleiben die
# Firmware-Variablen zurueck.
#
# Zweite Falle derselben Sorte: "undefine" an einer LAUFENDEN VM macht
# sie nur transient - sie laeuft weiter und verschwindet erst beim
# Ausschalten. Erst destroy, dann undefine.
# ----------------------------------------------------------------------

set -euo pipefail

ISO_ORDNER="${ISO_ORDNER:-/mnt/raid/VMs/iso}"
VM_ORDNER="${VM_ORDNER:-/mnt/raid/VMs}"
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Die Vorlagen werden an einen Pfad OHNE LEERZEICHEN kopiert, bevor
# virt-install sie anfasst. Das Repo liegt unter ".../eigene Daten/..."
# - und ein Pfad mit Leerzeichen ist bei --initrd-inject eine
# Fehlerquelle, die sich als stilles Nichtstun aeussert.
BEREIT="${VM_ORDNER}/bereitstellung"
mkdir -p "$BEREIT"

debian() {
    # Der Dateiname MUSS preseed.cfg sein. Debians Handbuch, Anhang
    # B.2.1, woertlich: "If you are using initrd preseeding, you only
    # have to make sure a file named preseed.cfg is included in the
    # root directory of the initrd."
    #
    # Mit jedem anderen Namen wird die Datei beim fruehen
    # initrd-Preseeding nicht gefunden. Der Boot-Parameter file= greift
    # erst NACH der Sprachfrage - zu spaet, der Installer haengt dann
    # schon.
    cp "${HIER}/preseed-debian13.cfg" "${BEREIT}/preseed.cfg"

    # KEIN console=ttyS0 in den extra-args: Auf einer seriellen Konsole
    # bietet der Installer nur "C" und "English" an, und das Preseed
    # auf de_DE.UTF-8 laeuft ins Leere. Die Ausgabe geht deshalb auf
    # den Grafikbildschirm; zum Nachsehen dient
    #     virsh screenshot FW-Debian13-GNOME --file /tmp/stand.ppm
    virt-install \
        --connect qemu:///system \
        --name FW-Debian13-GNOME \
        --memory 4096 --vcpus 2 \
        --cpu host-passthrough \
        --disk "path=${VM_ORDNER}/FW-Debian13-GNOME.qcow2,size=25,format=qcow2,bus=virtio" \
        --location "${ISO_ORDNER}/debian-13.7.0-amd64-netinst.iso" \
        --initrd-inject "${BEREIT}/preseed.cfg" \
        --extra-args "auto=true priority=critical" \
        --os-variant debian13 \
        --graphics spice \
        --video virtio \
        --network network=default,model=virtio \
        --noautoconsole \
        --wait -1
}

arch() {
    # Arch kennt kein Preseed. Der Weg fuehrt ueber cloud-init, das in
    # der releng-ISO enthalten ist (geprueft am 18.11.2026 in
    # arch/pkglist.x86_64.txt: cloud-init 26.2-1). Die Seed-ISO nach
    # der NoCloud-Spezifikation wird als zweites Laufwerk angehaengt -
    # das kommt ohne HTTP-Server aus.
    local seed="${BEREIT}/arch-seed.iso"
    local werkstatt
    werkstatt="$(mktemp -d)"

    printf 'instance-id: fensterrahmen\nlocal-hostname: arch-kde\n' \
        > "${werkstatt}/meta-data"

    # Das Setup-Skript wird in user-data eingebettet. runcmd laeuft,
    # wenn cloud-init fertig ist - damit ist das Warten auf
    # pacman-init, das .automated_script.sh ausdruecklich anmahnt,
    # schon erledigt.
    {
        printf '#cloud-config\n'
        printf 'write_files:\n'
        printf '  - path: /root/arch-kde-setup.sh\n'
        printf '    permissions: "0755"\n'
        printf '    content: |\n'
        sed 's/^/      /' "${HIER}/arch-kde-setup.sh"
        printf 'runcmd:\n'
        printf '  - /root/arch-kde-setup.sh\n'
    } > "${werkstatt}/user-data"

    xorriso -as mkisofs -output "$seed" -volid CIDATA -joliet -rock \
        "${werkstatt}/meta-data" "${werkstatt}/user-data" >/dev/null 2>&1
    rm -rf "$werkstatt"

    # UEFI, weil das Setup-Skript systemd-boot benutzt - zwei Zeilen
    # statt einer GRUB-Einrichtung auf BIOS.
    virt-install \
        --connect qemu:///system \
        --name FW-Arch-KDE \
        --memory 4096 --vcpus 2 \
        --cpu host-passthrough \
        --boot uefi \
        --disk "path=${VM_ORDNER}/FW-Arch-KDE.qcow2,size=25,format=qcow2,bus=virtio" \
        --disk "path=${ISO_ORDNER}/archlinux-2026.11.01-x86_64.iso,device=cdrom,readonly=on" \
        --disk "path=${seed},device=cdrom,readonly=on" \
        --os-variant archlinux \
        --graphics spice \
        --video virtio \
        --network network=default,model=virtio \
        --noautoconsole
}

# Arch mit GNOME - die Gegenprobe zu Debians GNOME 48.
#
# Gewuenscht von Stephan am 20.11.2026: "Bevor wir auf KDE
# weitermachen, wuerde ich jetzt doch eher Arch + GNOME in der
# aktuellen Version testen."
#
# Der Sinn dahinter: Debian 13 liefert GNOME 48 und wird es bis zum
# naechsten Stable liefern. Arch hat die aktuelle Fassung. Was dort
# bricht, bricht in zwei Jahren auch auf Debian - nur findet man es
# heute noch, solange man den Code im Kopf hat.
#
# Dieselbe Mechanik wie bei arch(), nur ein anderes Setup-Skript
# und ein anderer VM-Name. Beide Arch-VMs koennen nebeneinander
# stehen.
arch_gnome() {
    local seed="${BEREIT}/arch-gnome-seed.iso"
    local werkstatt
    werkstatt="$(mktemp -d)"

    printf 'instance-id: fensterrahmen-gnome\nlocal-hostname: arch-gnome\n' \
        > "${werkstatt}/meta-data"

    {
        printf '#cloud-config\n'
        printf 'write_files:\n'
        printf '  - path: /root/arch-gnome-setup.sh\n'
        printf '    permissions: "0755"\n'
        printf '    content: |\n'
        sed 's/^/      /' "${HIER}/arch-gnome-setup.sh"
        printf 'runcmd:\n'
        printf '  - /root/arch-gnome-setup.sh\n'
    } > "${werkstatt}/user-data"

    xorriso -as mkisofs -output "$seed" -volid CIDATA -joliet -rock \
        "${werkstatt}/meta-data" "${werkstatt}/user-data" >/dev/null 2>&1
    rm -rf "$werkstatt"

    virt-install \
        --connect qemu:///system \
        --name FW-Arch-GNOME \
        --memory 4096 --vcpus 2 \
        --cpu host-passthrough \
        --boot uefi \
        --disk "path=${VM_ORDNER}/FW-Arch-GNOME.qcow2,size=25,format=qcow2,bus=virtio" \
        --disk "path=${ISO_ORDNER}/archlinux-2026.11.01-x86_64.iso,device=cdrom,readonly=on" \
        --disk "path=${seed},device=cdrom,readonly=on" \
        --os-variant archlinux \
        --graphics spice \
        --video virtio \
        --network network=default,model=virtio \
        --noautoconsole
}

case "${1:-}" in
    debian) debian ;;
    arch)   arch ;;
    arch-gnome) arch_gnome ;;
    *)      echo "Aufruf: $0 {debian|arch|arch-gnome}" >&2; exit 2 ;;
esac
