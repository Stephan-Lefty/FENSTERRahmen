/*
 * FENSTERWechsel: Das Menü der rechten Maustaste auf der Leiste
 *
 * WARUM HIER UND NICHT IM STARTMENUE
 *
 * Festgelegt von Stephan am 19.11.2026:
 *
 *   "Über das Menü immer nur von GNOME auf Win und zurück
 *    umschalten. Alle anderen Einstellungen unter Win dann mit einem
 *    Rechtsklick auf die Leiste."
 *
 * Das trennt zwei Dinge, die vorher vermischt waren. Der Umstieg ist
 * eine Entscheidung, die man einmal trifft - die gehoert ins Menue.
 * Das Einrichten ist Feinarbeit an etwas, das man vor sich sieht -
 * das gehoert an die Stelle, auf die man zeigt.
 *
 * WAS HIER NICHT HINEINPASST
 *
 * Farbe und Menueknopf-Bild. Ein Shell-Menue kann keinen Farbwaehler
 * und keinen Dateidialog zeigen; dafuer gibt es das
 * Einstellungsfenster, und der letzte Eintrag fuehrt dorthin.
 */

import Clutter from 'gi://Clutter';
import GObject from 'gi://GObject';
import Shell from 'gi://Shell';
import St from 'gi://St';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';
import {Slider} from 'resource:///org/gnome/shell/ui/slider.js';

const STILE = [
    ['rand', 'Klassisch – Symbole am Rand'],
    ['zentriert', 'Modern – Symbole in der Mitte'],
];

const PLAETZE = [
    ['unten', 'Unten'],
    ['oben', 'Oben'],
    ['links', 'Links'],
    ['rechts', 'Rechts'],
];

/* Das Praefix der eigenen Menueeintraege. Selbst vergeben in
 * stand.py - deshalb verlaesslich und kein geratener Name. */
const EIGENES_PRAEFIX = 'de.stephanlefty.FENSTERWechsel.';

/*
 * Ein Schieberegler als Menueeintrag.
 *
 * GNOME hatte frueher PopupSliderMenuItem, heute setzt man den
 * Slider aus ui/slider.js selbst in einen Eintrag. Der Eintrag darf
 * dabei NICHT aktivierbar sein - sonst schliesst sich das Menue beim
 * ersten Klick auf den Regler, und man kann ihn nie bewegen.
 */
const Reglerzeile = GObject.registerClass(
class Reglerzeile extends PopupMenu.PopupBaseMenuItem {
    _init(titel, wert, beiAenderung) {
        super._init({activate: false});

        this._titel = new St.Label({
            text: titel,
            y_align: Clutter.ActorAlign.CENTER,
        });
        this.add_child(this._titel);

        this._regler = new Slider(wert);
        this._regler.x_expand = true;
        this.add_child(this._regler);

        this._regler.connect('notify::value', () => {
            beiAenderung(this._regler.value);
        });

        /* Pfeiltasten und Bild-auf/ab an den Regler weiterreichen.
         * Ohne das bewegt die linke Pfeiltaste die Menueauswahl
         * weiter, statt den Regler zu verstellen. */
        this.connect('key-press-event', (_eintrag, ereignis) =>
            this._regler.emit('key-press-event', ereignis));
    }

    setzeTitel(text) {
        this._titel.text = text;
    }
});

/*
 * Das Menue selbst.
 *
 * Es haengt an keinem Knopf, sondern wird an der Mausstelle
 * geoeffnet. Deshalb ein eigener Anker: ein unsichtbarer Actor, den
 * wir vor dem Oeffnen dorthin setzen, wo geklickt wurde. GNOMEs
 * PopupMenu braucht etwas, woran es sich ausrichten kann - ohne
 * Anker erscheint es in der Ecke.
 */
export class Leistenmenue {
    constructor(einstellungen, oeffneEinstellungen) {
        this._eigene = einstellungen;
        this._oeffneEinstellungen = oeffneEinstellungen;

        this._anker = new St.Widget({width: 0, height: 0, opacity: 0});
        Main.layoutManager.uiGroup.add_child(this._anker);

        this.menu = new PopupMenu.PopupMenu(this._anker, 0.0, St.Side.BOTTOM);
        this.menu.actor.add_style_class_name('fw-leistenmenue');
        Main.layoutManager.uiGroup.add_child(this.menu.actor);
        this.menu.actor.hide();

        this._manager = new PopupMenu.PopupMenuManager(this._anker);
        this._manager.addMenu(this.menu);

        this._bauen();
    }

    _bauen() {
        /* Die Stile. Punkte statt Haekchen: Es ist eine Auswahl aus
         * zwei Moeglichkeiten, keine Liste von Schaltern. */
        this._stilEintraege = new Map();
        for (const [wert, titel] of STILE) {
            const eintrag = new PopupMenu.PopupMenuItem(titel);
            eintrag.connect('activate', () =>
                this._eigene.set_string('stil', wert));
            this.menu.addMenuItem(eintrag);
            this._stilEintraege.set(wert, eintrag);
        }

        this.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

        /* Der Leistenplatz steckt in einem Untermenue: Vier weitere
         * Zeilen auf der obersten Ebene machen aus einem
         * ueberschaubaren Menue eine Liste, die man lesen muss. */
        this._platzMenue = new PopupMenu.PopupSubMenuMenuItem('Leiste am Rand');
        this._platzEintraege = new Map();
        for (const [wert, titel] of PLAETZE) {
            const eintrag = new PopupMenu.PopupMenuItem(titel);
            eintrag.connect('activate', () =>
                this._eigene.set_string('leistenplatz', wert));
            this._platzMenue.menu.addMenuItem(eintrag);
            this._platzEintraege.set(wert, eintrag);
        }
        this.menu.addMenuItem(this._platzMenue);

        this.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

        /* Der Regler arbeitet in 0 bis 1, die Einstellung in Prozent.
         * Prozent ist das, was Stephan genannt hat und was im
         * Einstellungsfenster steht - also wird hier umgerechnet und
         * nicht dort. */
        this._regler = new Reglerzeile(
            this._reglerTitel(), this._eigene.get_int('deckkraft') / 100,
            wert => {
                const prozent = Math.round(wert * 100);
                if (prozent !== this._eigene.get_int('deckkraft'))
                    this._eigene.set_int('deckkraft', prozent);
                this._regler.setzeTitel(this._reglerTitel(prozent));
            });
        this.menu.addMenuItem(this._regler);

        this.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

        /* Ein Schalter, kein Eintrag mit Punkt: Es ist ein An und
         * Aus, keine Auswahl aus mehreren. */
        this._flaechen = new PopupMenu.PopupSwitchMenuItem(
            'Arbeitsflächen anzeigen',
            this._eigene.get_boolean('arbeitsflaechen'));
        this._flaechen.connect('toggled', (_eintrag, an) =>
            this._eigene.set_boolean('arbeitsflaechen', an));
        this.menu.addMenuItem(this._flaechen);

        this.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

        const mehr = new PopupMenu.PopupMenuItem('Weitere Einstellungen …');
        mehr.connect('activate', () => this._oeffneEinstellungen());
        this.menu.addMenuItem(mehr);

        /*
         * ZURUECK ZU GNOME
         *
         * Festgelegt von Stephan am 19.11.2026: "FENSTERWechsel
         * können wir jetzt bei dem Menü rausnehmen, wenn du auf den
         * Rechtsklick der Taskleiste auch noch GNOME einpflegst."
         *
         * Damit liegt alles, was die Oberflaeche betrifft, an einer
         * Stelle - und das Startmenue zeigt nur noch Programme.
         *
         * Aufgerufen wird der vorhandene Menueeintrag und kein
         * eigener Befehl: Er traegt Terminal=true, also sieht man,
         * was passiert, und bekommt die Meldungen am Ende zu lesen.
         * Ein stiller Aufruf im Hintergrund waere bei einem Schritt,
         * der die ganze Oberflaeche umstellt, das Falsche.
         */
        this.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

        const zurueck = new PopupMenu.PopupMenuItem('Zurück zu GNOME');
        zurueck.connect('activate', () => {
            const eintrag = Shell.AppSystem.get_default()
                .lookup_app(`${EIGENES_PRAEFIX}original.desktop`);
            if (eintrag)
                eintrag.activate();
            else
                Main.notify('FENSTERWechsel',
                    'Der Eintrag zum Zurückstellen fehlt. '
                    + 'Im Terminal:  fensterwechsel zurueck');
        });
        this.menu.addMenuItem(zurueck);

        /* Beim Oeffnen nachsehen, was gilt. Die Werte koennen sich
         * ueber das Einstellungsfenster oder die Kommandozeile
         * geaendert haben - ein Menue, das einen alten Stand anzeigt,
         * ist schlimmer als keines. */
        this.menu.connect('open-state-changed', (_m, offen) => {
            if (offen)
                this._auffrischen();
        });
    }

    _reglerTitel(prozent) {
        const wert = prozent ?? this._eigene.get_int('deckkraft');
        return `Sichtbar ${wert} %`;
    }

    _auffrischen() {
        const stil = this._eigene.get_string('stil');
        for (const [wert, eintrag] of this._stilEintraege) {
            eintrag.setOrnament(wert === stil
                ? PopupMenu.Ornament.DOT : PopupMenu.Ornament.NO_DOT);
        }

        const platz = this._eigene.get_string('leistenplatz');
        for (const [wert, eintrag] of this._platzEintraege) {
            eintrag.setOrnament(wert === platz
                ? PopupMenu.Ornament.DOT : PopupMenu.Ornament.NO_DOT);
        }
        const gewaehlt = PLAETZE.find(([w]) => w === platz);
        this._platzMenue.label.text = `Leiste am Rand: ${gewaehlt?.[1] ?? platz}`;

        const prozent = this._eigene.get_int('deckkraft');
        this._regler.setzeTitel(this._reglerTitel(prozent));

        /* setToggleState und nicht "toggle": Das Erste setzt den
         * Zustand, das Zweite dreht ihn um - und loest dabei das
         * Signal aus, das die Einstellung aendert. Beim blossen
         * Oeffnen des Menues waere das ein Umschalten ohne Klick. */
        this._flaechen.setToggleState(
            this._eigene.get_boolean('arbeitsflaechen'));
    }

    /* An der Mausstelle oeffnen. */
    oeffnenBei(x, y) {
        this._anker.set_position(Math.round(x), Math.round(y));
        this.menu.open(true);
    }

    destroy() {
        this._manager.removeMenu(this.menu);
        this.menu.destroy();
        this._anker.destroy();
    }
}
