"""Den Zustand vorher wegschreiben - und zurueckholen koennen.

Ein Programm, das die Oberflaeche umbaut, ueber die der Benutzer es
bedient, braucht einen Rueckweg. Sonst ist der erste Fehlschlag auch
der letzte: Wer die Taskleiste verloren hat, findet das Terminal nicht
mehr, mit dem er sie zurueckholen koennte.

Die Sicherung ist deshalb kein Zusatz, sondern laeuft vor jedem Lauf -
ohne Schalter, der das abstellt.
"""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

# Plasmas Einstellungen liegen in mehreren Dateien. Die hier fassen
# alles an, was dieses Programm aendert - mehr zu sichern waere
# Beruhigung, nicht Vorsorge.
PLASMA_DATEIEN = ("kdeglobals", "dolphinrc", "kglobalshortcutsrc", "kwinrc")

# Die dconf-Pfade, die das GNOME-Backend anfasst.
#
# Sie werden beim Zurueckholen ZUERST GELOESCHT und danach aus dem
# Abzug wiederhergestellt. Das ist noetig, weil "dconf load" nur
# setzt, was in der Datei steht - ein Schluessel, der vorher gar nicht
# gesetzt war und erst durch FENSTERRahmen entstanden ist, steht dort
# nicht und bliebe stehen.
#
# Gefunden am 19.11.2026, gemeldet von Stephan ("zurueck funktioniert
# nicht, auch nicht mit ab- und anmelden"): org.gnome.shell
# enabled-extensions war vor dem Lauf leer (Vorgabe), taucht deshalb
# im Abzug nicht auf - und die vier Erweiterungen blieben nach dem
# Zurueckholen eingeschaltet. Derselbe Fall wie bei Plasma mit
# "dolphinrc gab es vorher nicht", nur in dconf statt in Dateien.
#
# Loeschen UND laden ergibt zusammen den Ausgangszustand: Was vorher
# gesetzt war, steht im Abzug und kommt zurueck; was nicht drinsteht,
# war vorher auf der Vorgabe und ist es danach wieder.
#
# /org/gnome/desktop/background/ FEHLT HIER MIT ABSICHT.
#
# "anwenden" setzt das Hintergrundbild nur in drei Faellen: Es gibt
# keines, der Pfad zeigt ins Leere, oder es ist schon eines von uns
# (siehe darf_setzen() in gnome.py). Wer sich ein eigenes Bild
# ausgesucht hat, behaelt es ohnehin.
#
# Stuende der Pfad hier, hiesse "zurueck" fuer die uebrigen: zurueck
# zu LEER oder zu einem Pfad, der ins Leere zeigt. GNOME zeigt dann
# die Grundfarbe, meist Weiss, und sagt nicht warum - genau der
# Fehler, der am 20.11.2026 gemeldet wurde.
#
# Ein funktionierendes Bild stehen zu lassen ist das kleinere Uebel.
# Damit sich niemand wundert, sagt "zurueck" es auch (siehe
# __main__.py).
GNOME_PFADE = (
    "/org/gnome/shell/",
    "/org/gnome/desktop/wm/preferences/",
    "/org/gnome/desktop/wm/keybindings/",
    "/org/gnome/nautilus/preferences/",
    "/org/gnome/settings-daemon/plugins/media-keys/",
)


def sicherungsordner() -> Path:
    """~/.local/share/fensterrahmen/sicherung - nach XDG, nicht ~/."""
    basis = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return Path(basis) / "fensterrahmen" / "sicherung"


@dataclass(frozen=True)
class Sicherung:
    ordner: Path
    dateien: tuple[Path, ...]

    @property
    def leer(self) -> bool:
        return not self.dateien


def sichere_gnome(ziel: Path, ausfuehren=None) -> Sicherung:
    """Schreibt die komplette dconf-Datenbank weg.

    'dconf dump /' statt einzelner Schluessel: Der Rueckweg soll auch
    dann noch funktionieren, wenn eine spaetere Fassung von
    FENSTERRahmen mehr Schluessel anfasst als diese hier.
    """
    # Spaet binden, siehe hole_gnome_zurueck().
    if ausfuehren is None:
        ausfuehren = subprocess.run

    ziel.mkdir(parents=True, exist_ok=True)
    datei = ziel / "dconf-vorher.ini"
    ergebnis = ausfuehren(
        ["dconf", "dump", "/"], capture_output=True, text=True, timeout=30
    )
    if ergebnis.returncode != 0:
        raise RuntimeError(
            "dconf dump ist fehlgeschlagen - ohne Sicherung wird nichts "
            f"geändert. Meldung: {ergebnis.stderr.strip()}"
        )
    datei.write_text(ergebnis.stdout, encoding="utf-8")
    return Sicherung(ziel, (datei,))


#: Wo die eigene Erweiterung ihre Einstellungen ablegt. Derselbe
#: Pfad wie im Schema - ein zweiter Ort waere eine zweite Wahrheit.
EIGENER_PFAD = "/org/gnome/shell/extensions/fensterleiste/"


def _lies_eigene_einstellungen(ausfuehren) -> str:
    """Die eigenen Einstellungen als dconf-Abzug, oder leer.

    Leer ist der Normalfall und kein Fehler: Vor der ersten
    Aenderung steht dort nichts, und wer die Erweiterung gar nicht
    hat, hat auch keinen Pfad.
    """
    try:
        ergebnis = ausfuehren(
            ["dconf", "dump", EIGENER_PFAD],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except Exception:
        return ""
    if ergebnis.returncode != 0:
        return ""
    return ergebnis.stdout or ""


def _schreib_eigene_einstellungen(abzug: str, ausfuehren) -> None:
    """Zurueckschreiben, was vor dem Leeren dastand.

    Ein leerer Abzug wird uebergangen: "dconf load" mit leerer
    Eingabe tut nichts, aber ein Aufruf, der nichts tut, steht
    hinterher trotzdem im Protokoll und laedt zu der Frage ein, was
    er dort soll.
    """
    if not abzug.strip():
        return
    try:
        ausfuehren(
            ["dconf", "load", EIGENER_PFAD],
            input=abzug,
            text=True,
            capture_output=True,
            timeout=30,
        )
    except Exception:
        # Die eigenen Einstellungen zu verlieren ist aergerlich. Den
        # Rueckweg daran scheitern zu lassen waere schlimmer: Dann
        # saesse jemand vor einer Oberflaeche, die er loswerden
        # wollte.
        pass


def hole_gnome_zurueck(
    ordner: Path, ausfuehren=None
) -> tuple[int, int]:
    """Spielt den dconf-Abzug zurueck. Liefert (geleert, geladen).

    Zwei Schritte, und die Reihenfolge ist zwingend:

    1. Die Pfade aus GNOME_PFADE leeren (dconf reset -f).
    2. Den Abzug laden.

    Nur zu laden genuegt nicht - siehe die Begruendung bei
    GNOME_PFADE. Nur zu leeren waere noch schlimmer: Dann waeren auch
    die Einstellungen weg, die der Benutzer vor dem Lauf selbst
    gemacht hat.
    """
    # ausfuehren wird SPAET gebunden, nicht als Vorgabewert.
    #
    # "def f(..., ausfuehren=subprocess.run)" zurrt die Funktion beim
    # Import fest. Ein monkeypatch auf subprocess.run greift danach
    # nicht mehr - der Test patcht ins Leere und prueft in
    # Wirklichkeit den Rechner. Genau so war der CI-Lauf seit dem
    # 21.11.2026 rot, ohne dass es lokal auffiel.
    if ausfuehren is None:
        ausfuehren = subprocess.run

    abzug = ordner / "dconf-vorher.ini"

    # OHNE ABZUG WIRD TROTZDEM ZURUECKGEHOLT - nur eben auf die
    # Werkseinstellung statt auf die eigenen Einstellungen.
    #
    # Der Grund ist der Zweck dieses Befehls: Jemand sitzt vor einer
    # Oberflaeche, mit der er nicht zurechtkommt, und will sie los
    # sein. "Keine Sicherung gefunden" ist in dem Moment die
    # nutzloseste aller Antworten.
    #
    # Das Leeren der Pfade allein liefert ein sauberes GNOME; der
    # Abzug ist die Kuer, nicht die Pflicht.
    hat_abzug = abzug.is_file()

    # Die eigenen Einstellungen ueber das Leeren hinwegretten.
    #
    # Sie liegen unter /org/gnome/shell/extensions/fensterleiste/ -
    # dem ueblichen Ort fuer eine Erweiterung und damit mitten in
    # /org/gnome/shell/, das gleich geleert wird. Ohne diese beiden
    # Zeilen waere eine eingestellte Leistenfarbe nach einem Ausflug
    # zu GNOME wieder weg.
    #
    # Das waere falsch: Der Wechsel der Oberflaeche ist kein
    # Zuruecksetzen der Vorlieben. Wer zurueckkommt, soll seine Leiste
    # so vorfinden, wie er sie eingerichtet hat.
    eigene = _lies_eigene_einstellungen(ausfuehren)

    geleert = 0
    for pfad in GNOME_PFADE:
        ergebnis = ausfuehren(
            ["dconf", "reset", "-f", pfad], capture_output=True, text=True, timeout=30
        )
        if ergebnis.returncode == 0:
            geleert += 1

    if not hat_abzug:
        _schreib_eigene_einstellungen(eigene, ausfuehren)
        return geleert, 0

    with abzug.open("rb") as quelle:
        ergebnis = ausfuehren(["dconf", "load", "/"], stdin=quelle, timeout=60)
    if ergebnis.returncode != 0:
        raise RuntimeError("dconf load ist fehlgeschlagen")

    # NACH dem Laden, nicht davor: Der Abzug stammt aus der Zeit vor
    # dem ersten Umstellen und enthaelt die eigenen Einstellungen
    # entweder gar nicht oder in einem aelteren Stand. Zuerst
    # geschrieben, wuerde er sie gleich wieder ueberschreiben.
    _schreib_eigene_einstellungen(eigene, ausfuehren)

    return geleert, 1


def hole_plasma_zurueck(ordner: Path, ziel: Path | None = None) -> tuple[int, int]:
    """Spielt die Dateikopien zurueck.

    Liefert (zurueckgespielt, geloescht).

    Der zweite Wert ist der Grund, warum diese Funktion ueberhaupt
    noetig ist und nicht einfach "cp -r" reicht: Plasma legt seine
    Konfigurationsdateien erst an, wenn eine Einstellung vom Standard
    abweicht. Eine Datei, die es vor dem Lauf NICHT gab, muss beim
    Zurueckholen geloescht werden - nicht wiederhergestellt. Sonst
    bleibt eine Datei zurueck, die FENSTERRahmen selbst erzeugt hat,
    und der Zustand ist nicht der von vorher.

    Diese Merkzettel legt sichere_plasma() als "<name>.gab-es-nicht" ab.
    """
    ziel = ziel or Path(
        os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    )
    zurueckgespielt = 0
    geloescht = 0

    for name in PLASMA_DATEIEN:
        kopie = ordner / name
        merkzettel = ordner / f"{name}.gab-es-nicht"
        am_ziel = ziel / name

        if kopie.is_file():
            am_ziel.parent.mkdir(parents=True, exist_ok=True)
            am_ziel.write_bytes(kopie.read_bytes())
            zurueckgespielt += 1
        elif merkzettel.is_file() and am_ziel.is_file():
            am_ziel.unlink()
            geloescht += 1

    return zurueckgespielt, geloescht


def sichere_plasma(ziel: Path, quelle: Path | None = None) -> Sicherung:
    """Kopiert die Konfigurationsdateien, die wir anfassen.

    Fehlende Dateien sind kein Fehler: Plasma legt sie erst an, wenn
    eine Einstellung vom Standard abweicht. Eine Datei, die es nicht
    gibt, wird beim Zurueckholen geloescht - das ist der richtige
    Gegenwert zu "gab es vorher nicht".
    """
    quelle = quelle or Path(
        os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    )
    ziel.mkdir(parents=True, exist_ok=True)
    gesichert: list[Path] = []

    for name in PLASMA_DATEIEN:
        herkunft = quelle / name
        kopie = ziel / name
        if herkunft.is_file():
            kopie.write_bytes(herkunft.read_bytes())
            gesichert.append(kopie)
        else:
            # Merkzettel: Diese Datei gab es vorher nicht.
            (ziel / f"{name}.gab-es-nicht").write_text("", encoding="utf-8")

    return Sicherung(ziel, tuple(gesichert))
