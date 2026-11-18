"""Backend fuer KDE Plasma 6.

Der auffaelligste Unterschied zu gnome.py ist, wie wenig hier steht.
Plasma ist von Haus aus nahe an dem, was ein Umsteiger erwartet:
Taskleiste unten, Startmenue mit Kategorien, Fensterknoepfe rechts,
Doppelklick im Dateimanager, Einrasten an Raendern und in Ecken. Fuenf
von neun Merkmalen sind SCHON_SO.

Das ist kein Mangel des Backends, sondern das Ergebnis - und es gehoert
in die Ausgabe, damit niemand nach einem Fehler sucht, den es nicht gibt.

Geprueft am 18.11.2026 auf Plasma 6.7.5 (Manjaro), mit kreadconfig6
gegen das laufende System. Wo Plasma seine Vorgaben in eine Binaerdatei
packt und ich sie nicht belegen konnte, steht Stand.UNGEPRUEFT statt
eines geratenen Schluessels.

Zur Panel-Konfiguration: plasma-org.kde.plasma.desktop-appletsrc ist
eine erzeugte Datei. Von Hand hineinzuschreiben geht schief, sobald
plasmashell das naechste Mal speichert. Der einzige unterstuetzte Weg
ist die Skript-Schnittstelle ueber D-Bus:

    qdbus6 org.kde.plasmashell /PlasmaShell \\
        org.kde.PlasmaShell.evaluateScript "$(cat panel.js)"

Das wird erst gebraucht, wenn wir die Leiste wirklich umbauen muessen -
bisher nicht, weil Plasma sie schon richtig hinstellt.
"""

from __future__ import annotations

from .backend import Antwort, Schritt, Stand, Umgebung

NAME = "KDE Plasma"

# kwriteconfig6 fuer Plasma 6. Die 5er-Fassung schreibt in andere
# Dateien; ein Backend, das beide bedient, waere eine Fehlerquelle ohne
# Gegenwert - Plasma 5 ist auf keinem der Zielsysteme mehr im Einsatz.
SCHREIBER = "kwriteconfig6"


def _schreibe(
    datei: str,
    gruppen: str | tuple[str, ...],
    schluessel: str,
    wert: str,
    was: str,
    typ: str | None = None,
) -> Schritt:
    """Baut einen kwriteconfig6-Aufruf.

    Zwei Dinge, die ich am 18.11.2026 aus `kwriteconfig6 --help` gelernt
    habe, nachdem ich sie zuerst falsch hatte:

    1. VERSCHACHTELTE GRUPPEN werden durch WIEDERHOLTES --group
       angegeben ("use repeatedly for nested groups"), nicht durch
       Verketten mit "][" wie in der Datei selbst. Der verkettete Wert
       landet als Gruppenname mit Klammern darin - die Einstellung
       steht dann an einer Stelle, an der sie nie gelesen wird.

    2. WAHRHEITSWERTE brauchen --type bool. Ohne das schreibt
       kwriteconfig6 die Zeichenkette "false", und ob KConfig die beim
       Lesen als falsch versteht, haengt am lesenden Programm.
    """
    if isinstance(gruppen, str):
        gruppen = (gruppen,)

    befehl: list[str] = [SCHREIBER, "--file", datei]
    for gruppe in gruppen:
        befehl += ["--group", gruppe]
    befehl += ["--key", schluessel]
    if typ:
        befehl += ["--type", typ]
    befehl.append(wert)
    return Schritt(was, tuple(befehl))


def _ohne_werkzeug(umgebung: Umgebung) -> Antwort | None:
    """Gemeinsame Vorpruefung: Ist kwriteconfig6 ueberhaupt da?"""
    if not umgebung.befehl_da(SCHREIBER):
        return Antwort(
            Stand.FEHLT,
            hinweis=(
                f"{SCHREIBER} fehlt. Es steckt im Paket kconfig "
                "(Arch: sudo pacman -S kconfig, Debian: sudo apt install "
                "libkf6config-bin)."
            ),
        )
    return None


def taskleiste_unten(umgebung: Umgebung) -> Antwort:
    return Antwort(
        Stand.SCHON_SO,
        hinweis="Plasma stellt die Leiste ab Werk an den unteren Rand.",
    )


def startmenue_mit_programmliste(umgebung: Umgebung) -> Antwort:
    # Kickoff zeigt ab Werk Kategorien und eine Programmliste - das
    # Merkmal ist damit erfuellt.
    #
    # Was ich NICHT belegen konnte: der Schluessel, mit dem sich beim
    # Oeffnen statt der Favoriten gleich "Alle Anwendungen" zeigen
    # laesst. Plasma 6 packt Kickoffs Vorgaben in eine Binaerdatei
    # (keine main.xml im Dateisystem), und einen geratenen Schluessel
    # zu schreiben hiesse, eine Einstellung zu melden, die nichts tut.
    # Steht in TODO.md.
    return Antwort(
        Stand.SCHON_SO,
        hinweis=(
            "Kickoff zeigt Kategorien und Programmliste ab Werk. Der "
            "Startknopf öffnet die Favoriten; auf »Alle Anwendungen« "
            "umzustellen ist noch offen (siehe TODO.md)."
        ),
    )


def fensterknoepfe_rechts(umgebung: Umgebung) -> Antwort:
    return Antwort(
        Stand.SCHON_SO,
        hinweis="Breeze setzt Minimieren, Maximieren und Schließen ab Werk rechts.",
    )


def alt_tab_einzelne_fenster(umgebung: Umgebung) -> Antwort:
    return Antwort(
        Stand.SCHON_SO,
        hinweis="KWin schaltet ab Werk einzelne Fenster, nicht Programme.",
    )


def fenster_an_den_rand(umgebung: Umgebung) -> Antwort:
    return Antwort(
        Stand.SCHON_SO,
        hinweis="KWin rastet ab Werk an Rändern und in Ecken ein.",
    )


def dateimanager_doppelklick(umgebung: Umgebung) -> Antwort:
    # Geprueft am 18.11.2026 auf Plasma 6.7.5:
    #   kreadconfig6 --file kdeglobals --group KDE --key SingleClick
    #   -> false
    #
    # Plasma hat die Vorgabe vor einigen Fassungen auf Doppelklick
    # umgestellt. Der Schluessel wird trotzdem gesetzt: Eine Vorgabe,
    # die sich einmal geaendert hat, kann sich wieder aendern, und das
    # Setzen kostet nichts.
    fehlt = _ohne_werkzeug(umgebung)
    if fehlt:
        return fehlt
    return Antwort(
        Stand.UMSETZBAR,
        (
            _schreibe(
                "kdeglobals",
                "KDE",
                "SingleClick",
                "false",
                "Dateien öffnen mit Doppelklick",
                typ="bool",
            ),
        ),
    )


def dateimanager_liste(umgebung: Umgebung) -> Antwort:
    fehlt = _ohne_werkzeug(umgebung)
    if fehlt:
        return fehlt
    # Dolphins ViewMode: 0 = Symbole, 1 = Kompakt, 2 = Details.
    # "Details" ist die Entsprechung zu Nautilus' list-view.
    return Antwort(
        Stand.UMSETZBAR,
        (
            _schreibe(
                "dolphinrc",
                "General",
                "ViewMode",
                "2",
                "Dolphin zeigt die Detailansicht mit Spalten",
            ),
            _schreibe(
                "dolphinrc",
                "General",
                "ShowFullPath",
                "true",
                "Vollständigen Pfad in der Adressleiste zeigen",
                typ="bool",
            ),
        ),
    )


def schreibtisch_symbole(umgebung: Umgebung) -> Antwort:
    return Antwort(
        Stand.SCHON_SO,
        hinweis=(
            "Der Plasma-Schreibtisch ist ab Werk eine Ordneransicht und "
            "zeigt Symbole."
        ),
    )


def tastenkuerzel(umgebung: Umgebung) -> Antwort:
    fehlt = _ohne_werkzeug(umgebung)
    if fehlt:
        return fehlt

    # Plasmas globale Kuerzel liegen in kglobalshortcutsrc, aber das
    # Format ist dreiteilig und durch Kommas getrennt:
    #
    #     <Taste>,<Vorgabe>,<Anzeigename>
    #
    # Ein zweiteiliger Wert wird stillschweigend verworfen. Das ist der
    # haeufigste Fehler beim Skripten von KDE-Kuerzeln.
    #
    # KWin bringt "Show Desktop" schon mit; nur der Dateimanager fehlt.
    return Antwort(
        Stand.UMSETZBAR,
        (
            _schreibe(
                "kglobalshortcutsrc",
                ("services", "org.kde.dolphin.desktop"),
                "_launch",
                "Meta+E,none,Dolphin",
                "Super+E öffnet Dolphin",
            ),
        ),
    )


HANDLER = {
    "taskleiste_unten": taskleiste_unten,
    "startmenue_mit_programmliste": startmenue_mit_programmliste,
    "fensterknoepfe_rechts": fensterknoepfe_rechts,
    "alt_tab_einzelne_fenster": alt_tab_einzelne_fenster,
    "fenster_an_den_rand": fenster_an_den_rand,
    "dateimanager_doppelklick": dateimanager_doppelklick,
    "dateimanager_liste": dateimanager_liste,
    "schreibtisch_symbole": schreibtisch_symbole,
    "tastenkuerzel": tastenkuerzel,
}
