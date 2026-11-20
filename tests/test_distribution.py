"""Tests für die Erkennung der Distribution.

Gefragt von Stephan am 20.11.2026: "Ist die GNOME-Edition dann
unabhängig von der Distribution?"

Alles, was FENSTERRahmen *tut*, war es längst – gsettings und
kwriteconfig6 gibt es überall gleich. Distributionsabhängig ist nur,
was es *sagt*: die Hinweise auf fehlende Pakete.
"""

from __future__ import annotations

import pytest

from fensterrahmen.distribution import (
    ARCH,
    DEBIAN,
    FEDORA,
    UNBEKANNT,
    familie,
    installbefehl,
    nachinstallieren,
    paketname,
)


def _hat(*werkzeuge):
    """Ein System, auf dem genau diese Werkzeuge liegen."""
    return lambda name: name if name in werkzeuge else None


def test_erkennung_am_werkzeug_nicht_am_namen():
    """Manjaro ist Arch, EndeavourOS auch.

    /etc/os-release zu lesen klingt genauer und ist es nicht: Es
    gibt Dutzende Ableger, und jeder trägt dort seinen eigenen
    Namen ein. Wer pacman hat, installiert mit pacman.
    """
    assert familie(_hat("pacman")) == ARCH
    assert familie(_hat("apt")) == DEBIAN
    assert familie(_hat("dnf")) == FEDORA
    assert familie(_hat()) == UNBEKANNT


def test_arch_gewinnt_gegen_nachinstalliertes_apt():
    """Die Reihenfolge ist kein Zufall.

    Wer apt auf einem Arch-System nachinstalliert hat, benutzt
    trotzdem pacman für seine Systempakete.
    """
    assert familie(_hat("pacman", "apt")) == ARCH


@pytest.mark.parametrize(
    "fam,erwartet",
    [
        (DEBIAN, "gnome-shell-extension-arc-menu"),
        (ARCH, "gnome-shell-extension-arcmenu"),
    ],
)
def test_paketnamen_unterscheiden_sich(fam, erwartet):
    """Dasselbe Paket heißt nicht überall gleich."""
    assert paketname("gnome-shell-extension-arc-menu", fam) == erwartet


def test_was_es_nicht_gibt_wird_gesagt():
    """Ein Befehl für ein fehlendes Paket sieht aus wie ein Fehler.

    adwaita-icon-theme-legacy gibt es nur in Debian; anderswo steckt
    der ältere Satz im Hauptpaket. "sudo pacman -S
    adwaita-icon-theme-legacy" liefe ins Leere.
    """
    assert paketname("adwaita-icon-theme-legacy", ARCH) is None
    satz = nachinstallieren("adwaita-icon-theme-legacy", ARCH)
    assert "nicht verfügbar" in satz
    assert "pacman" not in satz


def test_unbekannte_distribution_nennt_das_paket():
    """Lieber den Namen als einen geratenen Befehl.

    Wer ein System ohne apt, pacman und dnf benutzt, kennt es
    besser als wir – ihm genügt der Paketname.
    """
    satz = nachinstallieren("nautilus", UNBEKANNT)
    assert "nautilus" in satz
    assert "sudo" not in satz


def test_der_befehl_passt_zur_familie():
    assert installbefehl(DEBIAN) == "sudo apt install"
    assert installbefehl(ARCH) == "sudo pacman -S"
    assert installbefehl(FEDORA) == "sudo dnf install"
    assert installbefehl(UNBEKANNT) is None


def test_unbekanntes_paket_faellt_auf_den_debian_namen_zurueck():
    """Sehr viele Pakete heißen überall gleich.

    Eine Schätzung ist besser als gar kein Hinweis – und sie steht
    neben einem Befehl, dessen Fehlschlag man sofort sieht.
    """
    assert paketname("firefox-esr", ARCH) == "firefox-esr"


def test_keine_debian_befehle_mehr_im_gnome_backend():
    """Der Test, der die Frage beantwortet.

    Stünde irgendwo noch ein fest eingetragenes "apt install",
    wäre die GNOME-Edition nicht distributionsunabhängig – und man
    merkte es erst auf einem Arch-System.
    """
    from pathlib import Path

    quelle = Path(__file__).parent.parent / "fensterrahmen" / "gnome.py"
    text = quelle.read_text(encoding="utf-8")

    # Geprüft wird der ausführbare Teil, nicht die Erklärungen:
    # Dort steht "apt install" als Beispiel für den Fehler, den
    # diese Datei gerade behebt. Ein Test, der das anstreicht,
    # verbietet das Erklären.
    import ast

    class Suche(ast.NodeVisitor):
        def __init__(self):
            self.treffer = []

        def visit_Constant(self, knoten):
            if isinstance(knoten.value, str) and "apt install" in knoten.value:
                self.treffer.append(knoten.value[:60])

    baum = ast.parse(text)
    # Docstrings herausnehmen - sie sind Erklärung, kein Ausgabetext.
    for knoten in ast.walk(baum):
        if isinstance(knoten, (ast.FunctionDef, ast.AsyncFunctionDef,
                               ast.ClassDef, ast.Module)):
            if (knoten.body and isinstance(knoten.body[0], ast.Expr)
                    and isinstance(knoten.body[0].value, ast.Constant)):
                knoten.body = knoten.body[1:]

    sucher = Suche()
    sucher.visit(baum)
    assert not sucher.treffer, sucher.treffer
