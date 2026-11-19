"""Tests für das Einfärben der Ordnersymbole.

Der wichtigste Test hier ist test_graue_konturen_bleiben_grau. Darauf
beruht die ganze Mechanik: Statt eine Liste zu pflegen, welcher
Farbwert zur Ordnerfläche gehört und welcher zum Rand, wird der
Farbton gedreht - und Grau hat keinen Farbton, der sich drehen ließe.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from fensterwechsel.ordnerfarben import (
    LEITFARBE,
    SAETTIGUNGSGRENZE,
    einzelsymbol_befehl,
    entferne_satz,
    erzeuge_satz,
    faerbe_svg,
    index_theme,
    satzpfad,
)

#: Adwaitas fünf Ordnertöne und zwei seiner Grautöne. Nicht
#: ausgedacht - am 19.11.2026 aus folder.svg der Debian-VM gezählt.
ORDNERTOENE = ("#62a0ea", "#438de6", "#c0d5ea", "#afd4ff", "#a4caee")
GRAUTOENE = ("#2e3436", "#9a9996")


def test_graue_konturen_bleiben_grau():
    """Die Voraussetzung für den ganzen Ansatz.

    Gedreht wird der Farbton, nicht ersetzt wird die Farbe. Grau hat
    keinen Farbton - also bleibt es, was es ist. Ohne diese
    Eigenschaft müsste eine Liste gepflegt werden, welcher Wert zur
    Ordnerfläche gehört und welcher zum Rand.
    """
    svg = " ".join(GRAUTOENE)
    assert faerbe_svg(svg, "#2ec27e") == svg


def test_bunte_toene_wechseln_die_farbe():
    for ton in ORDNERTOENE:
        assert faerbe_svg(ton, "#2ec27e") != ton


def test_hell_und_dunkel_bleiben_erhalten():
    """Sonst wird aus dem Ordner ein flacher Klecks.

    Adwaitas Ordner besteht aus fünf Tönen - Fläche, Lasche, Kante,
    zwei Glanzlichter. Wer alle durch EINE Farbe ersetzt, verliert
    die Plastik. Geprüft wird deshalb die Reihenfolge der
    Helligkeiten, nicht ihr genauer Wert.
    """
    def helligkeit(hexwert: str) -> float:
        t = hexwert.lstrip("#")
        r, g, b = (int(t[i:i + 2], 16) for i in (0, 2, 4))
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    vorher = [helligkeit(t) for t in ORDNERTOENE]
    nachher = [helligkeit(faerbe_svg(t, "#9141ac")) for t in ORDNERTOENE]

    reihenfolge = sorted(range(len(vorher)), key=lambda i: vorher[i])
    neue = sorted(range(len(nachher)), key=lambda i: nachher[i])
    assert reihenfolge == neue, "Die Abstufung ist durcheinander"


def test_ungueltige_farbe_laesst_alles_wie_es_war():
    """Lieber keine Farbe als eine zufällige.

    Ein unvollständiger Farbwert ergäbe beim Umrechnen eine Farbe
    aus uninitialisiertem Speicher - also einen Ton, der aussieht
    wie eine Entscheidung.
    """
    svg = "#62a0ea #438de6"
    assert faerbe_svg(svg, "#xyz") == svg
    assert faerbe_svg(svg, "") == svg


def test_satz_erbt_von_adwaita():
    """Ohne Inherits wäre das System nach dem Umstellen symbollos.

    Der Satz enthält nur die Ordner. Alles andere - und das ist
    alles - holt GNOME von Adwaita.
    """
    text = index_theme()
    assert "Inherits=Adwaita" in text
    # Ohne Directories-Eintrag übergeht GTK den Satz, auch wenn die
    # Dateien da sind.
    assert "Directories=" in text
    assert "[scalable/places]" in text


def test_erzeugen_nimmt_was_die_leitfarbe_traegt(tmp_path, monkeypatch):
    """Erkannt wird am Inhalt, nicht am Dateinamen.

    Der erste Entwurf nahm "folder*.svg" - das klang richtig und
    ließ vier Symbole blau zurück, darunter ausgerechnet den
    Schreibtisch und den persönlichen Ordner (user-desktop.svg,
    user-home.svg). Beide sind Ordner und heißen nicht so.
    """
    quelle = tmp_path / "adwaita"
    quelle.mkdir()
    (quelle / "folder.svg").write_text(f"<svg fill='#{LEITFARBE}'/>")
    (quelle / "user-home.svg").write_text(f"<svg fill='#{LEITFARBE}'/>")
    (quelle / "user-trash.svg").write_text("<svg fill='#2ec27e'/>")

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "daten"))
    pfad, anzahl = erzeuge_satz("#e66100", quelle=quelle)

    assert anzahl == 2, "Der Papierkorb ist kein Ordner"
    namen = {p.name for p in (pfad / "scalable" / "places").iterdir()}
    assert namen == {"folder.svg", "user-home.svg"}


def test_ohne_vorlagen_wird_nichts_erzeugt(tmp_path, monkeypatch):
    """Lieber keine Farbe als ein leerer Symbolsatz.

    Ein Satz ohne Dateien, auf den icon-theme zeigt, ließe alle
    Ordner verschwinden - und zwar systemweit.
    """
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "daten"))
    _, anzahl = erzeuge_satz("#2ec27e", quelle=tmp_path / "gibt-es-nicht")
    assert anzahl == 0


def test_entfernen_raeumt_vollstaendig_auf(tmp_path, monkeypatch):
    quelle = tmp_path / "adwaita"
    quelle.mkdir()
    (quelle / "folder.svg").write_text(f"<svg fill='#{LEITFARBE}'/>")

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "daten"))
    erzeuge_satz("#2ec27e", quelle=quelle)
    assert satzpfad().is_dir()

    assert entferne_satz() is True
    assert not satzpfad().exists()
    # Ein zweites Mal ist kein Fehler, nur nichts zu tun.
    assert entferne_satz() is False


def test_einzelner_ordner_bekommt_eine_eigenschaft(tmp_path):
    """Keine Einstellung, sondern eine Eigenschaft des Ordners.

    Sie wandert mit ihm mit und bleibt, wenn FENSTERWechsel
    verschwindet - deshalb gio und nicht gsettings.
    """
    befehl = einzelsymbol_befehl(tmp_path, tmp_path / "x.svg")
    assert befehl[0] == "gio"
    assert "metadata::custom-icon" in befehl
    assert befehl[-1].startswith("file://")


def test_saettigungsgrenze_liegt_zwischen_den_beiden_gruppen():
    """Die Zahl steht nicht zufällig da.

    Adwaitas hellster Ordnerton hat 0,36 Sättigung, der graueste
    Rand 0,02. Läge die Grenze außerhalb, würde entweder ein Rand
    mitgefärbt oder ein Glanzlicht nicht.
    """
    import colorsys

    def saettigung(hexwert: str) -> float:
        t = hexwert.lstrip("#")
        r, g, b = (int(t[i:i + 2], 16) / 255 for i in (0, 2, 4))
        return colorsys.rgb_to_hls(r, g, b)[2]

    assert max(saettigung(t) for t in GRAUTOENE) < SAETTIGUNGSGRENZE
    assert min(saettigung(t) for t in ORDNERTOENE) > SAETTIGUNGSGRENZE
