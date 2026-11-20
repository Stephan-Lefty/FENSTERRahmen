#!/usr/bin/env bash
# Ein .deb fuer Debian-Benutzer bauen.
#
#     ./paket-bauen.sh          erzeugt fensterrahmen_<Fassung>_all.deb
#
# WARUM EIN EIGENES SKRIPT UND KEIN debhelper
#
# debhelper waere der uebliche Weg und braucht dh-python,
# python3-setuptools, debhelper-compat und ein debian/rules, das
# wiederum pybuild ruft. Das ist richtig fuer ein Paket, das nach
# Debian hinein soll - und zu viel fuer eines, das Stephan selbst
# verteilt.
#
# Hier wird stattdessen ein Baum zusammengestellt und mit dpkg-deb
# verpackt. Dieselben Dateien an denselben Orten wie bei
# installieren.sh --system, nur eben von dpkg verwaltet: Das Paket
# weiss, was es angelegt hat, und raeumt es beim Entfernen wieder
# weg.
#
# ARCHITEKTUR "all": Es ist reines Python, JavaScript und ein paar
# Bilder. Nichts davon ist uebersetzt, also laeuft es auf jedem
# Rechner gleich.

set -euo pipefail

cd "$(dirname "$0")"

FASSUNG=$(python3 -c "
import re
print(re.search(r'\"(.+?)\"', open('fensterrahmen/__init__.py').read().split('__version__')[1]).group(1))
")
UUID="fensterleiste@fensterrahmen.stephanlefty.de"
BAU="$(mktemp -d)"
trap 'rm -rf "$BAU"' EXIT

echo "FENSTERRahmen $FASSUNG wird verpackt."
echo

# ------------------------------------------------- Das Python-Paket
#
# Nach dist-packages, nicht site-packages: Debian trennt beides,
# und was per Hand oder per Paket kommt, gehoert nach dist.
#
# --no-compile: Die .pyc-Dateien erzeugt dpkg beim Installieren
# selbst (py3compile). Sie jetzt mitzuliefern hiesse, sie fuer die
# falsche Python-Fassung mitzuliefern.
echo "1/5  Das Programm"
python3 -m pip install --quiet --no-compile --no-deps \
    --target "$BAU/usr/lib/python3/dist-packages" . 2>/dev/null
rm -rf "$BAU/usr/lib/python3/dist-packages"/*.dist-info/RECORD

# DIE HINTERGRUNDBILDER NICHT ZWEIMAL.
#
# Sie gehoeren zum Python-Paket (package-data), damit sie auch bei
# einer Installation aus dem Quellverzeichnis da sind. Im .deb
# liegen sie aber ohnehin unter /usr/share/backgrounds, wo
# wallpaperordner() zuerst nachsieht - und doppelt waren es
# 134 MB statt 68.
rm -rf "$BAU/usr/lib/python3/dist-packages/fensterrahmen/wallpaper"
echo "     nach /usr/lib/python3/dist-packages"

mkdir -p "$BAU/usr/bin"
cat > "$BAU/usr/bin/fensterrahmen" <<'STARTER'
#!/bin/sh
# Startet das Modul. Kein Konsolenskript von pip: Dessen erste
# Zeile nennt den Python-Pfad des BAUENDEN Rechners, und der muss
# auf dem Zielrechner nicht derselbe sein.
exec python3 -m fensterrahmen "$@"
STARTER
chmod 755 "$BAU/usr/bin/fensterrahmen"

# ------------------------------------------------ Die Erweiterung
echo "2/5  Die Erweiterung"
mkdir -p "$BAU/usr/share/gnome-shell/extensions/$UUID"
cp -r "erweiterung/$UUID/." "$BAU/usr/share/gnome-shell/extensions/$UUID/"
# Uebersetzte Schemata gehoeren nicht ins Paket - sie entstehen im
# postinst. Eine mitgelieferte gschemas.compiled waere die des
# bauenden Rechners.
rm -f "$BAU/usr/share/gnome-shell/extensions/$UUID/schemas/gschemas.compiled"
echo "     nach /usr/share/gnome-shell/extensions"

mkdir -p "$BAU/usr/share/nautilus-python/extensions"
cp erweiterung/nautilus/fensterrahmen-ordnerfarbe.py \
   "$BAU/usr/share/nautilus-python/extensions/"

# --------------------------------------------- Bilder und Katalog
echo "3/5  Bilder und Beschreibung"
mkdir -p "$BAU/usr/share/backgrounds/fensterrahmen"
cp fensterrahmen/wallpaper/*.png "$BAU/usr/share/backgrounds/fensterrahmen/"

mkdir -p "$BAU/usr/share/metainfo" \
         "$BAU/usr/share/applications" \
         "$BAU/usr/share/icons/hicolor/256x256/apps"
cp appstream/de.stephanlefty.FENSTERRahmen.metainfo.xml "$BAU/usr/share/metainfo/"
cp appstream/de.stephanlefty.FENSTERRahmen.desktop "$BAU/usr/share/applications/"
cp assets/icon-256.png \
   "$BAU/usr/share/icons/hicolor/256x256/apps/de.stephanlefty.FENSTERRahmen.png"
echo "     $(ls "$BAU/usr/share/backgrounds/fensterrahmen" | wc -l) Bilder, Katalogeintrag, Symbol"

# Pflicht fuer jedes Debian-Paket - ohne beanstandet lintian, und
# ohne Lizenztext ist unklar, was man mit den Dateien darf.
mkdir -p "$BAU/usr/share/doc/fensterrahmen"
cp LICENSE "$BAU/usr/share/doc/fensterrahmen/copyright"
gzip -9n -c CHANGELOG.md > "$BAU/usr/share/doc/fensterrahmen/changelog.gz"

# ------------------------------------------------ Die Steuerdatei
echo "4/5  Die Steuerdatei"
GROESSE=$(du -sk "$BAU" | cut -f1)
mkdir -p "$BAU/DEBIAN"
cat > "$BAU/DEBIAN/control" <<CONTROL
Package: fensterrahmen
Version: $FASSUNG
Section: x11
Priority: optional
Architecture: all
Installed-Size: $GROESSE
Maintainer: Stephan Lefty <stephan-lefty@protonmail.com>
Depends: python3 (>= 3.11), dconf-cli, desktop-file-utils
Recommends: gnome-shell (>= 45), python3-nautilus
Suggests: gnome-shell-extension-tiling-assistant, gnome-shell-extension-desktop-icons-ng, adwaita-icon-theme-legacy, papirus-icon-theme
Homepage: https://github.com/Stephan-Lefty/FENSTERRahmen
Description: Eine vertraute Oberflaeche fuer Umsteiger
 FENSTERRahmen richtet den Linux-Schreibtisch so ein, dass sich
 Umsteiger zurechtfinden: Taskleiste unten, Startmenue mit
 Programmliste, Fensterknoepfe rechts, Alt+Tab fuer einzelne
 Fenster, Doppelklick im Dateimanager.
 .
 Es ahmt kein anderes System nach. Statt eines Themes stellt es nur
 Einstellungen - die ueberleben eine Aktualisierung des Desktops,
 ein ersetztes Stylesheet nicht.
 .
 Ein Trockenlauf zeigt vorher jeden Befehl, und ein einziger Befehl
 nimmt alles wieder zurueck.
CONTROL

# Das Schema MUSS nach dem Entpacken uebersetzt werden.
#
# Sobald metadata.json ein settings-schema nennt, laedt die
# Erweiterung NUR mit uebersetztem Schema - nicht "ohne
# Einstellungen", sondern gar nicht. Ein Paket ohne diesen Schritt
# installierte eine Erweiterung, die stumm fehlt.
cat > "$BAU/DEBIAN/postinst" <<'POSTINST'
#!/bin/sh
set -e

UUID="fensterleiste@fensterrahmen.stephanlefty.de"

if [ -d "/usr/share/gnome-shell/extensions/$UUID/schemas" ]; then
    glib-compile-schemas "/usr/share/gnome-shell/extensions/$UUID/schemas" || true
fi

update-desktop-database -q /usr/share/applications 2>/dev/null || true
gtk-update-icon-cache -qf /usr/share/icons/hicolor 2>/dev/null || true

cat <<'HINWEIS'

FENSTERRahmen ist installiert. Als Naechstes:

    fensterrahmen bericht        zeigt, was geschehen wuerde
    fensterrahmen anwenden --wirklich

Danach einmal ab- und wieder anmelden - GNOME laedt eine neue
Erweiterung nicht im laufenden Betrieb nach.

HINWEIS

exit 0
POSTINST
chmod 755 "$BAU/DEBIAN/postinst"

# Vor dem Entfernen: die Einstellungen des Benutzers zuruecknehmen
# geht hier NICHT - dpkg laeuft als root, und gemeint ist das dconf
# des angemeldeten Benutzers. Deshalb nur der Hinweis.
cat > "$BAU/DEBIAN/prerm" <<'PRERM'
#!/bin/sh
set -e

if [ "$1" = "remove" ]; then
    cat <<'HINWEIS'

Hinweis: Die Einstellungen des Schreibtischs nimmt dieses Paket
nicht zurueck - sie stehen im dconf des jeweiligen Benutzers, und
dpkg laeuft als root. Jeder Benutzer, der FENSTERRahmen benutzt
hat, macht das einmal selbst:

    fensterrahmen zurueck

Am besten VOR dem Entfernen des Pakets.

HINWEIS
fi

exit 0
PRERM
chmod 755 "$BAU/DEBIAN/prerm"

cat > "$BAU/DEBIAN/postrm" <<'POSTRM'
#!/bin/sh
set -e

# WAS DAS PAKET SELBST ERZEUGT HAT, MUSS ES SELBST WEGRAEUMEN.
#
# gschemas.compiled entsteht erst im postinst - dpkg kennt die
# Datei also nicht und laesst sie liegen. Und weil der Ordner damit
# nicht leer ist, bleibt auch er stehen: Nach "apt remove" lag die
# halbe Erweiterung noch da (nachgemessen in der VM, 20.11.2026).
#
# Eine Erweiterung mit Schema, aber ohne Code, ist dabei nicht nur
# unordentlich: GNOME meldet sie beim naechsten Start als fehlende
# Erweiterung.
UUID="fensterleiste@fensterrahmen.stephanlefty.de"
if [ "$1" = "remove" ] || [ "$1" = "purge" ]; then
    rm -f "/usr/share/gnome-shell/extensions/$UUID/schemas/gschemas.compiled"
    # Nur wenn leer - rmdir weigert sich sonst, und das ist richtig
    # so: Was dort noch liegt, hat jemand anders hingelegt.
    rmdir "/usr/share/gnome-shell/extensions/$UUID/schemas" 2>/dev/null || true
    rmdir "/usr/share/gnome-shell/extensions/$UUID" 2>/dev/null || true

    # Dasselbe beim Python-Paket: __pycache__ entsteht beim ersten
    # Lauf, nicht beim Installieren - dpkg kennt es nicht und laesst
    # den Ordner deshalb stehen.
    find /usr/lib/python3/dist-packages/fensterrahmen \
        -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
    rmdir /usr/lib/python3/dist-packages/fensterrahmen 2>/dev/null || true
fi

update-desktop-database -q /usr/share/applications 2>/dev/null || true
gtk-update-icon-cache -qf /usr/share/icons/hicolor 2>/dev/null || true

exit 0
POSTRM
chmod 755 "$BAU/DEBIAN/postrm"

# -------------------------------------------------------- Packen
echo "5/5  Packen"
ZIEL="fensterrahmen_${FASSUNG}_all.deb"
fakeroot dpkg-deb --build --root-owner-group "$BAU" "$ZIEL" >/dev/null

echo
echo "Fertig:  $ZIEL  ($(du -h "$ZIEL" | cut -f1))"
echo
echo "Installieren:"
echo
echo "    sudo apt install ./$ZIEL"
echo
echo "apt statt dpkg -i: Es zieht die fehlenden Abhängigkeiten mit."
