#!/usr/bin/env bash
# FENSTERRahmen installieren.
#
#     ./installieren.sh            fuer den angemeldeten Benutzer
#     sudo ./installieren.sh --system   fuer alle
#
# WARUM ES DIESES SKRIPT GIBT
#
# FENSTERRahmen besteht aus drei Teilen, die an drei verschiedene
# Orte gehoeren, und keiner davon ist zu erraten:
#
#   das Programm        ein Python-Paket mit einem Startbefehl
#   die Erweiterung     ein Ordner samt UEBERSETZTEM Schema
#   die Hintergrundbilder
#                       dorthin, wo Debian seine auch hat
#
# Jeder einzelne Teil funktioniert ohne die anderen - nur eben
# nicht sichtbar. Wer die Erweiterung vergisst, bekommt die
# Einstellungen ohne Leiste; wer die Bilder vergisst, bekommt eine
# Auswahl mit sechs leeren Kacheln.
#
# INSTALLIERT WIRD NUR, WAS AUS DIESEM REPOSITORY KOMMT. Fehlende
# Fremdpakete werden genannt, nicht nachgeladen - wie ueberall in
# diesem Programm. Welche das sind, sagt "fensterrahmen bericht".

set -euo pipefail

cd "$(dirname "$0")"

SYSTEM=0
[ "${1:-}" = "--system" ] && SYSTEM=1

if [ "$SYSTEM" = 1 ] && [ "$(id -u)" != 0 ]; then
    echo "--system braucht Rechte:  sudo $0 --system" >&2
    exit 2
fi

if [ "$SYSTEM" = 0 ] && [ "$(id -u)" = 0 ]; then
    # Als root ohne --system landete alles im Heimatverzeichnis von
    # root - also an einem Ort, den der angemeldete Benutzer nie
    # sieht. Das sieht aus wie eine geglueckte Installation.
    echo "Als root bitte mit --system aufrufen." >&2
    exit 2
fi

# Wie man auf DIESEM System nachinstalliert.
#
# Dieselbe Ueberlegung wie in fensterrahmen/distribution.py, nur
# muss sie hier noch einmal stehen: Dieses Skript laeuft, BEVOR das
# Python-Paket da ist, und kann es deshalb nicht fragen.
#
# Erkannt wird am vorhandenen Werkzeug, nicht am Namen der
# Distribution. Wer pacman hat, installiert mit pacman - ob das
# System nun Arch, Manjaro oder EndeavourOS heisst.
nachinstallieren() {
    local debian_name="$1" arch_name="${2:-$1}" fedora_name="${3:-$1}"
    if command -v pacman >/dev/null; then
        echo "sudo pacman -S $arch_name"
    elif command -v dnf >/dev/null; then
        echo "sudo dnf install $fedora_name"
    elif command -v apt >/dev/null; then
        echo "sudo apt install $debian_name"
    else
        echo "bitte $debian_name nachinstallieren"
    fi
}

# pip ist nicht ueberall dabei - Debian 13 bringt es in einer
# schlanken Installation nicht mit. Ohne diese Pruefung bricht das
# Skript mitten in Schritt 1 ab, mit "Kommando nicht gefunden" und
# ohne zu sagen, was zu tun ist.
if ! python3 -m pip --version >/dev/null 2>&1; then
    echo "python3-pip fehlt." >&2
    echo "  $(nachinstallieren python3-pip python-pip python3-pip)" >&2
    exit 3
fi

# SCHON ALS PAKET INSTALLIERT? Dann hier nicht weitermachen.
#
# pip stolpert sonst ueber die apt-Installation und bricht mitten
# in Schritt 1 ab:
#
#   Cannot uninstall fensterrahmen - no RECORD file was found
#
# Die Meldung stimmt und erklaert nichts. Zwei Installationswege
# nebeneinander waeren ausserdem genau die Art Zustand, die
# spaeter niemand mehr aufloest: dpkg kennt seine Dateien, pip
# seine, und beide ueberschreiben dieselben.
if command -v dpkg >/dev/null && dpkg -s fensterrahmen >/dev/null 2>&1; then
    echo "FENSTERRahmen ist bereits als Paket installiert." >&2
    echo >&2
    echo "Zum Aktualisieren das Paket neu bauen und einspielen:" >&2
    echo "    ./paket-bauen.sh && sudo apt install ./fensterrahmen_*.deb" >&2
    echo >&2
    echo "Oder das Paket zuerst entfernen:" >&2
    echo "    sudo apt remove fensterrahmen" >&2
    exit 3
fi

# DASSELBE FUER ARCH. Dort heisst das Werkzeug pacman und das Paket
# entsteht aus dem PKGBUILD - der Konflikt ist derselbe und faellt
# genauso spaet auf: pacman bricht erst beim Einspielen ab, mit
# einer Liste von Dateien, "die im Dateisystem existieren"
# (gesehen am 21.11.2026 in der Arch-VM).
if command -v pacman >/dev/null && pacman -Q fensterrahmen >/dev/null 2>&1; then
    echo "FENSTERRahmen ist bereits als Paket installiert." >&2
    echo >&2
    echo "Zum Aktualisieren das Paket neu bauen und einspielen:" >&2
    echo "    makepkg -fi" >&2
    echo >&2
    echo "Oder das Paket zuerst entfernen:" >&2
    echo "    sudo pacman -R fensterrahmen" >&2
    exit 3
fi

echo "FENSTERRahmen wird installiert."
echo

# ------------------------------------------------- 1. Das Programm
#
# pip mit --user bzw. systemweit. --break-system-packages ist auf
# Debian 13 noetig, weil das System-Python als "extern verwaltet"
# markiert ist (PEP 668). Der Name klingt dramatischer als es ist:
# Wir installieren ein Paket, das es in keiner Distribution gibt,
# und ueberschreiben damit nichts.
echo "1/4  Das Programm"
if [ "$SYSTEM" = 1 ]; then
    python3 -m pip install --break-system-packages --root-user-action=ignore . >/dev/null
    ZIEL_BILDER="/usr/share/backgrounds/fensterrahmen"
else
    python3 -m pip install --user --break-system-packages --root-user-action=ignore . >/dev/null
    ZIEL_BILDER="$HOME/.local/share/backgrounds/fensterrahmen"
fi
echo "     fensterrahmen: $(command -v fensterrahmen || echo 'nicht im PATH – siehe unten')"

# ------------------------------------------------ 2. Die Bilder
#
# Neben Debians eigene, in einen eigenen Unterordner. Lose
# dazwischen waeren sie beim Entfernen einzeln herauszusuchen.
#
# Die Beschreibungsdatei schreibt FENSTERRahmen selbst beim ersten
# "anwenden" - sie muss auf den Ort zeigen, an dem die Bilder
# WIRKLICH liegen, und das weiss erst dieses Skript.
echo "2/4  Die Hintergrundbilder"
mkdir -p "$ZIEL_BILDER"
cp fensterrahmen/wallpaper/*.png "$ZIEL_BILDER/"
echo "     $(ls "$ZIEL_BILDER"/*.png | wc -l) Bilder nach $ZIEL_BILDER"

# ------------------------------------------------ 3. Die Erweiterung
#
# Nur unter GNOME. Unter Plasma gibt es nichts zu installieren -
# dort bringt der Desktop Leiste und Startmenue selbst mit, und
# eine GNOME-Erweiterung laege nur herum.
echo "3/4  Die Erweiterung"
if [ "${XDG_CURRENT_DESKTOP:-}" = "" ] || \
   echo "${XDG_CURRENT_DESKTOP:-}" | grep -qi gnome; then
    if [ "$SYSTEM" = 1 ]; then
        erweiterung/installieren.sh --system
    else
        erweiterung/installieren.sh
    fi
else
    echo "     Kein GNOME ($XDG_CURRENT_DESKTOP) – übersprungen."
fi

# ------------------------------------- 4. In der Software-Verwaltung
#
# Gemeldet von Stephan am 20.11.2026: Er suchte in GNOME Software
# nach "fenster" und fand das Programm nicht, obwohl es
# installiert war.
#
# DIE SOFTWARE-VERWALTUNG LIEST KEINE .desktop-DATEIEN, sondern
# einen eigenen Katalog aus metainfo. Was dort nicht steht, gibt
# es fuer sie nicht - und das sieht man einer .desktop-Datei nicht
# an. Deshalb gehoeren hier drei Dinge zusammen: die
# Beschreibung, ein Eintrag, auf den sie zeigt, und ein Symbol
# unter dem Namen, den beide nennen.
echo "4/4  In der Software-Verwaltung"
if [ "$SYSTEM" = 1 ]; then
    METAINFO="/usr/share/metainfo"
    ANWENDUNGEN="/usr/share/applications"
    SYMBOLE="/usr/share/icons/hicolor/256x256/apps"
else
    BASIS="${XDG_DATA_HOME:-$HOME/.local/share}"
    METAINFO="$BASIS/metainfo"
    ANWENDUNGEN="$BASIS/applications"
    SYMBOLE="$BASIS/icons/hicolor/256x256/apps"
fi

mkdir -p "$METAINFO" "$ANWENDUNGEN" "$SYMBOLE"
cp appstream/de.stephanlefty.FENSTERRahmen.metainfo.xml "$METAINFO/"
cp appstream/de.stephanlefty.FENSTERRahmen.desktop "$ANWENDUNGEN/"
cp assets/icon-256.png "$SYMBOLE/de.stephanlefty.FENSTERRahmen.png"
echo "     Beschreibung, Eintrag und Symbol abgelegt"

# Ohne das liest die Oberflaeche weiter den alten Stand - siehe
# stand.py, dieselbe Falle hat die Uebersicht schon einmal
# durcheinandergebracht.
command -v update-desktop-database >/dev/null && \
    update-desktop-database "$ANWENDUNGEN" 2>/dev/null || true
command -v gtk-update-icon-cache >/dev/null && \
    gtk-update-icon-cache -qf "$(dirname "$(dirname "$SYMBOLE")")" 2>/dev/null || true

echo
echo "Fertig. Als Nächstes:"
echo
echo "    fensterrahmen bericht        zeigt, was geschehen würde"
echo "    fensterrahmen anwenden --wirklich"
echo
echo "Danach einmal ab- und wieder anmelden: GNOME lädt eine neue"
echo "Erweiterung nicht im laufenden Betrieb nach."
