"""Tests fuer die Desktop-Erkennung und das Lesen von gsettings-Schemata."""

from __future__ import annotations

import pytest

from fensterwechsel.erkennung import EchteUmgebung, erkenne_desktop, erstelle_bericht
from fensterwechsel.merkmale import SCHLUESSEL

from .attrappe import gnome_vollstaendig, plasma_vollstaendig


@pytest.mark.parametrize(
    "variablen,erwartet",
    [
        ({"XDG_CURRENT_DESKTOP": "GNOME"}, "gnome"),
        ({"XDG_CURRENT_DESKTOP": "ubuntu:GNOME"}, "gnome"),
        ({"XDG_CURRENT_DESKTOP": "KDE"}, "plasma"),
        ({"XDG_CURRENT_DESKTOP": "plasma"}, "plasma"),
        # Mehrteilige Werte: der zweite Teil zaehlt genauso.
        ({"XDG_CURRENT_DESKTOP": "X-Generic:KDE"}, "plasma"),
        # Zweiter Versuch ueber XDG_SESSION_DESKTOP.
        ({"XDG_SESSION_DESKTOP": "plasmawayland"}, "plasma"),
        ({"XDG_SESSION_DESKTOP": "gnome-xorg"}, "gnome"),
    ],
)
def test_erkennung_aus_der_umgebung(variablen, erwartet):
    assert erkenne_desktop(variablen) == erwartet


@pytest.mark.parametrize(
    "variablen",
    [
        {},
        {"XDG_CURRENT_DESKTOP": ""},
        {"XDG_CURRENT_DESKTOP": "XFCE"},
        {"XDG_CURRENT_DESKTOP": "sway"},
    ],
)
def test_unbekannter_desktop_wird_nicht_geraten(variablen):
    """Lieber None als eine geratene Antwort.

    Auf einem Rechner koennen GNOME und Plasma beide installiert sein.
    Ein Rueckfall auf "ist gnome-shell da?" waere dort falsch - und
    zwar unbemerkt.
    """
    assert erkenne_desktop(variablen) is None


# --------------------------------------------- gsettings range auswerten


@pytest.mark.parametrize(
    "ausgabe,erwartet",
    [
        ("enum\n'Mint'\n'Redmond'\n", ("Mint", "Redmond")),
        ("enum\n'single'\n'double'\n", ("single", "double")),
        # Kein Enum - leeres Tupel, nicht None.
        ("type s\n", ()),
        ("type as\n", ()),
        ("range i 0 100\n", ()),
        ("", ()),
    ],
)
def test_range_ausgabe_zerlegen(ausgabe, erwartet):
    assert EchteUmgebung._lies_range(ausgabe) == erwartet


# ------------------------------------------------------------- Bericht


@pytest.mark.parametrize(
    "desktop,umgebung",
    [("gnome", gnome_vollstaendig()), ("plasma", plasma_vollstaendig())],
)
def test_bericht_deckt_den_ganzen_katalog_ab(desktop, umgebung):
    bericht = erstelle_bericht(desktop, umgebung)
    assert set(bericht.antworten) == set(SCHLUESSEL)


def test_bericht_behaelt_die_katalogreihenfolge():
    """Die Reihenfolge ist Absicht: erst sichtbar, dann spuerbar.

    Wer nach dem dritten Schritt abbricht, soll trotzdem etwas
    Brauchbares haben.
    """
    bericht = erstelle_bericht("gnome", gnome_vollstaendig())
    assert tuple(bericht.antworten) == SCHLUESSEL
