"""Welcher Stil gerade eingestellt ist - und die Menüeinträge dafür.

Der Umschalter braucht eine Antwort auf "wo stehen wir gerade?". Die
Alternative waere, den Desktop zu befragen (sind die Erweiterungen an?
steht ArcMenu auf Mint?) - das klingt eleganter und ist es nicht: Ein
halb umgestellter Zustand, etwa nach einem abgebrochenen Lauf, waere
nicht eindeutig zuzuordnen, und der Umschalter wuerde raten.

Eine Datei, in der steht, was zuletzt gemacht wurde, ist ehrlicher.
"""

from __future__ import annotations

import os
from pathlib import Path

from .backend import STIL_LINKS, STIL_MITTIG

ORIGINAL = "original"


def _datenordner() -> Path:
    basis = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return Path(basis) / "fensterwechsel"


def standdatei() -> Path:
    return _datenordner() / "stand"


def lies_stand() -> str:
    """Liefert ORIGINAL, STIL_LINKS oder STIL_MITTIG.

    Ohne Datei gilt ORIGINAL - wer FENSTERWechsel noch nie benutzt
    hat, sitzt vor einem unveraenderten Desktop.
    """
    datei = standdatei()
    if not datei.is_file():
        return ORIGINAL
    inhalt = datei.read_text(encoding="utf-8").strip()
    return inhalt if inhalt in (STIL_LINKS, STIL_MITTIG) else ORIGINAL


def schreibe_stand(wert: str) -> None:
    datei = standdatei()
    datei.parent.mkdir(parents=True, exist_ok=True)
    datei.write_text(f"{wert}\n", encoding="utf-8")


# ---------------------------------------------------------- Menüeinträge
#
# Vier Eintraege statt eines Umschalters, und zwar mit gemeinsamem
# Namensanfang "FENSTERWechsel: ". Gruende:
#
# 1. Ein echtes Untermenue braeuchte eine .directory- plus eine
#    .menu-Datei nach der XDG-Menuespezifikation. Das ist fragil, und
#    ob ArcMenu es anzeigt, haengt am Layout.
# 2. Ein einzelner Umschalter, der durchrotiert, zwingt zum Raten:
#    Beim Klick weiss man nicht, wo man landet. Vier Eintraege sagen,
#    was sie tun.
#
# Categories=System;Settings; laesst sie unter "Systemwerkzeuge"
# erscheinen. Utility waere "Zubehoer" - die falsche Schublade fuer
# etwas, das den ganzen Schreibtisch umstellt.

# DIE NAMEN MUESSEN KURZ SEIN, und zwar kuerzer als es aussieht.
#
# Im Startmenue steht fuer einen Eintrag rund eine Handbreit Platz;
# alles darueber wird mit "..." abgeschnitten. Mit dem ausgeschriebenen
# "FENSTERWechsel:" davor blieb bei zwei Eintraegen genau
# "FENSTERWechsel: Windows..." uebrig - zweimal dasselbe, nicht
# unterscheidbar (Stephan, 19.11.2026, mit Bildschirmfoto).
#
# Deshalb zweierlei: die Kurzform "FW:" UND das Unterscheidende so
# weit vorn wie moeglich. Was hinten abgeschnitten wird, darf nicht
# die Information sein, auf die es ankommt.
#
# Ein Zeilenumbruch nach dem Doppelpunkt waere die andere Moeglichkeit
# gewesen und geht nicht: .desktop-Dateien sind zeilenbasiert
# (Schluessel=Wert je Zeile), ein \n im Name-Wert zerreisst die Datei.
#
# Die ausfuehrliche Erklaerung steckt im Comment-Feld - das zeigt die
# Oberflaeche als Hinweis beim Darueberfahren, dort ist Platz.
EINTRAEGE = (
    (
        "stil-links",
        "FW: Windows (links)",
        "Taskleiste unten, Symbole links, Startmenü mit Kategorien "
        "und vollständiger Programmliste",
        f"anwenden --wirklich --warten --stil {STIL_LINKS}",
    ),
    (
        "stil-mittig",
        "FW: Windows 11 (mittig)",
        "Taskleiste unten, Symbole mittig, Startmenü mit angehefteten "
        "Programmen als Kacheln",
        f"anwenden --wirklich --warten --stil {STIL_MITTIG}",
    ),
    (
        "original",
        # {desktop} wird beim Anlegen ersetzt - der Eintrag heisst
        # also "FW: GNOME zurück" oder "FW: Plasma zurück", je
        # nachdem, was laeuft.
        #
        # Vorher hiess er nur "FW: Original", und Stephan fragte zu
        # Recht, was das bedeuten soll und wo der GNOME-Befehl sei
        # (19.11.2026). Der Eintrag WAR der GNOME-Befehl - man sah es
        # ihm nur nicht an.
        "FW: {desktop} zurück",
        "Stellt den Zustand von vor der ersten Umstellung wieder her – "
        "das sind Ihre eigenen Einstellungen, nicht die ab Werk",
        "zurueck --warten",
    ),
)

# KEIN Eintrag fuer den Bericht - bewusst (Stephan, 19.11.2026:
# "Braucht man den Befehl Stand anzeigen überhaupt?").
#
# Nein. Die Zielgruppe sind Leute, die von Windows kommen; fuer die
# ist ein Terminalfenster mit Pfeilen, Haken und Schemanamen keine
# Hilfe. Und die Information steht ohnehin auf dem Bildschirm: Wer
# die Taskleiste links sieht, hat den Windows-Stil; wer sie mittig
# sieht, den von Windows 11; wer keine sieht, das Original.
#
# Die Hinweise auf fehlende Pakete gehen nicht verloren - die zeigt
# "anwenden" ebenfalls an. Und wer wirklich nachsehen will, hat ein
# Terminal und tippt "fensterwechsel bericht".
#
# Drei Eintraege statt vier. In einem Menue fuer Umsteiger zaehlt
# jede Zeile, die nicht da ist.


def _anwendungsordner() -> Path:
    basis = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return Path(basis) / "applications"


def eintrag_pfad(kennung: str) -> Path:
    return _anwendungsordner() / f"de.stephanlefty.FENSTERWechsel.{kennung}.desktop"


def eintrag_text(name: str, beschreibung: str, befehl: str, symbol: str) -> str:
    """Der Inhalt einer .desktop-Datei.

    Terminal=true ist Absicht und keine Nachlaessigkeit: Jeder dieser
    Befehle meldet, was er getan hat und was danach noch zu tun ist
    (ab- und anmelden). Ohne Fenster bliebe das unsichtbar, und der
    Benutzer saesse vor einem Desktop, der sich scheinbar nicht
    geaendert hat - genau der Fehler, den dieses Programm an anderer
    Stelle schon zweimal gemacht hat.
    """
    return f"""[Desktop Entry]
Type=Application
Name={name}
Comment={beschreibung}
Exec=fensterwechsel {befehl}
Icon={symbol}
Terminal=true
Categories=System;Settings;
Keywords=Windows;GNOME;Plasma;Umstieg;Oberfläche;FENSTERWechsel;
"""


def lege_menueeintraege_an(symbol: str, desktop: str = "GNOME") -> tuple[Path, ...]:
    """Schreibt die vier Eintraege nach ~/.local/share/applications.

    desktop steht im Namen des Zurueck-Eintrags ("FW: GNOME zurück").
    Ohne ihn hiess der Eintrag nur "FW: Original" - und niemand sah
    ihm an, dass er der Weg zurueck zu GNOME ist.
    """
    ordner = _anwendungsordner()
    ordner.mkdir(parents=True, exist_ok=True)
    _entferne_abgeschaffte()
    angelegt = []
    for kennung, name, beschreibung, befehl in EINTRAEGE:
        pfad = eintrag_pfad(kennung)
        pfad.write_text(
            eintrag_text(name.format(desktop=desktop), beschreibung, befehl, symbol),
            encoding="utf-8",
        )
        pfad.chmod(0o644)
        angelegt.append(pfad)
    return tuple(angelegt)


#: Eintraege, die es einmal gab und nicht mehr gibt. Sie werden bei
#: jedem Anlegen mit entfernt - sonst bliebe bei jemandem, der eine
#: aeltere Fassung benutzt hat, eine Leiche im Menue stehen.
ABGESCHAFFT = ("bericht",)


def entferne_menueeintraege() -> int:
    entfernt = 0
    for kennung in (*(e[0] for e in EINTRAEGE), *ABGESCHAFFT):
        pfad = eintrag_pfad(kennung)
        if pfad.is_file():
            pfad.unlink()
            entfernt += 1
    return entfernt


def _entferne_abgeschaffte() -> None:
    for kennung in ABGESCHAFFT:
        pfad = eintrag_pfad(kennung)
        if pfad.is_file():
            pfad.unlink()
