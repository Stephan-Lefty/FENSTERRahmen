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


# ------------------------------- Die Bilder selbst, nicht der Katalog


def _jpeg_masse(pfad):
    """Breite und Höhe einer JPEG-Datei, ohne Bibliothek.

    Pillow ist nicht installiert und ImageMagick nicht überall. Der
    JPEG-Kopf ist aber eine Kette aus Segmenten, und eines davon –
    der Start of Frame – trägt die Maße an fester Stelle. Das sind
    zwanzig Zeilen, und sie laufen auf jedem Läufer.

    Gibt (Breite, Höhe) zurück oder None, wenn es kein JPEG ist.
    """
    rohdaten = pfad.read_bytes()
    if rohdaten[:2] != b"\xff\xd8":
        return None

    i = 2
    while i < len(rohdaten) - 9:
        if rohdaten[i] != 0xFF:
            i += 1
            continue
        marke = rohdaten[i + 1]
        # SOF0 bis SOF15, ohne DHT (C4), DNL (C8) und DAC (CC).
        if 0xC0 <= marke <= 0xCF and marke not in (0xC4, 0xC8, 0xCC):
            hoehe = int.from_bytes(rohdaten[i + 5 : i + 7], "big")
            breite = int.from_bytes(rohdaten[i + 7 : i + 9], "big")
            return breite, hoehe
        laenge = int.from_bytes(rohdaten[i + 2 : i + 4], "big")
        i += 2 + laenge

    return None


def test_jedes_mitgelieferte_bild_ist_genau_4k():
    """Gefordert von Stephan am 05.12.2026: „für 4k optimiert".

    Die Vorlagen waren 3840x2161 – ein Pixel zu hoch. Das sieht nach
    nichts aus und ist doch der Unterschied zwischen „passt" und
    „wird skaliert": GNOME rechnet ein Bild, das nicht aufgeht, auf
    die Bildschirmgröße um, und das kostet genau die Schärfe, für die
    man 4K-Bilder mitliefert.

    Warum als Test und nicht als einmalige Umwandlung: Das nächste
    Bild kommt als Datei von außen, in der Größe, die der Zufall
    bestimmt. Ein zu kleines fällt am Bildschirm kaum auf – es ist
    nur ein bisschen weicher – und genau deshalb braucht es eine
    Stelle, die es ablehnt.
    """
    from pathlib import Path

    from fensterrahmen.hintergruende import BILDER, DUNKEL, HELL

    ordner = Path(__file__).resolve().parent.parent / "fensterrahmen" / "wallpaper"
    assert ordner.is_dir(), f"{ordner} fehlt"

    geprueft = 0
    for stamm, _ in BILDER:
        for endung in (HELL, DUNKEL):
            datei = ordner / f"{stamm}{endung}"
            assert datei.is_file(), f"{datei.name} fehlt"

            masse = _jpeg_masse(datei)
            assert masse is not None, f"{datei.name} ist kein JPEG"
            assert masse == (3840, 2160), f"{datei.name} ist {masse[0]}x{masse[1]}"
            geprueft += 1

    assert geprueft == 12, f"nur {geprueft} Bilder geprüft"


def test_kein_bild_ist_unnoetig_gross():
    """Eine Obergrenze, damit das Repo nicht wieder zuwächst.

    Vor dem 05.12.2026 lagen hier 66 MB PNG – zweimal, weil es den
    Ordner auch im Wurzelverzeichnis gibt. Als JPEG mit Qualität 92
    sind es 9,6 MB bei einem gemessenen Abstand von 45,5 bis 49,7 dB
    PSNR; jenseits von 40 dB sieht man keinen Unterschied mehr.

    2 MB je Bild lässt Luft für ein unruhigeres Motiv, ohne dass
    jemand versehentlich ein unkomprimiertes hineinlegt.
    """
    from pathlib import Path

    from fensterrahmen.hintergruende import BILDER, DUNKEL, HELL

    ordner = Path(__file__).resolve().parent.parent / "fensterrahmen" / "wallpaper"
    zu_gross = []
    for stamm, _ in BILDER:
        for endung in (HELL, DUNKEL):
            datei = ordner / f"{stamm}{endung}"
            if datei.is_file() and datei.stat().st_size > 2 * 1024 * 1024:
                zu_gross.append(f"{datei.name} ({datei.stat().st_size // 1024} KB)")

    assert not zu_gross, "zu groß: " + ", ".join(zu_gross)
