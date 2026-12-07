/*
 * FENSTERRahmen: Symbole auf dem Schreibtisch
 *
 * Ersetzt die fremde Erweiterung ding@rastersoft.com - 1.337 Zeilen,
 * von denen FENSTERRahmen einen Bruchteil braucht.
 *
 * WAS ES ZEIGT
 *
 * Den Inhalt des Schreibtisch-Ordners, dazu Papierkorb und
 * persoenlichen Ordner. Ein Doppelklick oeffnet - bei einer
 * .desktop-Datei startet er das Programm, bei einem Ordner den
 * Dateimanager, bei allem anderen das zustaendige Programm.
 *
 * WAS ES NOCH NICHT KANN, und das gehoert hierher statt in eine
 * Enttaeuschung: kein Ziehen, kein Umbenennen, kein Auswahlrahmen,
 * kein Kontextmenue. Wer das braucht, oeffnet den Dateimanager -
 * ein Doppelklick auf den persoenlichen Ordner genuegt.
 *
 * DIE EINE PRIVATE SCHNITTSTELLE
 *
 * Main.layoutManager._backgroundGroup ist die Ebene unter den
 * Fenstern. Der Unterstrich sagt: privat, kann sich aendern.
 *
 * Beim Ecken-Umriss habe ich eine private Schnittstelle abgelehnt
 * (siehe ecken.js) - dort gab es eine Alternative, naemlich darauf
 * zu verzichten. Hier gibt es keine: GNOME bietet fuer
 * Schreibtischsymbole gar keine oeffentliche Ebene an. DING loest
 * das mit einem eigenen Prozess, der ein Fenster ganz nach unten
 * legt; das waere ein zweites Programm samt Paketierung und
 * Autostart.
 *
 * Die Entscheidung ist also bewusst und nicht aus Bequemlichkeit.
 * Faellt die Gruppe eines Tages weg, zeigt sich das sofort und an
 * einer einzigen Stelle - _flaecheHolen().
 */

import St from 'gi://St';
import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

import {zelleFuer, platz, artVon, zeigbar, sortiert, istDoppelklick,
        DOPPELKLICK_MS} from './schreibtischrechnung.js';

/*
 * Wie lange zwei Klicks auseinanderliegen duerfen - aus GNOMEs
 * eigener Einstellung.
 *
 * GEFRAGT, NICHT FESTGESCHRIEBEN: Wer den Wert in den
 * Einstellungen hochsetzt, weil ihm die Hand zittert, meint damit
 * auch den Schreibtisch. Ein eigener Wert waere eine zweite
 * Wahrheit ueber dieselbe Sache.
 *
 * FEHLT DAS SCHEMA, WIRD NICHT GEFRAGT. Gio.Settings auf ein
 * unbekanntes Schema beendet nicht die Funktion, sondern den
 * ganzen Prozess - also die Shell. Deshalb erst nachsehen.
 */
function doppelklickzeit() {
    try {
        const quelle = Gio.SettingsSchemaSource.get_default();
        const schema = quelle?.lookup(
            'org.gnome.desktop.peripherals.mouse', true);
        if (!schema || !schema.has_key('double-click'))
            return DOPPELKLICK_MS;
        return new Gio.Settings({settings_schema: schema})
            .get_int('double-click');
    } catch (e) {
        return DOPPELKLICK_MS;
    }
}

/*
 * Wie lange nach einer Aenderung gewartet wird, bevor neu gelesen
 * wird.
 *
 * Wer eine Datei auf den Schreibtisch kopiert, loest mehrere
 * Ereignisse aus - angelegt, geschrieben, fertig. Ohne diese Pause
 * wuerde der Schreibtisch dreimal hintereinander neu gezeichnet,
 * und beim Entpacken eines Archivs hundertmal.
 */
const RUHE_MS = 300;

export class Schreibtisch {
    constructor(einstellungen) {
        this._einstellungen = einstellungen;
        this._behaelter = null;
        this._waechter = null;
        this._waechterSignal = 0;
        this._umbau = 0;
        this._groesseSignal = 0;
    }

    einschalten() {
        if (this._behaelter !== null)
            return;

        this._behaelter = new St.Widget({
            style_class: 'fensterrahmen-schreibtisch',
            layout_manager: new Clutter.FixedLayout(),
            reactive: false,
        });

        const flaeche = this._flaecheHolen();
        if (flaeche === null) {
            this._behaelter.destroy();
            this._behaelter = null;
            return;
        }

        /* Neu zeichnen, wenn sich die Bildschirmaufteilung aendert -
         * ein zweiter Monitor, eine andere Aufloesung, oder die
         * eigene Leiste wechselt den Rand. Ohne das staenden die
         * Symbole hinterher unter der Leiste. */
        this._groesseSignal = Main.layoutManager.connect(
            'monitors-changed', () => this._neuzeichnen());

        this._neuzeichnen();
        this._waechterStarten();
    }

    ausschalten() {
        this._umbauAbbrechen();

        if (this._groesseSignal) {
            Main.layoutManager.disconnect(this._groesseSignal);
            this._groesseSignal = 0;
        }
        if (this._waechterSignal) {
            this._waechter.disconnect(this._waechterSignal);
            this._waechterSignal = 0;
        }
        if (this._waechter) {
            this._waechter.cancel();
            this._waechter = null;
        }
        if (this._behaelter) {
            this._behaelter.destroy();
            this._behaelter = null;
        }
    }

    /*
     * Die Flaeche, auf der die Symbole liegen duerfen.
     *
     * Der Arbeitsbereich des PRIMAEREN Bildschirms, also ohne die
     * Leiste. Nicht die volle Bildschirmgroesse: Sonst laege die
     * unterste Reihe hinter der eigenen Leiste, und bei einer Leiste
     * oben die oberste.
     */
    _flaecheHolen() {
        const gruppe = Main.layoutManager._backgroundGroup;
        if (!gruppe)
            return null;
        if (this._behaelter && this._behaelter.get_parent() !== gruppe)
            gruppe.add_child(this._behaelter);

        const nummer = Main.layoutManager.primaryIndex;
        return Main.layoutManager.getWorkAreaForMonitor(nummer);
    }

    _waechterStarten() {
        const ordner = schreibtischOrdner();
        if (ordner === null)
            return;
        try {
            this._waechter = Gio.File.new_for_path(ordner).monitor_directory(
                Gio.FileMonitorFlags.WATCH_MOVES, null);
            this._waechterSignal = this._waechter.connect(
                'changed', () => this._spaeterNeuzeichnen());
        } catch (e) {
            logError(e, 'FENSTERRahmen: Schreibtisch nicht beobachtbar');
        }
    }

    _spaeterNeuzeichnen() {
        this._umbauAbbrechen();
        this._umbau = GLib.timeout_add(GLib.PRIORITY_DEFAULT, RUHE_MS, () => {
            this._umbau = 0;
            this._neuzeichnen();
            return GLib.SOURCE_REMOVE;
        });
    }

    _umbauAbbrechen() {
        if (this._umbau) {
            GLib.source_remove(this._umbau);
            this._umbau = 0;
        }
    }

    _neuzeichnen() {
        if (this._behaelter === null)
            return;
        const flaeche = this._flaecheHolen();
        if (flaeche === null)
            return;

        this._behaelter.remove_all_children();
        this._behaelter.set_position(0, 0);
        this._behaelter.set_size(flaeche.x + flaeche.width,
            flaeche.y + flaeche.height);

        const groesse = this._einstellungen.get_int('symbolgroesse');
        const zelle = zelleFuer(groesse);

        this._eintraegeSammeln().forEach((eintrag, i) => {
            const wo = platz(i, flaeche, zelle);
            const knopf = this._symbolBauen(eintrag, groesse, zelle);
            knopf.set_position(wo.x, wo.y);
            this._behaelter.add_child(knopf);
        });
    }

    /*
     * Was angezeigt wird: erst Papierkorb und persoenlicher Ordner,
     * dann der Inhalt des Schreibtisch-Ordners.
     *
     * Die beiden festen zuerst und nicht einsortiert: Sie sind keine
     * Dateien, sondern Zugaenge. Wer den Papierkorb sucht, sucht ihn
     * links oben - nicht zwischen "Gaming" und "offen.digital".
     */
    _eintraegeSammeln() {
        const fest = [
            {
                anzeige: 'Persönlicher Ordner',
                art: 'ordner',
                uri: Gio.File.new_for_path(GLib.get_home_dir()).get_uri(),
                symbol: new Gio.ThemedIcon({name: 'user-home'}),
            },
            {
                anzeige: 'Papierkorb',
                art: 'ordner',
                uri: 'trash:///',
                symbol: new Gio.ThemedIcon({name: 'user-trash'}),
            },
        ];
        return [...fest, ...sortiert(this._ordnerLesen())];
    }

    /*
     * Den Schreibtisch-Ordner auslesen.
     *
     * SYNCHRON, und das ist eine Abwaegung: Ein Schreibtisch hat
     * Dutzende Eintraege, keine Zehntausende - das Lesen dauert
     * Millisekunden. Asynchron waere sauberer, braechte aber einen
     * zweiten Zustand ("wird gerade gelesen") samt Abbruch, wenn
     * waehrenddessen neu gezeichnet wird. Fuer diese Groessenordnung
     * ist das mehr Fehlerquelle als Gewinn.
     */
    _ordnerLesen() {
        const ordner = schreibtischOrdner();
        if (ordner === null)
            return [];

        const eintraege = [];
        try {
            const verzeichnis = Gio.File.new_for_path(ordner);
            const liste = verzeichnis.enumerate_children(
                'standard::name,standard::display-name,standard::type,standard::icon',
                Gio.FileQueryInfoFlags.NONE, null);

            let info;
            while ((info = liste.next_file(null)) !== null) {
                const name = info.get_name();
                if (!zeigbar(name))
                    continue;

                const datei = verzeichnis.get_child(name);
                const istOrdner =
                    info.get_file_type() === Gio.FileType.DIRECTORY;
                const art = artVon(name, istOrdner);

                if (art === 'starter') {
                    const starter = Gio.DesktopAppInfo.new_from_filename(
                        datei.get_path());
                    /* Ein kaputter Starter wird uebersprungen und
                     * nicht als Datei gezeigt: Ein Doppelklick
                     * darauf oeffnete sonst einen Texteditor. */
                    if (starter === null)
                        continue;
                    eintraege.push({
                        anzeige: starter.get_name() || name,
                        art,
                        starter,
                        symbol: starter.get_icon(),
                    });
                } else {
                    eintraege.push({
                        anzeige: info.get_display_name() || name,
                        art,
                        uri: datei.get_uri(),
                        symbol: info.get_icon(),
                    });
                }
            }
            liste.close(null);
        } catch (e) {
            logError(e, 'FENSTERRahmen: Schreibtisch nicht lesbar');
        }
        return eintraege;
    }

    _symbolBauen(eintrag, groesse, zelle) {
        const knopf = new St.Button({
            style_class: 'fensterrahmen-schreibtischsymbol',
            can_focus: true,
            reactive: true,
            width: zelle.breite,
            height: zelle.hoehe,
        });

        const kasten = new St.BoxLayout({
            orientation: Clutter.Orientation.VERTICAL,
            x_align: Clutter.ActorAlign.CENTER,
            y_align: Clutter.ActorAlign.CENTER,
        });

        const symbol = new St.Icon({
            gicon: eintrag.symbol,
            icon_size: groesse,
            x_align: Clutter.ActorAlign.CENTER,
        });
        /* Der Stil am Aktor gewinnt gegen das Stylesheet. Ohne das
         * setzt eine Klassenregel die Groesse gleich wieder zurueck
         * - derselbe Fall wie bei den Knoepfen in der Leiste. */
        symbol.set_style(`icon-size: ${groesse}px;`);
        kasten.add_child(symbol);

        const beschriftung = new St.Label({
            text: eintrag.anzeige,
            style_class: 'fensterrahmen-schreibtischname',
            x_align: Clutter.ActorAlign.CENTER,
        });
        beschriftung.clutter_text.set_line_wrap(true);
        beschriftung.clutter_text.set_ellipsize(3 /* Pango END */);
        beschriftung.set_width(zelle.breite - 8);
        kasten.add_child(beschriftung);

        knopf.set_child(kasten);

        /* DOPPELKLICK, NICHT EINFACHKLICK.
         *
         * Auf dem Schreibtisch waehlt der erste Klick aus und der
         * zweite oeffnet - so halten es Windows und GNOME. Ein
         * Einfachklick waere hier besonders aergerlich, weil man
         * beim Zielen auf den freien Bildschirm leicht danebentrifft.
         *
         * SELBST GEZAEHLT. Hier stand bis zum 07.12.2026
         * ereignis.get_click_count(); unter GNOME 51 gibt es das
         * nicht mehr, und der Doppelklick warf nur noch eine
         * Ausnahme ins Journal. Die Rechnung steht jetzt in
         * schreibtischrechnung.js und wird dort geprueft.
         *
         * Der letzte Klick wird JE SYMBOL gemerkt, nicht global:
         * Zwei schnelle Klicks auf zwei Symbole sind kein
         * Doppelklick, auch wenn sie dicht beieinander liegen.
         */
        let letzter = null;
        knopf.connect('button-press-event', (akteur, ereignis) => {
            const [x, y] = global.get_pointer();
            const jetzt = {zeit: ereignis.get_time(), x, y};

            if (istDoppelklick(letzter, jetzt, doppelklickzeit())) {
                /* Zuruecksetzen, sonst waere der dritte Klick
                 * gleich der naechste Doppelklick. */
                letzter = null;
                this._oeffnen(eintrag);
                return Clutter.EVENT_STOP;
            }

            letzter = jetzt;
            return Clutter.EVENT_PROPAGATE;
        });

        return knopf;
    }

    _oeffnen(eintrag) {
        try {
            if (eintrag.art === 'starter')
                eintrag.starter.launch([], null);
            else
                Gio.AppInfo.launch_default_for_uri(eintrag.uri, null);
        } catch (e) {
            logError(e, `FENSTERRahmen: ${eintrag.anzeige} nicht geöffnet`);
        }
    }
}

/*
 * Wo die Schreibtischsymbole liegen.
 *
 * NICHT "~/Desktop": Der Ordner heisst in jeder Sprache anders - auf
 * einem deutschen System "Schreibtisch", auf einem franzoesischen
 * "Bureau". GLib kennt den Namen aus ~/.config/user-dirs.dirs.
 *
 * Dieselbe Ueberlegung steht in ordnerfarben.py auf der Python-Seite;
 * sie hier zu wiederholen ist kein Versehen, sondern noetig - die
 * Erweiterung laeuft in einem anderen Prozess und kann nichts davon
 * lesen.
 *
 * Liefert null, wenn es keinen gibt. Das ist kein Fehler: Wer seinen
 * Schreibtisch-Ordner geloescht hat, will offenbar keinen.
 */
export function schreibtischOrdner() {
    const ordner = GLib.get_user_special_dir(
        GLib.UserDirectory.DIRECTORY_DESKTOP);
    if (!ordner || !GLib.file_test(ordner, GLib.FileTest.IS_DIR))
        return null;
    return ordner;
}
