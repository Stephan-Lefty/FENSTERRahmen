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

from .backend import LEISTE_UNTEN, LEISTENPLAETZE, STIL_LINKS, STIL_MITTIG, STILE

ORIGINAL = "original"


def _datenordner() -> Path:
    basis = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return Path(basis) / "fensterwechsel"


def standdatei() -> Path:
    return _datenordner() / "stand"


def lies_stand() -> tuple[str, str]:
    """Liefert (stil, leiste).

    stil ist ORIGINAL, STIL_LINKS oder STIL_MITTIG; leiste einer der
    vier Plaetze. Ohne Datei gilt (ORIGINAL, LEISTE_UNTEN) - wer
    FENSTERWechsel noch nie benutzt hat, sitzt vor einem
    unveraenderten Desktop.

    BEIDE Werte, nicht nur der Stil: Sonst kann ein Menueeintrag, der
    die Leiste verschiebt, den eingestellten Stil nicht behalten -
    und einer, der den Stil wechselt, nicht den Leistenplatz. Beide
    Achsen sind unabhaengig, und das muessen sie auch im Gedaechtnis
    bleiben (Stephan, 19.11.2026: "wie verschiebe ich jetzt z.B. die
    mittige Leiste nach links?").
    """
    datei = standdatei()
    if not datei.is_file():
        return ORIGINAL, LEISTE_UNTEN

    zeilen = datei.read_text(encoding="utf-8").split()
    stil = zeilen[0] if zeilen and zeilen[0] in STILE else ORIGINAL
    leiste = (
        zeilen[1] if len(zeilen) > 1 and zeilen[1] in LEISTENPLAETZE
        else LEISTE_UNTEN
    )
    return stil, leiste


def schreibe_stand(stil: str, leiste: str = LEISTE_UNTEN) -> None:
    datei = standdatei()
    datei.parent.mkdir(parents=True, exist_ok=True)
    datei.write_text(f"{stil} {leiste}\n", encoding="utf-8")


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
# "FENSTERWechsel: Win..." uebrig - zweimal dasselbe, nicht
# unterscheidbar (Stephan, 19.11.2026, mit Bildschirmfoto).
#
# Deshalb zweierlei: die Kurzform "FW:" UND das Unterscheidende so
# weit vorn wie moeglich. Was hinten abgeschnitten wird, darf nicht
# die Information sein, auf die es ankommt.
#
# KEIN FREMDER MARKENNAME in den Namen (Stephan, 19.11.2026).
# Markenrecht unterscheidet zwei Arten der Nennung: Beschreibend
# ("fuer Leute, die von X umsteigen") ist zulaessig, das ist eine
# Tatsachenbehauptung ueber die Zielgruppe. Als PRODUKTBEZEICHNUNG -
# ein Menueeintrag namens "X-Stil" - wirkt es wie eine
# Herkunftsangabe, und das ist das Heikle.
#
# Eine Abkuerzung hilft dabei nicht: Wer eine Marke abkuerzt, benutzt
# sie trotzdem. "Klassisch" und "Modern" beschreiben, was die Stile
# tun, und kommen ganz ohne Fremdbezug aus. Wer das Programm sucht,
# findet es ueber die README - dort steht ohne Umschweife, fuer wen
# es gedacht ist.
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
        "FW: Klassisch (am Rand)",
        "Taskleiste unten, Symbole am Rand, Startmenü mit Kategorien "
        "und vollständiger Programmliste",
        f"anwenden --wirklich --warten --stil {STIL_LINKS}",
        None,
    ),
    (
        "stil-mittig",
        "FW: Modern (zentriert)",
        "Taskleiste unten, Symbole mittig, Startmenü mit angehefteten "
        "Programmen als Kacheln",
        f"anwenden --wirklich --warten --stil {STIL_MITTIG}",
        None,
    ),
    (
        "bildschirmfoto",
        # OHNE "FW:" - das hier ist kein FENSTERWechsel-Befehl,
        # sondern ein Programm, das es sonst nirgends gibt.
        "Bildschirmfoto",
        "Bereich, Fenster oder ganzen Bildschirm aufnehmen – auch als "
        "Video",
        # Leer: Der Aufruf steht in EXTERNE_BEFEHLE.
        "",
        # Ein Symbolname, keine Datei - es gibt eines im System.
        # Geprueft in der Debian-VM: liegt in Adwaita unter
        # symbolic/legacy/ und in AdwaitaLegacy als PNG.
        "applets-screenshooter",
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
        None,
    ),
)

# KEIN Eintrag fuer den Bericht - bewusst (Stephan, 19.11.2026:
# "Braucht man den Befehl Stand anzeigen überhaupt?").
#
# Nein. Die Zielgruppe sind Umsteiger; fuer die
# ist ein Terminalfenster mit Pfeilen, Haken und Schemanamen keine
# Hilfe. Und die Information steht ohnehin auf dem Bildschirm: Wer
# die Taskleiste links sieht, hat den klassischen Stil; wer sie mittig
# sieht, den neueren; wer keine sieht, das Original.
#
# Die Hinweise auf fehlende Pakete gehen nicht verloren - die zeigt
# "anwenden" ebenfalls an. Und wer wirklich nachsehen will, hat ein
# Terminal und tippt "fensterwechsel bericht".
#
# Drei Eintraege statt vier. In einem Menue fuer Umsteiger zaehlt
# jede Zeile, die nicht da ist.


def _bilderordner() -> Path:
    """Wo die mitgelieferten Symbole liegen - im Paket, nicht im Repo."""
    return Path(__file__).parent / "bilder"


def _anwendungsordner() -> Path:
    basis = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return Path(basis) / "applications"


def eintrag_pfad(kennung: str) -> Path:
    return _anwendungsordner() / f"de.stephanlefty.FENSTERWechsel.{kennung}.desktop"


#: Eintraege, die NICHT fensterwechsel aufrufen, sondern etwas
#: anderes. Der Schluessel ist die Kennung, der Wert die Exec-Zeile.
#:
#: BILDSCHIRMFOTO
#:
#: Gefragt von Stephan am 19.11.2026: "Wo ist Bildschirmfoto als App
#: versteckt? Da komme ich nur ran, wenn ich ein Programmfenster
#: offen habe."
#:
#: Gar nicht - es gibt sie nicht. Seit GNOME 42 steckt das
#: Bildschirmfoto in der Shell selbst, hat keine .desktop-Datei und
#: taucht deshalb in keiner Programmliste auf. Erreichbar ist es
#: ueber die Druck-Taste und ueber die Schnelleinstellungen.
#:
#: Fuer Umsteiger ist das eine Luecke: Sie kennen es als Programm,
#: nicht als Taste. Dieser Eintrag schliesst sie, ohne das alte
#: gnome-screenshot nachzuinstallieren - das koennte weniger und ist
#: seit GNOME 42 abgeloest.
#:
#: UEBER DAS PORTAL, NICHT UEBER DIE SHELL.
#:
#: Die Shell hat eine Methode InteractiveScreenshot, die genau das
#: Richtige tut - und sie weist fremde Aufrufer ab:
#:
#:     GDBus.Error:org.freedesktop.DBus.Error.AccessDenied:
#:     InteractiveScreenshot is not allowed
#:
#: Das ist keine Schikane, sondern der Grund, warum es Portale gibt:
#: Ein beliebiges Programm soll den Bildschirm nicht ungefragt
#: abfotografieren koennen. Der vorgesehene Weg fuehrt ueber
#: org.freedesktop.portal.Screenshot, und das Portal oeffnet
#: dieselbe Oberflaeche der Shell.
#:
#: interactive=true ist der Unterschied zwischen "frag den Benutzer,
#: was er aufnehmen will" und "knips sofort den ganzen Bildschirm".
#: Wer auf ein Programmsymbol klickt, erwartet das Erste.
#:
#: Beide Wege wurden am 19.11.2026 in der Debian-VM ausprobiert -
#: der erste scheiterte, der zweite oeffnete das Aufnahmefenster mit
#: Auswahl, Bildschirm, Fenster und Videoaufnahme.
BILDSCHIRMFOTO_AUFRUF = (
    "gdbus call --session --dest org.freedesktop.portal.Desktop "
    "--object-path /org/freedesktop/portal/desktop "
    "--method org.freedesktop.portal.Screenshot.Screenshot "
    "'' \"{'interactive': <true>}\""
)

EXTERNE_BEFEHLE: dict[str, str] = {
    "bildschirmfoto": BILDSCHIRMFOTO_AUFRUF,
}


def eintrag_text(
    name: str, beschreibung: str, befehl: str, symbol: str, terminal: bool = True
) -> str:
    """Der Inhalt einer .desktop-Datei.

    Terminal=true ist Absicht und keine Nachlaessigkeit: Jeder dieser
    Befehle meldet, was er getan hat und was danach noch zu tun ist
    (ab- und anmelden). Ohne Fenster bliebe das unsichtbar, und der
    Benutzer saesse vor einem Desktop, der sich scheinbar nicht
    geaendert hat - genau der Fehler, den dieses Programm an anderer
    Stelle schon zweimal gemacht hat.

    KLEINGESCHRIEBEN, UND ZWAR AUSDRUECKLICH.

    Python schreibt einen Wahrheitswert als "True" und "False".
    Die XDG-Spezifikation kennt nur "true" und "false" - alles andere
    ist kein gueltiger Wert. Hier stand bis zum 19.11.2026
    f"{terminal}" und damit "Terminal=True"; aufgefallen ist es erst,
    als der erste Eintrag OHNE Terminal dazukam und ein Test die
    Kleinschreibung einforderte.

    Dass es trotzdem funktionierte, spricht fuer die Nachsicht von
    GLib und nicht fuer die Zeile.
    """
    return f"""[Desktop Entry]
Type=Application
Name={name}
Comment={beschreibung}
Exec={befehl}
Icon={symbol}
Terminal={"true" if terminal else "false"}
Categories=System;Settings;
Keywords=Umstieg;Oberfläche;Taskleiste;Startmenü;FENSTERWechsel;
"""


def index_auffrischen_befehl() -> list[str]:
    """Der Befehl, der GNOMEs Anwendungsindex neu einliest.

    DIESER SCHRITT HAT GEFEHLT, und das erklaert, warum die Uebersicht
    nach jeder Aenderung durcheinander war (Stephan, 19.11.2026:
    "Warum ist immer wieder die Uebersicht hier zerschossen?").

    Die .desktop-Dateien zu schreiben genuegt nicht. Solange
    ~/.local/share/applications/mimeinfo.cache nicht erneuert wird,
    zeigt die Oberflaeche weiter die alten Namen - umbenannte
    Eintraege erscheinen unter ihrem frueheren Namen, geloeschte
    bleiben stehen. Es sah aus, als habe das Programm die Eintraege
    kaputtgemacht; tatsaechlich hatte es nur vergessen, Bescheid zu
    sagen.

    update-desktop-database gehoert zum Paket desktop-file-utils und
    ist auf jedem Desktop vorhanden, der .desktop-Dateien kennt.
    """
    return ["update-desktop-database", str(_anwendungsordner())]


def tote_anheftungen(roh: str, vorhandene: set[str]) -> str | None:
    """Entfernt Verweise auf .desktop-Dateien, die es nicht mehr gibt.

    Wenn eine Kennung wegfaellt - so wie "bericht" am 19.11.2026 -
    zeigt die Anheftung ins Leere. Die Oberflaeche stellt so einen
    Eintrag als namenlose Kachel dar.

    Angefasst werden NUR unsere eigenen Dateien. Was sonst in der
    Liste steht, geht uns nichts an, auch wenn es ins Leere zeigt.
    """
    import re

    tot = [
        d for d in re.findall(r"'(de\.stephanlefty\.FENSTERWechsel\.[^']+)'", roh)
        if d not in vorhandene
    ]
    if not tot:
        return None

    bereinigt = roh
    for datei in tot:
        # Den ganzen Block {...} mit dieser Datei herausschneiden.
        bereinigt = re.sub(
            r"\{[^{}]*'" + re.escape(datei) + r"'[^{}]*\}\s*,?\s*",
            "",
            bereinigt,
        )
    # Ein Komma vor der schliessenden Klammer waere ungueltig.
    bereinigt = re.sub(r",\s*\]", "]", bereinigt)
    return bereinigt


#: Welche Eintraege im Urzustand sinnvoll sind.
#:
#: Wer auf der urspruenglichen Oberflaeche sitzt, hat keine Leiste,
#: die sich verschieben liesse - und braucht auch kein "zurück",
#: weil er schon dort ist. Uebrig bleiben die beiden Stile
#: (Stephan, 19.11.2026: "Bei Gnome darf eigentlich im Menü nur der
#: Wechsel auf klassisch und modern auftauchen").
#:
#: Vier Eintraege weniger im Menue sind vier Gelegenheiten weniger,
#: etwas anzuklicken, das gerade nichts tut.
IM_URZUSTAND = ("stil-links", "stil-mittig")


def passende_eintraege(stand: str) -> tuple[tuple, ...]:
    """Die Eintraege, die im jetzigen Zustand etwas bewirken."""
    if stand == ORIGINAL:
        return tuple(e for e in EINTRAEGE if e[0] in IM_URZUSTAND)
    return EINTRAEGE


def lege_menueeintraege_an(
    symbol: str, desktop: str = "GNOME", stand: str = ORIGINAL
) -> tuple[Path, ...]:
    """Schreibt die passenden Eintraege nach ~/.local/share/applications.

    desktop steht im Namen des Zurueck-Eintrags ("FW: GNOME zurück").
    Ohne ihn hiess der Eintrag nur "FW: Original" - und niemand sah
    ihm an, dass er der Weg zurueck zu GNOME ist.

    stand entscheidet, WELCHE Eintraege ueberhaupt erscheinen. Was
    gerade nichts bewirken kann, wird geloescht statt angezeigt.
    """
    ordner = _anwendungsordner()
    ordner.mkdir(parents=True, exist_ok=True)
    _entferne_abgeschaffte()

    passend = passende_eintraege(stand)

    # Alles entfernen, was im jetzigen Zustand nicht hergehoert.
    gewollt = {e[0] for e in passend}
    for kennung, *_ in EINTRAEGE:
        if kennung not in gewollt:
            pfad = eintrag_pfad(kennung)
            if pfad.is_file():
                pfad.unlink()

    angelegt = []
    for kennung, name, beschreibung, befehl, eigenes in passend:
        pfad = eintrag_pfad(kennung)
        # Drei Faelle, und die Endung entscheidet:
        #
        #   "x.png"  eine Datei im Bilderordner
        #   "x"      ein Symbolname aus dem Symbolsatz des Systems
        #   None     das Programmsymbol
        #
        # Der mittlere Fall kam mit dem Bildschirmfoto dazu: Dafuer
        # gibt es ein passendes Symbol im System, und ein eigenes
        # danebenzulegen hiesse, dasselbe Bild ein zweites Mal zu
        # pflegen - in einer anderen Aufloesung als der Rest.
        if not eigenes:
            bild = symbol
        elif eigenes.endswith(".png"):
            bild = str(_bilderordner() / eigenes)
        else:
            bild = eigenes

        # Fremde Befehle laufen ohne Terminalfenster - sie öffnen
        # ihre eigene Oberfläche und melden nichts.
        if kennung in EXTERNE_BEFEHLE:
            zeile, terminal = EXTERNE_BEFEHLE[kennung], False
        else:
            zeile, terminal = f"fensterwechsel {befehl}", True

        pfad.write_text(
            eintrag_text(
                name.format(desktop=desktop), beschreibung, zeile, bild, terminal
            ),
            encoding="utf-8",
        )
        pfad.chmod(0o644)
        angelegt.append(pfad)
    return tuple(angelegt)


#: Eintraege, die es einmal gab und nicht mehr gibt. Sie werden bei
#: jedem Anlegen mit entfernt - sonst bliebe bei jemandem, der eine
#: aeltere Fassung benutzt hat, eine Leiche im Menue stehen.
ABGESCHAFFT = (
    "bericht",
    # Die vier einzelnen Leistenplaetze - ersetzt durch den einen
    # Eintrag, der dash-to-panels eigenen Dialog oeffnet.
    "leiste-unten",
    "leiste-oben",
    "leiste-links",
    "leiste-rechts",
    # Auch der eine Sammel-Eintrag, der sie ersetzen sollte. Stephan
    # hat die Frage zu Ende gedacht (19.11.2026): "Also brauchen wir
    # bei FENSTERWechsel nur klassisch, modern und Gnome."
    #
    # Richtig. Wer die Leiste verschieben will, erreicht
    # dash-to-panels Einstellungen mit einem Rechtsklick auf die
    # Leiste. Ein eigener Menueeintrag dafuer waere ein Wegweiser zu
    # einer Tuer, vor der man ohnehin steht.
    "leiste-einstellen",
)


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


# ------------------------------------------------- Gruppe in der Übersicht
#
# GNOMEs Programmübersicht kann Einträge zu einer Gruppe zusammenfassen.
# Stephan hat das am 19.11.2026 von Hand gemacht und den Weg damit
# gezeigt - gespeichert wird es in dconf unter
# org/gnome/desktop/app-folders/folders/<kennung>.
#
# Feste Kennung statt der zufälligen UUID, die GNOME selbst vergibt:
# Nur so lässt sich die Gruppe beim Entfernen wiederfinden.
#
# Das ersetzt das "FW:" im Namen NICHT. Die Gruppe gibt es nur in
# GNOMEs eigener Übersicht; im ArcMenu stehen die Einträge weiterhin
# flach unter Systemwerkzeuge, und dort trägt das Präfix.

GRUPPE = "fensterwechsel"
GRUPPE_PFAD = f"/org/gnome/desktop/app-folders/folders/{GRUPPE}/"


def gruppe_schritte(desktop: str = "gnome") -> list[list[str]]:
    """Befehle, die die Gruppe anlegen. Leer, wenn nicht GNOME.

    Gibt Befehle zurück statt sie auszuführen - wie die Backends
    auch. So lässt sich der Trockenlauf ohne Sonderweg abbilden.
    """
    if desktop != "gnome":
        return []

    dateien = ", ".join(f"'{eintrag_pfad(k).name}'" for k, *_ in EINTRAEGE)
    schema = "org.gnome.desktop.app-folders.folder"
    return [
        ["gsettings", "set", f"{schema}:{GRUPPE_PFAD}", "name", "FENSTERWechsel"],
        ["gsettings", "set", f"{schema}:{GRUPPE_PFAD}", "translate", "false"],
        ["gsettings", "set", f"{schema}:{GRUPPE_PFAD}", "apps", f"[{dateien}]"],
    ]


def fremde_dopplungen(dconf_abzug: str) -> list[str]:
    """Findet Gruppen, die dasselbe enthalten wie unsere.

    GNOME legt beim Zusammenfassen per Maus eine Gruppe mit zufälliger
    UUID an. Wer das von Hand gemacht hat und danach FENSTERWechsel
    laufen lässt, hat zwei Gruppen gleichen Namens mit demselben
    Inhalt nebeneinander (Stephan, 19.11.2026: "aber nicht sauber").

    Erkannt werden sie daran, dass sie unsere .desktop-Dateien
    enthalten - nicht am Namen. Eine Gruppe, die jemand "Umschalten"
    genannt und mit unseren Einträgen gefüllt hat, ist genauso eine
    Dopplung.
    """
    gefunden = []
    kennung = None
    hat_unsere = False

    for zeile in dconf_abzug.splitlines():
        zeile = zeile.strip()
        if zeile.startswith("[folders/"):
            if kennung and hat_unsere and kennung != GRUPPE:
                gefunden.append(kennung)
            kennung = zeile[len("[folders/"):].rstrip("]/")
            hat_unsere = False
        elif zeile.startswith("apps=") and "de.stephanlefty.FENSTERWechsel." in zeile:
            hat_unsere = True

    if kennung and hat_unsere and kennung != GRUPPE:
        gefunden.append(kennung)
    return gefunden


def gruppe_eintragen(vorhandene: list[str]) -> list[str] | None:
    """Ergänzt die Gruppe in folder-children - ohne die anderen zu verlieren.

    Die Liste zu überschreiben statt zu ergänzen würde System,
    Utilities und was der Benutzer sonst angelegt hat mitreißen.
    None heißt: steht schon drin, nichts zu tun.
    """
    if GRUPPE in vorhandene:
        return None
    return [*vorhandene, GRUPPE]


# ----------------------------------------------- Anheften im Startmenü
#
# ArcMenus Kachel-Layout zeigt oben "Angeheftet". Dort standen bis
# zum 19.11.2026 nur Firefox, Dateien, Terminal und ArcMenus eigene
# Einstellungen - Letztere ohne Symbol, weil sie auf ein internes
# Icon zeigen, das die Oberfläche nicht findet.
#
# Stephan wollte die FENSTERWechsel-Befehle dort haben. Sie bringen
# ihr Symbol aus der .desktop-Datei mit, also erscheint es auch.

#: Welche Eintraege im Startmenue angeheftet werden.
#:
#: NICHT alle sieben. Die Spalte "Angeheftet" ist schmal; mit sieben
#: eigenen Eintraegen darin werden die Namen abgeschnitten - aus
#: "Dateien" wird "ateien" (Stephan, 19.11.2026, mit Bildschirmfoto).
#:
#: Angeheftet gehoert, was man oft braucht: die beiden Stile und der
#: Weg zurueck. Wo die Leiste sitzt, stellt man einmal ein - diese
#: vier Eintraege stehen unter "Alle Anwendungen" und in der Gruppe.
#:
#: Stephan: "Dann wirkt das Windows 11 Menü aufgeräumter." Genau
#: darum geht es - das Startmenue ist kein Inhaltsverzeichnis des
#: Programms, sondern die Stelle, an der man schnell etwas erreicht.
ANHEFTEN = ("stil-links", "stil-mittig", "original")


#: Die Kennung von ArcMenus eigenem Einstellungs-Eintrag.
ARCMENU_EINTRAG = "gnome-extensions prefs arcmenu@arcmenu.com"


def entferne_arcmenu_eintrag(roh: str) -> str | None:
    """Nimmt ArcMenus Einstellungs-Eintrag aus den Anheftungen.

    Er stand dort ab Werk und war an zwei Stellen kaputt: 'icon'
    zeigte auf ArcMenu_ArcMenuIcon, eine Datei, die es nirgends gibt,
    und 'name' fehlte zeitweise ganz - dann zeigte die Oberflaeche
    den Kopf der Uebersetzungsdatei an ("Project-Id-Version: Arc
    Menu / ...").

    Erst habe ich versucht, beides zu flicken. Stephan hat die
    bessere Antwort gegeben (19.11.2026): "ArcMenü kann auch aus den
    angehefteten raus!"

    Er hat recht. Ein Eintrag namens "ArcMenu-Einstellungen" gehoert
    nicht in das Startmenue von jemandem, der gerade erst umsteigt -
    und was nicht da ist, kann auch nicht kaputt dargestellt werden.
    Erreichbar bleibt er ueber "Alle Anwendungen".

    Angefasst wird nur dieser eine Eintrag. None heisst: war nicht da.
    """
    import re

    if ARCMENU_EINTRAG not in roh:
        return None

    bereinigt = re.sub(
        r"\{[^{}]*" + re.escape(ARCMENU_EINTRAG) + r"[^{}]*\}\s*,?\s*",
        "",
        roh,
    )
    # Ein Komma vor der schliessenden Klammer waere ungueltig.
    bereinigt = re.sub(r",\s*\]", "]", bereinigt)
    return bereinigt


def anheften(roh: str) -> str | None:
    """Ergänzt die eigenen Einträge in der Anheftungsliste.

    Bekommt den GVariant-TEXT und gibt den neuen Text zurück, nicht
    eine Liste von Kennungen. Das ist der Kern der Sache:

    Der erste Versuch las nur die ids heraus und baute daraus eine
    neue Liste - und warf dabei alle anderen Felder weg. Aus

        {'id': '...', 'name': 'ArcMenu Settings', 'icon': '...'}

    wurde {'id': '...'}. Ohne Namen zeigte ArcMenu den Kopf seiner
    Übersetzungsdatei an: "Project-Id-Version: Ar..." (Stephan,
    19.11.2026, mit Bildschirmfoto).

    Damit war genau die Regel verletzt, die zwei Absätze weiter oben
    steht: ergänzen, nicht ersetzen. Sie gilt nicht nur für die
    Liste, sondern für jeden Eintrag darin.

    Jetzt bleiben die vorhandenen Blöcke unangetastet, und die
    eigenen werden hinten angehängt.

    None heißt: steht schon alles drin.
    """
    eigene = [eintrag_pfad(k).name for k, *_ in EINTRAEGE if k in ANHEFTEN]
    fehlende = [e for e in eigene if e not in roh]
    if not fehlende:
        return None

    neue = ", ".join("{'id': '" + e + "'}" for e in fehlende)
    bestand = roh.strip()

    # Leere Liste? Dann gibt es nichts zu erhalten.
    if bestand in ("[]", "@aa{ss} []", ""):
        return "[" + neue + "]"

    # Sonst vor der schliessenden Klammer einhaengen - der Bestand
    # bleibt Zeichen fuer Zeichen, wie er war.
    schluss = bestand.rfind("]")
    if schluss == -1:
        return "[" + neue + "]"
    return bestand[:schluss].rstrip().rstrip(",") + ", " + neue + "]"
