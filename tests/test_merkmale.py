"""Der Test, der den Entwurf zusammenhaelt.

Wenn jemand ein Merkmal in den Katalog schreibt und vergisst, es in
einem der Backends zu beantworten, faellt es hier auf - nicht erst
beim Benutzer, der sich fragt, warum sein Startmenue unveraendert ist.
"""

from __future__ import annotations

import pytest

from fensterwechsel import gnome, merkmale, plasma
from fensterwechsel.backend import Antwort, Schritt, Stand

from .attrappe import (
    gnome_nackt,
    gnome_vollstaendig,
    plasma_ohne_werkzeug,
    plasma_vollstaendig,
)

BACKENDS = (gnome, plasma)


@pytest.mark.parametrize("backend", BACKENDS, ids=lambda b: b.NAME)
def test_jedes_merkmal_in_beiden_backends(backend):
    """Kein Merkmal darf in einem Backend fehlen."""
    fehlend = [s for s in merkmale.SCHLUESSEL if s not in backend.HANDLER]
    assert not fehlend, (
        f"{backend.NAME} beantwortet diese Merkmale nicht: {fehlend}"
    )


@pytest.mark.parametrize("backend", BACKENDS, ids=lambda b: b.NAME)
def test_keine_verwaisten_handler(backend):
    """Und umgekehrt: kein Handler ohne Merkmal im Katalog."""
    verwaist = [s for s in backend.HANDLER if s not in merkmale.SCHLUESSEL]
    assert not verwaist, (
        f"{backend.NAME} beantwortet Merkmale, die es nicht gibt: {verwaist}"
    )


def test_schluessel_sind_eindeutig():
    assert len(merkmale.SCHLUESSEL) == len(set(merkmale.SCHLUESSEL))


def test_jedes_merkmal_hat_eine_begruendung():
    """Ohne Begruendung keine Aufnahme in den Katalog.

    Die Begruendung steht in der Ausgabe von "erklaeren" und ist die
    Antwort auf die Frage, warum ein Programm den Desktop umbaut.
    """
    for merkmal in merkmale.KATALOG:
        assert len(merkmal.begruendung) > 40, merkmal.schluessel
        assert merkmal.titel, merkmal.schluessel


def test_benutzertexte_ohne_ersatzschreibweise():
    """Titel und Begruendung gehen an den Benutzer - mit echten Umlauten.

    Im Quelltext stehen Kommentare bewusst in ASCII. Was auf dem
    Bildschirm landet, darf das nicht: "Startmenue" sieht nach einem
    Fehler aus, nicht nach einer Entscheidung.
    """
    verdaechtig = ("ue ", "ae ", "oe ", "Ue", "Ae", "Oe", "ss ")
    for merkmal in merkmale.KATALOG:
        text = f"{merkmal.titel} {merkmal.begruendung}"
        for muster in ("Menue", "Groesse", "oeffn", "schliess", "Kuerzel", "laesst"):
            assert muster not in text, f"{merkmal.schluessel}: {muster!r} im Benutzertext"


def test_finde_wirft_bei_unbekanntem_schluessel():
    with pytest.raises(KeyError):
        merkmale.finde("gibt-es-nicht")


# --------------------------------------------------------- Antwort-Regeln


def test_umsetzbar_ohne_schritte_ist_ein_fehler():
    with pytest.raises(ValueError):
        Antwort(Stand.UMSETZBAR)


def test_schon_so_mit_schritten_ist_ein_fehler():
    schritt = Schritt("irgendwas", ("true",))
    with pytest.raises(ValueError):
        Antwort(Stand.SCHON_SO, (schritt,))


def test_fehlt_braucht_einen_hinweis():
    """Ein Mangel ohne Hinweis laesst den Benutzer ratlos zurueck."""
    with pytest.raises(ValueError):
        Antwort(Stand.FEHLT)


def test_schritt_ohne_befehl_ist_ein_fehler():
    with pytest.raises(ValueError):
        Schritt("Beschreibung ohne Befehl", ())


# ------------------------------------------------- Antworten sind gueltig


@pytest.mark.parametrize(
    "backend,umgebung",
    [
        (gnome, gnome_vollstaendig()),
        (gnome, gnome_nackt()),
        (plasma, plasma_vollstaendig()),
        (plasma, plasma_ohne_werkzeug()),
    ],
    ids=["gnome-vollständig", "gnome-nackt", "plasma-vollständig", "plasma-ohne-kconfig"],
)
def test_alle_antworten_sind_wohlgeformt(backend, umgebung):
    """Jeder Handler liefert eine gueltige Antwort, in jeder Lage.

    "Wohlgeformt" prueft die Antwort-Klasse schon selbst beim Bauen -
    dieser Test stellt sicher, dass jeder Handler ueberhaupt bis dahin
    kommt, statt unterwegs zu stolpern.
    """
    for schluessel in merkmale.SCHLUESSEL:
        antwort = backend.HANDLER[schluessel](umgebung)
        assert isinstance(antwort, Antwort), schluessel
        if antwort.stand is Stand.UMSETZBAR:
            assert antwort.schritte, schluessel
        else:
            assert not antwort.schritte, schluessel
