"""Tests fuer die Desktop-Erkennung und das Lesen von gsettings-Schemata."""

from __future__ import annotations

import pytest

from fensterrahmen.erkennung import EchteUmgebung, erkenne_desktop, erstelle_bericht
from fensterrahmen.merkmale import SCHLUESSEL

from .attrappe import gnome_vollstaendig


@pytest.mark.parametrize(
    "variablen,erwartet",
    [
        ({"XDG_CURRENT_DESKTOP": "GNOME"}, "gnome"),
        ({"XDG_CURRENT_DESKTOP": "ubuntu:GNOME"}, "gnome"),
        # Mehrteilige Werte: der zweite Teil zaehlt genauso.
        ({"XDG_CURRENT_DESKTOP": "X-Generic:GNOME"}, "gnome"),
        # Zweiter Versuch ueber XDG_SESSION_DESKTOP.
        ({"XDG_SESSION_DESKTOP": "gnome-xorg"}, "gnome"),
        # KDE wird NICHT mehr erkannt - es gibt kein Backend dafuer.
        # Der Hinweis kommt stattdessen aus BEKANNT_UNPASSEND.
        ({"XDG_CURRENT_DESKTOP": "KDE"}, None),
        ({"XDG_SESSION_DESKTOP": "plasmawayland"}, None),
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

    Auf einem Rechner koennen mehrere Desktops installiert sein.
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
    [("gnome", gnome_vollstaendig())],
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


def test_cinnamon_wird_beim_namen_genannt():
    """Geprüft an GuideOS 1.1 (Debian 13 mit Cinnamon 6.4.13).

    Vorher meldete das Programm nur »nicht erkannt« und schlug vor,
    es mit ``--desktop gnome`` zu versuchen. Das ergibt auf Cinnamon
    einen überzeugend aussehenden Bericht – »4 umzustellen« – und
    schriebe GNOME-Schlüssel in eine Sitzung, die ``org.cinnamon.*``
    liest. Ein Vorschlag, der ins Leere führt, ist schlimmer als
    keiner.
    """
    from fensterrahmen.erkennung import erkenne_desktop, unpassender_desktop

    umgebung = {"XDG_CURRENT_DESKTOP": "X-Cinnamon"}

    assert erkenne_desktop(umgebung) is None
    name, begruendung = unpassender_desktop(umgebung)
    assert name == "Cinnamon"
    assert begruendung and "schon mit" in begruendung


def test_unterstuetzte_desktops_gelten_nicht_als_unpassend():
    """Sonst stünde der Hinweis dort, wo alles in Ordnung ist."""
    from fensterrahmen.erkennung import unpassender_desktop

    for wert in ("GNOME", "ubuntu:GNOME"):
        assert unpassender_desktop({"XDG_CURRENT_DESKTOP": wert}) is None


def test_auch_ohne_begruendung_wird_gewarnt():
    """Lieber ein Eintrag ohne ausgefeilten Text als ein Desktop,
    dem wir ``--desktop gnome`` vorschlagen."""
    from fensterrahmen.erkennung import unpassender_desktop

    name, begruendung = unpassender_desktop({"XDG_CURRENT_DESKTOP": "LXQt"})
    assert name == "LXQt"
    assert begruendung is None


def test_kde_gilt_jetzt_als_unpassend():
    """Seit dem 24.11.2026 gibt es kein Plasma-Backend mehr.

    Wer FENSTERRahmen auf KDE startet, soll einen Satz bekommen und
    nicht vier Knoepfe, von denen zwei nichts tun. Der Grund steht in
    der Begruendung: Plasma bringt sechs von neun Merkmalen ab Werk
    mit.
    """
    from fensterrahmen.erkennung import unpassender_desktop

    for wert in ("KDE", "plasma", "X-Generic:KDE"):
        treffer = unpassender_desktop({"XDG_CURRENT_DESKTOP": wert})
        assert treffer is not None, wert
        assert treffer[0] == "KDE Plasma"
