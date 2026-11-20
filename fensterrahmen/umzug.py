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


def alte_spuren() -> list[str]:
    """Was vom alten Namen noch herumliegt. Für den Bericht."""
    gefunden = []
    basis = _datenordner()

    if (basis / "icons" / ALTER_SATZ).is_dir():
        gefunden.append(f"Symbolsatz {ALTER_SATZ}")
    if (basis / "gnome-shell" / "extensions" / ALTE_UUID).is_dir():
        gefunden.append(f"Erweiterung {ALTE_UUID}")

    anwendungen = basis / "applications"
    if anwendungen.is_dir():
        alte = list(anwendungen.glob(f"de.stephanlefty.{ALT}.*.desktop"))
        if alte:
            gefunden.append(f"{len(alte)} Menüeinträge")

    if (basis / "gnome-background-properties" / f"de.stephanlefty.{ALT}.xml").is_file():
        gefunden.append("Hintergrund-Beschreibung")

    return gefunden


def raeume_auf(ausfuehren=subprocess.run) -> list[str]:
    """Die Reste entfernen. Liefert, was getan wurde.

    DIE REIHENFOLGE IST NICHT BELIEBIG.

    Der Symbolsatz kommt zuerst, und vor dem Löschen wird
    ``icon-theme`` zurückgestellt. Andersherum zeigte die Einstellung
    für einen Moment auf einen Satz, den es nicht mehr gibt – und ein
    fehlender Symbolsatz bedeutet nicht "Standardsymbole", sondern
    gar keine.
    """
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
    alte_erweiterung = basis / "gnome-shell" / "extensions" / ALTE_UUID
    if alte_erweiterung.is_dir():
        ausfuehren(
            ["gnome-extensions", "disable", ALTE_UUID],
            capture_output=True, text=True,
        )
        shutil.rmtree(alte_erweiterung, ignore_errors=True)
        getan.append("alte Erweiterung entfernt")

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
