"""Tests für das Einfärben der Ordnersymbole.

Der wichtigste Test hier ist test_graue_konturen_bleiben_grau. Darauf
beruht die ganze Mechanik: Statt eine Liste zu pflegen, welcher
Farbwert zur Ordnerfläche gehört und welcher zum Rand, wird der
Farbton gedreht - und Grau hat keinen Farbton, der sich drehen ließe.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from fensterrahmen.ordnerfarben import (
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


def test_satz_erbt_vom_grundsatz():
    """Ohne Inherits wäre das System nach dem Umstellen symbollos.

    Der Satz enthält nur die Ordner. Alles andere - und das ist
    alles - holt GTK vom Grundsatz.
    """
    text = index_theme("Adwaita", ["scalable/places"])
    assert "Inherits=Adwaita" in text
    # Ohne Directories-Eintrag übergeht GTK den Satz, auch wenn die
    # Dateien da sind.
    assert "Directories=scalable/places" in text
    assert "[scalable/places]" in text


def test_satz_erbt_vom_gewaehlten_nicht_immer_von_adwaita():
    """Der Grund, warum index_theme jetzt ein Argument braucht.

    Vorher stand Adwaita fest drin. Wer Papirus gewählt hatte und
    eine Ordnerfarbe, bekam Papirus-Symbole mit Adwaita-Ordnern -
    oder die Farbe verschwand, je nachdem was zuletzt gesetzt
    wurde. Beides ohne Fehlermeldung.
    """
    text = index_theme("Papirus", ["64x64/places", "16x16/places"])
    assert "Inherits=Papirus,hicolor" in text
    assert "Adwaita" not in text
    # Jede Größe braucht ihren eigenen Abschnitt, mit der Größe aus
    # dem Pfadnamen - sonst liefert GTK das falsche Symbol.
    assert "[64x64/places]" in text
    assert "Size=64" in text
    assert "Size=16" in text


def test_satz_merkt_sich_grundsatz_und_farbe(tmp_path, monkeypatch):
    """Sonst wäre beides nach dem Einschalten vergessen.

    Ist der Satz eingestellt, zeigt ``icon-theme`` auf ihn selbst.
    Welcher Satz darunter liegt, steht dann nirgends sonst - und
    der nächste Wechsel fiele still auf Adwaita zurück.
    """
    from fensterrahmen.ordnerfarben import satz_zustand, satzpfad

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    assert satz_zustand() is None

    satzpfad().mkdir(parents=True)
    (satzpfad() / "index.theme").write_text(
        index_theme("Papirus", ["64x64/places"], "#e66100"), encoding="utf-8"
    )
    assert satz_zustand() == ("Papirus", "#e66100")


def test_zustand_aus_altem_satz_ohne_x_zeilen(tmp_path, monkeypatch):
    """Ein Satz aus 0.2.0 kennt die X-Zeilen noch nicht.

    Inherits nennt denselben Namen. Den zu lesen ist besser, als
    den Benutzer stillschweigend auf Adwaita zurückzusetzen.
    """
    from fensterrahmen.ordnerfarben import satz_zustand, satzpfad

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    satzpfad().mkdir(parents=True)
    (satzpfad() / "index.theme").write_text(
        "[Icon Theme]\nName=FENSTERRahmen Ordner\n"
        "Inherits=Adwaita,hicolor\nDirectories=scalable/places\n",
        encoding="utf-8",
    )
    assert satz_zustand() == ("Adwaita", "")


def test_leitfarbe_wird_gelernt(tmp_path):
    """Nicht eingetragen, sondern aus folder.svg gelesen.

    Als Liste von Konstanten wäre sie bei jedem neuen Satz
    nachzutragen - und bis dahin färbt FENSTERRahmen nichts und
    sagt nicht, warum.
    """
    from fensterrahmen.ordnerfarben import leitfarbe_von

    satz = tmp_path / "Eigenbau"
    platz = satz / "48x48" / "places"
    platz.mkdir(parents=True)
    # Weiß und Grau hat jeder Satz; der Ordnerton ist das, was
    # heraussticht.
    (platz / "folder.svg").write_text(
        '<svg fill="#ffffff" stroke="#9a9996"><path fill="#3daee9"/></svg>'
    )
    assert leitfarbe_von(satz) == "3daee9"


def test_leitfarbe_ohne_ordnersymbol_ist_none(tmp_path):
    """Ein Satz ohne färbbaren Ordner wird nicht angefasst.

    Lieber keine Farbe als ein halber Satz: HighContrast hat
    Ordner, aber keinen bunten - dort gibt es nichts zu drehen.
    """
    from fensterrahmen.ordnerfarben import leitfarbe_von

    satz = tmp_path / "Grau"
    platz = satz / "places" / "32"
    platz.mkdir(parents=True)
    (platz / "folder.svg").write_text('<svg fill="#ffffff" stroke="#000000"/>')
    assert leitfarbe_von(satz) is None


def test_symbolische_symbole_bleiben_unberuehrt(tmp_path):
    """Sie folgen der Schriftfarbe - das darf nicht festgenagelt werden.

    Ein eingefärbtes symbolisches Symbol wäre in einem der beiden
    Stile schlecht zu sehen. Papirus hat davon allein 1400 Stück.
    """
    from fensterrahmen.ordnerfarben import ordnerquellen

    satz = tmp_path / "Satz"
    (satz / "16x16" / "places").mkdir(parents=True)
    (satz / "16x16" / "places" / "folder.svg").write_text("<svg/>")
    (satz / "16x16" / "symbolic" / "places").mkdir(parents=True)
    (satz / "16x16" / "symbolic" / "places" / "folder-symbolic.svg").write_text("<svg/>")

    pfade = [str(d) for d, _ in ordnerquellen(satz)]
    assert any("16x16/places/folder.svg" in p for p in pfade)
    assert not any("symbolic" in p for p in pfade)


def test_beide_ablagestrukturen(tmp_path):
    """Größe zuerst oder Kontext zuerst - beide sind verbreitet.

        Adwaita/Papirus   64x64/places/folder.svg
        Breeze            places/64/folder.svg

    Breeze fiel beim ersten Entwurf durch, weil dort die
    Größenordner eine Ebene TIEFER liegen.
    """
    from fensterrahmen.ordnerfarben import ordnerquellen

    satz = tmp_path / "Gemischt"
    (satz / "64x64" / "places").mkdir(parents=True)
    (satz / "64x64" / "places" / "a.svg").write_text("<svg/>")
    (satz / "places" / "32").mkdir(parents=True)
    (satz / "places" / "32" / "b.svg").write_text("<svg/>")

    unterpfade = {u for _, u in ordnerquellen(satz)}
    assert unterpfade == {"64x64/places", "places/32"}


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

    Sie wandert mit ihm mit und bleibt, wenn FENSTERRahmen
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


def test_wechsel_laesst_keine_altlasten(tmp_path, monkeypatch):
    """Nach Papirus -> Adwaita lagen 5503 SVGs in 18 MB herum.

    Benutzt wurden davon 14. Sichtbar war nichts davon - nur ein
    Satz, der mit jedem Wechsel wächst, weil in den bestehenden
    hineingeschrieben wurde statt ihn zu ersetzen.
    """
    from fensterrahmen.ordnerfarben import erzeuge_satz, satzpfad

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))

    gross = tmp_path / "icons" / "Gross"
    (gross / "64x64" / "places").mkdir(parents=True)
    (gross / "index.theme").write_text("[Icon Theme]\n")
    for name in ("folder", "folder-zwei", "folder-drei"):
        (gross / "64x64" / "places" / f"{name}.svg").write_text(
            '<svg><path fill="#3daee9"/></svg>'
        )

    klein = tmp_path / "icons" / "Klein"
    (klein / "scalable" / "places").mkdir(parents=True)
    (klein / "index.theme").write_text("[Icon Theme]\n")
    (klein / "scalable" / "places" / "folder.svg").write_text(
        '<svg><path fill="#3daee9"/></svg>'
    )

    _, viele = erzeuge_satz("#e66100", grundsatz="Gross")
    assert viele == 3

    _, wenige = erzeuge_satz("#e66100", grundsatz="Klein")
    assert wenige == 1

    # Der alte Grundsatz darf nichts hinterlassen haben.
    assert not (satzpfad() / "64x64").exists()
    assert len(list(satzpfad().rglob("*.svg"))) == 1
    # Und die Baustelle muss weg sein, nicht nur unbenutzt.
    assert not satzpfad().with_name(satzpfad().name + ".neu").exists()


def test_misslungener_satz_laesst_den_alten_stehen(tmp_path, monkeypatch):
    """Sonst stünde man bei einem Abbruch ohne Ordnersymbole da.

    Und das heißt nicht »Standardsymbole«, sondern gar keine - der
    Satz ist eingestellt, nur leer.
    """
    from fensterrahmen.ordnerfarben import erzeuge_satz, satzpfad

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))

    gut = tmp_path / "icons" / "Gut"
    (gut / "scalable" / "places").mkdir(parents=True)
    (gut / "index.theme").write_text("[Icon Theme]\n")
    (gut / "scalable" / "places" / "folder.svg").write_text(
        '<svg><path fill="#3daee9"/></svg>'
    )
    _, anzahl = erzeuge_satz("#e66100", grundsatz="Gut")
    assert anzahl == 1

    # Ein Satz ohne färbbaren Ordner: grau, nichts zu drehen.
    grau = tmp_path / "icons" / "Grau"
    (grau / "scalable" / "places").mkdir(parents=True)
    (grau / "index.theme").write_text("[Icon Theme]\n")
    (grau / "scalable" / "places" / "folder.svg").write_text(
        '<svg><path fill="#ffffff"/></svg>'
    )

    _, nichts = erzeuge_satz("#e66100", grundsatz="Grau")
    assert nichts == 0
    # Der gute Satz steht noch.
    assert (satzpfad() / "scalable" / "places" / "folder.svg").is_file()


def test_die_farbliste_steht_zweimal_und_muss_gleich_sein():
    """Dateimanager und Schreibtisch bieten dieselben Farben an.

    Die Liste steht in zwei Dateien – einmal Python (die
    Nautilus-Erweiterung), einmal GJS (das Kontextmenü auf dem
    Schreibtisch). Ein gemeinsamer Ort ginge nur über eine dritte
    Datei, die beide lesen, und das wäre für acht Paare mehr
    Umstand als Nutzen.

    Zwei Orte für dieselbe Sache sind aber zwei Orte, die
    auseinanderlaufen können. Also wird es gemessen statt gehofft:
    Wer eine Farbe hinzufügt und die andere Datei vergisst, bekommt
    hier einen roten Test statt einen Schreibtisch, der etwas
    anderes anbietet als der Dateimanager.
    """
    import re
    from pathlib import Path

    wurzel = Path(__file__).resolve().parent.parent

    python_datei = wurzel / "erweiterung" / "nautilus" / "fensterrahmen-ordnerfarbe.py"
    js_datei = (wurzel / "erweiterung"
                / "fensterleiste@fensterrahmen.stephanlefty.de"
                / "schreibtischrechnung.js")

    # ("Blau", "#3584e4") in Python, ['Blau', '#3584e4'] in GJS.
    aus_python = re.findall(
        r"""\(\s*["']([^"']+)["']\s*,\s*["'](#[0-9a-fA-F]{6})["']\s*\)""",
        python_datei.read_text(encoding="utf-8"),
    )
    aus_js = re.findall(
        r"""\[\s*['"]([^'"]+)['"]\s*,\s*['"](#[0-9a-fA-F]{6})['"]\s*\]""",
        js_datei.read_text(encoding="utf-8"),
    )

    # Acht Farben - findet der Ausdruck weniger, stimmt nicht die
    # Liste, sondern der Test.
    assert len(aus_python) == 8, f"Dateimanager: {len(aus_python)} statt 8"
    assert len(aus_js) == 8, f"Schreibtisch: {len(aus_js)} statt 8"
    assert aus_python == aus_js, (
        "Die Farblisten laufen auseinander.\n"
        f"  Dateimanager: {aus_python}\n"
        f"  Schreibtisch: {aus_js}"
    )
