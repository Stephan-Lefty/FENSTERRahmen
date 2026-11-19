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
    # Die vier Leistenplaetze - jeder mit EIGENEM Symbol.
    #
    # Sie gab es schon einmal und flogen wieder raus, weil sieben
    # gleich aussehende Kacheln niemandem helfen (Stephan,
    # 19.11.2026: "Das verwirrt den User nur!"). Der Fehler lag aber
    # nicht an der Funktion, sondern an der Darstellung - was er
    # danach auch sagte: "Du hast bei Windows jetzt wieder rechts,
    # links und oben raus geworfen".
    #
    # Mit einem Symbol, das die Leiste an ihrem Platz zeigt, ist auf
    # einen Blick klar, was ein Eintrag tut. Das war die eigentliche
    # Antwort.
    (
        "leiste-unten",
        "FW: Leiste unten",
        "Verschiebt die Leiste an den unteren Rand – der Stil bleibt",
        "anwenden --wirklich --warten --leiste unten",
        "leiste-unten.png",
    ),
    (
        "leiste-oben",
        "FW: Leiste oben",
        "Verschiebt die Leiste an den oberen Rand – der Stil bleibt",
        "anwenden --wirklich --warten --leiste oben",
        "leiste-oben.png",
    ),
    (
        "leiste-links",
        "FW: Leiste links",
        "Stellt die Leiste senkrecht an den linken Rand – der Stil bleibt",
        "anwenden --wirklich --warten --leiste links",
        "leiste-links.png",
    ),
    (
        "leiste-rechts",
        "FW: Leiste rechts",
        "Stellt die Leiste senkrecht an den rechten Rand – der Stil bleibt",
        "anwenden --wirklich --warten --leiste rechts",
        "leiste-rechts.png",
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
        # Eigenes Symbol, wo eines hinterlegt ist - sonst das
        # Programmsymbol.
        bild = str(_bilderordner() / eigenes) if eigenes else symbol
        pfad.write_text(
            eintrag_text(name.format(desktop=desktop), beschreibung, befehl, bild),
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


#: Der Symbolname, den ArcMenu fuer seinen eigenen Eintrag einsetzt.
#:
#: Er zeigt ins Leere: Die Datei gibt es nirgends im System, weil
#: Debians Paket keine Symbole von ArcMenu mitliefert. Die Oberflaeche
#: stellt den Eintrag deshalb ohne Bild dar (Stephan, 19.11.2026:
#: "das Icon von Arc fehlt").
ARCMENU_KAPUTTES_SYMBOL = "ArcMenu_ArcMenuIcon"

#: Was stattdessen genommen wird - ein Zahnrad aus dem Icon-Theme.
#: Vorhanden, sobald adwaita-icon-theme-legacy installiert ist, und
#: inhaltlich richtig: Der Eintrag oeffnet Einstellungen.
ARCMENU_ERSATZSYMBOL = "preferences-system"


#: Die Kennung von ArcMenus eigenem Eintrag.
ARCMENU_EINTRAG = "gnome-extensions prefs arcmenu@arcmenu.com"

#: Der Name, der eingesetzt wird, wenn keiner da ist.
ARCMENU_ERSATZNAME = "ArcMenu-Einstellungen"


def repariere_arcmenu_eintrag(roh: str) -> str | None:
    """Macht ArcMenus eigenen Eintrag wieder darstellbar.

    ZWEI DINGE sind daran kaputt, und beide muessen behoben werden -
    der erste Versuch fasste nur das Symbol an und reichte nicht
    (Stephan, 19.11.2026: "Das geht auch nicht"):

    1. 'icon' zeigt auf ArcMenu_ArcMenuIcon, eine Datei, die es
       nirgends gibt. Debians Paket liefert keine Symbole der
       Erweiterung mit. Folge: Kachel ohne Bild.
    2. 'name' fehlt manchmal ganz. Dann versucht ArcMenu, einen
       leeren Text zu uebersetzen, und gettext liefert bei leerem
       msgid den KOPF der Uebersetzungsdatei zurueck. Im Menue steht
       dann "Project-Id-Version: Arc Menu / Report-Msgid-Bugs-To:
       / ...".

    EIN EINGRIFF IN FREMDE KONFIGURATION, deshalb eng gefasst:
    Angefasst wird nur dieser eine Eintrag, nur die beiden Felder,
    und nur wenn sie fehlen oder den bekannten kaputten Wert haben.
    Kennung und Position in der Liste bleiben unberuehrt.

    None heisst: nichts zu reparieren.
    """
    import re

    if ARCMENU_EINTRAG not in roh:
        return None

    # Den Block {...} mit ArcMenus Kennung herausgreifen.
    muster = re.compile(r"\{[^{}]*" + re.escape(ARCMENU_EINTRAG) + r"[^{}]*\}")
    treffer = muster.search(roh)
    if not treffer:
        return None

    block = treffer.group(0)
    neu = block

    if ARCMENU_KAPUTTES_SYMBOL in neu:
        neu = neu.replace(ARCMENU_KAPUTTES_SYMBOL, ARCMENU_ERSATZSYMBOL)
    elif "'icon'" not in neu:
        neu = neu[:-1].rstrip().rstrip(",") + f", 'icon': '{ARCMENU_ERSATZSYMBOL}'}}"

    if "'name'" not in neu:
        neu = neu[:-1].rstrip().rstrip(",") + f", 'name': '{ARCMENU_ERSATZNAME}'}}"

    if neu == block:
        return None
    return roh.replace(block, neu)


#: Alter Name, damit vorhandene Aufrufe nicht brechen.
repariere_arcmenu_symbol = repariere_arcmenu_eintrag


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
