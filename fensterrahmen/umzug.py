"""Reste aus der Zeit vor der Umbenennung aufräumen.

Das Programm hieß bis zum 20.11.2026 FENSTERWechsel. Der neue Name
steht überall im Quelltext – aber vier Dinge liegen auf dem Rechner
des Benutzers und tragen weiter den alten:

1. Der Symbolsatz ``FENSTERWechsel-Ordner``. **Das ist das
   gefährliche.** Sein Name steht in ``icon-theme``; zeigt die
   Einstellung auf einen Satz, den es nicht mehr gibt, verschwinden
   ALLE Symbole – nicht nur die Ordner.

2. Die Erweiterung ``fensterleiste@fensterwechsel.stephanlefty.de``.
   Sie steht in ``enabled-extensions`` und liegt als Ordner da. Ohne
   Aufräumen liefe sie neben der neuen – zwei Leisten übereinander,
   genau das Problem von gestern.

3. Die Menüeinträge ``de.stephanlefty.FENSTERWechsel.*.desktop``.
   Sie blieben neben den neuen stehen, jeder Eintrag doppelt.

4. Die Hintergrund-Beschreibung gleichen Namens. Sie zeigt auf
   Bilddateien, die es nach einer Neuinstallation nicht mehr gibt.

WAS NICHT UMZIEHEN MUSS

Das Einstellungsschema heißt weiterhin
``org.gnome.shell.extensions.fensterleiste`` und liegt unter
``/org/gnome/shell/extensions/fensterleiste/`` – beides ohne den
Produktnamen. Das war beim Umbenennen die wichtigste Entscheidung:
Hätte ich es mitgezogen, wären Leistenfarbe, Sichtbarkeit und die
Belegung der rechten Maustaste beim ersten Start weg gewesen.

Ein Schema umzubenennen kostet die Einstellungen aller Benutzer.
Dafür muss es einen Grund geben, und "der Produktname steht drin"
ist keiner, wenn er gar nicht drinsteht.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

ALT = "FENSTERWechsel"
NEU = "FENSTERRahmen"

ALTE_UUID = "fensterleiste@fensterwechsel.stephanlefty.de"
ALTER_SATZ = f"{ALT}-Ordner"


def _datenordner() -> Path:
    basis = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return Path(basis)


def _eingeschaltete(ausfuehren) -> list[str]:
    """Die UUIDs aus org.gnome.shell enabled-extensions."""
    try:
        ergebnis = ausfuehren(
            ["gsettings", "get", "org.gnome.shell", "enabled-extensions"],
            capture_output=True, text=True,
        )
    except Exception:
        return []
    return re.findall(r"'([^']+)'", getattr(ergebnis, "stdout", "") or "")


def _austragen(uuid: str, ausfuehren) -> bool:
    """Eine UUID aus enabled-extensions streichen. True, wenn noetig war.

    WARUM NICHT "gnome-extensions disable": Der Befehl verlangt, dass
    es die Erweiterung gibt. Genau hier gibt es sie nicht mehr - nur
    ihren Namen in der Liste. Er antwortet dann "existiert nicht" und
    laesst den Eintrag stehen.
    """
    liste = _eingeschaltete(ausfuehren)
    if uuid not in liste:
        return False
    rest = [u for u in liste if u != uuid]
    wert = "[" + ", ".join(f"'{u}'" for u in rest) + "]"
    ausfuehren(
        ["gsettings", "set", "org.gnome.shell", "enabled-extensions", wert],
        capture_output=True, text=True,
    )
    return True


def alte_spuren(ausfuehren=None) -> list[str]:
    """Was vom alten Namen noch herumliegt. Für den Bericht."""
    # ausfuehren wird SPAET gebunden, nicht als Vorgabewert.
    #
    # "def f(..., ausfuehren=subprocess.run)" zurrt die Funktion beim
    # Import fest. Ein monkeypatch auf subprocess.run greift danach
    # nicht mehr - der Test patcht ins Leere und prueft in
    # Wirklichkeit den Rechner. Genau so war der CI-Lauf seit dem
    # 21.11.2026 rot, ohne dass es lokal auffiel.
    if ausfuehren is None:
        ausfuehren = subprocess.run

    gefunden = []
    basis = _datenordner()

    if (basis / "icons" / ALTER_SATZ).is_dir():
        gefunden.append(f"Symbolsatz {ALTER_SATZ}")
    if (basis / "gnome-shell" / "extensions" / ALTE_UUID).is_dir():
        gefunden.append(f"Erweiterung {ALTE_UUID}")
    elif ALTE_UUID in _eingeschaltete(ausfuehren):
        # DER ORDNER IST WEG, DER EINTRAG NICHT.
        #
        # Gefunden am 23.11.2026 in der Debian-VM: In
        # enabled-extensions stand die alte UUID, den Ordner gab es
        # langst nicht mehr. GNOME versucht sie bei jeder Anmeldung
        # zu laden und meldet "existiert nicht".
        gefunden.append(f"Eintrag {ALTE_UUID} (Ordner ist schon weg)")

    anwendungen = basis / "applications"
    if anwendungen.is_dir():
        alte = list(anwendungen.glob(f"de.stephanlefty.{ALT}.*.desktop"))
        if alte:
            gefunden.append(f"{len(alte)} Menüeinträge")

    if (basis / "gnome-background-properties" / f"de.stephanlefty.{ALT}.xml").is_file():
        gefunden.append("Hintergrund-Beschreibung")

    return gefunden


def raeume_auf(ausfuehren=None) -> list[str]:
    """Die Reste entfernen. Liefert, was getan wurde.

    DIE REIHENFOLGE IST NICHT BELIEBIG.

    Der Symbolsatz kommt zuerst, und vor dem Löschen wird
    ``icon-theme`` zurückgestellt. Andersherum zeigte die Einstellung
    für einen Moment auf einen Satz, den es nicht mehr gibt – und ein
    fehlender Symbolsatz bedeutet nicht "Standardsymbole", sondern
    gar keine.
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

    getan = []
    basis = _datenordner()

    # 1. Symbolsatz - erst abmelden, dann loeschen.
    alter_satz = basis / "icons" / ALTER_SATZ
    if alter_satz.is_dir():
        if _zeigt_auf(ALTER_SATZ, ausfuehren):
            ausfuehren(
                ["gsettings", "reset", "org.gnome.desktop.interface", "icon-theme"],
                capture_output=True, text=True,
            )
            getan.append("Symbolsatz zurückgestellt")
        shutil.rmtree(alter_satz, ignore_errors=True)
        getan.append(f"{ALTER_SATZ} entfernt")

    # 2. Erweiterung - erst ausschalten, dann loeschen.
    #
    # DAS AUSTRAGEN HAENGT NICHT AM ORDNER. Bis zum 23.11.2026 stand
    # beides unter derselben Bedingung: Nur wenn der Ordner noch da
    # war, wurde auch die Liste bereinigt. Wer den Ordner anders
    # losgeworden ist - durch eine Neuinstallation etwa -, behielt
    # den Eintrag fuer immer, und GNOME suchte bei jeder Anmeldung
    # eine Erweiterung, die es nicht gibt.
    alte_erweiterung = basis / "gnome-shell" / "extensions" / ALTE_UUID
    if alte_erweiterung.is_dir():
        ausfuehren(
            ["gnome-extensions", "disable", ALTE_UUID],
            capture_output=True, text=True,
        )
        shutil.rmtree(alte_erweiterung, ignore_errors=True)
        getan.append("alte Erweiterung entfernt")
    if _austragen(ALTE_UUID, ausfuehren):
        getan.append("alten Eintrag aus enabled-extensions gestrichen")

    # 3. Menueeintraege.
    anwendungen = basis / "applications"
    if anwendungen.is_dir():
        anzahl = 0
        for datei in anwendungen.glob(f"de.stephanlefty.{ALT}.*.desktop"):
            datei.unlink()
            anzahl += 1
        if anzahl:
            getan.append(f"{anzahl} alte Menüeinträge entfernt")

    # 4. Hintergrund-Beschreibung.
    beschreibung = (
        basis / "gnome-background-properties" / f"de.stephanlefty.{ALT}.xml"
    )
    if beschreibung.is_file():
        beschreibung.unlink()
        getan.append("alte Hintergrund-Beschreibung entfernt")

    # 5. Die Erweiterung des Dateimanagers.
    #
    # Gemeldet von Stephan am 20.11.2026: "Einzelne Ordner färben
    # geht nicht." Der Eintrag im Kontextmenü war da - er rief nur
    # ``fensterwechsel ordnerfarbe`` auf, einen Befehl, den es seit
    # der Umbenennung nicht mehr gibt.
    #
    # WARUM HIER UND NICHT IM INSTALLATIONSSKRIPT: Die alte Datei
    # liegt im Heimatverzeichnis des Benutzers. ``installieren.sh
    # --system`` läuft als root und sieht es nicht - es würde dort
    # suchen, wo nichts liegt, und erfolgreich nichts tun. Dieses
    # Aufräumen läuft beim ``anwenden``, also als der Benutzer, der
    # die Datei auch hat.
    alte_nautilus = (
        basis / "nautilus-python" / "extensions"
        / f"{ALT.lower()}-ordnerfarbe.py"
    )
    if alte_nautilus.is_file():
        alte_nautilus.unlink()
        # Der Zwischenspeicher gehört mit weg: Python lädt sonst
        # weiter die übersetzte Fassung der gelöschten Datei.
        zwischen = alte_nautilus.parent / "__pycache__"
        for rest in zwischen.glob(f"{alte_nautilus.stem}*.pyc"):
            rest.unlink()
        getan.append("alte Dateimanager-Erweiterung entfernt")

    return getan


def _zeigt_auf(satzname: str, ausfuehren) -> bool:
    """Steht dieser Symbolsatz gerade in icon-theme?"""
    try:
        ergebnis = ausfuehren(
            ["gsettings", "get", "org.gnome.desktop.interface", "icon-theme"],
            capture_output=True, text=True, timeout=10,
        )
    except Exception:
        return False
    return satzname in (ergebnis.stdout or "")
