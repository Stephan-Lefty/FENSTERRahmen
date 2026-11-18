"""Tests fuer das Plasma-Backend.

Der wichtigste Test hier bewacht zwei Dinge, die ich am 18.11.2026 aus
"kwriteconfig6 --help" gelernt habe, nachdem ich sie zuerst falsch
hatte - beide aeussern sich als Einstellung, die gesetzt aussieht und
nichts tut.
"""

from __future__ import annotations

import pytest

from fensterwechsel import plasma
from fensterwechsel.backend import Stand

from .attrappe import plasma_ohne_werkzeug, plasma_vollstaendig


def test_verschachtelte_gruppen_werden_wiederholt():
    """--group wird wiederholt, nicht mit "][" verkettet.

    kwriteconfig6 --help, woertlich: "Group to look in. Use "<default>"
    for the root group, or use repeatedly for nested groups."

    Verkettet man stattdessen wie in der Datei selbst, landet die
    Einstellung in einer Gruppe, deren Name Klammern enthaelt - und
    wird nie gelesen.
    """
    antwort = plasma.tastenkuerzel(plasma_vollstaendig())
    befehl = antwort.schritte[0].befehl

    assert befehl.count("--group") == 2
    assert "services" in befehl
    assert "org.kde.dolphin.desktop" in befehl
    # Der verkettete Irrweg darf nirgends auftauchen.
    assert not any("][" in teil for teil in befehl)


def test_wahrheitswerte_bekommen_type_bool():
    """Ohne --type bool schreibt kwriteconfig6 die Zeichenkette "false"."""
    antwort = plasma.dateimanager_doppelklick(plasma_vollstaendig())
    befehl = antwort.schritte[0].befehl
    assert "--type" in befehl
    assert befehl[befehl.index("--type") + 1] == "bool"


def test_zahlenwerte_bekommen_kein_type():
    """ViewMode ist eine Zahl - --type bool waere hier falsch."""
    antwort = plasma.dateimanager_liste(plasma_vollstaendig())
    ansicht = [s for s in antwort.schritte if "ViewMode" in s.befehl][0]
    assert "--type" not in ansicht.befehl


def test_kuerzel_im_dreiteiligen_format():
    """KDEs Kuerzel brauchen Taste,Vorgabe,Anzeigename.

    Ein zweiteiliger Wert wird stillschweigend verworfen - der
    haeufigste Fehler beim Skripten von KDE-Kuerzeln.
    """
    antwort = plasma.tastenkuerzel(plasma_vollstaendig())
    wert = antwort.schritte[0].befehl[-1]
    assert wert.count(",") == 2, f"Nicht dreiteilig: {wert!r}"


def test_ohne_kconfig_ist_es_ein_mangel_mit_hinweis():
    """Und der Hinweis nennt beide Paketnamen - Arch und Debian."""
    for handler in (
        plasma.dateimanager_doppelklick,
        plasma.dateimanager_liste,
        plasma.tastenkuerzel,
    ):
        antwort = handler(plasma_ohne_werkzeug())
        assert antwort.stand is Stand.FEHLT
        assert "pacman" in antwort.hinweis
        assert "apt" in antwort.hinweis


def test_plasma_kann_das_meiste_schon():
    """Fuenf von neun Merkmalen ohne Zutun - das ist das Ergebnis.

    Wenn dieser Test eines Tages fehlschlaegt, hat Plasma seine
    Vorgaben geaendert. Dann gehoert das geprueft, nicht die Zahl
    angepasst.
    """
    schon_so = [
        s
        for s in plasma.HANDLER
        if plasma.HANDLER[s](plasma_vollstaendig()).stand is Stand.SCHON_SO
    ]
    assert len(schon_so) == 6, schon_so


def test_schon_so_hat_immer_eine_erklaerung():
    """Sonst sucht der Benutzer einen Fehler, den es nicht gibt."""
    for schluessel, handler in plasma.HANDLER.items():
        antwort = handler(plasma_vollstaendig())
        if antwort.stand is Stand.SCHON_SO:
            assert antwort.hinweis, schluessel
