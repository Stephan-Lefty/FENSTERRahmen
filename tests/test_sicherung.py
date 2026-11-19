"""Tests fuer Sichern und Zurueckholen.

Der Rueckweg ist bei diesem Programm keine Nebensache: Wer die
Taskleiste verliert, findet das Terminal nicht mehr, mit dem er sie
zurueckholen koennte. Deshalb wird hier scharf geprueft - besonders der
Fall "Datei gab es vorher nicht".
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from fensterwechsel.sicherung import (
    PLASMA_DATEIEN,
    hole_plasma_zurueck,
    sichere_gnome,
    sichere_plasma,
    sicherungsordner,
)


def test_sicherungsordner_folgt_xdg(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    assert sicherungsordner() == tmp_path / "fensterwechsel" / "sicherung"


# ------------------------------------------------------------- GNOME


def test_gnome_sicherung_schreibt_den_dconf_abzug(tmp_path):
    def gefaelschtes_dconf(befehl, **kwargs):
        assert befehl == ["dconf", "dump", "/"]
        return subprocess.CompletedProcess(befehl, 0, stdout="[org/gnome]\nx=1\n", stderr="")

    sicherung = sichere_gnome(tmp_path, ausfuehren=gefaelschtes_dconf)
    assert len(sicherung.dateien) == 1
    assert sicherung.dateien[0].read_text() == "[org/gnome]\nx=1\n"


def test_gnome_ohne_sicherung_wird_nichts_geaendert(tmp_path):
    """Schlägt dconf fehl, bricht alles ab - lieber nichts tun."""

    def scheitert(befehl, **kwargs):
        return subprocess.CompletedProcess(befehl, 1, stdout="", stderr="kaputt")

    with pytest.raises(RuntimeError, match="ohne Sicherung"):
        sichere_gnome(tmp_path, ausfuehren=scheitert)


# ------------------------------------------------------------ Plasma


def test_plasma_sichert_vorhandene_dateien(tmp_path):
    quelle = tmp_path / "config"
    quelle.mkdir()
    (quelle / "kdeglobals").write_text("[KDE]\nSingleClick=true\n")

    ziel = tmp_path / "sicherung"
    sicherung = sichere_plasma(ziel, quelle=quelle)

    assert len(sicherung.dateien) == 1
    assert (ziel / "kdeglobals").read_text() == "[KDE]\nSingleClick=true\n"


def test_plasma_merkt_sich_fehlende_dateien(tmp_path):
    """Der Merkzettel ist der Kern des Rückwegs.

    Plasma legt seine Dateien erst an, wenn etwas vom Standard
    abweicht. Ohne Merkzettel bliebe nach dem Zurückholen eine Datei
    stehen, die FENSTERWechsel selbst erzeugt hat.
    """
    quelle = tmp_path / "config"
    quelle.mkdir()
    ziel = tmp_path / "sicherung"

    sichere_plasma(ziel, quelle=quelle)

    for name in PLASMA_DATEIEN:
        assert (ziel / f"{name}.gab-es-nicht").is_file()


def test_zurueckholen_stellt_den_inhalt_wieder_her(tmp_path):
    quelle = tmp_path / "config"
    quelle.mkdir()
    (quelle / "kdeglobals").write_text("vorher\n")

    ordner = tmp_path / "sicherung"
    sichere_plasma(ordner, quelle=quelle)

    # Jetzt verändern, so wie es ein Lauf täte.
    (quelle / "kdeglobals").write_text("nachher\n")

    zurueck, geloescht = hole_plasma_zurueck(ordner, ziel=quelle)
    assert zurueck == 1
    assert geloescht == 0
    assert (quelle / "kdeglobals").read_text() == "vorher\n"


def test_zurueckholen_entfernt_neu_entstandene_dateien(tmp_path):
    """Der wichtigste Fall - und der, den ein simples Kopieren verfehlt."""
    quelle = tmp_path / "config"
    quelle.mkdir()
    # dolphinrc gibt es vorher NICHT.
    ordner = tmp_path / "sicherung"
    sichere_plasma(ordner, quelle=quelle)

    # Der Lauf legt sie an.
    (quelle / "dolphinrc").write_text("[General]\nViewMode=2\n")

    zurueck, geloescht = hole_plasma_zurueck(ordner, ziel=quelle)
    assert zurueck == 0
    assert geloescht == 1
    assert not (quelle / "dolphinrc").exists()


def test_zurueckholen_ohne_sicherung_meldet_null(tmp_path):
    leer = tmp_path / "leer"
    leer.mkdir()
    ziel = tmp_path / "config"
    ziel.mkdir()
    assert hole_plasma_zurueck(leer, ziel=ziel) == (0, 0)
