# Maintainer: Stephan Lefty <stephan-lefty@protonmail.com>
#
# Das Gegenstueck zum .deb, fuer Arch und seine Ableger.
#
#     makepkg -si
#
# WARUM EIN PKGBUILD UND NICHT NUR DAS SKRIPT
#
# installieren.sh tut dasselbe, aber niemand weiss hinterher, was
# es getan hat. Ein Paket weiss es: pacman kennt jede Datei, meldet
# Konflikte, und "pacman -R fensterrahmen" raeumt wieder auf.
#
# Seit dem 20.11.2026 ist Arch ein geprueftes Ziel, nicht mehr nur
# ein wahrscheinliches: GNOME Shell 51.1 in der VM FW-Arch-GNOME,
# Erweiterung aktiv, Leiste steht.
#
# GEBAUT WIRD AUS DEM ARBEITSVERZEICHNIS, nicht aus einem Archiv.
#
# Der Grund dafuer war bis zum 05.12.2026, dass das Repo privat war -
# eine source-Zeile mit einer URL, die nur Stephan oeffnen kann,
# waere eine Anleitung gewesen, die bei niemandem funktioniert. Seit
# dem 05.12.2026 ist es oeffentlich, und damit waere eine source-Zeile
# auf ein Release-Archiv moeglich.
#
# Sie kommt trotzdem erst mit dem ersten Release: Eine source-Zeile
# zeigt auf einen Stand mit Pruefsumme, nicht auf "den letzten". Wer
# heute baut, hat das Repo ohnehin ausgecheckt.

pkgname=fensterrahmen

# DIE FASSUNG WIRD GELESEN, NICHT WIEDERHOLT.
#
# Sie steht ausschliesslich in fensterrahmen/__init__.py - so sagt
# es das Aenderungsprotokoll, und so soll es bleiben. Hier stand
# sie am 21.11.2026 kurzzeitig ein zweites Mal, und prompt lagen
# beide auseinander: Das Paket hiess 0.3.0, der Code darin war
# 0.2.0. Aufgefallen ist es nur, weil "fensterrahmen --version"
# danach die alte Zahl nannte.
#
# Zwei Orte fuer dieselbe Zahl sind zwei Orte, die auseinanderlaufen
# koennen - und eine Paketfassung, die nicht zum Inhalt passt, ist
# schlimmer als gar keine: Sie sagt, ein Fehler sei behoben, der
# noch drinsteckt.
pkgver=$(sed -n 's/^__version__ = "\(.*\)"/\1/p' \
    "$(dirname "$(realpath "${BASH_SOURCE[0]}")")/fensterrahmen/__init__.py")
pkgrel=1
pkgdesc="Eine vertraute Oberfläche für Umsteiger – auf GNOME"
arch=('any')
url="https://github.com/Stephan-Lefty/FENSTERRahmen"
license=('MIT')

# python-gobject fuer die Erweiterungen, dconf fuer das Sichern und
# Zuruecknehmen, desktop-file-utils fuer den Anwendungsindex.
depends=('python' 'python-gobject' 'dconf' 'desktop-file-utils')

# gnome-shell ist bewusst kein depends, obwohl FENSTERRahmen seit
# dem 24.11.2026 nur noch GNOME einstellt: Das Paket laesst sich so
# auch auf einem Rechner einspielen, auf dem GNOME erst noch
# installiert wird. Was fehlt, meldet "fensterrahmen bericht" samt
# Installationsbefehl - und zwar bevor etwas schiefgeht.
# Hier standen bis zum 25.11.2026 zwei fremde Erweiterungen:
# tiling-assistant fuer die Ecken, desktop-icons-ng fuer die
# Schreibtischsymbole. Beides kommt jetzt aus der eigenen
# Erweiterung. Ein Vorschlag, der nichts mehr bewirkt, ist kein
# harmloser Rest, sondern ein falscher Hinweis - er laesst den
# Benutzer etwas installieren, das FENSTERRahmen anschliessend
# ausschaltet.
optdepends=(
    'gnome-shell: für die eigene Leiste und das Startmenü'
    'python-nautilus: für die Ordnerfarbe im Kontextmenü'
    'papirus-icon-theme: ein farbiger Symbolsatz zur Auswahl'
)

makedepends=('python-build' 'python-installer' 'python-wheel' 'python-setuptools')
options=('!debug')
install=fensterrahmen.install

_uuid="fensterleiste@fensterrahmen.stephanlefty.de"

build() {
    cd "$startdir"
    python -m build --wheel --no-isolation
}

package() {
    cd "$startdir"

    # ---------------------------------------------- Das Programm
    python -m installer --destdir="$pkgdir" dist/*.whl

    # DIE HINTERGRUNDBILDER NICHT ZWEIMAL. Sie gehoeren zum
    # Python-Paket, damit sie auch bei einer Installation aus dem
    # Quellverzeichnis da sind - im Paket liegen sie ohnehin unter
    # /usr/share/backgrounds, wo wallpaperordner() zuerst nachsieht.
    rm -rf "$pkgdir"/usr/lib/python*/site-packages/fensterrahmen/wallpaper

    # Der Starter von pip nennt den Python-Pfad des BAUENDEN
    # Rechners in seiner ersten Zeile. Auf Arch ist das derselbe,
    # aber verlassen will ich mich darauf nicht.
    install -d "$pkgdir/usr/bin"
    printf '#!/bin/sh\nexec python -m fensterrahmen "$@"\n' \
        > "$pkgdir/usr/bin/fensterrahmen"
    chmod 755 "$pkgdir/usr/bin/fensterrahmen"

    # -------------------------------------------- Die Erweiterung
    install -d "$pkgdir/usr/share/gnome-shell/extensions/$_uuid"
    cp -r "erweiterung/$_uuid/." \
        "$pkgdir/usr/share/gnome-shell/extensions/$_uuid/"

    # Uebersetzte Schemata gehoeren nicht ins Paket - sie entstehen
    # im .install. Eine mitgelieferte waere die des bauenden
    # Rechners.
    rm -f "$pkgdir/usr/share/gnome-shell/extensions/$_uuid/schemas/gschemas.compiled"

    install -Dm644 erweiterung/nautilus/fensterrahmen-ordnerfarbe.py \
        "$pkgdir/usr/share/nautilus-python/extensions/fensterrahmen-ordnerfarbe.py"

    # ------------------------------------------ Bilder und Katalog
    install -d "$pkgdir/usr/share/backgrounds/fensterrahmen"
    install -m644 fensterrahmen/wallpaper/*.jpg \
        "$pkgdir/usr/share/backgrounds/fensterrahmen/"

    install -Dm644 appstream/de.stephanlefty.FENSTERRahmen.metainfo.xml \
        "$pkgdir/usr/share/metainfo/de.stephanlefty.FENSTERRahmen.metainfo.xml"
    install -Dm644 appstream/de.stephanlefty.FENSTERRahmen.desktop \
        "$pkgdir/usr/share/applications/de.stephanlefty.FENSTERRahmen.desktop"
    install -Dm644 assets/icon-256.png \
        "$pkgdir/usr/share/icons/hicolor/256x256/apps/de.stephanlefty.FENSTERRahmen.png"

    install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
}
