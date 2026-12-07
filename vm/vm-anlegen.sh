#!/usr/bin/env bash
# Legt die Testumgebungen fuer FENSTERRahmen an.
#
#     ./vm-anlegen.sh debian      Debian 13 mit GNOME
#     ./vm-anlegen.sh arch-gnome  Arch Linux mit GNOME
#
# Es gab bis zum 24.11.2026 ein drittes Ziel "arch" mit KDE Plasma.
# Mit dem Plasma-Backend ist es entfallen.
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

# Arch mit GNOME - die Gegenprobe zu Debians GNOME 48.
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
        # BENUTZER und PASSWORT koennen von aussen kommen.
        #
        #     BENUTZER=meiner PASSWORT=geheim ./vm-anlegen.sh arch-gnome
        #
        # Eingesetzt wird hier und nicht in der Datei selbst: Das
        # Setup-Skript liegt im oeffentlichen Repo, ein echtes
        # Passwort darf dort nicht hinein - auch nicht fuer eine
        # Wegwerf-VM, denn die Historie vergisst es nicht.
        #
        # Die Werte landen in der Seed-ISO unter bereitstellung/
        # und in der VM. Beides ist der eigene Rechner.
        sed -e "s|^BENUTZER=.*|BENUTZER=${BENUTZER:-test}|" \
            -e "s|^PASSWORT=.*|PASSWORT=${PASSWORT:-fenster}|" \
            "${HIER}/arch-gnome-setup.sh" | sed 's/^/      /'
        printf 'runcmd:\n'
        printf '  - /root/arch-gnome-setup.sh\n'
    } > "${werkstatt}/user-data"

    # DIE ALTE SEED-ISO MUSS WEG, BEVOR XORRISO SCHREIBT.
    #
    # Sie gehoert nach einem Lauf nicht mehr uns, sondern
    # libvirt-qemu (mode 644) - QEMU uebernimmt die Datei, waehrend
    # die VM sie eingebunden hat. Ein zweiter Lauf scheitert dann an
    # "Permission denied".
    #
    # Gefunden am 07.12.2026, und zwar muehsam: Die Ausgabe ging
    # nach /dev/null, "set -e" brach ab, und das Skript endete ohne
    # ein Wort und ohne VM. Deshalb steht hier jetzt beides - das
    # Wegraeumen UND eine Fehlermeldung, falls es doch klemmt.
    rm -f "$seed"

    if ! xorriso -as mkisofs -output "$seed" -volid CIDATA -joliet -rock \
        "${werkstatt}/meta-data" "${werkstatt}/user-data" >/dev/null 2>"${werkstatt}/fehler"
    then
        echo "Die Seed-ISO liess sich nicht schreiben:" >&2
        cat "${werkstatt}/fehler" >&2
        echo "Liegt unter $seed noch eine Datei, die jemand anderem gehoert?" >&2
        rm -rf "$werkstatt"
        exit 4
    fi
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
    arch-gnome) arch_gnome ;;
    *)      echo "Aufruf: $0 {debian|arch-gnome}" >&2; exit 2 ;;
esac
