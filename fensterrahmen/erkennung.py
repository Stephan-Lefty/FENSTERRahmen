"""Welcher Desktop laeuft hier - und was weiss das System ueber sich?

Zwei Dinge in einer Datei, weil sie dasselbe Problem haben: Beide muessen
in den Tests ersetzbar sein, ohne dass ein Desktop laeuft. Deshalb die
Attrappe am Ende, die auch von den Tests benutzt wird.
"""

from __future__ import annotations

import os
import shutil
import subprocess

from . import gnome
from .backend import LEISTE_UNTEN, STIL_LINKS, Bericht, Umgebung
from .merkmale import KATALOG

#: FENSTERRahmen stellt GNOME ein - und sonst nichts.
#:
#: Es gab bis zum 24.11.2026 ein zweites Backend fuer KDE Plasma. Es
#: ist entfernt worden, und der Grund steht in der Liste unten: Plasma
#: bringt sechs von neun Merkmalen ab Werk mit, und von den
#: verbleibenden drei kamen zwei gar nicht an, weil sie an laufenden
#: Diensten vorbei in Dateien geschrieben wurden.
#:
#: Ein halbes Backend ist schlechter als keines. Wer Plasma benutzt,
#: bekommt jetzt einen klaren Satz statt vier Knoepfe, von denen zwei
#: nichts tun.
BACKENDS = {
    "gnome": gnome,
}


def erkenne_desktop(umgebungsvariablen: dict[str, str] | None = None) -> str | None:
    """Liefert 'gnome' oder None.

    XDG_CURRENT_DESKTOP ist die Variable, die alle Desktops setzen; sie
    kann mehrere durch Doppelpunkt getrennte Werte enthalten
    ('ubuntu:GNOME'). Deshalb wird geteilt und nicht verglichen.

    Bewusst KEIN Rueckfall auf "wenn gnome-shell installiert ist, dann
    GNOME": Auf einem Rechner koennen beide installiert sein, und dann
    waere die Antwort geraten. Lieber None und eine klare Frage an den
    Benutzer.
    """
    umgebungsvariablen = (
        umgebungsvariablen if umgebungsvariablen is not None else dict(os.environ)
    )
    roh = umgebungsvariablen.get("XDG_CURRENT_DESKTOP", "")
    teile = [t.strip().lower() for t in roh.split(":") if t.strip()]

    for teil in teile:
        if teil in ("gnome", "gnome-classic", "unity"):
            return "gnome"

    # XDG_SESSION_DESKTOP als zweiter Versuch - manche Anmeldedienste
    # setzen nur diese.
    zweit = umgebungsvariablen.get("XDG_SESSION_DESKTOP", "").strip().lower()
    if zweit in ("gnome", "gnome-xorg"):
        return "gnome"

    return None


#: Desktops, die FENSTERRahmen nicht einstellt - und warum.
#:
#: Geprueft am 21.11.2026 an GuideOS 1.1 (Debian 13 mit Cinnamon
#: 6.4.13), nachdem Stephan gefragt hatte, ob unser Werkzeug dort
#: sauber laeuft.
#:
#: WARUM DAS HIER STEHT UND NICHT NUR "nicht erkannt": Die alte
#: Meldung schlug vor, es mit ``--desktop gnome`` zu versuchen. Auf
#: Cinnamon ergibt das einen Bericht, der ueberzeugend aussieht -
#: "4 umzustellen" - und GNOME-Schluessel in eine Sitzung schreibt,
#: die ``org.cinnamon.*`` liest. Die Einstellungen stehen dann da
#: und tun nichts. Genau der Fehlertyp, den dieses Programm sonst
#: bekaempft, nur diesmal von ihm selbst erzeugt.
#:
#: Ein Vorschlag, der ins Leere fuehrt, ist schlimmer als keiner.
BEKANNT_UNPASSEND = {
    "x-cinnamon": (
        "Cinnamon",
        "Cinnamon bringt das Gewohnte schon mit: Leiste unten, Startmenü "
        "mit Programmliste, Fensterknöpfe rechts, Alt+Tab für einzelne "
        "Fenster, Symbole auf dem Schreibtisch. Nachgesehen an GuideOS 1.1 "
        "– sechs von sieben Merkmalen stimmen ab Werk.",
    ),
    "cinnamon": ("Cinnamon", None),
    "xfce": (
        "Xfce",
        "Xfce ist ebenfalls von Haus aus klassisch aufgebaut. "
        "FENSTERRahmen kennt seine Einstellungen nicht.",
    ),
    "mate": (
        "MATE",
        "MATE ist ein Fork des klassischen GNOME 2 und bringt die "
        "gewohnte Anordnung bereits mit.",
    ),
    "lxqt": ("LXQt", None),
    "budgie": ("Budgie", None),
    "kde": (
        "KDE Plasma",
        "Plasma bringt sechs von neun Merkmalen ab Werk mit: Leiste "
        "unten, Startmenü mit Kategorien, Fensterknöpfe rechts, Alt+Tab "
        "für einzelne Fenster, Einrasten am Rand und Symbole auf dem "
        "Schreibtisch. Nachgesehen an Plasma 6.8.3. Für die drei "
        "übrigen gibt es die Systemeinstellungen – dort stehen sie an "
        "einer Stelle, die Plasma auch wirklich liest.",
    ),
    "plasma": ("KDE Plasma", None),
}


def unpassender_desktop(
    umgebungsvariablen: dict[str, str] | None = None,
) -> tuple[str, str | None] | None:
    """Ein bekannter Desktop, den wir bewusst nicht einstellen.

    Liefert (Name, Begruendung) oder None. Die Begruendung darf
    fehlen - dann gilt der allgemeine Satz. Lieber ein Eintrag ohne
    ausgefeilten Text als ein Desktop, dem wir ``--desktop gnome``
    vorschlagen.
    """
    umgebungsvariablen = (
        umgebungsvariablen if umgebungsvariablen is not None else dict(os.environ)
    )
    for quelle in ("XDG_CURRENT_DESKTOP", "XDG_SESSION_DESKTOP"):
        roh = umgebungsvariablen.get(quelle, "")
        for teil in (t.strip().lower() for t in roh.split(":") if t.strip()):
            if teil in BEKANNT_UNPASSEND:
                return BEKANNT_UNPASSEND[teil]
    return None


class EchteUmgebung:
    """Fragt das laufende System. Im Test durch Attrappe ersetzt."""

    def __init__(self, stil: str = STIL_LINKS, leiste: str = LEISTE_UNTEN) -> None:
        self.stil = stil
        self.leiste = leiste

    def befehl_da(self, name: str) -> bool:
        return shutil.which(name) is not None

    def datei_da(self, pfad: str) -> bool:
        return os.path.exists(pfad)

    def schema_wert(self, schema: str, schluessel: str) -> str | None:
        if not self.befehl_da("gsettings"):
            return None
        befehl = ["gsettings"]
        ordner = self.schemadir_fuer(schema)
        if ordner:
            befehl += ["--schemadir", ordner]
        befehl += ["get", schema, schluessel]
        try:
            ergebnis = subprocess.run(
                befehl, capture_output=True, text=True, timeout=10
            )
        except (OSError, subprocess.TimeoutExpired):
            return None
        if ergebnis.returncode != 0:
            return None
        return ergebnis.stdout.strip()

    def schema_werte(self, schema: str, schluessel: str) -> tuple[str, ...] | None:
        """Fragt gsettings nach den erlaubten Werten eines Schluessels.

        Rueckgabe:
            None          Schema unbekannt (Erweiterung nicht da)
            ()            Schema da, aber der Schluessel ist kein Enum
            ('a', 'b')    Enum mit diesen Werten

        Der Umweg ueber --schemadir ist noetig, weil Debians Paket
        gnome-shell-extension-arc-menu (65-2) sein Schema nach
        /usr/share/glib-2/schemas/ legt statt nach
        /usr/share/glib-2.0/schemas/ - ein Tippfehler im Paket, durch
        den es nie im systemweiten Zwischenspeicher landet. Die
        Erweiterung funktioniert trotzdem, weil GNOME Shell das
        mitgelieferte gschemas.compiled im Ordner der Erweiterung
        liest. Genau dort suchen wir deshalb auch.
        """
        if not self.befehl_da("gsettings"):
            return None

        for schemadir in (None, *self._erweiterungsordner()):
            befehl = ["gsettings"]
            if schemadir:
                befehl += ["--schemadir", schemadir]
            befehl += ["range", schema, schluessel]
            try:
                ergebnis = subprocess.run(
                    befehl, capture_output=True, text=True, timeout=10
                )
            except (OSError, subprocess.TimeoutExpired):
                continue

            if ergebnis.returncode != 0:
                fehler = ergebnis.stderr.lower()
                # "No such key" heisst: Schema gefunden, Schluessel
                # nicht. Das ist eine Antwort, kein Fehlschlag - sonst
                # suchen wir weiter, obwohl wir schon da sind.
                if "no such key" in fehler or "kein derartiger schl" in fehler:
                    return ()
                continue

            return self._lies_range(ergebnis.stdout)

        return None

    def schemadir_fuer(self, schema: str) -> str | None:
        """Liefert den Ordner, in dem das Schema liegt - oder None.

        None heisst: im systemweiten Zwischenspeicher. Nur wenn das
        Schema dort FEHLT und in einem Erweiterungsordner liegt, muss
        jeder gsettings-Aufruf ein --schemadir mitbekommen.
        """
        if not self.befehl_da("gsettings"):
            return None

        # Erst der Normalfall: Kennt der systemweite Cache es schon?
        if self._kennt_schema(schema, None):
            return None

        for ordner in self._erweiterungsordner():
            if self._kennt_schema(schema, ordner):
                return ordner
        return None

    @staticmethod
    def _kennt_schema(schema: str, schemadir: str | None) -> bool:
        befehl = ["gsettings"]
        if schemadir:
            befehl += ["--schemadir", schemadir]
        befehl += ["list-keys", schema]
        try:
            ergebnis = subprocess.run(
                befehl, capture_output=True, text=True, timeout=10
            )
        except (OSError, subprocess.TimeoutExpired):
            return False
        return ergebnis.returncode == 0

    @staticmethod
    def _lies_range(ausgabe: str) -> tuple[str, ...]:
        """Zerlegt die Ausgabe von 'gsettings range'.

        Enum sieht so aus:
            enum
            'Mint'
            'Redmond'

        Alles andere ('type s', 'type as', 'range i 0 100') ist kein
        Enum und liefert ein leeres Tupel.
        """
        zeilen = [z.strip() for z in ausgabe.splitlines() if z.strip()]
        if not zeilen or zeilen[0] != "enum":
            return ()
        return tuple(z.strip("'") for z in zeilen[1:])

    @staticmethod
    def _erweiterungsordner() -> tuple[str, ...]:
        """Orte, an denen GNOME-Erweiterungen ihre Schemata ablegen."""
        kandidaten = [
            os.path.expanduser("~/.local/share/gnome-shell/extensions"),
            "/usr/share/gnome-shell/extensions",
        ]
        gefunden: list[str] = []
        for wurzel in kandidaten:
            if not os.path.isdir(wurzel):
                continue
            for eintrag in sorted(os.listdir(wurzel)):
                ordner = os.path.join(wurzel, eintrag, "schemas")
                if os.path.isdir(ordner):
                    gefunden.append(ordner)
        return tuple(gefunden)


def erstelle_bericht(desktop: str, umgebung: Umgebung) -> Bericht:
    """Fragt jedes Merkmal beim Backend ab - in Katalogreihenfolge."""
    modul = BACKENDS[desktop]
    bericht = Bericht(desktop=modul.NAME)
    for merkmal in KATALOG:
        bericht.antworten[merkmal.schluessel] = modul.HANDLER[merkmal.schluessel](
            umgebung
        )
    return bericht
