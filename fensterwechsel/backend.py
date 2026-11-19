"""Die gemeinsame Sprache der Backends.

Der Kern des Entwurfs steckt in einem Satz: **Ein Backend fuehrt nichts
aus.** Es bekommt ein Merkmal und gibt zurueck, welche Befehle noetig
waeren. Ausgefuehrt wird woanders (anwenden.py).

Das hat drei Folgen, und alle drei sind der Grund fuer den Aufwand:

1. Der Trockenlauf ist nicht nachgebaut, sondern dasselbe wie der echte
   Lauf - nur ohne den letzten Schritt. Ein Trockenlauf, der einen
   eigenen Codeweg hat, zeigt irgendwann etwas anderes als der Ernstfall.
2. Die Tests laufen ohne GNOME und ohne Plasma. GitHubs Ubuntu-Laeufer
   hat keinen Desktop; ein Backend, das selbst gsettings aufruft, waere
   dort nicht pruefbar - und damit ungeprueft.
3. Der Benutzer kann vorher lesen, was passieren wird. Bei einem
   Programm, das die Oberflaeche umbaut, ueber die er es bedient, ist
   das keine Hoeflichkeit, sondern die Voraussetzung zum Zustimmen.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Protocol


class Stand(Enum):
    """Wie ein Backend auf ein Merkmal antwortet."""

    UMSETZBAR = "umsetzbar"
    """Es gibt Schritte, und sie koennen laufen."""

    SCHON_SO = "schon so"
    """Der Desktop macht das von Haus aus. Keine Schritte, kein Mangel.

    Plasma trifft das oft. Das ist keine Luecke im Backend, sondern
    der Grund, warum Plasma fuer Umsteiger der kuerzere Weg ist.
    """

    FEHLT = "fehlt"
    """Etwas muss erst installiert werden. hinweis nennt den Befehl.

    Bewusst getrennt von NICHT_MOEGLICH: Hier kann der Benutzer etwas
    tun.
    """

    NICHT_MOEGLICH = "nicht moeglich"
    """Auf diesem Desktop nicht erreichbar, ohne zu basteln.

    Wird angezeigt, nicht verschwiegen. Eine Liste, die nur die
    Erfolge nennt, laesst den Benutzer raten, warum etwas fehlt.
    """

    UNGEPRUEFT = "ungeprueft"
    """Der Weg ist bekannt, aber nicht belegt - deshalb wird er nicht
    gegangen.

    Gibt es, weil die Alternative schlechter ist: einen geratenen
    Konfigurationsschluessel zu schreiben, der stillschweigend nichts
    tut. hinweis sagt, was zu klaeren ist, und TODO.md fuehrt es.
    """


@dataclass(frozen=True)
class Schritt:
    """Ein einzelner Befehl, der ausgefuehrt werden soll.

    befehl ist eine argv-Liste, nie eine Zeichenkette fuer die Shell.
    Pfade mit Leerzeichen gibt es hier ueberall (das Arbeitsverzeichnis
    heisst "eigene Daten"), und eine Shell-Zeichenkette ist genau die
    Stelle, an der das schiefgeht.
    """

    beschreibung: str
    befehl: tuple[str, ...]

    def __post_init__(self) -> None:
        if not self.befehl:
            raise ValueError("Ein Schritt ohne Befehl ist keiner")


@dataclass(frozen=True)
class Antwort:
    """Was ein Backend zu einem Merkmal sagt."""

    stand: Stand
    schritte: tuple[Schritt, ...] = ()
    hinweis: str = ""

    def __post_init__(self) -> None:
        if self.stand is Stand.UMSETZBAR and not self.schritte:
            raise ValueError("UMSETZBAR ohne Schritte ist widersprüchlich")
        if self.stand is not Stand.UMSETZBAR and self.schritte:
            raise ValueError(f"{self.stand.value} mit Schritten ist widersprüchlich")
        if self.stand in (Stand.FEHLT, Stand.NICHT_MOEGLICH, Stand.UNGEPRUEFT):
            if not self.hinweis:
                raise ValueError(f"{self.stand.value} braucht einen Hinweis")


#: Die zwei Spielarten des vertrauten Stils.
#:
#: LINKS  ist der klassische Stil: Startknopf und Programme am linken
#:        Rand, Startmenue mit Kategorien UND vollstaendiger
#:        Programmliste.
#: MITTIG ist der neuere Stil: Symbole in der Leistenmitte, Startmenue mit
#:        angehefteten Programmen als Raster.
#:
#: LINKS ist die Vorgabe, weil die Programmliste dort ohne weiteren
#: Klick sichtbar ist. MITTIG gibt es, weil neuere Umsteiger genau das
#: gewohnt sind - die Wahl trifft der Benutzer, nicht dieses Programm.
# "rand" und "zentriert" statt "links" und "mittig" (Stephan,
# 19.11.2026). Das beseitigt eine Doppeldeutigkeit: "links" meinte
# bisher die Anordnung der Symbole UND einen der vier Leistenplaetze.
# Zwei verschiedene Dinge unter demselben Wort sind eine Einladung
# zum Missverstaendnis - gerade in einer Kommandozeile, wo
# "--stil links --leiste links" etwas voellig anderes bedeutet als
# es aussieht.
STIL_LINKS = "rand"
STIL_MITTIG = "zentriert"
STILE = (STIL_LINKS, STIL_MITTIG)

#: Wo die Leiste sitzt. Geprueft am 19.11.2026 im Quelltext von
#: dash-to-panel (positions.js: "export const BOTTOM = 'BOTTOM'") -
#: die Werte sind die Namen selbst, in Grossbuchstaben.
#:
#: Unten ist die Vorgabe, weil die Leiste auf dem gewohnten System
#: seit jeher dort sitzt. Die anderen drei gibt es, weil manche sie
#: jeher woanders haben - auch dort laesst sich die Leiste
#: genauso verschieben.
LEISTE_UNTEN = "unten"
LEISTE_OBEN = "oben"
LEISTE_LINKS = "links"
LEISTE_RECHTS = "rechts"
LEISTENPLAETZE = (LEISTE_UNTEN, LEISTE_OBEN, LEISTE_LINKS, LEISTE_RECHTS)

#: Unsere Namen auf die von dash-to-panel.
LEISTE_NACH_D2P = {
    LEISTE_UNTEN: "BOTTOM",
    LEISTE_OBEN: "TOP",
    LEISTE_LINKS: "LEFT",
    LEISTE_RECHTS: "RIGHT",
}


class Umgebung(Protocol):
    """Was ein Backend ueber das laufende System wissen muss.

    Ein schmales Protokoll, damit die Tests es mit wenigen Zeilen
    nachstellen koennen. Alles, was hier nicht drinsteht, darf ein
    Backend nicht wissen wollen.

    Der Stil haengt hier und nicht an den Handler-Signaturen: Nur zwei
    der neun Merkmale interessieren sich dafuer, und alle achtzehn
    Funktionen um einen Parameter zu erweitern, den sechzehn davon
    ignorieren, waere Laerm.
    """

    stil: str
    leiste: str

    def befehl_da(self, name: str) -> bool:
        """Liegt das Programm im Pfad?"""
        ...

    def schema_wert(self, schema: str, schluessel: str) -> str | None:
        """Der JETZIGE Wert eines Schluessels, als Text.

        Gebraucht fuer Schluessel, die man ergaenzen statt ersetzen
        muss - etwa dash-to-panels panel-positions, wo die Kennung
        des Monitors im Schluessel steckt.
        """
        ...

    def datei_da(self, pfad: str) -> bool:
        """Gibt es diese Datei?

        Fuer Dinge, die weder Befehl noch gsettings-Schema sind - etwa
        die Symbole fuer die Menue-Kategorien, die als Dateien in einem
        Icon-Theme liegen.
        """
        ...

    def schema_werte(self, schema: str, schluessel: str) -> tuple[str, ...] | None:
        """Welche Werte erlaubt dieser gsettings-Schluessel?

        None heisst: Schema nicht gefunden (Erweiterung nicht
        installiert). Leeres Tupel heisst: gefunden, aber kein Enum.

        Das ist der Grund, warum diese Methode ueberhaupt existiert -
        siehe gnome.py, startmenue_mit_programmliste.
        """
        ...

    def schemadir_fuer(self, schema: str) -> str | None:
        """In welchem Ordner liegt dieses Schema - falls nicht im Cache?

        None heisst: im systemweiten Zwischenspeicher, gsettings
        findet es von allein.

        Ohne diese Methode waere das Programm auf Debian 13 halb
        kaputt, und zwar auf die unangenehme Art (gefunden am
        19.11.2026 beim ersten Lauf auf echtem GNOME): Die Erkennung
        fand ArcMenus Schema ueber --schemadir und meldete brav
        "Startmenue auf Layout Mint". Die ERZEUGTEN BEFEHLE trugen den
        Parameter aber nicht, und das Setzen scheiterte mit "Kein
        derartiges Schema". Der Bericht versprach also etwas, das das
        Anwenden nicht halten konnte.
        """
        ...


@dataclass
class Bericht:
    """Das Ergebnis eines ganzen Durchlaufs, je Merkmal eine Antwort."""

    desktop: str
    antworten: dict[str, Antwort] = field(default_factory=dict)

    @property
    def schritte(self) -> tuple[Schritt, ...]:
        """Alle Schritte in Katalogreihenfolge."""
        gesammelt: list[Schritt] = []
        for antwort in self.antworten.values():
            gesammelt.extend(antwort.schritte)
        return tuple(gesammelt)

    def zaehlen(self, stand: Stand) -> int:
        return sum(1 for a in self.antworten.values() if a.stand is stand)
