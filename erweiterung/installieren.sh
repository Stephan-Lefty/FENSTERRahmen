#!/usr/bin/env bash
# Die eigene Erweiterung installieren.
#
#     ./installieren.sh            fuer den angemeldeten Benutzer
#     ./installieren.sh --system   fuer alle (braucht Rechte)
#
# WARUM ES DIESES SKRIPT GIBT
#
# Eine GNOME-Erweiterung ist ein Ordner, den man kopiert - bis sie
# Einstellungen bekommt. Dann gehoert ein uebersetztes Schema dazu,
# und zwar zwingend:
#
#   Sobald metadata.json ein "settings-schema" nennt, laedt die
#   Erweiterung NUR NOCH, wenn das Schema uebersetzt vorliegt.
#   Nicht "ohne Einstellungen" - gar nicht.
#
# Ein vergessenes glib-compile-schemas ergibt also keine Erweiterung
# mit Standardwerten, sondern eine, die stumm fehlt. Deshalb kopiert
# dieses Skript nicht nur, es uebersetzt auch - und prueft hinterher,
# ob die Shell das Schema wirklich findet.

set -euo pipefail

UUID="fensterleiste@fensterrahmen.stephanlefty.de"
SCHEMA="org.gnome.shell.extensions.fensterleiste"
QUELLE="$(cd "$(dirname "$0")/$UUID" && pwd)"

# Einmal merken statt zweimal abfragen: Der Dateimanager-Teil
# weiter unten muss demselben Weg folgen.
SYSTEMWEIT=0
[ "${1:-}" = "--system" ] && SYSTEMWEIT=1

if [ "$SYSTEMWEIT" = 1 ]; then
    ZIEL="/usr/share/gnome-shell/extensions/$UUID"
else
    ZIEL="${XDG_DATA_HOME:-$HOME/.local/share}/gnome-shell/extensions/$UUID"
fi

# Wie man auf DIESEM System installiert.
#
# Am vorhandenen Werkzeug erkannt, nicht am Namen der Distribution:
# Es gibt Dutzende Debian- und Arch-Ableger, und jeder traegt in
# /etc/os-release seinen eigenen Namen ein. Wer pacman hat,
# installiert mit pacman - ob das System nun Arch, Manjaro oder
# EndeavourOS heisst.
if command -v pacman >/dev/null; then
    INSTALL="sudo pacman -S"; PAKET_GLIB="glib2"; PAKET_NAUTILUS="python-nautilus"
elif command -v dnf >/dev/null; then
    INSTALL="sudo dnf install"; PAKET_GLIB="glib2-devel"; PAKET_NAUTILUS="nautilus-python"
elif command -v apt >/dev/null; then
    INSTALL="sudo apt install"; PAKET_GLIB="libglib2.0-dev-bin"; PAKET_NAUTILUS="python3-nautilus"
else
    INSTALL=""; PAKET_GLIB="glib2"; PAKET_NAUTILUS="nautilus-python"
fi

command -v glib-compile-schemas >/dev/null || {
    echo "glib-compile-schemas fehlt." >&2
    if [ -n "$INSTALL" ]; then
        echo "  $INSTALL $PAKET_GLIB" >&2
    else
        echo "  Bitte $PAKET_GLIB nachinstallieren." >&2
    fi
    exit 2
}

# ---------------------------------------------------------------
# DIE ERWEITERUNG AUS DER ZEIT VOR DER UMBENENNUNG
#
# Bis zum 20.11.2026 hiess das Programm FENSTERWechsel, und die
# Erweiterung entsprechend anders. Bliebe sie liegen, liefe sie
# neben der neuen - zwei Leisten uebereinander, genau das Problem
# vom 19.11.
#
# Erst ausschalten, dann loeschen: Eine eingeschaltete Erweiterung,
# deren Dateien fehlen, meldet GNOME bei jedem Start als Fehler.
# ---------------------------------------------------------------
#
# DER ALTE ORT LIEGT IMMER IM HEIMATVERZEICHNIS, auch bei einer
# systemweiten Installation - dorthin hatte die alte Fassung sie
# gelegt. Gibt es kein HOME, ist auch nichts aufzuraeumen: Das ist
# der Fall bei einem Lauf ueber den Gastagenten, und frueher brach
# das Skript dort mit "HOME ist nicht gesetzt" ab, obwohl es gar
# nichts zu tun gab.
ALTE_UUID="fensterleiste@fensterwechsel.stephanlefty.de"
ALT_ZIEL="${XDG_DATA_HOME:-${HOME:-}/.local/share}/gnome-shell/extensions/$ALTE_UUID"
if [ -n "${XDG_DATA_HOME:-}${HOME:-}" ] && [ -d "$ALT_ZIEL" ]; then
    gnome-extensions disable "$ALTE_UUID" 2>/dev/null || true
    rm -rf "$ALT_ZIEL"
    echo "Alte Erweiterung ($ALTE_UUID) entfernt."
fi

# EINE KOPIE IM HEIMATVERZEICHNIS SCHLAEGT DIE SYSTEMWEITE.
#
# GNOME sucht Erweiterungen zuerst unter
# ~/.local/share/gnome-shell/extensions. Liegt dort eine aeltere
# Fassung, laedt die Shell DIESE - und jede systemweite
# Installation sieht aus, als haette sie nichts bewirkt.
#
# Genau das ist am 20.11.2026 passiert: Eine Kopie von 09:07
# ueberdeckte stundenlang alles, was danach nach /usr/share ging.
# Mehrere Pruefungen liefen gegen den alten Stand, ohne dass
# irgendwo etwas davon stand - der schlimmste Fall von "sieht
# gemacht aus und ist es nicht", weil er auch die PRUEFUNG
# entwertet.
if [ "$SYSTEMWEIT" = 1 ]; then
    for HEIM in /home/*/.local/share/gnome-shell/extensions/"$UUID" \
                "${HOME:-/root}/.local/share/gnome-shell/extensions/$UUID"; do
        if [ -d "$HEIM" ]; then
            echo
            echo "ACHTUNG: Eine Kopie liegt im Heimatverzeichnis und hat Vorrang:"
            echo "    $HEIM"
            echo "Diese systemweite Installation bliebe wirkungslos. Entfernen mit:"
            echo "    rm -rf \"$HEIM\""
            echo
        fi
    done
fi

echo "Von:  $QUELLE"
echo "Nach: $ZIEL"

mkdir -p "$ZIEL"
# --delete waere hier falsch: Im Zielordner kann eine compiled
# gschemas.compiled liegen, die wir gleich neu erzeugen - aber auch
# nichts, was uns gehoert. Wir ueberschreiben, statt aufzuraeumen.
cp -r "$QUELLE/." "$ZIEL/"

glib-compile-schemas "$ZIEL/schemas"

# Gegenprobe. Ohne sie waere das Ergebnis dieses Skripts "sieht gut
# aus" - und die Erweiterung laedt beim naechsten Anmelden nicht.
if ! GSETTINGS_SCHEMA_DIR="$ZIEL/schemas" gsettings list-keys "$SCHEMA" >/dev/null 2>&1; then
    echo "Das Schema $SCHEMA wird nicht gefunden - die Erweiterung würde" >&2
    echo "nicht laden. Inhalt von $ZIEL/schemas:" >&2
    ls -la "$ZIEL/schemas" >&2
    exit 3
fi

echo "Schema übersetzt und gefunden."

# ---------------------------------------------------------------
# DIE ERWEITERUNG FUER DEN DATEIMANAGER
#
# Sie bringt "Ordnerfarbe" ins Kontextmenue - Rechtsklick auf einen
# Ordner, acht Farben, Standardfarbe zum Abwaehlen.
#
# Sie liegt woanders als die Shell-Erweiterung und wird von einem
# anderen Programm geladen, deshalb ein eigener Schritt. Sie braucht
# python3-nautilus; fehlt das, wird sie trotzdem abgelegt und
# wartet dort - installiert wird nichts, wie ueberall in diesem
# Programm.
# ---------------------------------------------------------------
NAUTILUS_QUELLE="$(cd "$(dirname "$0")/nautilus" 2>/dev/null && pwd || true)"
if [ -n "$NAUTILUS_QUELLE" ]; then
    # SIE MUSS DEM REST FOLGEN. Vorher stand hier immer das
    # Heimatverzeichnis - auch bei --system, und dort gibt es
    # unter Umstaenden gar keines. Dann brach das Skript mit
    # "HOME ist nicht gesetzt" ab, NACHDEM die Shell-Erweiterung
    # schon lag: eine halbe Installation, die nach einem Fehler
    # aussah und zur Haelfte geglueckt war.
    if [ "$SYSTEMWEIT" = 1 ]; then
        NAUTILUS_ZIEL="/usr/share/nautilus-python/extensions"
    else
        NAUTILUS_ZIEL="${XDG_DATA_HOME:-$HOME/.local/share}/nautilus-python/extensions"
    fi
    mkdir -p "$NAUTILUS_ZIEL"
    cp "$NAUTILUS_QUELLE"/*.py "$NAUTILUS_ZIEL/"
    echo "Dateimanager-Erweiterung nach $NAUTILUS_ZIEL kopiert."

    echo "Wirkt nach:  nautilus -q"

    # NICHT AUF EINE FASSUNG FESTNAGELN.
    #
    # Hier stand require_version('Nautilus', '4.0'). Auf Arch mit
    # GNOME 51 liegt Nautilus-4.1.typelib - die Pruefung meldete
    # also "fehlt", obwohl die Anbindung da war, und der Benutzer
    # haette ein Paket nachinstalliert, das er schon hat.
    #
    # Die Erweiterung selbst nagelt nichts fest: Sie importiert
    # schlicht Nautilus und nimmt, was da ist. Die PRUEFUNG war
    # strenger als das Gepruefte - und damit falsch.
    # Der einfache Weg ist hier auch der haltbarste: Es gibt keine
    # stabile Schnittstelle, um die Fassungen aufzuzaehlen -
    # GIRepository.get_default heisst in neueren Fassungen
    # dup_default. Der Import selbst nimmt ohnehin, was da ist.
    if ! python3 -c "from gi.repository import Nautilus" 2>/dev/null; then
        echo
        echo "HINWEIS: Die Python-Anbindung für den Dateimanager fehlt –"
        echo "ohne sie bleibt der Eintrag »Ordnerfarbe« im Kontextmenü aus:"
        if [ -n "$INSTALL" ]; then
            echo "    $INSTALL $PAKET_NAUTILUS"
        else
            echo "    Bitte $PAKET_NAUTILUS nachinstallieren."
        fi
    fi
fi

echo
echo "Einschalten mit:"
echo "    gnome-extensions enable $UUID"
echo
echo "Unter Wayland wird eine neue Fassung erst nach dem Ab- und"
echo "Anmelden geladen - die Shell behält den alten Code im Speicher."
echo "Der Dateimanager braucht ein  nautilus -q  und einen Neustart."
