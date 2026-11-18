"""Tests fuer das GNOME-Backend.

Der wichtigste Test hier ist test_layout_wird_aus_dem_schema_geholt.
Er bewacht den Befund vom 18.11.2026: ArcMenu hat die Layout-Namen
zwischen v65 und master von Gross- auf Kleinschreibung umbenannt. Ein
fest eingetragener Name laesst das Startmenue still auf Default
zurueckfallen - und wer den Bildschirm nicht sieht, merkt davon nichts.
"""

from __future__ import annotations

import pytest

from fensterwechsel import gnome
from fensterwechsel.backend import Stand

from .attrappe import Attrappe, gnome_nackt, gnome_vollstaendig

ARCMENU = "org.gnome.shell.extensions.arcmenu"


def _nur_arcmenu(werte: tuple[str, ...]) -> Attrappe:
    return Attrappe(
        befehle={"gsettings"},
        schemata={ARCMENU: {"menu-layout": werte}},
    )


# ----------------------------------------------- ArcMenu-Umbenennungsfalle


@pytest.mark.parametrize(
    "schema_werte,erwartet",
    [
        (("Default", "Mint", "Redmond", "Eleven"), "Mint"),
        (("arcmenu", "mint", "redmond", "11"), "mint"),
        # Ohne Mint faellt es auf Redmond zurueck - auch das zeigt die
        # Programmliste sofort.
        (("Default", "Redmond", "Eleven"), "Redmond"),
        (("arcmenu", "redmond", "11"), "redmond"),
    ],
    ids=["v65-gross", "master-klein", "v65-ohne-mint", "master-ohne-mint"],
)
def test_layout_wird_aus_dem_schema_geholt(schema_werte, erwartet):
    antwort = gnome.startmenue_mit_programmliste(_nur_arcmenu(schema_werte))
    assert antwort.stand is Stand.UMSETZBAR
    gesetzt = [s for s in antwort.schritte if s.befehl[-2] == "menu-layout"]
    assert gesetzt, "Es wird gar kein Layout gesetzt"
    assert gesetzt[0].befehl[-1] == f"'{erwartet}'"


def test_eleven_wird_nie_gewaehlt():
    """Windows 11 versteckt die Programmliste - das ist der Kern.

    Selbst wenn Eleven das einzige Windows-artige Layout waere, darf es
    nicht gewaehlt werden: Es verfehlt genau das Merkmal, um das es
    geht.
    """
    antwort = gnome.startmenue_mit_programmliste(
        _nur_arcmenu(("Default", "Mint", "Redmond", "Eleven"))
    )
    alle_werte = [s.befehl[-1] for s in antwort.schritte]
    assert "'Eleven'" not in alle_werte
    assert "'11'" not in alle_werte


def test_unbekannte_layoutnamen_setzen_nichts():
    """Lieber nichts tun als einen Wert, der still verworfen wird."""
    antwort = gnome.startmenue_mit_programmliste(
        _nur_arcmenu(("voellig", "andere", "namen"))
    )
    assert antwort.stand is Stand.UNGEPRUEFT
    assert not antwort.schritte
    assert "umbenannt" in antwort.hinweis


def test_fehlendes_arcmenu_nennt_das_paket():
    antwort = gnome.startmenue_mit_programmliste(gnome_nackt())
    assert antwort.stand is Stand.FEHLT
    assert "gnome-shell-extension-arc-menu" in antwort.hinweis


# ------------------------------------------------------------ Alt+Tab


def test_alt_tab_fasst_beide_schluessel_an():
    """Nur switch-windows zu setzen genuegt nicht.

    Alt+Tab waere dann doppelt vergeben, und GNOME entscheidet die
    Kollision zugunsten von switch-applications - die Einstellung
    saehe richtig aus und taete nichts.
    """
    antwort = gnome.alt_tab_einzelne_fenster(gnome_vollstaendig())
    angefasst = {s.befehl[-2] for s in antwort.schritte}
    assert "switch-applications" in angefasst
    assert "switch-windows" in angefasst


def test_alt_tab_laesst_alt_tab_bei_den_fenstern():
    antwort = gnome.alt_tab_einzelne_fenster(gnome_vollstaendig())
    fenster = [s for s in antwort.schritte if s.befehl[-2] == "switch-windows"]
    assert "<Alt>Tab" in fenster[0].befehl[-1]


# ------------------------------------------------------- Tastenkuerzel


def test_kuerzel_nur_fuer_vorhandene_programme():
    """Eine Taste, die ins Leere greift, ist schlimmer als keine."""
    nur_nautilus = Attrappe(befehle={"gsettings", "nautilus"})
    antwort = gnome.tastenkuerzel(nur_nautilus)
    assert antwort.stand is Stand.UMSETZBAR
    befehle = " ".join(" ".join(s.befehl) for s in antwort.schritte)
    assert "nautilus" in befehle
    assert "gnome-system-monitor" not in befehle


def test_kuerzelliste_steht_am_ende():
    """Die Liste zeigt auf Unterpfade - die muessen vorher gefuellt sein."""
    antwort = gnome.tastenkuerzel(gnome_vollstaendig())
    assert antwort.schritte[-1].befehl[-2] == "custom-keybindings"


def test_ohne_zielprogramme_kein_kuerzel():
    leer = Attrappe(befehle={"gsettings"})
    antwort = gnome.tastenkuerzel(leer)
    assert antwort.stand is Stand.NICHT_MOEGLICH
    assert antwort.hinweis


# ---------------------------------------------------------- Dateimanager


def test_doppelklick_prueft_die_erlaubten_werte():
    antwort = gnome.dateimanager_doppelklick(gnome_vollstaendig())
    assert antwort.stand is Stand.UMSETZBAR
    assert antwort.schritte[0].befehl[-1] == "'double'"


def test_doppelklick_ohne_nautilus():
    ohne = Attrappe(befehle={"gsettings"})
    antwort = gnome.dateimanager_doppelklick(ohne)
    assert antwort.stand is Stand.FEHLT


def test_doppelklick_wenn_nautilus_den_wert_nicht_mehr_kennt():
    """Vorsorge fuer den Fall, dass GNOME die Einstellung abschafft."""
    geaendert = Attrappe(
        befehle={"gsettings", "nautilus"},
        schemata={"org.gnome.nautilus.preferences": {"click-policy": ("single",)}},
    )
    antwort = gnome.dateimanager_doppelklick(geaendert)
    assert antwort.stand is Stand.UNGEPRUEFT
    assert not antwort.schritte


# ------------------------------------------------------------ Allgemein


def test_kein_schritt_ruft_eine_shell():
    """Befehle sind argv-Listen, nie Shell-Zeichenketten.

    Das Arbeitsverzeichnis heisst "eigene Daten" - mit Leerzeichen.
    Eine Shell-Zeichenkette ist genau die Stelle, an der das schiefgeht.
    """
    for schluessel, handler in gnome.HANDLER.items():
        antwort = handler(gnome_vollstaendig())
        for schritt in antwort.schritte:
            assert schritt.befehl[0] != "sh", schluessel
            assert schritt.befehl[0] != "bash", schluessel
            assert not any("&&" in teil for teil in schritt.befehl), schluessel
