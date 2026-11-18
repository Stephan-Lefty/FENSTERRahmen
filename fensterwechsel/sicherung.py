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


def sicherungsordner() -> Path:
    """~/.local/share/fensterwechsel/sicherung - nach XDG, nicht ~/."""
    basis = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return Path(basis) / "fensterwechsel" / "sicherung"


@dataclass(frozen=True)
class Sicherung:
    ordner: Path
    dateien: tuple[Path, ...]

    @property
    def leer(self) -> bool:
        return not self.dateien


def sichere_gnome(ziel: Path, ausfuehren=subprocess.run) -> Sicherung:
    """Schreibt die komplette dconf-Datenbank weg.

    'dconf dump /' statt einzelner Schluessel: Der Rueckweg soll auch
    dann noch funktionieren, wenn eine spaetere Fassung von
    FENSTERWechsel mehr Schluessel anfasst als diese hier.
    """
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
