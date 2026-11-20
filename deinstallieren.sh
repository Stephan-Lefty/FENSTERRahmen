#!/usr/bin/env bash
# FENSTERRahmen wieder entfernen.
#
#     ./deinstallieren.sh            was fuer den Benutzer installiert wurde
#     sudo ./deinstallieren.sh --system   was systemweit liegt
#
# DIE REIHENFOLGE IST DER GANZE PUNKT
#
# Zuerst die Einstellungen zuruecknehmen, dann die Dateien loeschen.
# Andersherum zeigt die Einstellung einen Moment lang auf einen
# Symbolsatz, den es nicht mehr gibt - und das heisst nicht
# "Standardsymbole", sondern GAR KEINE. Dieselbe Falle wie beim
# Umbenennen; sie ist hier nur groesser, weil hinterher niemand mehr
# da ist, der sie korrigiert.
#
# Deshalb laeuft "fensterrahmen zurueck" als Erstes und als der
# BENUTZER - nicht als root. Was dort zurueckgestellt wird, steht in
# seinem dconf, und root hat ein anderes.
#
# WAS NICHT GELOESCHT WIRD
#
# Die Sicherung unter ~/.local/share/fensterrahmen bleibt liegen.
# Sie ist der einzige Weg zurueck, falls "zurueck" nicht vollstaendig
# gelaufen ist - und sie ist ein paar Kilobyte gross. Wer sie wirklich
# los sein will, loescht den Ordner selbst; das steht am Ende.

set -euo pipefail

cd "$(dirname "$0")"

SYSTEM=0
[ "${1:-}" = "--system" ] && SYSTEM=1

if [ "$SYSTEM" = 1 ] && [ "$(id -u)" != 0 ]; then
    echo "--system braucht Rechte:  sudo $0 --system" >&2
    exit 2
fi

UUID="fensterleiste@fensterrahmen.stephanlefty.de"

echo "FENSTERRahmen wird entfernt."
echo

# ------------------------------------- 1. Die Einstellungen zurueck
#
# Das ist der wichtigste Schritt, und er gehoert dem Benutzer.
# Als root uebersprungen, mit einem Hinweis: Jeder Benutzer, der
# FENSTERRahmen benutzt hat, muss ihn selbst gemacht haben, sonst
# bleibt sein Schreibtisch umgestellt zurueck.
echo "1/4  Die Einstellungen"
if [ "$SYSTEM" = 1 ]; then
    echo "     Übersprungen – das gehört jedem Benutzer selbst."
    echo "     Vorher nötig, einmal je Benutzer:  fensterrahmen zurueck"
elif command -v fensterrahmen >/dev/null; then
    fensterrahmen zurueck 2>&1 | sed 's/^/     /'
else
    echo "     fensterrahmen nicht gefunden – nichts zurückzustellen."
fi

# ------------------------------------------- 2. Die eigenen Dateien
#
# Erst jetzt, nachdem icon-theme zurueckgestellt ist.
echo
echo "2/4  Die Dateien"
if [ "$SYSTEM" = 1 ]; then
    ORTE=(
        "/usr/share/gnome-shell/extensions/$UUID"
        # Auch die Kopie im Heimatverzeichnis - sie hat Vorrang und
        # bliebe sonst als Geisterfassung liegen.
        "${XDG_DATA_HOME:-${HOME:-/root}/.local/share}/gnome-shell/extensions/$UUID"
        "/usr/share/nautilus-python/extensions/fensterrahmen-ordnerfarbe.py"
        "/usr/share/backgrounds/fensterrahmen"
        "/usr/share/gnome-background-properties/de.stephanlefty.FENSTERRahmen.xml"
        "/usr/share/metainfo/de.stephanlefty.FENSTERRahmen.metainfo.xml"
        "/usr/share/applications/de.stephanlefty.FENSTERRahmen.desktop"
        "/usr/share/icons/hicolor/256x256/apps/de.stephanlefty.FENSTERRahmen.png"
    )
else
    BASIS="${XDG_DATA_HOME:-$HOME/.local/share}"
    ORTE=(
        "$BASIS/gnome-shell/extensions/$UUID"
        "$BASIS/nautilus-python/extensions/fensterrahmen-ordnerfarbe.py"
        "$BASIS/backgrounds/fensterrahmen"
        "$BASIS/gnome-background-properties/de.stephanlefty.FENSTERRahmen.xml"
        "$BASIS/icons/FENSTERRahmen-Ordner"
        "$BASIS/metainfo/de.stephanlefty.FENSTERRahmen.metainfo.xml"
        "$BASIS/applications/de.stephanlefty.FENSTERRahmen.desktop"
        "$BASIS/icons/hicolor/256x256/apps/de.stephanlefty.FENSTERRahmen.png"
    )
fi

for ORT in "${ORTE[@]}"; do
    if [ -e "$ORT" ]; then
        rm -rf "$ORT"
        echo "     entfernt: $ORT"
    fi
done

# ------------------------------------------ 3. Die Menueeintraege
#
# Sie bleiben beim "zurueck" absichtlich stehen - darueber geht es
# jederzeit wieder hin. Beim Deinstallieren muessen sie weg, sonst
# stehen vier Eintraege im Menue, die ins Leere starten.
echo
echo "3/4  Die Menüeinträge"
if [ "$SYSTEM" = 1 ]; then
    echo "     Übersprungen – sie liegen im Heimatverzeichnis."
    echo "     Je Benutzer:  fensterrahmen menue --entfernen"
elif command -v fensterrahmen >/dev/null; then
    fensterrahmen menue --entfernen 2>&1 | sed 's/^/     /'
fi

# ------------------------------------------------- 4. Das Programm
#
# ZULETZT. Vorher braucht es noch "fensterrahmen zurueck" und
# "fensterrahmen menue --entfernen" - ein Programm, das sich selbst
# als Erstes loescht, kann seine eigenen Spuren nicht mehr beseitigen.
echo
echo "4/4  Das Programm"
if python3 -m pip show fensterrahmen >/dev/null 2>&1; then
    if [ "$SYSTEM" = 1 ]; then
        python3 -m pip uninstall -y --break-system-packages \
            --root-user-action=ignore fensterrahmen >/dev/null
    else
        python3 -m pip uninstall -y --break-system-packages fensterrahmen >/dev/null
    fi
    echo "     deinstalliert"
else
    echo "     war nicht über pip installiert"
fi

echo
echo "Fertig."
echo
if [ "$SYSTEM" = 0 ]; then
    echo "Nicht gelöscht, bewusst:"
    echo
    echo "    ~/.local/share/fensterrahmen    die Sicherung des Urzustands"
    echo "    dconf-Einstellungen der Leiste  (Farbe, Stil, Größen)"
    echo
    echo "Beides ist klein und tut nichts. Wer es auch los sein will:"
    echo
    echo "    rm -rf ~/.local/share/fensterrahmen"
    echo "    dconf reset -f /org/gnome/shell/extensions/fensterleiste/"
    echo
fi
echo "Einmal ab- und wieder anmelden: Die Shell behält den Code der"
echo "Erweiterung bis dahin im Speicher."
