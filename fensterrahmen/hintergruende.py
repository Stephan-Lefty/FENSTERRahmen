"""Die mitgelieferten Hintergrundbilder in GNOMEs Auswahl eintragen.

Gewuenscht von Stephan am 19.11.2026: "Unsere Wallpaper muessen wir
zu den GNOME/Debian-Wallpapers dazupacken, damit die am selben Ort
sind."

WARUM DAS MEHR IST ALS EINE KOPIE

Die Bilder in einen Ordner zu legen genuegt nicht. GNOMEs
Hintergrund-Auswahl liest keine Ordner, sondern eine Liste: Fuer
jedes Bild gibt es eine XML-Datei unter
``gnome-background-properties``, die Namen, Pfad und Darstellungsart
nennt. Ohne sie ist das Bild da und taucht nirgends auf - wieder
eine Einstellung, die gemacht aussieht und nichts bewirkt.

OHNE ROOT

Debian legt seine eigenen nach ``/usr/share``. Dorthin zu schreiben
braucht Rechte, die FENSTERRahmen nicht hat und nicht haben soll.
Der gleichwertige Ort im Heimatverzeichnis ist
``~/.local/share/gnome-background-properties`` - GNOME sucht in
allen Verzeichnissen aus XDG_DATA_DIRS, und das eigene steht dort
an erster Stelle. Das Ergebnis sieht in der Auswahl genauso aus.

DIE BILDER BLEIBEN IM PAKET

Kopiert wird nur die Beschreibung, nicht das Bild. Zwei Kopien
desselben Bildes waeren zwei Orte, an denen es veralten kann - und
nach einer Neuinstallation zeigte die alte Beschreibung auf die alte
Kopie.
"""

from __future__ import annotations

import os
from pathlib import Path
from xml.sax.saxutils import escape

#: Die Bilder und wie sie in der Auswahl heissen sollen.
#:
#: Je ein Paar aus heller und dunkler Fassung. GNOME fuehrt beide
#: getrennt (picture-uri und picture-uri-dark) und wechselt mit dem
#: Systemstil - wer den dunklen Stil einschaltet, bekommt das
#: dunkle Bild, ohne etwas umzustellen.
#:
#: Vorher stand in beiden Feldern dasselbe Bild. Das war kein
#: Fehler, aber eine verschenkte Haelfte: Die Moeglichkeit war da
#: und wurde nicht benutzt, weil es nur ein Bild gab.
#:
#: Die Namen stehen bewusst ohne Marken da: In einer Liste neben
#: "Fold" und "Pills" waere ein fremder Produktname eine
#: Produktbezeichnung, und genau darauf kommt es rechtlich an.
BILDER = (
    ("blaue-wellenlandschaft", "Blaue Wellenlandschaft"),
    ("leuchtende-wellen", "Leuchtende Wellen"),
    ("neon-wellen", "Neonwellen"),
    ("blaue-wellenlandschaft-mit-icon", "Blaue Wellenlandschaft mit Zeichen"),
    ("leuchtende-wellen-mit-icon", "Leuchtende Wellen mit Zeichen"),
    ("neon-wellen-mit-icon", "Neonwellen mit Zeichen"),
)

#: Wie die beiden Fassungen eines Motivs heissen.
#:
#: Die Endungen stammen aus Stephans Dateinamen und werden nicht
#: uebersetzt: Ein zweites Benennungsschema waere eine Zuordnung,
#: die beim naechsten Bild vergessen wird.
#:
#: JPEG UND NICHT PNG, SEIT DEM 05.12.2026. Die Vorlagen waren PNG
#: und zusammen 66 MB; als JPEG mit Qualitaet 92 sind es 9,6 MB.
#: Gemessen wurde der Unterschied, nicht geschaetzt: PSNR 45,5 bis
#: 49,7 dB gegenueber der Vorlage - jenseits von 40 dB sieht man
#: nichts mehr. Ein verlustfreies PNG waere hier die teurere
#: Ehrlichkeit: Es kostet das Fuenffache an Platz fuer einen
#: Unterschied, den der Bildschirm nicht zeigt.
#:
#: Wichtig war dabei 4:4:4 (ohne Unterabtastung der Farbe). Mit
#: JPEGs Voreinstellung wird die Farbe halbiert, und bei diesen
#: Motiven traegt gerade sie das Bild.
HELL = "-light-mode.jpg"
DUNKEL = "-dark-mode.jpg"

#: Name der Beschreibungsdatei. Mit Praefix, damit sie sich von
#: Debians eigenen unterscheidet und beim Aufraeumen auffindbar ist.
DATEINAME = "de.stephanlefty.FENSTERRahmen.xml"


#: Wo Hintergrundbilder hingehoeren, in der Reihenfolge der Suche.
#:
#: Gewuenscht von Stephan am 20.11.2026: "Unsere Wallpaper jetzt
#: auch sauber in den Ordner unterbringen, wo auch die Debian
#: Wallpaper sind."
#:
#: Debian legt seine nach ``/usr/share/backgrounds/gnome``. Der
#: gleichrangige Platz daneben ist ein eigener Unterordner - nicht
#: lose zwischen Debians Dateien, denn beim Entfernen muesste man
#: sie sonst einzeln wieder heraussuchen.
#:
#: ``~/.local/share/backgrounds`` ist derselbe Ort fuer einen
#: einzelnen Benutzer; dorthin legt auch der Dateimanager ab, was
#: man per "Als Hintergrund festlegen" auswaehlt.
#:
#: Das Paketverzeichnis steht zuletzt und ist der Notnagel: Wer
#: FENSTERRahmen aus dem Quellverzeichnis startet, soll die Bilder
#: trotzdem in der Auswahl finden.
ORTE = (
    "/usr/share/backgrounds/fensterrahmen",
    "~/.local/share/backgrounds/fensterrahmen",
)


def wallpaperordner() -> Path:
    """Wo die mitgelieferten Hintergrundbilder liegen.

    Gesucht wird nach EINER DATEI, nicht nach dem Ordner. Ein
    leerer Ordner an erster Stelle - etwa ein Rest einer
    entfernten Installation - haette sonst gewonnen, und die
    Auswahl zeigte sechs leere Kacheln.

    Die Beschreibung nennt GNOME einen DATEIPFAD, und der wird bei
    jedem Oeffnen der Auswahl gelesen. Deshalb muss hier stehen, wo
    die Bilder WIRKLICH liegen, nicht wo sie liegen sollten.
    """
    probe = BILDER[0][0] + HELL

    for ort in ORTE:
        ordner = Path(os.path.expanduser(ort))
        if (ordner / probe).is_file():
            return ordner

    return Path(__file__).parent / "wallpaper"


def eigenschaftsordner() -> Path:
    """Wo GNOME nach Hintergrund-Beschreibungen sucht."""
    basis = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return Path(basis) / "gnome-background-properties"


def beschreibung_pfad() -> Path:
    return eigenschaftsordner() / DATEINAME


def beschreibung_text(bildordner: Path) -> str:
    """Die XML, die GNOME liest.

    Das DOCTYPE steht so in Debians eigenen Dateien - GNOME prueft
    es nicht, aber eine Datei, die anders aussieht als ihre
    Nachbarn, laedt zu der Frage ein, ob sie richtig ist.

    picture-uri und picture-uri-dark fuehrt GNOME 48 getrennt, und
    jedes Motiv gibt es in beiden Fassungen. Wer den dunklen Stil
    einschaltet, bekommt das dunkle Bild - ohne etwas umzustellen
    und ohne einen zweiten Eintrag in der Auswahl.

    FEHLT EINE DER BEIDEN FASSUNGEN, wird der Eintrag ganz
    weggelassen. Ein halbes Paar waere schlimmer als keines: Die
    Vorschau zeigte ein Bild, und beim Wechsel des Stils bliebe der
    Schreibtisch leer.
    """
    zeilen = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<!DOCTYPE wallpapers SYSTEM "gnome-wp-list.dtd">',
        "<wallpapers>",
    ]
    for stamm, name in BILDER:
        hell = bildordner / f"{stamm}{HELL}"
        dunkel = bildordner / f"{stamm}{DUNKEL}"
        if not (hell.is_file() and dunkel.is_file()):
            continue
        zeilen += [
            '  <wallpaper deleted="false">',
            f"    <name>{escape(name)}</name>",
            f"    <filename>{escape(str(hell))}</filename>",
            f"    <filename-dark>{escape(str(dunkel))}</filename-dark>",
            "    <options>zoom</options>",
            "    <shade_type>solid</shade_type>",
            "    <pcolor>#1a4d8f</pcolor>",
            "    <scolor>#000000</scolor>",
            "  </wallpaper>",
        ]
    zeilen += ["</wallpapers>", ""]
    return "\n".join(zeilen)


def trage_ein(bildordner: Path) -> Path:
    """Schreibt die Beschreibung. Liefert den Pfad.

    Fehlt ein Bild, wird trotzdem geschrieben: Der Eintrag bleibt
    dann in der Auswahl leer, und das ist eine Auskunft. Die Datei
    wegzulassen waere keine.
    """
    ordner = eigenschaftsordner()
    ordner.mkdir(parents=True, exist_ok=True)

    ziel = ordner / DATEINAME
    ziel.write_text(beschreibung_text(bildordner), encoding="utf-8")
    return ziel


def entferne() -> bool:
    """Nimmt die Beschreibung wieder heraus. True, wenn es eine gab.

    Gehoert zu "zurueck": Wer GNOME zurueckholt, soll auch keine
    Eintraege von uns mehr in seiner Hintergrund-Auswahl finden.
    """
    pfad = beschreibung_pfad()
    if not pfad.exists():
        return False
    pfad.unlink()
    return True
