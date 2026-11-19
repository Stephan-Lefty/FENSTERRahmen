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
    EIGENER_PFAD,
    GNOME_PFADE,
    hole_gnome_zurueck,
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


# ------------------------------------------- GNOME zurückholen


def test_gnome_zurueck_leert_vor_dem_laden(tmp_path):
    """Reset UND load - die Reihenfolge ist der ganze Punkt.

    Gemeldet von Stephan am 19.11.2026: "zurueck funktioniert nicht,
    auch nicht mit ab- und anmelden". Ursache: dconf load setzt nur,
    was in der Datei steht. org.gnome.shell enabled-extensions war vor
    dem Lauf leer (Vorgabe) und taucht im Abzug deshalb gar nicht auf
    - die vier Erweiterungen blieben eingeschaltet.
    """
    ordner = tmp_path / "sicherung"
    ordner.mkdir()
    (ordner / "dconf-vorher.ini").write_text("[org/gnome/desktop/wm/preferences]\n")

    aufrufe = []

    def merken(befehl, **kwargs):
        aufrufe.append(list(befehl))
        return subprocess.CompletedProcess(befehl, 0, stdout="", stderr="")

    hole_gnome_zurueck(ordner, ausfuehren=merken)

    resets = [a for a in aufrufe if a[:3] == ["dconf", "reset", "-f"]]
    loads = [a for a in aufrufe if a[:2] == ["dconf", "load"]]

    assert len(resets) == len(GNOME_PFADE), "Nicht alle Bereiche geleert"
    assert loads, "Der Abzug wird gar nicht geladen"
    # Jedes Leeren muss VOR dem Laden passieren.
    assert aufrufe.index(loads[0]) > aufrufe.index(resets[-1])


def test_gnome_pfade_decken_die_shell_ab():
    """Ohne /org/gnome/shell/ bleiben die Erweiterungen an."""
    assert any(p.startswith("/org/gnome/shell") for p in GNOME_PFADE)


def test_gnome_zurueck_ohne_abzug_stellt_werkseinstellung_her(tmp_path):
    """Ohne Abzug wird trotzdem zurückgeholt - auf die Werkseinstellung.

    "Keine Sicherung gefunden" ist die nutzloseste aller Antworten für
    jemanden, der vor einer Oberfläche sitzt, mit der er nicht
    zurechtkommt. Das Leeren der Pfade allein ergibt ein sauberes
    GNOME; der Abzug ist die Kür, nicht die Pflicht.
    """
    leer = tmp_path / "ohne-abzug"
    leer.mkdir()

    aufrufe = []

    def merken(befehl, **kwargs):
        aufrufe.append(list(befehl))
        return subprocess.CompletedProcess(befehl, 0, stdout="", stderr="")

    geleert, geladen = hole_gnome_zurueck(leer, ausfuehren=merken)

    assert geleert == len(GNOME_PFADE)
    assert geladen == 0, "Ohne Abzug darf nichts geladen werden"
    assert not [a for a in aufrufe if a[:2] == ["dconf", "load"]]


# ===================================================================
# DIE EIGENEN EINSTELLUNGEN ÜBERLEBEN DAS ZURÜCKHOLEN
#
# Sie liegen unter /org/gnome/shell/extensions/fensterleiste/ – dem
# üblichen Ort für eine Erweiterung und damit mitten in dem Bereich,
# den „zurueck" leert. Ohne Gegenmaßnahme wäre eine eingestellte
# Leistenfarbe nach einem Ausflug zu GNOME wieder weg.
#
# Das wäre falsch: Der Wechsel der Oberfläche ist kein Zurücksetzen
# der Vorlieben.
# ===================================================================


def _mitschnitt(eigener_abzug: str = ""):
    """Ein Ausführer, der mitschreibt und einen Abzug vortäuscht."""
    aufrufe = []

    def merken(befehl, **kwargs):
        aufrufe.append({"befehl": list(befehl), "input": kwargs.get("input")})
        ausgabe = ""
        if list(befehl)[:2] == ["dconf", "dump"] and befehl[2] == EIGENER_PFAD:
            ausgabe = eigener_abzug
        return subprocess.CompletedProcess(befehl, 0, stdout=ausgabe, stderr="")

    return aufrufe, merken


def test_eigene_einstellungen_werden_vor_dem_leeren_gelesen(tmp_path):
    ordner = tmp_path / "s"
    ordner.mkdir()
    aufrufe, merken = _mitschnitt("[/]\nfarbe='#0000ff'\n")

    hole_gnome_zurueck(ordner, ausfuehren=merken)

    dumps = [i for i, a in enumerate(aufrufe) if a["befehl"][:2] == ["dconf", "dump"]]
    resets = [i for i, a in enumerate(aufrufe) if a["befehl"][:3] == ["dconf", "reset", "-f"]]

    assert dumps, "Die eigenen Einstellungen werden gar nicht gelesen"
    assert dumps[0] < resets[0], "Gelesen wird erst, nachdem schon geleert wurde"


def test_eigene_einstellungen_kommen_danach_zurueck(tmp_path):
    """Die blaue Leiste bleibt blau."""
    ordner = tmp_path / "s"
    ordner.mkdir()
    aufrufe, merken = _mitschnitt("[/]\nfarbe='#0000ff'\ndeckkraft=40\n")

    hole_gnome_zurueck(ordner, ausfuehren=merken)

    zurueck = [a for a in aufrufe if a["befehl"] == ["dconf", "load", EIGENER_PFAD]]
    assert zurueck, "Die eigenen Einstellungen werden nicht zurückgeschrieben"
    assert "#0000ff" in zurueck[0]["input"]
    assert "deckkraft=40" in zurueck[0]["input"]


def test_eigene_einstellungen_kommen_nach_dem_abzug(tmp_path):
    """Reihenfolge: erst der alte Abzug, dann die eigenen Werte.

    Der Abzug stammt aus der Zeit vor dem ersten Umstellen. Zuerst
    geschrieben, würden die eigenen Werte gleich wieder überschrieben.
    """
    ordner = tmp_path / "s"
    ordner.mkdir()
    (ordner / "dconf-vorher.ini").write_text("[org/gnome/desktop/wm/preferences]\n")
    aufrufe, merken = _mitschnitt("[/]\nfarbe='#0000ff'\n")

    hole_gnome_zurueck(ordner, ausfuehren=merken)

    alles = [a["befehl"] for a in aufrufe]
    assert alles.index(["dconf", "load", EIGENER_PFAD]) > alles.index(["dconf", "load", "/"])


def test_ohne_eigene_einstellungen_kein_ueberfluessiger_aufruf(tmp_path):
    """Wer die Erweiterung nie benutzt hat, hat dort nichts stehen."""
    ordner = tmp_path / "s"
    ordner.mkdir()
    aufrufe, merken = _mitschnitt("")

    hole_gnome_zurueck(ordner, ausfuehren=merken)

    assert not [a for a in aufrufe if a["befehl"] == ["dconf", "load", EIGENER_PFAD]]


def test_eigener_pfad_liegt_im_geleerten_bereich():
    """Die Begründung für diese ganze Mechanik, als Test.

    Läge der Pfad außerhalb, wäre das Retten überflüssig – und dieser
    Test fiele auf, bevor jemand den toten Code jahrelang pflegt.
    """
    assert any(EIGENER_PFAD.startswith(p) for p in GNOME_PFADE)


def test_rueckweg_scheitert_nicht_an_den_eigenen_einstellungen(tmp_path):
    """Lieber die Farbe verlieren als den Rückweg.

    Wer „zurueck" ruft, sitzt vor einer Oberfläche, die er loswerden
    will. Daran darf nichts scheitern, schon gar nicht eine Kosmetik.
    """
    ordner = tmp_path / "s"
    ordner.mkdir()

    def stoerrisch(befehl, **kwargs):
        if list(befehl)[:2] == ["dconf", "dump"]:
            raise OSError("dconf ist hier nicht installiert")
        return subprocess.CompletedProcess(befehl, 0, stdout="", stderr="")

    geleert, geladen = hole_gnome_zurueck(ordner, ausfuehren=stoerrisch)

    assert geleert == len(GNOME_PFADE)
