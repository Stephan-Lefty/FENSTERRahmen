"""Tests für die Hintergrundbilder in GNOMEs Auswahl.

Der wichtigste Test hier ist
test_halbes_paar_wird_weggelassen. Ein Eintrag mit nur einer der
beiden Fassungen sieht in der Auswahl vollständig aus – und lässt
den Schreibtisch leer, sobald jemand den Stil wechselt.
"""

from __future__ import annotations

from fensterrahmen.hintergruende import (
    BILDER,
    DUNKEL,
    HELL,
    beschreibung_text,
    entferne,
    trage_ein,
    wallpaperordner,
)


def _lege_bilder_an(ordner, motive):
    ordner.mkdir(parents=True, exist_ok=True)
    for stamm in motive:
        for endung in (HELL, DUNKEL):
            (ordner / f"{stamm}{endung}").write_bytes(b"\x89PNG\r\n")


def test_jedes_motiv_wird_ein_eintrag(tmp_path):
    _lege_bilder_an(tmp_path, [s for s, _ in BILDER])
    text = beschreibung_text(tmp_path)
    assert text.count("<wallpaper ") == len(BILDER)


def test_hell_und_dunkel_sind_verschiedene_dateien(tmp_path):
    """Sonst wäre die Möglichkeit da und würde nicht benutzt.

    GNOME führt picture-uri und picture-uri-dark getrennt. Vorher
    stand in beiden Feldern dasselbe Bild – kein Fehler, aber eine
    verschenkte Hälfte.
    """
    _lege_bilder_an(tmp_path, ["blaue-wellenlandschaft"])
    text = beschreibung_text(tmp_path)

    import re
    hell = re.search(r"<filename>([^<]+)</filename>", text).group(1)
    dunkel = re.search(r"<filename-dark>([^<]+)</filename-dark>", text).group(1)

    assert hell != dunkel
    assert hell.endswith(HELL)
    assert dunkel.endswith(DUNKEL)


def test_halbes_paar_wird_weggelassen(tmp_path):
    """Lieber kein Eintrag als ein halber.

    Mit nur einer Fassung zeigte die Vorschau ein Bild – und beim
    Umschalten auf den anderen Stil bliebe der Schreibtisch leer.
    """
    tmp_path.mkdir(parents=True, exist_ok=True)
    stamm = BILDER[0][0]
    (tmp_path / f"{stamm}{HELL}").write_bytes(b"\x89PNG\r\n")
    # die dunkle Fassung fehlt

    text = beschreibung_text(tmp_path)
    assert "<wallpaper " not in text
    # Die Datei bleibt trotzdem gültiges XML.
    assert text.startswith("<?xml")
    assert "</wallpapers>" in text


def test_ohne_bilder_bleibt_die_liste_leer_aber_gueltig(tmp_path):
    text = beschreibung_text(tmp_path)
    assert "<wallpapers>" in text and "</wallpapers>" in text
    assert "<wallpaper " not in text


def test_drei_motive_mit_und_ohne_zeichen():
    """Sechs Einträge: drei Motive, jeweils mit und ohne Zeichen."""
    staemme = [s for s, _ in BILDER]
    ohne = [s for s in staemme if "-mit-icon" not in s]
    mit = [s for s in staemme if "-mit-icon" in s]

    assert len(ohne) == 3, ohne
    assert len(mit) == 3, mit
    # Zu jedem Motiv ohne Zeichen gibt es eines mit.
    assert {f"{s}-mit-icon" for s in ohne} == set(mit)


def test_namen_sind_unterscheidbar():
    """In der Auswahl steht nur der Name - er muss das Motiv nennen."""
    namen = [n for _, n in BILDER]
    assert len(set(namen)) == len(namen)
    for name in namen:
        assert len(name) <= 40, name


def test_die_bilder_liegen_wirklich_im_paket():
    """Ein Pfad auf eine fehlende Datei ergäbe leere Kacheln.

    Geprüft wird gegen den echten Paketordner, nicht gegen eine
    Attrappe: Dass BILDER und die ausgelieferten Dateien
    zusammenpassen, merkt man sonst erst in der Auswahl.
    """
    ordner = wallpaperordner()
    if not ordner.is_dir():
        import pytest
        pytest.skip("Wallpaper noch nicht ins Paket kopiert")

    fehlend = [
        f"{stamm}{endung}"
        for stamm, _ in BILDER
        for endung in (HELL, DUNKEL)
        if not (ordner / f"{stamm}{endung}").is_file()
    ]
    assert not fehlend, f"Im Paket fehlen: {fehlend}"


def test_eintragen_und_entfernen(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    bilder = tmp_path / "quelle"
    _lege_bilder_an(bilder, [BILDER[0][0]])

    pfad = trage_ein(bilder)
    assert pfad.is_file()
    assert entferne() is True
    assert entferne() is False


def test_bilder_werden_dort_gesucht_wo_sie_liegen(tmp_path, monkeypatch):
    """Nach einer Datei, nicht nach dem Ordner.

    Ein leerer Ordner an erster Stelle – etwa der Rest einer
    entfernten Installation – hätte sonst gewonnen, und die Auswahl
    zeigte sechs leere Kacheln.
    """
    from fensterrahmen import hintergruende

    leer = tmp_path / "leer"
    voll = tmp_path / "voll"
    leer.mkdir()
    voll.mkdir()
    probe = hintergruende.BILDER[0][0] + hintergruende.HELL
    (voll / probe).write_bytes(b"png")

    monkeypatch.setattr(hintergruende, "ORTE", (str(leer), str(voll)))
    assert hintergruende.wallpaperordner() == voll


def test_ohne_installation_bleibt_das_paket(tmp_path, monkeypatch):
    """Wer aus dem Quellverzeichnis startet, soll sie trotzdem sehen."""
    from fensterrahmen import hintergruende

    monkeypatch.setattr(hintergruende, "ORTE", (str(tmp_path / "gibtsnicht"),))
    assert hintergruende.wallpaperordner().name == "wallpaper"
