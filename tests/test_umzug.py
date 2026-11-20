"""Tests für das Aufräumen nach der Umbenennung.

Das Programm hieß bis zum 20.11.2026 FENSTERWechsel. Vier Dinge
liegen beim Benutzer und tragen weiter den alten Namen - und eines
davon ist gefährlich: Zeigt ``icon-theme`` auf einen Symbolsatz, den
es nicht mehr gibt, verschwinden ALLE Symbole, nicht nur die Ordner.
"""

from __future__ import annotations

import subprocess

from fensterrahmen.umzug import ALTE_UUID, ALTER_SATZ, alte_spuren, raeume_auf


def _lege_alte_spuren_an(basis):
    """Einen Rechner nachstellen, auf dem die alte Fassung lief."""
    (basis / "icons" / ALTER_SATZ / "scalable" / "places").mkdir(parents=True)
    (basis / "icons" / ALTER_SATZ / "index.theme").write_text("[Icon Theme]\n")

    (basis / "gnome-shell" / "extensions" / ALTE_UUID).mkdir(parents=True)
    (basis / "gnome-shell" / "extensions" / ALTE_UUID / "extension.js").write_text("")

    anwendungen = basis / "applications"
    anwendungen.mkdir(parents=True)
    for kennung in ("stil-links", "stil-mittig", "original"):
        (anwendungen / f"de.stephanlefty.FENSTERWechsel.{kennung}.desktop").write_text(
            "[Desktop Entry]\n"
        )

    hintergrund = basis / "gnome-background-properties"
    hintergrund.mkdir(parents=True)
    (hintergrund / "de.stephanlefty.FENSTERWechsel.xml").write_text("<wallpapers/>")


def _mitschnitt(icon_theme=""):
    aufrufe = []

    def merken(befehl, **kwargs):
        aufrufe.append(list(befehl))
        ausgabe = ""
        if list(befehl)[:2] == ["gsettings", "get"]:
            ausgabe = icon_theme
        return subprocess.CompletedProcess(befehl, 0, stdout=ausgabe, stderr="")

    return aufrufe, merken


def test_findet_alle_vier_spuren(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    _lege_alte_spuren_an(tmp_path)

    gefunden = " ".join(alte_spuren())
    assert ALTER_SATZ in gefunden
    assert ALTE_UUID in gefunden
    assert "3 Menüeinträge" in gefunden
    assert "Hintergrund" in gefunden


def test_auf_einem_frischen_rechner_gibt_es_nichts(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    assert alte_spuren() == []
    assert raeume_auf(ausfuehren=_mitschnitt()[1]) == []


def test_symbolsatz_wird_erst_abgemeldet_dann_geloescht(tmp_path, monkeypatch):
    """Die Reihenfolge ist der ganze Punkt.

    Andersherum zeigte icon-theme für einen Moment auf einen Satz,
    den es nicht mehr gibt - und ein fehlender Symbolsatz bedeutet
    nicht "Standardsymbole", sondern gar keine.
    """
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    _lege_alte_spuren_an(tmp_path)
    aufrufe, merken = _mitschnitt(icon_theme=f"'{ALTER_SATZ}'")

    raeume_auf(ausfuehren=merken)

    resets = [a for a in aufrufe if a[:2] == ["gsettings", "reset"]]
    assert resets, "icon-theme wurde nicht zurückgestellt"
    assert "icon-theme" in resets[0]
    assert not (tmp_path / "icons" / ALTER_SATZ).exists()


def test_fremder_symbolsatz_wird_nicht_angefasst(tmp_path, monkeypatch):
    """Wer Papirus eingestellt hat, behält Papirus.

    Zurückgestellt wird nur, wenn die Einstellung auf UNSEREN alten
    Satz zeigt. Sonst nähme das Aufräumen jemandem seine Wahl weg.
    """
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    _lege_alte_spuren_an(tmp_path)
    aufrufe, merken = _mitschnitt(icon_theme="'Papirus'")

    raeume_auf(ausfuehren=merken)

    assert not [a for a in aufrufe if a[:2] == ["gsettings", "reset"]]
    # Der alte Satz verschwindet trotzdem - er gehört uns.
    assert not (tmp_path / "icons" / ALTER_SATZ).exists()


def test_alte_erweiterung_wird_erst_ausgeschaltet(tmp_path, monkeypatch):
    """Sonst liefe sie neben der neuen - zwei Leisten übereinander."""
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    _lege_alte_spuren_an(tmp_path)
    aufrufe, merken = _mitschnitt()

    raeume_auf(ausfuehren=merken)

    assert ["gnome-extensions", "disable", ALTE_UUID] in aufrufe
    assert not (tmp_path / "gnome-shell" / "extensions" / ALTE_UUID).exists()


def test_alte_menueeintraege_verschwinden(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    _lege_alte_spuren_an(tmp_path)

    raeume_auf(ausfuehren=_mitschnitt()[1])

    uebrig = list((tmp_path / "applications").glob("*FENSTERWechsel*"))
    assert not uebrig


def test_neue_eintraege_bleiben_stehen(tmp_path, monkeypatch):
    """Aufgeräumt wird der alte Name, nicht der neue.

    Ein zu gieriges Muster hätte beim zweiten Lauf die eigenen
    Einträge gelöscht - und der Weg zurück wäre weg gewesen.
    """
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    _lege_alte_spuren_an(tmp_path)
    neu = tmp_path / "applications" / "de.stephanlefty.FENSTERRahmen.original.desktop"
    neu.write_text("[Desktop Entry]\n")

    raeume_auf(ausfuehren=_mitschnitt()[1])

    assert neu.is_file(), "Der neue Eintrag wurde mitgelöscht"


def test_zweiter_lauf_findet_nichts_mehr(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    _lege_alte_spuren_an(tmp_path)

    assert raeume_auf(ausfuehren=_mitschnitt()[1])
    assert raeume_auf(ausfuehren=_mitschnitt()[1]) == []


def test_alte_dateimanager_erweiterung_weg(tmp_path, monkeypatch):
    """Der Eintrag war da und rief einen toten Befehl auf.

    Gemeldet von Stephan: »Einzelne Ordner färben geht nicht.«
    Richtig – fensterwechsel-ordnerfarbe.py lag noch da und rief
    ``fensterwechsel ordnerfarbe`` auf, das es seit der
    Umbenennung nicht mehr gibt.
    """
    from fensterrahmen.umzug import raeume_auf

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    ordner = tmp_path / "nautilus-python" / "extensions"
    ordner.mkdir(parents=True)
    alt = ordner / "fensterwechsel-ordnerfarbe.py"
    alt.write_text("# ruft fensterwechsel auf\n")
    (ordner / "__pycache__").mkdir()
    (ordner / "__pycache__" / "fensterwechsel-ordnerfarbe.cpython-313.pyc").write_bytes(b"x")

    getan = raeume_auf(ausfuehren=lambda *a, **k: None)

    assert not alt.exists()
    assert not list((ordner / "__pycache__").glob("*.pyc"))
    assert any("Dateimanager" in e for e in getan)
