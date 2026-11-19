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
braucht Rechte, die FENSTERWechsel nicht hat und nicht haben soll.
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
#: Die Namen stehen bewusst ohne Marken da: In einer Liste neben
#: "Fold" und "Pills" waere ein fremder Produktname eine
#: Produktbezeichnung, und genau darauf kommt es rechtlich an.
BILDER = (
    ("hintergrund-vertraut.png", "FENSTERWechsel – Vertraut"),
    ("hintergrund-gnome.png", "FENSTERWechsel – GNOME"),
)

#: Name der Beschreibungsdatei. Mit Praefix, damit sie sich von
#: Debians eigenen unterscheidet und beim Aufraeumen auffindbar ist.
DATEINAME = "de.stephanlefty.FENSTERWechsel.xml"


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

    picture-uri und picture-uri-dark fuehrt GNOME 48 getrennt;
    hier steht fuer beide dasselbe Bild. Ein eigenes Dunkelbild
    haetten wir nicht, und ein fehlendes filename-dark laesst den
    Eintrag im dunklen Stil leer.
    """
    zeilen = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<!DOCTYPE wallpapers SYSTEM "gnome-wp-list.dtd">',
        "<wallpapers>",
    ]
    for datei, name in BILDER:
        pfad = escape(str(bildordner / datei))
        zeilen += [
            '  <wallpaper deleted="false">',
            f"    <name>{escape(name)}</name>",
            f"    <filename>{pfad}</filename>",
            f"    <filename-dark>{pfad}</filename-dark>",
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
