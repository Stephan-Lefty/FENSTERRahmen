/*
 * FENSTERWechsel: Das Einstellungsfenster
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

export default class FensterleistePrefs extends ExtensionPreferences {
    fillPreferencesWindow(fenster) {
        const e = this.getSettings();

        const seite = new Adw.PreferencesPage({
            title: 'Leiste',
            icon_name: 'preferences-desktop-appearance-symbolic',
        });
        fenster.add(seite);

        seite.add(this._aussehen(e));
        seite.add(this._symbole(e));
        seite.add(this._menueknopf(e, fenster));
    }

    /* ------------------------------------------------- Symbole */

    /*
     * Die Programmsymbole einfaerben.
     *
     * Eine eigene Gruppe, weil hier eine Grenze erklaert werden
     * muss: Das wirkt in Leiste und Startmenue, sonst nirgends. Wer
     * das in einer Zeile unter "Aussehen" faende, erwartete zu Recht
     * mehr.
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

        gruppe.add(this._farbe(e));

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

        dialog.open(fenster, null, (quelle, ergebnis) => {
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
