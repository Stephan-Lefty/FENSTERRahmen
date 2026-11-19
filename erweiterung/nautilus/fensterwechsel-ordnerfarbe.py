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

import os
import subprocess

from gi.repository import Gio, GLib, GObject, Nautilus

#: Die Eigenschaft, in der das eigene Symbol eines Ordners steht.
#: GNOMEs eigener Mechanismus - sie haengt am Ordner, nicht an uns.
SYMBOL = "metadata::custom-icon"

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

        eintraege = [oben]

        verknuepfen = self._verknuepfungseintrag(ordner)
        if verknuepfen:
            eintraege.append(verknuepfen)

        return eintraege

    # ------------------------------------------- Schreibtisch

    def _verknuepfungseintrag(self, ordner):
        """"Auf dem Schreibtisch anzeigen" – und wieder weg.

        Gewünscht von Stephan am 19.11.2026: "Gibt es eine
        Möglichkeit, dass ich z.B. per Rechtsklick den Test-Ordner
        mit dem Schreibtisch verknüpfen kann?"

        Nautilus hatte das einmal ("Verknüpfung erstellen") und hat
        es ausgebaut. Für Umsteiger fehlt damit ein Handgriff, den
        sie kennen - und der Weg über zwei geöffnete Fenster und
        gedrückte Zusatztaste ist keiner, auf den man von selbst
        kommt.

        DER EINTRAG WECHSELT SEINE BESCHRIFTUNG, statt zwei Einträge
        nebeneinander zu zeigen. Von denen wäre bei jedem Rechtsklick
        einer wirkungslos.
        """
        schreibtisch = GLib.get_user_special_dir(
            GLib.UserDirectory.DIRECTORY_DESKTOP
        )
        if not schreibtisch:
            return None

        # Nur fuer einen Ordner: Bei mehreren waere unklar, ob die
        # Beschriftung "anlegen" oder "entfernen" heissen soll.
        if len(ordner) != 1:
            return None

        pfad = ordner[0].get_location().get_path()
        if not pfad or os.path.dirname(pfad) == schreibtisch:
            # Was schon dort liegt, braucht keine Verknuepfung dorthin.
            return None

        ziel = os.path.join(schreibtisch, os.path.basename(pfad))
        vorhanden = os.path.islink(ziel) and os.path.realpath(ziel) == pfad

        eintrag = Nautilus.MenuItem(
            name="FENSTERWechsel::Schreibtisch",
            label=(
                "Vom Schreibtisch entfernen" if vorhanden
                else "Auf dem Schreibtisch anzeigen"
            ),
            tip=(
                "Die Verknüpfung löschen – der Ordner selbst bleibt"
                if vorhanden
                else "Eine Verknüpfung auf dem Schreibtisch anlegen"
            ),
        )
        eintrag.connect("activate", self._verknuepfen, pfad, ziel, vorhanden)
        return eintrag

    @staticmethod
    def _symbol_lesen(pfad):
        """Das eigene Symbol eines Ordners, oder None."""
        try:
            info = Gio.File.new_for_path(pfad).query_info(
                SYMBOL, Gio.FileQueryInfoFlags.NONE, None
            )
            return info.get_attribute_string(SYMBOL)
        except GLib.Error:
            return None

    @staticmethod
    def _symbol_setzen(pfad, wert):
        """Dasselbe Symbol an einen zweiten Ort haengen.

        Gemeldet von Stephan am 19.11.2026: "Aber die Farbe wird
        nicht mitgenommen!"

        Richtig: metadata::custom-icon haengt an DEM Ordner, auf den
        es gesetzt wurde. Eine Verknuepfung ist eine eigene Datei mit
        eigenen Eigenschaften - sie erbt nichts vom Ziel. Auf dem
        Schreibtisch stand deshalb ein blauer Ordner neben einem
        roten, und beide waren derselbe.

        Ueber gio und nicht ueber Gio.File.set_attribute: Die
        Metadaten liegen beim Dateimanager-Dienst, nicht im
        Dateisystem, und der Umweg ueber das Werkzeug ist der Weg,
        der auch in der Kommandozeile funktioniert - eine Wahrheit
        statt zweier.
        """
        if not wert:
            return
        try:
            subprocess.Popen(
                ["gio", "set", pfad, SYMBOL, wert],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except OSError:
            pass

    @staticmethod
    def _verknuepfen(_eintrag, pfad, ziel, vorhanden):
        """Eine Verknüpfung anlegen oder entfernen.

        EIN SYMBOLISCHER LINK UND KEINE KOPIE. Eine Kopie wäre ein
        zweiter Ordner, der sofort auseinanderläuft - und wer ihn auf
        dem Schreibtisch löscht, hätte seine Dateien gelöscht.

        Beim Entfernen wird ausdrücklich geprüft, dass das Ziel ein
        Link ist. Ohne diese Zeile könnte ein gleichnamiger echter
        Ordner auf dem Schreibtisch mit gelöscht werden - und das
        wäre der schlimmste Fehler, den dieses Menü machen kann.
        """
        try:
            if vorhanden:
                if os.path.islink(ziel):
                    os.unlink(ziel)
                return

            if os.path.lexists(ziel):
                # Da liegt schon etwas anderes. Lieber nichts tun als
                # fremde Daten ueberschreiben.
                return
            os.symlink(pfad, ziel)

            # Die Farbe mitnehmen. Eine Verknuepfung ist eine eigene
            # Datei und erbt nichts vom Ziel - ohne diese Zeile
            # stuenden auf dem Schreibtisch ein blauer und im
            # Dateimanager ein roter Ordner, und beide waeren
            # derselbe.
            Ordnerfarbe._symbol_setzen(
                ziel, Ordnerfarbe._symbol_lesen(pfad))
        except OSError:
            # Kein Schreibrecht, Ordner weg, Dateisystem voll. Im
            # Kontextmenue laesst sich das nicht melden - aber ein
            # Absturz des Dateimanagers waere schlimmer.
            pass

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
            self._verknuepfung_mitfaerben(pfad, farbe)
            datei.invalidate_extension_info()

    def _verknuepfung_mitfaerben(self, pfad, farbe):
        """Eine Verknuepfung auf dem Schreibtisch mitfaerben.

        Deckt den anderen Weg ab: erst verknuepfen, spaeter die Farbe
        aendern. Ohne das bliebe die Verknuepfung in der alten Farbe
        stehen, und niemand kaeme auf die Idee, dass sie eine eigene
        Datei mit eigenen Eigenschaften ist.

        Geprueft wird, dass es WIRKLICH eine Verknuepfung auf diesen
        Ordner ist. Ein gleichnamiger echter Ordner auf dem
        Schreibtisch geht uns nichts an.
        """
        schreibtisch = GLib.get_user_special_dir(
            GLib.UserDirectory.DIRECTORY_DESKTOP
        )
        if not schreibtisch:
            return

        ziel = os.path.join(schreibtisch, os.path.basename(pfad))
        if not os.path.islink(ziel) or os.path.realpath(ziel) != pfad:
            return

        # Der Befehl laeuft im Hintergrund, die Datei entsteht also
        # erst gleich. Deshalb wird hier nicht gelesen, sondern
        # derselbe Pfad noch einmal gesetzt - der Befehl kennt ihn.
        self._rufe(
            ["fensterwechsel", "ordnerfarbe", farbe, "--ordner", ziel]
        )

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
