"""Ordnerfarbe im Kontextmenü des Dateimanagers.

Gewünscht von Stephan am 19.11.2026: "Können wir das direkt unter
Rechtsklick auf den Ordner und dort Farbe einzelner Ordner wählen
oder abwählen."

Richtig - das ist die Stelle, an der man danach greift. Zwei Fenster
weiter im Einstellungsdialog nach einem Ordnerwähler zu suchen,
während man den Ordner vor sich hat, ist ein Umweg.

WAS DAS HIER IST

Eine Erweiterung für Nautilus, geschrieben in Python. Nautilus lädt
sie beim Start aus ~/.local/share/nautilus-python/extensions/ und
fragt sie bei jedem Rechtsklick, welche Einträge sie beisteuern
möchte.

Dafür braucht es das Paket python3-nautilus. FENSTERWechsel
installiert es nicht - wie bei allen anderen Erweiterungen auch:
Es meldet, was fehlt, und nennt den Befehl.

EINE PALETTE STATT EINES FARBWÄHLERS

Ein Kontextmenü kann keinen Farbkreis zeigen. Es könnte einen Dialog
öffnen, und das wäre wieder ein Fenster mehr für etwas, das in zwei
Klicks erledigt sein soll.

Die acht Farben sind GNOMEs eigene Palette - dieselben Werte, die in
den HIG stehen und die GNOME-Programme für farbige Kennzeichnungen
benutzen. Eine erfundene Palette sähe daneben aus wie ein
Fremdkörper.
"""

import subprocess

from gi.repository import GObject, Nautilus

#: GNOMEs Palette. Die Werte stammen aus den Human Interface
#: Guidelines, nicht aus dem Farbkasten - deshalb passen sie zu dem,
#: was andere Programme an farbigen Kennzeichnungen zeigen.
FARBEN = (
    ("Blau", "#3584e4"),
    ("Grün", "#33d17a"),
    ("Gelb", "#f6d32d"),
    ("Orange", "#ff7800"),
    ("Rot", "#e01b24"),
    ("Lila", "#9141ac"),
    ("Braun", "#986a44"),
    ("Grau", "#77767b"),
)


class Ordnerfarbe(GObject.GObject, Nautilus.MenuProvider):
    """Der Eintrag "Ordnerfarbe" mit Untermenü."""

    def get_file_items(self, dateien):
        """Welche Einträge für die ausgewählten Objekte.

        Nur für Ordner, und nur für echte: Ein Netzwerkort oder ein
        Papierkorb-Eintrag hat keine Datei, an die sich eine
        Eigenschaft hängen ließe.

        Die Signatur hat sich zwischen den Fassungen geändert - früher
        nahm sie zusätzlich das Fenster entgegen. Nautilus 43 und
        neuer ruft sie so auf; die alte Form würde hier einen
        Typfehler geben und die Erweiterung lautlos abschalten.
        """
        ordner = [d for d in dateien if d.is_directory() and d.get_location()]
        if not ordner:
            return []

        oben = Nautilus.MenuItem(
            name="FENSTERWechsel::Ordnerfarbe",
            label="Ordnerfarbe",
            tip="Diesen Ordner einfärben",
        )

        untermenue = Nautilus.Menu()
        oben.set_submenu(untermenue)

        for name, wert in FARBEN:
            eintrag = Nautilus.MenuItem(
                name=f"FENSTERWechsel::Farbe{wert}",
                label=name,
                tip=f"Diesen Ordner {name.lower()} färben",
            )
            eintrag.connect("activate", self._faerben, ordner, wert)
            untermenue.append_item(eintrag)

        zurueck = Nautilus.MenuItem(
            name="FENSTERWechsel::FarbeZurueck",
            label="Standardfarbe",
            tip="Die eigene Farbe wieder entfernen",
        )
        zurueck.connect("activate", self._zuruecksetzen, ordner)
        untermenue.append_item(zurueck)

        return [oben]

    def _faerben(self, _eintrag, ordner, farbe):
        """Über den Befehl, nicht über einen eigenen Nachbau.

        Die Rechnung - vierzehn SVGs, Farbton drehen, wegschreiben -
        steht in fensterwechsel/ordnerfarben.py. Sie hier ein zweites
        Mal zu schreiben hieße, sie zweimal richtig halten zu müssen.
        """
        for datei in ordner:
            pfad = datei.get_location().get_path()
            if not pfad:
                continue
            self._rufe(["fensterwechsel", "ordnerfarbe", farbe, "--ordner", pfad])
            datei.invalidate_extension_info()

    def _zuruecksetzen(self, _eintrag, ordner):
        """Die Eigenschaft entfernen, nicht überschreiben.

        "gio set -t unset" löscht sie; ein leerer Wert bliebe als
        leeres Symbol stehen.
        """
        for datei in ordner:
            pfad = datei.get_location().get_path()
            if not pfad:
                continue
            self._rufe(
                ["gio", "set", "-t", "unset", pfad, "metadata::custom-icon"]
            )
            datei.invalidate_extension_info()

    @staticmethod
    def _rufe(befehl):
        """Ohne auf das Ende zu warten.

        Nautilus zeichnet in demselben Faden, in dem dieser Rückruf
        läuft. Zu warten hieße, das Fenster so lange einzufrieren -
        bei vierzehn Dateien merkt man das.
        """
        try:
            subprocess.Popen(
                befehl,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except OSError:
            # FENSTERWechsel ist nicht installiert. Im Kontextmenue
            # laesst sich das nicht melden - aber ein Eintrag, der
            # nichts tut, ist immer noch besser als ein Absturz des
            # Dateimanagers.
            pass
