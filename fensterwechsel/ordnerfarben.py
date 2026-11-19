"""Ordnersymbole einfärben – alle oder einzelne.

Gewünscht von Stephan am 19.11.2026: "Entweder alle Ordner in eine
Farbe oder aber optional einzelne Ordner in einer anderen Farbe."

WARUM NICHT MIT EINEM EFFEKT WIE IN DER LEISTE

Die Programmsymbole in der Leiste faerben wir beim Zeichnen ein - das
geht, weil wir sie selbst zeichnen. Ordner zeichnet der Dateimanager,
und der gehoert uns nicht. Dorthin reicht kein Effekt.

Der Weg, den GNOME dafuer vorsieht, ist ein Symbolsatz. Das klingt
nach viel und ist wenig: Ein Satz, der nur die 26 Ordnerdateien
enthaelt und ansonsten von Adwaita erbt, ist ein Ordner mit SVGs und
einer index.theme. Alles andere bleibt, wie es war.

Und es ist dieselbe Bauart wie der Rest dieses Programms: Eingestellt
wird ueber org.gnome.desktop.interface icon-theme - eine Einstellung,
kein ersetztes Stylesheet. Sie ueberlebt ein Upgrade.

WIE DIE FARBE ERSETZT WIRD

Nicht Ton gegen Ton. Adwaitas Ordner besteht aus fuenf Blautoenen -
Hauptflaeche, Lasche, Kante, zwei Glanzlichter -, und wer alle durch
EINE Farbe ersetzt, bekommt einen flachen Klecks ohne Plastik.

Stattdessen wird der FARBTON gedreht und die Helligkeit gelassen:
Jeder Ton behaelt sein Hell und Dunkel und bekommt den Farbton der
Wunschfarbe. Der Verlauf bleibt, die Form bleibt, nur die Farbe
wandert.

Das erledigt auch die Konturen von selbst: Sie sind grau, haben also
keine Saettigung, und eine Drehung des Farbtons aendert an Grau
nichts. Ohne diese Eigenschaft muesste man eine Liste pflegen,
welcher Farbwert zur Ordnerflaeche gehoert und welcher zum Rand.
"""

from __future__ import annotations

import colorsys
import os
import re
from pathlib import Path

#: Woher die Vorlagen kommen. Adwaita ist auf jedem GNOME vorhanden -
#: es ist der Satz, von dem alle anderen erben.
ADWAITA = Path("/usr/share/icons/Adwaita/scalable/places")

#: Wie der erzeugte Satz heisst. Mit Praefix, damit er sich in der
#: Liste der Symbolsaetze zuordnen laesst und beim Aufraeumen
#: auffindbar ist.
SATZNAME = "FENSTERWechsel-Ordner"

#: Ab welcher Saettigung ein Farbwert als "bunt" gilt und gedreht
#: wird. Unterhalb davon ist er grau - Kontur, Schatten, Glanz auf
#: Weiss - und bleibt, wie er ist.
#:
#: 0,15 ist nicht geraten: Adwaitas hellster Ordnerton (#c0d5ea) hat
#: 0,36 Saettigung, der graueste Rand (#9a9996) hat 0,02. Die Grenze
#: liegt weit von beiden entfernt.
SAETTIGUNGSGRENZE = 0.15

#: Woran ein Ordnersymbol zu erkennen ist: an Adwaitas Ordnerblau.
#:
#: NICHT am Dateinamen. Der erste Entwurf nahm "folder*.svg" - das
#: klang richtig und liess vier Symbole blau zurueck, darunter
#: ausgerechnet den Schreibtisch und den persoenlichen Ordner
#: (user-desktop.svg, user-home.svg). Beide sind Ordner und heissen
#: nicht so (gesehen am Bildschirm, 19.11.2026).
#:
#: Nach dem Inhalt zu gehen trifft genau die vierzehn, die das Blau
#: tragen - und erfasst von selbst, was eine spaetere
#: Adwaita-Fassung hinzufuegt. Was das Blau nicht traegt, ist kein
#: Ordner: Der Papierkorb ist gruen, der Netzwerkrechner grau.
LEITFARBE = "62a0ea"

_FARBE = re.compile(r"#([0-9a-fA-F]{6})\b")


def symbolordner() -> Path:
    """Wo eigene Symbolsaetze liegen - im Heimatverzeichnis.

    Nicht /usr/share/icons: Dorthin zu schreiben braucht Rechte, die
    FENSTERWechsel nicht hat und nicht haben soll. GNOME sucht in
    beiden.
    """
    basis = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return Path(basis) / "icons"


def satzpfad() -> Path:
    return symbolordner() / SATZNAME


def _drehe(hexwert: str, ziel_h: float, ziel_s: float) -> str:
    """Einen Farbwert auf den Zielfarbton drehen.

    Helligkeit bleibt, Farbton kommt vom Ziel. Die Saettigung wird
    gemischt statt uebernommen: Eine kraeftige Wunschfarbe soll die
    blassen Glanzlichter nicht ebenso kraeftig machen, sonst
    verschwindet der Verlauf.
    """
    r = int(hexwert[0:2], 16) / 255
    g = int(hexwert[2:4], 16) / 255
    b = int(hexwert[4:6], 16) / 255

    _, lichtheit, saettigung = colorsys.rgb_to_hls(r, g, b)

    if saettigung < SAETTIGUNGSGRENZE:
        return f"#{hexwert}"

    # Das Verhaeltnis der Saettigungen bleibt erhalten: War ein Ton
    # halb so gesaettigt wie der kraeftigste, bleibt er es.
    neu_s = min(1.0, saettigung * (ziel_s / 0.75)) if ziel_s else saettigung

    nr, ng, nb = colorsys.hls_to_rgb(ziel_h, lichtheit, neu_s)
    return "#%02x%02x%02x" % (
        round(nr * 255), round(ng * 255), round(nb * 255)
    )


def faerbe_svg(inhalt: str, farbe: str) -> str:
    """Alle bunten Farbwerte eines SVG auf den Zielfarbton drehen."""
    ziel_h, ziel_s = _zerlege(farbe)
    if ziel_h is None:
        return inhalt
    return _FARBE.sub(
        lambda treffer: _drehe(treffer.group(1), ziel_h, ziel_s), inhalt
    )


def _zerlege(farbe: str) -> tuple[float | None, float]:
    """Aus "#rrggbb" den Farbton und die Saettigung."""
    text = farbe.lstrip("#")
    if len(text) != 6:
        return None, 0.0
    try:
        r = int(text[0:2], 16) / 255
        g = int(text[2:4], 16) / 255
        b = int(text[4:6], 16) / 255
    except ValueError:
        return None, 0.0
    h, _, s = colorsys.rgb_to_hls(r, g, b)
    return h, s


def index_theme() -> str:
    """Die Beschreibung des Satzes.

    Inherits=Adwaita ist der ganze Trick: Alles, was hier fehlt -
    also alles ausser den Ordnern -, holt sich GNOME von dort. Ohne
    die Zeile waere das System nach dem Umstellen symbollos.

    Die Groessenangaben muessen trotzdem drinstehen: Ein Satz ohne
    Directories-Eintrag wird von GTK uebergangen, auch wenn die
    Dateien da sind.
    """
    return (
        "[Icon Theme]\n"
        "Name=FENSTERWechsel Ordner\n"
        "Comment=Adwaita mit eingefärbten Ordnern\n"
        "Inherits=Adwaita,hicolor\n"
        "Directories=scalable/places\n"
        "\n"
        "[scalable/places]\n"
        "Size=128\n"
        "MinSize=8\n"
        "MaxSize=512\n"
        "Context=Places\n"
        "Type=Scalable\n"
    )


def erzeuge_satz(farbe: str, quelle: Path | None = None) -> tuple[Path, int]:
    """Den Symbolsatz schreiben. Liefert (Pfad, Anzahl Dateien).

    Fehlt Adwaita, wird nichts erzeugt und 0 gemeldet - lieber keine
    Farbe als ein leerer Symbolsatz, der alle Ordner verschwinden
    laesst.
    """
    herkunft = quelle or ADWAITA
    if not herkunft.is_dir():
        return satzpfad(), 0

    ziel = satzpfad() / "scalable" / "places"
    ziel.mkdir(parents=True, exist_ok=True)

    anzahl = 0
    for datei in sorted(herkunft.glob("*.svg")):
        inhalt = datei.read_text(encoding="utf-8")
        # Nach dem Inhalt, nicht nach dem Namen - siehe LEITFARBE.
        if LEITFARBE not in inhalt.lower():
            continue
        (ziel / datei.name).write_text(faerbe_svg(inhalt, farbe), encoding="utf-8")
        anzahl += 1

    if anzahl:
        (satzpfad() / "index.theme").write_text(index_theme(), encoding="utf-8")

    return satzpfad(), anzahl


def entferne_satz() -> bool:
    """Den Satz wieder loeschen. True, wenn es einen gab.

    Gehoert zu "zurueck": Wer GNOME zurueckholt, soll keinen
    Symbolsatz von uns mehr in seiner Liste finden.
    """
    pfad = satzpfad()
    if not pfad.is_dir():
        return False

    for datei in sorted(pfad.rglob("*"), reverse=True):
        if datei.is_file():
            datei.unlink()
        elif datei.is_dir():
            datei.rmdir()
    pfad.rmdir()
    return True


def faerbe_einzelnen_ordner(ordner: Path, farbe: str) -> Path | None:
    """Ein eigenes Symbol fuer EINEN Ordner. Liefert den Symbolpfad.

    Der zweite Teil von Stephans Wunsch: "optional einzelne Ordner in
    einer anderen Farbe".

    Das geht nicht ueber den Symbolsatz - der gilt fuer alle. Nautilus
    kennt dafuer metadata::custom-icon, eine Eigenschaft am Ordner
    selbst. Sie wird hier nur vorbereitet: Diese Funktion legt die
    eingefaerbte Datei an, das Setzen der Eigenschaft ist ein Befehl
    (siehe einzelsymbol_befehl).

    Die Datei kommt NICHT in den Ordner selbst. Sie waere dort
    sichtbar, wuerde mitkopiert und beim Verschieben zur Karteileiche.
    """
    vorlage = (ADWAITA / "folder.svg")
    if not vorlage.is_file():
        return None

    ziel_ordner = satzpfad() / "einzeln"
    ziel_ordner.mkdir(parents=True, exist_ok=True)

    # Der Dateiname aus Farbe und Ordnername: Zwei Ordner in
    # derselben Farbe teilen sich dann eine Datei, zwei Farben
    # kommen sich nicht in die Quere.
    sauber = re.sub(r"[^a-zA-Z0-9]+", "-", ordner.name).strip("-").lower()
    ziel = ziel_ordner / f"{sauber}-{farbe.lstrip('#')}.svg"

    ziel.write_text(
        faerbe_svg(vorlage.read_text(encoding="utf-8"), farbe),
        encoding="utf-8",
    )
    return ziel


def schreibtisch() -> Path | None:
    """Wo die Schreibtischsymbole liegen.

    Nicht "~/Desktop": Der Ordner heisst in jeder Sprache anders -
    auf diesem System "Schreibtisch", auf einem franzoesischen
    "Bureau". Der Name steht in ~/.config/user-dirs.dirs, und
    xdg-user-dir liest ihn.
    """
    import os
    import subprocess

    try:
        ergebnis = subprocess.run(
            ["xdg-user-dir", "DESKTOP"],
            capture_output=True, text=True, timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return None

    pfad = (ergebnis.stdout or "").strip()
    if not pfad or pfad == os.path.expanduser("~"):
        # Ohne eigenen Schreibtischordner zeigt xdg-user-dir auf das
        # Heimatverzeichnis. Dort alles mitzufaerben waere falsch.
        return None

    ort = Path(pfad)
    return ort if ort.is_dir() else None


def verknuepfungen_zu(ordner: Path) -> list[Path]:
    """Verknuepfungen auf dem Schreibtisch, die auf diesen Ordner zeigen.

    Gemeldet von Stephan am 19.11.2026: "Aber die Farbe wird nicht
    mitgenommen!" - und danach, nachdem die Nautilus-Erweiterung es
    konnte: "Bei mir ist der immer noch blau."

    Beides hatte denselben Grund an verschiedenen Stellen. Die
    Farbuebernahme stand in der Erweiterung fuer den Dateimanager,
    und die wird nur beim Start von Nautilus geladen. Wer sie
    aktualisiert und nicht neu startet, hat den alten Code - und wer
    einen Ordner ueber die Kommandozeile faerbt, hatte sie nie im
    Spiel.

    Deshalb steht es jetzt hier: Das Einfaerben ist der Ort, an dem
    die Farbe entsteht, also gehoert das Mitziehen auch dorthin.

    Geprueft wird, dass es WIRKLICH eine Verknuepfung auf genau
    diesen Ordner ist. Ein gleichnamiger echter Ordner auf dem
    Schreibtisch geht uns nichts an.
    """
    ort = schreibtisch()
    if ort is None:
        return []

    ziel = ordner.resolve()
    gefunden = []
    try:
        for eintrag in ort.iterdir():
            if eintrag.is_symlink() and eintrag.resolve() == ziel:
                gefunden.append(eintrag)
    except OSError:
        return []
    return gefunden


def symbol_von(ordner: Path, ausfuehren=None) -> str | None:
    """Welches eigene Symbol dieser Ordner traegt, falls eines.

    Ueber gio und nicht ueber Gio.File: Die Metadaten liegen beim
    Dateimanager-Dienst und nicht im Dateisystem - und das Werkzeug
    ist der Weg, der auch in der Kommandozeile funktioniert.
    """
    import subprocess

    lauf = ausfuehren or subprocess.run
    try:
        ergebnis = lauf(
            ["gio", "info", "-a", "metadata::custom-icon", str(ordner)],
            capture_output=True, text=True, timeout=10,
        )
    except (OSError, Exception):
        return None

    for zeile in (ergebnis.stdout or "").splitlines():
        if "metadata::custom-icon:" in zeile:
            wert = zeile.split(":", 1)[1].strip()
            # "metadata::custom-icon: file:///..." - der Doppelpunkt
            # in "file://" darf nicht mitgeteilt werden, deshalb
            # wird am ersten getrennt und der Rest gesucht.
            stelle = wert.find("file://")
            return wert[stelle:] if stelle >= 0 else None
    return None


def verknuepfe_mit_schreibtisch(ordner: Path) -> tuple[Path | None, bool]:
    """Eine Verknuepfung anlegen. Liefert (Pfad, Farbe mitgenommen).

    Gemeldet von Stephan am 19.11.2026: "Auf rot geändert, dann
    geschlossen, neu geöffnet, dann ist der Ordner rot. Dann
    Verknüpfung auf Schreibtisch - die ist aber wieder blau."

    Eine Verknuepfung ist eine eigene Datei mit eigenen
    Eigenschaften und erbt nichts von ihrem Ziel. Sie bekommt die
    Farbe also nur, wenn jemand sie ihr gibt - und das passiert
    hier, nicht in der Erweiterung fuer den Dateimanager. Die wird
    nur beim Start von Nautilus geladen und hat deshalb schon
    einmal den alten Code ausgefuehrt.

    EIN SYMBOLISCHER LINK UND KEINE KOPIE. Eine Kopie waere ein
    zweiter Ordner, der sofort auseinanderlaeuft - und wer ihn auf
    dem Schreibtisch loescht, haette seine Dateien geloescht.
    """
    import os
    import subprocess

    ort = schreibtisch()
    if ort is None or not ordner.is_dir():
        return None, False

    ziel = ort / ordner.name
    if ziel.exists() or ziel.is_symlink():
        # Da liegt schon etwas. Lieber nichts tun als fremde Daten
        # ueberschreiben.
        return None, False

    try:
        os.symlink(ordner.resolve(), ziel)
    except OSError:
        return None, False

    symbol = symbol_von(ordner)
    if not symbol:
        return ziel, False

    try:
        subprocess.run(
            ["gio", "set", str(ziel), "metadata::custom-icon", symbol],
            capture_output=True, text=True, timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return ziel, False
    return ziel, True


def einzelsymbol_befehl(ordner: Path, symbol: Path) -> list[str]:
    """Der Befehl, der einem Ordner sein Symbol gibt.

    gio und nicht gsettings: Das ist keine Einstellung, sondern eine
    Eigenschaft dieses einen Ordners. Sie wandert mit ihm und bleibt,
    wenn FENSTERWechsel verschwindet.
    """
    return [
        "gio", "set", str(ordner),
        "metadata::custom-icon", symbol.as_uri(),
    ]
