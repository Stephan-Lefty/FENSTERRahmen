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

if [ "${1:-}" = "--system" ]; then
    ZIEL="/usr/share/gnome-shell/extensions/$UUID"
else
    ZIEL="${XDG_DATA_HOME:-$HOME/.local/share}/gnome-shell/extensions/$UUID"
fi

command -v glib-compile-schemas >/dev/null || {
    echo "glib-compile-schemas fehlt. Nachinstallieren mit:" >&2
    echo "  sudo apt install libglib2.0-dev-bin" >&2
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
ALTE_UUID="fensterleiste@fensterwechsel.stephanlefty.de"
ALT_ZIEL="${XDG_DATA_HOME:-$HOME/.local/share}/gnome-shell/extensions/$ALTE_UUID"
if [ -d "$ALT_ZIEL" ]; then
    gnome-extensions disable "$ALTE_UUID" 2>/dev/null || true
    rm -rf "$ALT_ZIEL"
    echo "Alte Erweiterung ($ALTE_UUID) entfernt."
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
    NAUTILUS_ZIEL="${XDG_DATA_HOME:-$HOME/.local/share}/nautilus-python/extensions"
    mkdir -p "$NAUTILUS_ZIEL"
    cp "$NAUTILUS_QUELLE"/*.py "$NAUTILUS_ZIEL/"
    echo "Dateimanager-Erweiterung nach $NAUTILUS_ZIEL kopiert."

    if ! python3 -c "import gi; gi.require_version('Nautilus', '4.0')" 2>/dev/null; then
        echo
        echo "HINWEIS: python3-nautilus fehlt – ohne das Paket bleibt der"
        echo "Eintrag »Ordnerfarbe« im Kontextmenü aus:"
        echo "    sudo apt install python3-nautilus"
    fi
fi

echo
echo "Einschalten mit:"
echo "    gnome-extensions enable $UUID"
echo
echo "Unter Wayland wird eine neue Fassung erst nach dem Ab- und"
echo "Anmelden geladen - die Shell behält den alten Code im Speicher."
echo "Der Dateimanager braucht ein  nautilus -q  und einen Neustart."
