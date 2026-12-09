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
import GObject from 'gi://GObject';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';
import * as ModalDialog from 'resource:///org/gnome/shell/ui/modalDialog.js';

import {zelleFuer, platz, artVon, zeigbar, sortiert, istDoppelklick,
        DOPPELKLICK_MS, menueFuer, menueLeer, naechsterOrdnername,
        nameGueltig, ORDNERFARBEN} from './schreibtischrechnung.js';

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

/*
 * Der Dialog zum Umbenennen.
 *
 * EIN EIGENER DIALOG UND KEIN FELD AM SYMBOL. Im Dateimanager
 * tippt man den neuen Namen unter dem Symbol - das setzt aber
 * voraus, dass man das Symbol anklicken, markieren und wieder
 * verlassen kann. Dieser Schreibtisch kann das (noch) nicht, und
 * ein halbes Feld waere schlechter als ein ganzer Dialog.
 *
 * Der alte Name steht schon drin und ist ausgewaehlt - wer nur
 * etwas anhaengen will, drueckt Ende; wer alles ersetzt, tippt
 * einfach los. So halten es GNOME und Windows.
 */
const Umbenennen = GObject.registerClass(
class Umbenennen extends ModalDialog.ModalDialog {
    _init(alterName, fertig) {
        super._init({styleClass: 'fensterrahmen-umbenennen'});

        /* ORIENTATION, NICHT vertical.
         *
         * "vertical" gibt es seit GNOME 49 nicht mehr, und der
         * Fehler kommt erst, wenn der Dialog gebaut wird - also
         * beim Klick auf "Umbenennen", nicht beim Laden. Gemeldet
         * von Stephan am 09.12.2026: "Ordner umbenennen geht
         * nicht."
         *
         * Dieselbe Umbenennung hatte uns am 24.11.2026 schon
         * einmal erwischt. Im uebrigen Code steht ueberall
         * orientation; hier nicht, weil der Dialog frisch
         * geschrieben war und niemand ihn geoeffnet hatte. */
        const kasten = new St.BoxLayout({
            orientation: Clutter.Orientation.VERTICAL,
            style_class: 'prompt-dialog',
        });
        kasten.add_child(new St.Label({
            text: 'Neuer Name',
            style_class: 'prompt-dialog-headline headline',
        }));

        this._feld = new St.Entry({
            text: alterName,
            can_focus: true,
            style_class: 'fensterrahmen-umbenennen-feld',
        });
        kasten.add_child(this._feld);
        this.contentLayout.add_child(kasten);

        this.setButtons([
            {label: 'Abbrechen', action: () => this.close(), key: Clutter.KEY_Escape},
            {label: 'Umbenennen', action: () => {
                const neu = this._feld.get_text();
                this.close();
                fertig(neu);
            }, default: true},
        ]);

        this._feld.clutter_text.connect('activate', () => {
            const neu = this._feld.get_text();
            this.close();
            fertig(neu);
        });
    }

    vfunc_map() {
        super.vfunc_map();
        this._feld.grab_key_focus();
        /* Alles ausgewaehlt: Wer einen ganz anderen Namen will,
         * tippt los, ohne vorher loeschen zu muessen. */
        this._feld.clutter_text.set_selection(0, -1);
    }
});

export class Schreibtisch {
    constructor(einstellungen) {
        this._einstellungen = einstellungen;
        this._behaelter = null;
        this._waechter = null;
        this._waechterSignal = 0;
        this._umbau = 0;
        this._groesseSignal = 0;
        this._flaechenSignal = 0;
        this._menue = null;
        this._anker = null;
    }

    einschalten() {
        if (this._behaelter !== null)
            return;

        /* REACTIVE, SEIT ES EIN KONTEXTMENUE GIBT.
         *
         * Vorher war die Flaeche durchlaessig - sie musste nichts
         * entgegennehmen, weil nur die Symbole anklickbar waren.
         * Der Rechtsklick auf den freien Schreibtisch braucht aber
         * einen Empfaenger.
         *
         * Nur der Rechtsklick wird verbraucht (EVENT_STOP); alles
         * andere laeuft weiter nach unten durch. Sonst verschluckte
         * diese Ebene Klicks, die GNOME oder ein Fenster darunter
         * erwarten. */
        this._behaelter = new St.Widget({
            style_class: 'fensterrahmen-schreibtisch',
            layout_manager: new Clutter.FixedLayout(),
            reactive: true,
        });

        /* Beim DRUECKEN, nicht beim Loslassen - aus demselben
         * Grund wie bei den Symbolen, siehe _symbolBauen(). */
        this._behaelter.connect('button-press-event', (akteur, ereignis) => {
            if (ereignis.get_button() !== Clutter.BUTTON_SECONDARY)
                return Clutter.EVENT_PROPAGATE;
            this._menueZeigen(this._zeigerpunkt(), menueLeer());
            return Clutter.EVENT_STOP;
        });

        const flaeche = this._flaecheHolen();
        if (flaeche === null) {
            this._behaelter.destroy();
            this._behaelter = null;
            return;
        }

        /* ZWEI SIGNALE, UND DAS ZWEITE WAR DER FEHLER.
         *
         * monitors-changed meldet einen zweiten Bildschirm oder
         * eine andere Aufloesung. Hier stand als Kommentar auch
         * "oder die eigene Leiste wechselt den Rand" - das tut es
         * aber NICHT. Die Absicht stand da, die Wirkung fehlte.
         *
         * Gemeldet von Stephan am 09.12.2026 mit einem Bild: Leiste
         * nach links geschoben, und die Symbole blieben am linken
         * Rand stehen - halb unter der Leiste.
         *
         * workareas-changed ist das richtige Signal. Es feuert,
         * sobald sich der nutzbare Bereich aendert, egal wodurch:
         * eigene Leiste, fremdes Dock, eingeblendete Tastatur. Die
         * Leiste reserviert ihren Platz ordentlich
         * (affectsStruts), der Arbeitsbereich stimmte also die
         * ganze Zeit - nur gefragt hat ihn niemand neu.
         */
        this._groesseSignal = Main.layoutManager.connect(
            'monitors-changed', () => this._neuzeichnen());
        this._flaechenSignal = global.display.connect(
            'workareas-changed', () => this._neuzeichnen());

        this._neuzeichnen();
        this._waechterStarten();
    }

    ausschalten() {
        this._umbauAbbrechen();
        this._menueSchliessen();

        if (this._anker) {
            this._anker.destroy();
            this._anker = null;
        }

        if (this._groesseSignal) {
            Main.layoutManager.disconnect(this._groesseSignal);
            this._groesseSignal = 0;
        }
        if (this._flaechenSignal) {
            global.display.disconnect(this._flaechenSignal);
            this._flaechenSignal = 0;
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
                /* fest heisst: kein Umbenennen, kein Papierkorb.
                 * Siehe menueFuer() - ein Klick zwischen dem
                 * Benutzer und seinem Heimatverzeichnis waere zu
                 * wenig Abstand. */
                fest: true,
                uri: Gio.File.new_for_path(GLib.get_home_dir()).get_uri(),
                symbol: new Gio.ThemedIcon({name: 'user-home'}),
            },
            {
                anzeige: 'Papierkorb',
                art: 'papierkorb',
                fest: true,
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
                        /* Der Pfad wird fuer Umbenennen und
                         * Papierkorb gebraucht - der Starter
                         * kennt ihn, aber nur als eigene Datei. */
                        pfad: datei.get_path(),
                        symbol: starter.get_icon(),
                    });
                } else {
                    eintraege.push({
                        anzeige: info.get_display_name() || name,
                        art,
                        uri: datei.get_uri(),
                        pfad: datei.get_path(),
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

        /* AUCH MITTEN IM WORT UMBRECHEN.
         *
         * Pangos Vorgabe bricht nur an Leerzeichen. "Persoenlicher
         * Ordner" ging damit auf zwei Zeilen, "Urlaubsbilder" nicht
         * - das wurde zu "Urlaubsbil...", obwohl darunter Platz
         * war. Ordnernamen aus einem Wort sind aber der Normalfall.
         *
         * WORD_CHAR heisst: an Leerzeichen, wenn es geht, sonst
         * eben im Wort. So haelt es auch Windows.
         */
        beschriftung.clutter_text.set_line_wrap_mode(2 /* Pango WORD_CHAR */);
        beschriftung.clutter_text.set_ellipsize(3 /* Pango END */);

        /* HOECHSTBREITE STATT FESTER BREITE.
         *
         * Hier stand set_width(). Das macht die Beschriftung so
         * breit wie die Zelle - auch bei "Zettel.txt". Solange sie
         * nur aus Schrift bestand, sah man das nicht.
         *
         * Seit dem 08.12.2026 liegt eine dunkle Flaeche darunter
         * (die weisse Schrift war auf dem hellen Wellenbild
         * ausgewaschen), und eine feste Breite ergaebe daraus einen
         * Balken quer durch die Zelle statt eines Schildchens um
         * den Namen.
         *
         * max-width laesst die Beschriftung sich an den Text
         * schmiegen und begrenzt sie trotzdem: Laengere Namen
         * brechen um und werden am Ende gekuerzt, genau wie vorher.
         */
        /* DIE DECKKRAFT DER FLAECHE KOMMT AUS DEN EINSTELLUNGEN.
         *
         * Im Stylesheet steht sie auch, als Rueckfall - aber dort
         * ist sie fest. Wie viel Flaeche ein Schreibtisch vertraegt,
         * bevor er nach Kaestchenraster aussieht, haengt aber am
         * Hintergrundbild und am Geschmack. Gewuenscht von Stephan
         * am 08.12.2026.
         *
         * 0 heisst "keine Flaeche" - dann bleibt weisse Schrift mit
         * Schatten, wie es bis zum 08.12.2026 war. Deshalb
         * 'transparent' und nicht rgba(...,0): Beides sieht gleich
         * aus, aber das eine sagt, was gemeint ist.
         */
        const schild = this._einstellungen.get_int('schreibtischschild');
        const flaeche = schild === 0
            ? 'transparent'
            : `rgba(0, 0, 0, ${(schild / 100).toFixed(2)})`;

        beschriftung.set_style(
            `max-width: ${zelle.breite - 8}px; background-color: ${flaeche};`);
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
            /* RECHTSKLICK HIER UND NICHT BEIM LOSLASSEN.
             *
             * Die erste Fassung vom 07.12.2026 hing am
             * button-release-event, und das Menue kam nie.
             * Gemeldet von Stephan: "Rechtsklick macht nix!"
             *
             * Der Grund steckt in St.Button: Es reagiert ab Werk
             * nur auf die linke Taste (button-mask). Den DRUCK der
             * rechten gibt es weiter, und damit laeuft das
             * Loslassen nicht mehr ueber den Knopf - es geht an
             * die Ebene darunter. Ein Behandler dort wartet
             * vergeblich.
             *
             * Das Druecken kommt dagegen nachweislich an: Daran
             * haengt der Doppelklick, und der funktioniert. */
            if (ereignis.get_button() === Clutter.BUTTON_SECONDARY) {
                this._menueZeigen(knopf, menueFuer(eintrag), eintrag);
                return Clutter.EVENT_STOP;
            }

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

    /* ------------------------------------------- Das Kontextmenue */

    /*
     * Ein unsichtbarer Anker am Zeiger.
     *
     * PopupMenu braucht einen Akteur, an dem es haengt - es richtet
     * seinen Pfeil danach aus. Fuer den freien Schreibtisch gibt es
     * keinen; also wird einer von einem Pixel Groesse dorthin
     * gestellt, wo der Zeiger steht. Dasselbe tut GNOME selbst an
     * mehreren Stellen.
     */
    _zeigerpunkt() {
        const [x, y] = global.get_pointer();
        if (this._anker === null || this._anker === undefined) {
            this._anker = new St.Widget({width: 1, height: 1, opacity: 0});
            Main.uiGroup.add_child(this._anker);
        }
        this._anker.set_position(x, y);
        return this._anker;
    }

    /*
     * Die Beschriftungen. Getrennt von der Zuordnung in
     * schreibtischrechnung.js: Dort steht, WELCHE Eintraege ein
     * Symbol bekommt, hier nur, wie sie heissen.
     */
    _beschriftung(was) {
        return {
            oeffnen: 'Öffnen',
            starten: 'Starten',
            farbe: 'Ordnerfarbe',
            umbenennen: 'Umbenennen…',
            papierkorb: 'In den Papierkorb',
            leeren: 'Papierkorb leeren',
            neuerOrdner: 'Neuer Ordner',
            neueDatei: 'Neue Textdatei',
            hintergrund: 'Hintergrund ändern…',
            anzeige: 'Anzeigeeinstellungen…',
            einstellungen: 'Einstellungen',
        }[was] ?? was;
    }

    /*
     * Das Untermenue mit den Ordnerfarben.
     *
     * DAS EINFAERBEN MACHT DAS PROGRAMM, NICHT DIE ERWEITERUNG.
     * "fensterrahmen ordnerfarbe <farbe> --ordner <pfad>" gibt es
     * laengst; es faerbt ein SVG ein, legt es ausserhalb des
     * Ordners ab und setzt metadata::custom-icon. Das hier noch
     * einmal in JavaScript zu bauen hiesse, dieselbe Sache an zwei
     * Orten zu pflegen - und der zweite waere der schlechtere, weil
     * die Erweiterung keine Tests hat.
     */
    _farbmenue(menue, eintrag) {
        const unter = new PopupMenu.PopupSubMenuMenuItem(
            this._beschriftung('farbe'));

        for (const [name, wert] of ORDNERFARBEN) {
            const zeile = unter.menu.addAction(name,
                () => this._farbeSetzen(eintrag, wert));
            /* Ein Punkt in der Farbe davor - acht Namen
             * untereinander sagen weniger als acht Farben. */
            zeile.insert_child_at_index(new St.Widget({
                style: `background-color: ${wert}; border-radius: 9px;`
                    + ' width: 18px; height: 18px; margin-right: 8px;',
                y_align: Clutter.ActorAlign.CENTER,
            }), 1);
        }

        unter.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
        unter.menu.addAction('Standard',
            () => this._farbeSetzen(eintrag, null));

        menue.addMenuItem(unter);
    }

    _farbeSetzen(eintrag, farbe) {
        if (!eintrag?.pfad)
            return;

        const programm = GLib.find_program_in_path('fensterrahmen');
        if (programm === null) {
            this._sagen('Das Programm „fensterrahmen" ist nicht im Pfad – '
                + 'die Farbe lässt sich von hier nicht setzen.');
            return;
        }

        const befehl = farbe === null
            ? [programm, 'ordnerfarbe', '--zuruecksetzen', '--ordner', eintrag.pfad]
            : [programm, 'ordnerfarbe', farbe, '--ordner', eintrag.pfad];

        try {
            const lauf = Gio.Subprocess.new(
                befehl, Gio.SubprocessFlags.STDOUT_PIPE | Gio.SubprocessFlags.STDERR_PIPE);
            lauf.communicate_utf8_async(null, null, (quelle, ergebnis) => {
                try {
                    const [, , fehler] = quelle.communicate_utf8_finish(ergebnis);
                    if (!quelle.get_successful()) {
                        this._sagen('Die Farbe ließ sich nicht setzen: '
                            + (fehler || '').trim());
                        return;
                    }
                    /* Neu zeichnen: Das Symbol kommt aus der
                     * Dateieigenschaft, und die hat sich gerade
                     * geaendert. */
                    this._neuzeichnen();
                } catch (e) {
                    logError(e, 'FENSTERRahmen: Ordnerfarbe');
                }
            });
        } catch (e) {
            this._sagen('Die Farbe ließ sich nicht setzen: ' + e.message);
        }
    }

    _menueZeigen(quelle, eintraege, eintrag = null) {
        this._menueSchliessen();

        const menue = new PopupMenu.PopupMenu(quelle, 0.0, St.Side.TOP);
        Main.uiGroup.add_child(menue.actor);
        menue.actor.hide();

        /* OHNE VERWALTER KOMMT MAN NICHT WIEDER HERAUS.
         *
         * Gemeldet von Stephan am 09.12.2026: "Ich kann das Fenster
         * nicht wieder schliessen, ohne dass ich was auswaehle!"
         *
         * Ein PopupMenu allein faengt weder Escape noch den Klick
         * daneben - das macht der PopupMenuManager, der dafuer den
         * Zeiger greift. leistenmenue.js hat ihn von Anfang an;
         * hier fehlte er, weil das Menue frisch geschrieben war.
         *
         * Ein Menue, das nur durch Auswaehlen weggeht, zwingt zu
         * einer Handlung, die man gar nicht wollte. Das ist
         * schlimmer als ein Menue, das gar nicht aufgeht. */
        this._verwalter = new PopupMenu.PopupMenuManager(quelle);
        this._verwalter.addMenu(menue);

        for (const was of eintraege) {
            if (was === 'farbe') {
                this._farbmenue(menue, eintrag);
                continue;
            }
            menue.addAction(this._beschriftung(was),
                () => this._tun(was, eintrag));
        }

        /* WEG, SOBALD ES ZU IST. Ein Menue, das liegen bleibt,
         * haengt an einem Knopf, den das naechste Neuzeichnen
         * zerstoert - und dann zeigt die Shell beim naechsten
         * Rechtsklick auf ein "already disposed"-Objekt. */
        menue.connect('open-state-changed', (m, offen) => {
            if (!offen)
                GLib.idle_add(GLib.PRIORITY_DEFAULT, () => {
                    this._menueAbraeumen(m);
                    return GLib.SOURCE_REMOVE;
                });
        });

        this._menue = menue;
        menue.open();
    }

    _menueAbraeumen(menue) {
        if (this._menue === menue)
            this._menue = null;
        menue.actor.destroy();
    }

    _menueSchliessen() {
        if (this._menue) {
            this._menue.close();
            this._menueAbraeumen(this._menue);
        }
    }

    _tun(was, eintrag) {
        switch (was) {
        case 'oeffnen':
        case 'starten':
            this._oeffnen(eintrag);
            break;
        case 'umbenennen':
            this._umbenennen(eintrag);
            break;
        case 'papierkorb':
            this._wegwerfen(eintrag);
            break;
        case 'leeren':
            this._papierkorbLeeren();
            break;
        case 'neuerOrdner':
            this._neuerOrdner();
            break;
        case 'neueDatei':
            this._neueDatei();
            break;
        case 'hintergrund':
            this._seite('gnome-background-panel.desktop');
            break;
        case 'anzeige':
            this._seite('gnome-display-panel.desktop');
            break;
        case 'einstellungen':
            this._seite('org.gnome.Settings.desktop');
            break;
        }
    }

    /*
     * Eine Seite der GNOME-Einstellungen oeffnen.
     *
     * Ueber ihre .desktop-Datei und nicht ueber den Aufruf von
     * gnome-control-center: Der Name der Unterseite ist eine
     * interne Zeichenkette, die sich zwischen zwei Fassungen
     * aendern darf. Die .desktop-Datei ist der benannte Weg.
     */
    _seite(datei) {
        try {
            const info = Gio.DesktopAppInfo.new(datei);
            if (info === null) {
                /* Fehlt die Seite, oeffnet sich eben die
                 * Systemsteuerung - besser als gar nichts, und
                 * ganz sicher besser als ein Klick, der nichts
                 * tut. */
                Gio.DesktopAppInfo.new('org.gnome.Settings.desktop')
                    ?.launch([], null);
                return;
            }
            info.launch([], null);
        } catch (e) {
            logError(e, `FENSTERRahmen: ${datei} nicht geöffnet`);
        }
    }

    /*
     * IN DEN PAPIERKORB, NICHT LOESCHEN.
     *
     * Gio.File.trash() legt die Datei dorthin, wo der Benutzer sie
     * wiederfindet. Ein echtes Loeschen gibt es hier bewusst nicht -
     * auf einem Schreibtisch liegt, was man gerade braucht, und ein
     * Fehlklick darf nicht endgueltig sein.
     */
    _wegwerfen(eintrag) {
        if (!eintrag?.pfad || eintrag.fest)
            return;
        try {
            Gio.File.new_for_path(eintrag.pfad).trash(null);
        } catch (e) {
            this._sagen(`„${eintrag.anzeige}" konnte nicht in den `
                + 'Papierkorb: ' + e.message);
        }
    }

    _papierkorbLeeren() {
        try {
            const korb = Gio.File.new_for_uri('trash:///');
            const liste = korb.enumerate_children(
                'standard::name', Gio.FileQueryInfoFlags.NONE, null);
            let info;
            let anzahl = 0;
            while ((info = liste.next_file(null)) !== null) {
                korb.get_child(info.get_name()).delete(null);
                anzahl++;
            }
            liste.close(null);
            this._sagen(anzahl === 0
                ? 'Der Papierkorb war schon leer.'
                : `${anzahl} Eintrag/Einträge endgültig gelöscht.`);
        } catch (e) {
            this._sagen('Der Papierkorb ließ sich nicht leeren: ' + e.message);
        }
    }

    _neuerOrdner() {
        const ordner = schreibtischOrdner();
        if (ordner === null)
            return;
        try {
            const vorhanden = this._ordnerLesen().map(e => e.anzeige);
            const name = naechsterOrdnername(vorhanden);
            Gio.File.new_for_path(ordner).get_child(name).make_directory(null);
        } catch (e) {
            this._sagen('Der Ordner ließ sich nicht anlegen: ' + e.message);
        }
    }

    /*
     * Eine leere Textdatei anlegen.
     *
     * Gewuenscht von Stephan am 09.12.2026: "Da fehlt neue Datei!"
     * Unter Windows ist "Neu > Textdokument" der haeufigste Eintrag
     * im Schreibtischmenue - man schreibt sich schnell etwas auf.
     *
     * NUR EINE TEXTDATEI, keine Auswahl aus zwanzig Vorlagen. GNOME
     * kann das ueber ~/Vorlagen, aber dort liegt bei den meisten
     * nichts; ein Untermenue, das leer ist, waere schlechter als
     * ein Eintrag, der genau eine Sache tut.
     */
    _neueDatei() {
        const ordner = schreibtischOrdner();
        if (ordner === null)
            return;
        try {
            const vorhanden = this._ordnerLesen().map(e => e.anzeige);
            const name = naechsterOrdnername(
                vorhanden, 'Neue Textdatei', '.txt');
            const datei = Gio.File.new_for_path(ordner).get_child(name);
            datei.create(Gio.FileCreateFlags.NONE, null).close(null);
        } catch (e) {
            this._sagen('Die Datei ließ sich nicht anlegen: ' + e.message);
        }
    }

    _umbenennen(eintrag) {
        if (!eintrag?.pfad || eintrag.fest)
            return;
        const alt = GLib.path_get_basename(eintrag.pfad);
        new Umbenennen(alt, neu => {
            if (!nameGueltig(neu)) {
                this._sagen('Dieser Name geht nicht: leer, mit „/", '
                    + '„." oder mit einem Punkt beginnend.');
                return;
            }
            try {
                Gio.File.new_for_path(eintrag.pfad).set_display_name(
                    neu.trim(), null);
            } catch (e) {
                this._sagen('Umbenennen ging nicht: ' + e.message);
            }
        }).open();
    }

    /*
     * Etwas sagen, das der Benutzer auch sieht.
     *
     * logError() landet im Journal - also nirgends. Genau daran lag
     * es, dass der kaputte Doppelklick zwei Wochen unbemerkt blieb.
     */
    _sagen(text) {
        Main.notify('FENSTERRahmen', text);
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
