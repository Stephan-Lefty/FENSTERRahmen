/*
 * FENSTERRahmen: Das Einstellungsfenster
 *
 * Gemeldet von Stephan am 19.11.2026: "Unter weitere Einstellungen
 * steht nix." Richtig - der Eintrag war da, das Fenster nicht.
 *
 * WARUM ES DIESES FENSTER UEBERHAUPT GIBT
 *
 * Das Leistenmenue kann Stil, Rand und Sichtbarkeit. Was es nicht
 * kann, ist ein Farbwaehler und eine Programmliste: Ein Menue der
 * Shell ist eine Liste von Zeilen, kein Dialog.
 *
 * Hier laeuft dagegen GTK mit libadwaita - dieselbe Bibliothek, aus
 * der GNOMEs eigene Einstellungen gebaut sind. Dass es "wie GNOME
 * aussieht", ist deshalb keine Nachahmung, sondern dieselbe Herkunft.
 */

import Adw from 'gi://Adw';
import Gdk from 'gi://Gdk';
import GLib from 'gi://GLib';
import Gio from 'gi://Gio';
import Gtk from 'gi://Gtk';

import {ExtensionPreferences} from 'resource:///org/gnome/Shell/Extensions/js/extensions/prefs.js';

/*
 * KURZ, WEIL DER PLATZ KURZ IST.
 *
 * In einer Adw.ComboRow steht der gewaehlte Wert rechts neben dem
 * Titel, und was nicht hinpasst, wird abgeschnitten - gemeldet von
 * Stephan am 19.11.2026: "Aussehen Stil, der Text bei der Auswahl
 * ist nicht voll zu lesen."
 *
 * Die Erklaerung gehoert deshalb in den Untertitel der Zeile. Dort
 * steht sie einmal und vollstaendig, statt in jedem Eintrag halb.
 * Im Leistenmenue sind die Texte laenger - eine Menuezeile hat die
 * ganze Breite.
 */
const STILE = [
    ['rand', 'Klassisch'],
    ['zentriert', 'Modern'],
];

const PLAETZE = [
    ['unten', 'Unten'],
    ['oben', 'Oben'],
    ['links', 'Links'],
    ['rechts', 'Rechts'],
];

/* "Original" statt "Bunt" - Stephans Wortwahl (19.11.2026). Es
 * trifft es besser: Gemeint ist nicht, dass die Symbole bunt sind,
 * sondern dass sie unveraendert bleiben. Manche sind ohnehin
 * einfarbig.
 *
 * Der Schluesselwert bleibt 'bunt': Ihn umzubenennen wuerde bei
 * jedem, der schon umgestellt hat, auf die Vorgabe zuruecksetzen -
 * fuer ein Wort in der Oberflaeche ein schlechter Tausch. */
const SYMBOLSTILE = [
    ['bunt', 'Original'],
    ['grau', 'Graustufen'],
    ['farbe', 'Einfarbig'],
];

const ANZEIGEN = [
    ['zahlen', 'Zahlen'],
    ['vorschau', 'Vorschau'],
];

const NEBENTASTE = [
    ['menue', 'Menü öffnen'],
    ['einstellungen', 'Einstellungen'],
    ['uebersicht', 'Übersicht'],
    ['programm', 'Programm starten'],
];

/*
 * Hier standen die vier Stufen der Schreibtischsymbole - "Winzig"
 * bis "Gross". Sie waren nicht unsere Wahl, sondern die der
 * Erweiterung "Desktop Icons NG", die nur diese vier kannte.
 *
 * Seit dem 25.11.2026 zeichnet FENSTERRahmen den Schreibtisch
 * selbst, und damit faellt die Zeile weg: Der Schreibtisch nimmt
 * dieselbe Pixelzahl wie die Leiste. Zwei Regler fuer dasselbe
 * Gefuehl waeren zwei Regler zu viel - wer die Leiste groesser
 * stellt, sieht schlechter, und das gilt auf dem Schreibtisch
 * genauso.
 */

/*
 * Und die des Dateimanagers - ZWEI SCHLUESSEL, nicht einer.
 *
 * Gemeldet von Stephan am 20.11.2026: "Schreibtisch und
 * Symbolleiste die Groesse aendern geht. Im Ordner nicht."
 *
 * Der Grund: Nautilus fuehrt die Symbolansicht und die
 * Listenansicht getrennt, mit eigenen Schluesseln und
 * unterschiedlich vielen Stufen - fuenf dort, drei hier. Wir
 * schrieben nur den der Symbolansicht.
 *
 * Und FENSTERRahmen stellt den Dateimanager SELBST auf
 * Listenansicht um; das ist eines der neun Merkmale. Die
 * Einstellung konnte also gar nicht wirken: Sie traf immer die
 * Ansicht, in der der Benutzer gerade nicht war. Wieder ein Wert,
 * der dasteht und nichts tut - diesmal durch zwei eigene
 * Entscheidungen, die sich gegenseitig aufhoben.
 *
 * Je Zeile steht deshalb beides: der Wert fuer die Symbolansicht
 * und der fuer die Listenansicht. Zwei der fuenf fallen dabei
 * zusammen, weil es dort nur drei Stufen gibt - das ist keine
 * Ungenauigkeit, sondern Nautilus.
 */
const DATEIMANAGERGROESSEN = [
    ['small', 'Klein', 'small'],
    ['small-plus', 'Etwas größer', 'small'],
    ['medium', 'Normal', 'medium'],
    ['large', 'Groß', 'large'],
    ['extra-large', 'Sehr groß', 'large'],
];


export default class FensterleistePrefs extends ExtensionPreferences {
    fillPreferencesWindow(fenster) {
        const e = this.getSettings();

        /*
         * Hoch genug fuer mehr als eine Gruppe.
         *
         * Die Vorgabe blieb bei vier Gruppen so niedrig, dass man
         * schon fuer die zweite rollen musste - also fuer alles
         * ausser dem Stil. Wer nicht weiss, dass da noch etwas
         * kommt, rollt nicht.
         *
         * ZWEI METHODEN, WEIL ES ZWEI KLASSEN GIBT: Bis GNOME 46 war
         * das hier ein Adw.PreferencesWindow mit set_default_size,
         * seit 47 ein Adw.PreferencesDialog mit content_width und
         * content_height. Der erste Versuch rief nur das Erste auf
         * und blieb wirkungslos - das Fenster war ein Dialog
         * (19.11.2026).
         */
        if (fenster.set_content_height) {
            fenster.set_content_width(620);
            fenster.set_content_height(760);
        } else if (fenster.set_default_size) {
            fenster.set_default_size(620, 760);
        }

        /*
         * ZWEI SEITEN, NICHT VIER GRUPPEN UNTEREINANDER.
         *
         * Der erste Entwurf hatte alles auf einer Seite, und das
         * Fenster zeigte davon zwei Gruppen - fuer den Rest musste
         * man rollen. Wer nicht weiss, dass da noch etwas kommt,
         * rollt nicht; die Ordnerfarbe war damit vorhanden und
         * unauffindbar.
         *
         * Die Groesse zu erzwingen half nicht: Ein
         * Adw.PreferencesDialog richtet sich nach seinem
         * Elternfenster, und content_height ist nur ein Wunsch.
         *
         * Zwei Seiten loesen es ohne Trick - und sie ordnen besser:
         * Das eine ist die Leiste selbst, das andere sind Symbole.
         */
        const leiste = new Adw.PreferencesPage({
            title: 'Leiste',
            icon_name: 'view-reveal-symbolic',
        });
        leiste.add(this._aussehen(e));
        leiste.add(this._menueknopf(e, fenster));
        fenster.add(leiste);

        const symbole = new Adw.PreferencesPage({
            title: 'Symbole',
            icon_name: 'folder-symbolic',
        });
        symbole.add(this._symbole(e));
        symbole.add(this._groessen(e));
        symbole.add(this._symbolsatz(fenster));
        symbole.add(this._ordner(e, fenster));
        fenster.add(symbole);
    }

    /* -------------------------------------------------- Symbole */

    /*
     * Die Programmsymbole einfaerben.
     *
     * Eine eigene Gruppe, weil hier eine Grenze erklaert werden
     * muss: Das wirkt in Leiste und Startmenue, sonst nirgends. Wer
     * das in einer Zeile unter "Aussehen" faende, erwartete zu Recht
     * mehr.
     *
     * DIESE METHODE WAR SCHON EINMAL WEG. Beim Herausnehmen des
     * Ordnerwaehlers am 19.11.2026 hat ein Loeschskript zu viel
     * mitgenommen - der Aufruf blieb stehen, die Methode nicht.
     * Ergebnis: "this._symbole is not a function", und das ganze
     * Einstellungsfenster liess sich nicht mehr oeffnen.
     *
     * Ein Fehler, den kein Test hier bemerkt haette: prefs.js laeuft
     * in einem eigenen Prozess mit GTK und libadwaita, und die Tests
     * dieses Projekts kommen ohne Desktop aus. Was bleibt, ist der
     * Blick ins Fenster nach jeder Aenderung daran.
     */
    _symbole(e) {
        const gruppe = new Adw.PreferencesGroup({
            title: 'Programmsymbole',
            description: 'Gilt in Leiste und Startmenü. Dateimanager, '
                + 'Schreibtischsymbole und andere Fenster zeichnen ihre '
                + 'Symbole selbst – dorthin reicht es nicht.',
        });

        gruppe.add(this._auswahl(
            e, 'symbolstil', 'Darstellung', SYMBOLSTILE,
            'Einfarbig wird nach Helligkeit eingefärbt.'));

        const ton = this._farbzeile(
            e, 'symbolfarbe', 'Farbe der Symbole',
            'Nur bei „Einfarbig“');

        /* Grau, solange nicht eingefaerbt wird. Eine Farbe zu waehlen
         * fuer etwas, das bunt oder grau bleibt, waere wieder eine
         * Einstellung ohne Wirkung. */
        const nachfuehren = () => {
            ton.sensitive = e.get_string('symbolstil') === 'farbe';
        };
        e.connect('changed::symbolstil', nachfuehren);
        nachfuehren();

        gruppe.add(ton);
        return gruppe;
    }

    /* -------------------------------------------------- Ordner */

    /*
     * Die Groessen - alle an einer Stelle.
     *
     * Gewuenscht von Stephan am 20.11.2026: "Koennen wir noch die
     * Groesse der Symbole und Ordner mit einpflegen. Dann waere
     * alles an einer Stelle."
     *
     * "An einer Stelle" ist der ganze Punkt. Dieselbe Frage - wie
     * gross sollen die Symbole sein - wird im System an mehreren
     * Orten gestellt und jedes Mal anders benannt: Was FENSTERRahmen
     * selbst zeichnet, rechnet in Pixeln; der Dateimanager kennt
     * fuenf Stufen.
     *
     * ES WAREN DREI ZEILEN. Die mittlere hiess "Auf dem
     * Schreibtisch" und stellte an der Erweiterung "Desktop Icons
     * NG". Seit dem 25.11.2026 zeichnet FENSTERRahmen den
     * Schreibtisch selbst und nimmt dafuer die Pixelzahl der
     * Leiste - die Zeile ist also nicht verschwunden, sondern in
     * die erste aufgegangen.
     *
     * DIE EINHEITEN WERDEN NICHT ANGEGLICHEN. Es waere verlockend,
     * aus dem Rest einen Regler zu machen - und falsch: Pixel und
     * fuenf Stufen gehen nicht aufeinander auf, und "Normal"
     * bedeutet im Dateimanager etwas anderes als eine Zahl. Zwei
     * Zeilen untereinander sind ehrlicher als eine, die schaetzt.
     */
    _groessen(e) {
        const gruppe = new Adw.PreferencesGroup({
            title: 'Größe der Symbole',
            description: 'Zwei Orte, zwei eigene Maße – '
                + 'zusammengestellt, nicht gleichgeschaltet.',
        });

        /* Leiste UND Schreibtisch rechnen in Pixeln, weil
         * FENSTERRahmen beide selbst zeichnet. 48 ist die
         * Leistenhoehe - mehr wuerde dort ueberstehen. */
        const leiste = new Adw.SpinRow({
            title: 'In der Leiste und auf dem Schreibtisch',
            /* DIE ZAHL IST VOR DER SKALIERUNG GEMEINT.
             *
             * Gewuenscht von Stephan am 21.11.2026, nachdem ihn
             * genau das verwirrt hatte: Er stellte 48 ein, hatte
             * 200 % Skalierung an und bekam 96 echte Pixel.
             *
             * Ein Beispiel statt einer Erklaerung: "30 werden bei
             * 150 % zu 45" sagt in sechs Woertern, was ein Satz
             * ueber logische und physische Pixel nicht erreicht. */
            subtitle: 'In Pixeln, vor der Bildschirmskalierung – '
                + '30 werden bei 150 % zu 45. Die Leiste wächst ab 32 mit.',
            adjustment: new Gtk.Adjustment({
                lower: 16, upper: 64, step_increment: 2, page_increment: 4,
            }),
        });
        leiste.value = e.get_int('symbolgroesse');
        leiste.connect('notify::value', () => {
            if (e.get_int('symbolgroesse') !== leiste.value)
                e.set_int('symbolgroesse', leiste.value);
        });
        gruppe.add(leiste);

        gruppe.add(this._fremdeGroesse(
            'Im Dateimanager',
            'org.gnome.nautilus.icon-view', 'default-zoom-level',
            DATEIMANAGERGROESSEN,
            'Symbol- und Listenansicht, auch für Ordner',
            {schema: 'org.gnome.nautilus.list-view',
             schluessel: 'default-zoom-level'}));

        /* DIE FLAECHE HINTER DER BESCHRIFTUNG.
         *
         * Gewuenscht von Stephan am 08.12.2026, nachdem die Flaeche
         * eingebaut war: "Kann man den Schatten unter dem Text noch
         * mit einem Regler anpassen?"
         *
         * Die Zeile steht hier bei den Groessen und nicht bei den
         * Farben: Sie gehoert zu dem, was man auf dem Schreibtisch
         * sieht, und wer die Symbole groesser stellt, sieht auch
         * diese Frage als Naechstes.
         *
         * 0 schaltet sie ab - das steht im Untertitel, weil ein
         * Regler, dessen unteres Ende etwas anderes bedeutet als
         * "wenig", sonst raten laesst. */
        const schild = new Adw.SpinRow({
            title: 'Fläche hinter der Beschriftung',
            subtitle: 'Auf dem Schreibtisch, in Prozent. '
                + '0 lässt nur die weiße Schrift mit Schatten.',
            adjustment: new Gtk.Adjustment({
                lower: 0, upper: 100, step_increment: 5, page_increment: 10,
            }),
        });
        e.bind('schreibtischschild', schild, 'value',
            Gio.SettingsBindFlags.DEFAULT);
        gruppe.add(schild);

        return gruppe;
    }

    /*
     * Eine Groesse, die einem anderen Programm gehoert.
     *
     * FEHLT DAS SCHEMA, STEHT HIER EIN HINWEIS statt einer Auswahl.
     * Gio.Settings auf ein nicht installiertes Schema beendet den
     * ganzen Prozess - nicht mit einer Ausnahme, die sich abfangen
     * laesst, sondern mit einem Abbruch. Das Einstellungsfenster
     * waere also nicht nur um eine Zeile aermer, sondern gar nicht
     * zu oeffnen, wenn jemand Nautilus nicht installiert hat - auf
     * einem GNOME ohne Dateimanager ist das kein erfundener Fall.
     *
     * Deshalb wird vorher gefragt, ob es das Schema gibt - und
     * nicht hinterher aufgeraeumt.
     */
    _fremdeGroesse(titel, schemaName, schluessel, werte, hinweis, zweites = null) {
        const quelle = Gio.SettingsSchemaSource.get_default();
        const schema = quelle?.lookup(schemaName, true);

        if (!schema || !schema.has_key(schluessel)) {
            return new Adw.ActionRow({
                title: titel,
                subtitle: hinweis + ' – nicht gefunden',
                sensitive: false,
            });
        }

        const fremd = new Gio.Settings({settings_schema: schema});
        const jetzt = fremd.get_string(schluessel);

        const zeile = new Adw.ComboRow({
            title: titel,
            subtitle: hinweis,
            model: Gtk.StringList.new(werte.map(([, name]) => name)),
        });

        /* Kennt das fremde Programm einen Wert, den wir nicht
         * auflisten, zeigt die Auswahl sonst stillschweigend den
         * ersten - und verstellte ihn beim naechsten Anklicken. */
        const stelle = werte.findIndex(([wert]) => wert === jetzt);
        zeile.selected = stelle >= 0 ? stelle : 0;

        /* Das zweite Ziel, wenn es eines gibt - siehe
         * DATEIMANAGERGROESSEN. Fehlt das Schema, bleibt es beim
         * ersten; das ist besser als gar keine Wirkung. */
        let zweitFremd = null;
        if (zweites) {
            const zweitSchema = quelle?.lookup(zweites.schema, true);
            if (zweitSchema?.has_key(zweites.schluessel))
                zweitFremd = new Gio.Settings({settings_schema: zweitSchema});
        }

        zeile.connect('notify::selected', () => {
            const eintrag = werte[zeile.selected];
            if (!eintrag)
                return;
            const [wert, , zweitWert] = eintrag;
            if (wert && fremd.get_string(schluessel) !== wert)
                fremd.set_string(schluessel, wert);
            if (zweitFremd && zweitWert &&
                zweitFremd.get_string(zweites.schluessel) !== zweitWert)
                zweitFremd.set_string(zweites.schluessel, zweitWert);
        });

        return zeile;
    }

    /*
     * Einen Befehl aufrufen und das Ergebnis melden.
     *
     * Ohne Rueckmeldung waere ein Knopf, der nichts bewirkt, nicht
     * von einem zu unterscheiden, der gewirkt hat - und genau diese
     * Art Fehler hat dieses Programm schon zu oft gehabt.
     *
     * DIESE METHODE WAR SCHON EINMAL WEG, und zwar unbemerkt
     * laenger als _symbole. Dasselbe Loeschskript am 19.11.2026 hat
     * beide mitgenommen; _symbole fiel sofort auf, weil sich das
     * Fenster nicht mehr oeffnete. _rufe fiel nicht auf, weil die
     * zwei Knoepfe bei der Ordnerfarbe erst beim KLICK darauf
     * zugreifen - und Stephan benutzt dafuer das Kontextmenue im
     * Dateimanager.
     *
     * Das ist die stillste Form des immer gleichen Fehlers in
     * diesem Projekt: etwas, das dasteht und nichts tut. Hier sogar
     * ohne einen falschen Wert - der Knopf war da, das Verhalten
     * nicht.
     */
    _rufe(fenster, zeile, befehl) {
        const urzustand = zeile.subtitle;
        try {
            const lauf = Gio.Subprocess.new(
                befehl,
                Gio.SubprocessFlags.STDOUT_PIPE | Gio.SubprocessFlags.STDERR_PIPE);

            lauf.communicate_utf8_async(null, null, (quelle, ergebnis) => {
                const [, ausgabe, fehler] = quelle.communicate_utf8_finish(ergebnis);
                const erste = (ausgabe || fehler || '').split('\n')[0];
                zeile.subtitle = erste || urzustand;
            });
        } catch (e) {
            zeile.subtitle =
                'FENSTERRahmen wurde nicht gefunden – '
                + 'bitte im Terminal aufrufen.';
        }
    }

    /*
     * Der Symbolsatz des Systems.
     *
     * Gewuenscht von Stephan am 19.11.2026: "Dann baue noch die
     * Iconsets als Optionen ein, aber nur soweit es
     * lizenztechnisch sauber ist."
     *
     * ANGEBOTEN WIRD, WAS INSTALLIERT IST. Die Liste kommt aus
     * `fensterrahmen symbolsatz --liste`, nicht aus einem eigenen
     * Durchsuchen der Verzeichnisse: Welcher Ordner ein Satz ist
     * und welcher faerbbare Ordner enthaelt, steht in
     * ordnerfarben.py - dieselbe Pruefung ein zweites Mal hier
     * waeren zwei Pruefungen, die irgendwann verschiedene Listen
     * ergeben.
     *
     * UND DIE ORDNERFARBE ZIEHT MIT UM. Das war der Knoten: Unser
     * eingefaerbter Satz IST ein Symbolsatz, also derselbe
     * Schalter. Wer hier etwas waehlte, verlor die Ordnerfarbe -
     * oder behielt sie und bekam Adwaita zurueck. Der Befehl baut
     * den Satz deshalb auf dem gewaehlten Grundsatz neu auf, in
     * derselben Farbe. Hier steht davon nichts, weil hier auch
     * nichts davon zu entscheiden ist.
     */
    _symbolsatz(fenster) {
        const gruppe = new Adw.PreferencesGroup({
            title: 'Symbolsatz',
            description: 'Gilt im ganzen System. Angeboten wird, was '
                + 'installiert ist – FENSTERRahmen installiert nichts.',
        });

        const saetze = this._saetze();

        if (saetze.length === 0) {
            /* Lieber sagen, dass die Liste leer ist, als eine leere
             * Auswahl anbieten, die sich nicht aufklappen laesst. */
            gruppe.add(new Adw.ActionRow({
                title: 'Keine Symbolsätze gefunden',
                subtitle: 'Im Terminal:  fensterrahmen symbolsatz',
            }));
            return gruppe;
        }

        const zeile = new Adw.ComboRow({
            title: 'Satz',
            subtitle: 'Wirkt sofort, ohne Abmelden',
            model: Gtk.StringList.new(saetze.map(s => s.name)),
        });

        const jetzt = saetze.findIndex(s => s.aktiv);
        zeile.selected = jetzt >= 0 ? jetzt : 0;

        /* Erst nach dem Setzen von `selected` anmelden: Sonst
         * loeste das Herstellen des Fensters selbst einen Wechsel
         * aus, und der Satz des Benutzers waere verstellt, bevor er
         * etwas angeklickt hat. */
        zeile.connect('notify::selected', () => {
            const gewaehlt = saetze[zeile.selected];
            if (gewaehlt && !gewaehlt.aktiv) {
                this._rufe(
                    fenster, zeile,
                    ['fensterrahmen', 'symbolsatz', gewaehlt.ordner]);
            }
        });

        gruppe.add(zeile);
        return gruppe;
    }

    /*
     * Die installierten Symbolsaetze erfragen.
     *
     * Synchron, und das ist hier richtig: Gemessen braucht der
     * Befehl 0,04 Sekunden, und die Auswahl muss gefuellt sein,
     * bevor das Fenster erscheint. Eine nachtraeglich gefuellte
     * Auswahl waere eine, die beim Aufklappen noch leer ist.
     *
     * Tabulatoren als Trenner, weil kein Satzname einen enthaelt -
     * anders als Leerzeichen ("Papirus Dark").
     */
    _saetze() {
        try {
            const [, ausgabe] = GLib.spawn_sync(
                null, ['fensterrahmen', 'symbolsatz', '--liste'],
                null, GLib.SpawnFlags.SEARCH_PATH, null);

            const text = new TextDecoder().decode(ausgabe);
            return text.split('\n').filter(z => z.includes('\t')).map(z => {
                const [marke, ordner, name] = z.split('\t');
                return {aktiv: marke === '*', ordner, name};
            });
        } catch (e) {
            return [];
        }
    }

    /* ------------------------------------------------ Ordnerfarbe */

    /*
     * Die Ordnerfarbe.
     *
     * HIER STEHT NUR DER KNOPF, DIE ARBEIT MACHT FENSTERRahmen.
     *
     * Ordnersymbole einzufaerben heisst, einen Symbolsatz zu
     * erzeugen: vierzehn SVG-Dateien einlesen, den Farbton drehen,
     * wegschreiben, eine index.theme danebenlegen. Das steht in
     * fensterrahmen/ordnerfarben.py und soll dort stehen bleiben -
     * dieselbe Rechnung ein zweites Mal in JavaScript waere zwei
     * Rechnungen, die irgendwann verschiedene Farben ergeben.
     *
     * Deshalb ruft dieses Fenster den Befehl auf, statt selbst zu
     * rechnen. Fehlt er, sagt das Fenster das - statt einen Knopf
     * anzubieten, der nichts tut.
     */
    _ordner(e, fenster) {
        const gruppe = new Adw.PreferencesGroup({
            title: 'Ordnerfarbe',
            description: 'Färbt die Ordnersymbole im ganzen System – '
                + 'Dateimanager, Schreibtisch und Seitenleiste.',
        });

        const zeile = new Adw.ActionRow({
            title: 'Alle Ordner',
            subtitle: 'Farbfeld anklicken, dann auf »Anwenden«',
        });

        const knopf = new Gtk.ColorButton({
            valign: Gtk.Align.CENTER,
            tooltip_text: 'Farbe wählen',
        });
        const rgba = new Gdk.RGBA();
        rgba.parse('#62a0ea');  /* GNOMEs eigenes Ordnerblau */
        knopf.set_rgba(rgba);

        /* Erst auf Knopfdruck, nicht bei jeder Farbbewegung: Der
         * Befehl schreibt vierzehn Dateien und stellt den Symbolsatz
         * um. Das bei jedem Zwischenton zu tun, waehrend jemand im
         * Farbkreis herumfaehrt, waere Unfug. */
        const anwenden = new Gtk.Button({
            label: 'Anwenden',
            valign: Gtk.Align.CENTER,
            css_classes: ['suggested-action'],
        });
        anwenden.connect('clicked', () => {
            const f = knopf.get_rgba();
            const hex = n => Math.round(n * 255).toString(16).padStart(2, '0');
            this._rufe(
                fenster, zeile,
                ['fensterrahmen', 'ordnerfarbe',
                 `#${hex(f.red)}${hex(f.green)}${hex(f.blue)}`]);
        });

        const zurueck = new Gtk.Button({
            icon_name: 'edit-undo-symbolic',
            tooltip_text: 'Zurück zu den Symbolen des Systems',
            valign: Gtk.Align.CENTER,
        });
        zurueck.connect('clicked', () => {
            this._rufe(
                fenster, zeile,
                ['fensterrahmen', 'ordnerfarbe', '--zuruecksetzen']);
        });

        zeile.add_suffix(knopf);
        zeile.add_suffix(anwenden);
        zeile.add_suffix(zurueck);
        gruppe.add(zeile);

        /*
         * EINZELNE ORDNER STEHEN HIER NUR ALS HINWEIS.
         *
         * Es gab hier einen Farbwaehler und einen Ordnerdialog.
         * Beides ist weg, seit der Rechtsklick im Dateimanager
         * funktioniert - Stephan am 19.11.2026: "Dann brauchen wir
         * das ja nicht in unserem Menü für einzelne Ordner."
         *
         * Genau. Wer einen bestimmten Ordner meint, hat ihn vor
         * sich; zwei Fenster weiter einen Ordnerwaehler zu oeffnen,
         * um ihn wiederzufinden, ist ein Umweg. Eine Funktion
         * zweimal anzubieten, wenn eine davon am richtigen Ort
         * sitzt, macht ein Programm nicht hilfreicher.
         *
         * Der Hinweis bleibt: Dass es ueberhaupt geht, sieht man dem
         * Kontextmenue nicht an, bevor man es geoeffnet hat.
         */
        const einzeln = new Adw.ActionRow({
            title: 'Einzelne Ordner anders färben',
            subtitle: 'Rechtsklick auf den Ordner im Dateimanager, '
                + 'dann »Ordnerfarbe«',
        });
        gruppe.add(einzeln);

        return gruppe;
    }

    /* ------------------------------------------------ Aussehen */

    _aussehen(e) {
        const gruppe = new Adw.PreferencesGroup({
            title: 'Aussehen',
            description: 'Stil, Rand und Farbe der Leiste.',
        });

        gruppe.add(this._auswahl(
            e, 'stil', 'Stil', STILE,
            'Klassisch: Menübutton und Programme am Rand. '
            + 'Modern: in der Mitte.'));
        gruppe.add(this._auswahl(
            e, 'leistenplatz', 'Leiste am Rand', PLAETZE,
            'Links und rechts stehen die Programme untereinander.'));

        /* Sichtbarkeit in Prozent, wie im Leistenmenue. Zwei
         * Bedienstellen fuer denselben Wert duerfen nicht in
         * verschiedenen Einheiten rechnen. */
        const sicht = new Adw.SpinRow({
            title: 'Sichtbarkeit',
            subtitle: '100 % ist voll sichtbar, 0 % ganz durchsichtig',
            adjustment: new Gtk.Adjustment({
                lower: 0, upper: 100, step_increment: 5, page_increment: 10,
            }),
        });
        e.bind('deckkraft', sicht, 'value', Gio.SettingsBindFlags.DEFAULT);
        gruppe.add(sicht);

        /* DIE HOEHE GEHOERT ZUR LEISTE, NICHT ZU DEN SYMBOLEN.
         *
         * Gewuenscht von Stephan am 21.11.2026: "Ich wuerde eher die
         * Variante mit 150 % nehmen und dann noch die Leiste so
         * gross machen wie bei 200 %."
         *
         * Bis dahin hing beides zusammen: Wer die Leiste hoeher
         * wollte, musste die Symbole groesser machen. Es sind aber
         * zwei Fragen - wie gross die Bilder sind, und wie viel
         * Platz die Leiste am Rand nimmt. */
        const hoehe = new Adw.SpinRow({
            title: 'Höhe der Leiste',
            subtitle: 'In Pixeln, vor der Bildschirmskalierung. '
                + '0 richtet sich nach den Symbolen.',
            adjustment: new Gtk.Adjustment({
                lower: 0, upper: 128, step_increment: 2, page_increment: 8,
            }),
        });
        e.bind('leistenhoehe', hoehe, 'value', Gio.SettingsBindFlags.DEFAULT);
        gruppe.add(hoehe);

        gruppe.add(this._farbe(e));

        /* Die Super-Taste. Sie gehoert hierher und nicht zu den
         * Symbolen: Sie bestimmt, was beim Druck AUFGEHT, und das
         * ist das Startmenue der Leiste. */
        const supertaste = new Adw.SwitchRow({
            title: 'Super-Taste öffnet das Startmenü',
            subtitle: 'Ausgeschaltet bringt sie GNOMEs Übersicht',
        });
        e.bind('superoeffnetmenue', supertaste, 'active',
            Gio.SettingsBindFlags.DEFAULT);
        gruppe.add(supertaste);

        const flaechen = new Adw.SwitchRow({
            title: 'Arbeitsflächen anzeigen',
            subtitle: 'Neben der Uhr, ein Klick wechselt',
        });
        e.bind('arbeitsflaechen', flaechen, 'active',
            Gio.SettingsBindFlags.DEFAULT);
        gruppe.add(flaechen);

        const anzeige = this._auswahl(
            e, 'flaechenanzeige', 'Darstellung', ANZEIGEN,
            'Vorschau zeigt, auf welcher Fläche etwas offen ist.');

        /* Grau, solange die Flaechen gar nicht angezeigt werden: Eine
         * Darstellung zu waehlen fuer etwas, das man nicht sieht,
         * waere eine Einstellung ohne Wirkung. */
        e.bind('arbeitsflaechen', anzeige, 'sensitive',
            Gio.SettingsBindFlags.GET);
        gruppe.add(anzeige);

        return gruppe;
    }

    /*
     * Der Farbwaehler.
     *
     * Die Einstellung ist ein Text wie "#1a4d8f", Gtk arbeitet mit
     * Gdk.RGBA. Umgerechnet wird an genau dieser Stelle - ein
     * Farbwert als Text ist das, was sich in dconf lesen und von
     * Hand setzen laesst, und das ist mehr wert als die Bequemlichkeit
     * eines Binaerformats.
     */
    _farbe(e) {
        return this._farbzeile(
            e, 'farbe', 'Farbe der Leiste',
            'Wirkt zusammen mit der Sichtbarkeit');
    }

    /* Eine Zeile mit Farbwaehler fuer einen beliebigen Schluessel.
     *
     * Eine Funktion fuer beide Farben: Die Umrechnung zwischen Text
     * und Gdk.RGBA zweimal zu schreiben hiesse, sie zweimal richtig
     * halten zu muessen. */
    _farbzeile(e, schluessel, titel, untertitel) {
        const zeile = new Adw.ActionRow({title: titel, subtitle: untertitel});

        const knopf = new Gtk.ColorButton({valign: Gtk.Align.CENTER});
        const rgba = new Gdk.RGBA();
        rgba.parse(e.get_string(schluessel) || '#000000');
        knopf.set_rgba(rgba);

        knopf.connect('color-set', () => {
            const f = knopf.get_rgba();
            const hex = n => Math.round(n * 255).toString(16).padStart(2, '0');
            e.set_string(schluessel,
                `#${hex(f.red)}${hex(f.green)}${hex(f.blue)}`);
        });

        /* Auch in die Gegenrichtung: Wer die Farbe per dconf oder in
         * einer zweiten geoeffneten Fassung dieses Fensters aendert,
         * soll hier nicht den alten Wert sehen. */
        e.connect(`changed::${schluessel}`, () => {
            const neu = new Gdk.RGBA();
            if (neu.parse(e.get_string(schluessel)))
                knopf.set_rgba(neu);
        });

        zeile.add_suffix(knopf);
        return zeile;
    }

    /* --------------------------------------------- Menueknopf */

    /*
     * IM FENSTER STEHT "RECHTE MAUSTASTE", IM SCHEMA "nebentaste".
     *
     * Das ist kein Versehen. Der Schluessel heisst nebentaste, weil
     * genau das zutrifft: Wer auf eine Linkshaender-Maus umstellt,
     * drueckt sie links. "Rechte Maustaste" waere dort der falsche
     * Name.
     *
     * In der Oberflaeche steht trotzdem "rechte Maustaste", weil
     * Stephan es so wollte - und zu Recht: Niemand, der von Windows
     * kommt, sucht eine Nebentaste. Praezise im Code, vertraut im
     * Fenster.
     */
    _menueknopf(e, fenster) {
        const gruppe = new Adw.PreferencesGroup({
            title: 'Menübutton',
            description: 'Das Icon und was die rechte Maustaste darauf tut.',
        });

        /* Das Bild. Ein Dateidialog und kein Texteingabefeld: Einen
         * Pfad abzutippen ist eine Gelegenheit, sich zu vertippen,
         * und das Ergebnis waere ein leerer Knopf ohne Fehlermeldung. */
        const bild = new Adw.ActionRow({
            title: 'Icon für Menübutton',
            subtitle: this._bildText(e),
        });

        const waehlen = new Gtk.Button({
            label: 'Auswählen …',
            valign: Gtk.Align.CENTER,
        });
        waehlen.connect('clicked', () => this._bildWaehlen(e, fenster, bild));
        bild.add_suffix(waehlen);

        const zurueck = new Gtk.Button({
            icon_name: 'edit-undo-symbolic',
            tooltip_text: 'Mitgeliefertes Icon',
            valign: Gtk.Align.CENTER,
        });
        zurueck.connect('clicked', () => {
            e.set_string('menuesymbol', '');
            bild.subtitle = this._bildText(e);
        });
        bild.add_suffix(zurueck);

        gruppe.add(bild);

        const was = this._auswahl(e, 'nebentaste', 'Rechte Maustaste', NEBENTASTE);
        gruppe.add(was);

        /* Die Programmwahl - eine Liste, kein Eingabefeld. Wer
         * "org.gnome.Terminal.desktop" eintippen muss, muss es
         * vorher irgendwo nachgesehen haben. */
        const programm = this._programmwahl(e);
        gruppe.add(programm);

        /* Nur sichtbar, wenn sie etwas bewirkt: Eine Programmwahl
         * neben "Dasselbe wie die Haupttaste" ist eine Einstellung,
         * die dasteht und nichts tut - davon hat dieses Projekt
         * genug gesehen. */
        const nachfuehren = () => {
            programm.sensitive = e.get_string('nebentaste') === 'programm';
        };
        e.connect('changed::nebentaste', nachfuehren);
        nachfuehren();

        return gruppe;
    }

    _bildText(e) {
        const pfad = e.get_string('menuesymbol');
        return pfad || 'Mitgeliefertes Icon';
    }

    _bildWaehlen(e, fenster, zeile) {
        const filter = new Gtk.FileFilter({name: 'Bilder'});
        filter.add_mime_type('image/png');
        filter.add_mime_type('image/svg+xml');
        filter.add_mime_type('image/jpeg');

        const dialog = new Gtk.FileDialog({
            title: 'Icon für den Menübutton',
            default_filter: filter,
        });

        /* get_root() und nicht das uebergebene Objekt: Das ist seit
         * GNOME 47 ein Adw.PreferencesDialog und kein Gtk.Window -
         * Ein Gtk.FileDialog verlangt ein Gtk.Window; was
         * fillPreferencesWindow bekommt, ist seit GNOME 47 ein
         * Adw.PreferencesDialog und damit keines. Mit dem Dialog als
         * Elternteil erscheint der Waehler ohne Bezug und faellt
         * hinter das Fenster zurueck. */
        dialog.open(zeile.get_root(), null, (quelle, ergebnis) => {
            try {
                const datei = quelle.open_finish(ergebnis);
                e.set_string('menuesymbol', datei.get_path());
                zeile.subtitle = this._bildText(e);
            } catch {
                /* Abgebrochen - kein Fehler, nur eine Antwort. */
            }
        });
    }

    _programmwahl(e) {
        const programme = Gio.AppInfo.get_all()
            .filter(a => a.should_show())
            .sort((a, b) => a.get_name().localeCompare(b.get_name()));

        const namen = new Gtk.StringList();
        for (const p of programme)
            namen.append(p.get_name());

        const zeile = new Adw.ComboRow({
            title: 'Welches Programm',
            model: namen,
        });

        const jetzt = e.get_string('nebentaste-programm');
        const stelle = programme.findIndex(p => p.get_id() === jetzt);
        if (stelle >= 0)
            zeile.selected = stelle;

        zeile.connect('notify::selected', () => {
            const gewaehlt = programme[zeile.selected];
            if (gewaehlt)
                e.set_string('nebentaste-programm', gewaehlt.get_id());
        });

        return zeile;
    }

    /* ------------------------------------------------- Hilfen */

    /*
     * Eine Auswahlzeile fuer einen Aufzaehlungsschluessel.
     *
     * Adw.ComboRow kennt nur Zahlen, gsettings nur die Nicks. Die
     * Zuordnung steht in der uebergebenen Liste und damit an einer
     * Stelle - nicht einmal hier und einmal im Schema.
     */
    _auswahl(e, schluessel, titel, werte, untertitel = '') {
        const namen = new Gtk.StringList();
        for (const [, text] of werte)
            namen.append(text);

        const zeile = new Adw.ComboRow({
            title: titel,
            subtitle: untertitel,
            model: namen,
        });

        const setzen = () => {
            const stelle = werte.findIndex(([w]) => w === e.get_string(schluessel));
            if (stelle >= 0 && zeile.selected !== stelle)
                zeile.selected = stelle;
        };
        setzen();

        zeile.connect('notify::selected', () => {
            const [wert] = werte[zeile.selected] ?? [];
            if (wert && wert !== e.get_string(schluessel))
                e.set_string(schluessel, wert);
        });
        e.connect(`changed::${schluessel}`, setzen);

        return zeile;
    }
}
