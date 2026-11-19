/*
 * FENSTERWechsel: Fensterleiste
 *
 * Eine Leiste am unteren Bildschirmrand mit den offenen Fenstern -
 * der eigene Unterbau fuer FENSTERWechsel.
 *
 * WARUM DAS HIER STEHT
 *
 * FENSTERWechsel setzte bisher auf Dash to Panel. Das ist ein gutes
 * Projekt - seit 2016 gepflegt, 16.000 Zeilen, zwei Entwickler. Aber
 * es ist fremd, und mit ihm stehen und fallen drei der neun Merkmale.
 * Ziel ist, ohne fremde Erweiterungen auszukommen.
 *
 * Von jenen 16.000 Zeilen brauchen wir einen Bruchteil: eine Leiste,
 * die offenen Fenster, ein Klick zum Wechseln. Keine Vorschaubilder,
 * keine zwanzig Einstellungen, kein eigener Dialog - die Einstellungen
 * kommen aus gsettings, dort wo FENSTERWechsel sie ohnehin setzt.
 *
 * AUFBAU
 *
 * GNOME ab Fassung 45 nutzt ES-Module und eine Extension-Klasse mit
 * enable() und disable(). Alles, was enable() anlegt, muss disable()
 * wieder abraeumen - sonst bleibt beim Abschalten etwas stehen, und
 * beim naechsten Einschalten liegt es doppelt da.
 */

import St from 'gi://St';
import Clutter from 'gi://Clutter';
import Meta from 'gi://Meta';
import Shell from 'gi://Shell';
import GObject from 'gi://GObject';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

/* Hoehe der Leiste in Pixeln. Spaeter aus gsettings; fuer den
 * Prototyp fest, damit die Machbarkeit nicht an Nebensachen haengt. */
const LEISTENHOEHE = 44;

/* Ein Knopf in der Leiste, der fuer ein Fenster steht. */
const Fensterknopf = GObject.registerClass(
class Fensterknopf extends St.Button {
    _init(fenster) {
        super._init({
            style_class: 'fensterleiste-knopf',
            can_focus: true,
            x_expand: false,
        });

        this._fenster = fenster;

        const kasten = new St.BoxLayout({
            style_class: 'fensterleiste-knopf-inhalt',
            y_align: Clutter.ActorAlign.CENTER,
        });

        /* Das Symbol des Programms, nicht des Fensters: Ein Fenster
         * hat keines, die Anwendung schon. */
        const verwaltung = Shell.WindowTracker.get_default();
        const anwendung = verwaltung.get_window_app(fenster);
        if (anwendung) {
            kasten.add_child(anwendung.create_icon_texture(24));
        }

        this._beschriftung = new St.Label({
            text: this._kurzerTitel(),
            y_align: Clutter.ActorAlign.CENTER,
            style_class: 'fensterleiste-titel',
        });
        kasten.add_child(this._beschriftung);

        this.set_child(kasten);

        /* Der Titel aendert sich im Betrieb - ein Browser zeigt den
         * Namen der Seite. Ohne dieses Signal bliebe die Beschriftung
         * auf dem Stand von vorhin stehen. */
        this._titelSignal = fenster.connect(
            'notify::title', () => this._titelAuffrischen());

        this.connect('clicked', () => this._umschalten());
        this.connect('destroy', () => this._abraeumen());

        /* Sichtbar machen, welches Fenster gerade vorn ist. Ohne das
         * sieht die Leiste aus wie eine Liste ohne Gegenwart. */
        this._fokusSignal = fenster.connect(
            'focus', () => this.hervorhebung());
        this.hervorhebung();
    }

    _kurzerTitel() {
        const titel = this._fenster.get_title() || '';
        return titel.length > 28 ? `${titel.slice(0, 27)}…` : titel;
    }

    _titelAuffrischen() {
        this._beschriftung.text = this._kurzerTitel();
    }

    /* Klick auf ein Fenster: nach vorn holen - oder minimieren, wenn
     * es schon vorn ist. Genau so verhaelt sich eine Taskleiste auf
     * dem gewohnten System, und das ist der Punkt. */
    _umschalten() {
        if (this._fenster.has_focus() && !this._fenster.minimized) {
            this._fenster.minimize();
            return;
        }
        this._fenster.activate(global.get_current_time());
    }

    hervorhebung() {
        if (this._fenster.has_focus())
            this.add_style_class_name('aktiv');
        else
            this.remove_style_class_name('aktiv');
    }

    _abraeumen() {
        for (const name of ['_titelSignal', '_fokusSignal']) {
            if (this[name]) {
                this._fenster.disconnect(this[name]);
                this[name] = null;
            }
        }
    }

    get fenster() {
        return this._fenster;
    }
});

/* Die Leiste selbst. */
const Fensterleiste = GObject.registerClass(
class Fensterleiste extends St.Widget {
    _init() {
        super._init({
            style_class: 'fensterleiste',
            layout_manager: new Clutter.BinLayout(),
            reactive: true,
        });

        /* Drei Bereiche nebeneinander, wie bei einer gewohnten
         * Taskleiste: links die Fenster, rechts Uhr und
         * Systemsymbole. Die Mitte bleibt vorerst leer - dort kaeme
         * spaeter die zentrierte Anordnung hin. */
        this._reihe = new St.BoxLayout({
            style_class: 'fensterleiste-reihe',
            x_expand: true,
            y_expand: true,
        });
        this.add_child(this._reihe);

        this._kasten = new St.BoxLayout({
            style_class: 'fensterleiste-kasten',
            x_expand: true,
            y_align: Clutter.ActorAlign.FILL,
        });
        this._reihe.add_child(this._kasten);

        /* Hier hinein wandern GNOMEs eigene Elemente. */
        this.systembereich = new St.BoxLayout({
            style_class: 'fensterleiste-system',
            x_expand: false,
            y_align: Clutter.ActorAlign.FILL,
        });
        this._reihe.add_child(this.systembereich);

        this._knoepfe = new Map();
    }

    /* Die Liste von Grund auf neu aufbauen.
     *
     * Einzelne Knoepfe zu ergaenzen und zu entfernen waere sparsamer
     * und deutlich fehleranfaelliger: Fenster wechseln die
     * Arbeitsflaeche, werden verschoben, schliessen sich waehrend des
     * Aufbaus. Bei einer Handvoll Fenstern kostet ein Neuaufbau
     * nichts. */
    auffrischen() {
        this._kasten.destroy_all_children();
        this._knoepfe.clear();

        const flaeche = global.workspace_manager.get_active_workspace();
        for (const fenster of global.display.get_tab_list(
                 Meta.TabList.NORMAL, flaeche)) {
            if (fenster.skip_taskbar)
                continue;
            const knopf = new Fensterknopf(fenster);
            this._kasten.add_child(knopf);
            this._knoepfe.set(fenster, knopf);
        }
    }

    hervorhebungen() {
        for (const knopf of this._knoepfe.values())
            knopf.hervorhebung();
    }
});

/* Die Elemente der GNOME-Leiste, die nach unten wandern.
 *
 * Sie werden UMGEHAENGT, nicht nachgebaut. Eine eigene Uhr waere
 * schnell geschrieben; ein eigener Kalender mit Terminen, eine eigene
 * Lautstaerkeregelung, ein eigenes Netzwerkmenue und ein eigener
 * Abmeldedialog nicht. Alles das haengt an diesen beiden Elementen,
 * und es funktioniert weiter, wenn man sie an einen anderen Ort
 * stellt.
 *
 * Die Namen sind nicht geraten: Sie stehen so im Quelltext von
 * Dash to Panel, das sie seit Jahren in Gebrauch hat.
 */
const SYSTEMELEMENTE = ['dateMenu', 'quickSettings'];

export default class FensterleisteExtension extends Extension {
    enable() {
        this._leiste = new Fensterleiste();

        /* In die Ebene der Leisten haengen, nicht in den Fensterbereich:
         * Sonst liegt sie unter den Fenstern. */
        Main.layoutManager.addChrome(this._leiste, {
            affectsStruts: true,
            trackFullscreen: true,
        });

        this._leistePlatzieren();

        /* Auf alles hoeren, was die Liste veraendert. Jede dieser
         * Verbindungen wird in disable() wieder geloest - eine
         * vergessene haelt die Erweiterung im Speicher und laesst sie
         * beim naechsten Einschalten doppelt laufen. */
        this._signale = [
            [global.display, 'window-created'],
            [global.display, 'grab-op-end'],
            [global.workspace_manager, 'active-workspace-changed'],
        ].map(([quelle, name]) => {
            const kennung = quelle.connect(name, () => this._auffrischen());
            return {quelle, kennung};
        });

        /* Geschlossene Fenster meldet "window-created" nicht. */
        this._fensterSignal = global.window_manager.connect(
            'destroy', () => this._auffrischen());

        /* Der Wechsel des Vordergrundfensters aendert die Liste nicht,
         * nur die Hervorhebung - deshalb kein voller Neuaufbau. */
        this._fokusSignal = global.display.connect(
            'notify::focus-window', () => this._leiste?.hervorhebungen());

        this._groesseSignal = Main.layoutManager.connect(
            'monitors-changed', () => this._leistePlatzieren());

        this._systemUebernehmen();
        this._auffrischen();
    }

    /* GNOMEs Uhr und Systemsymbole in die eigene Leiste holen.
     *
     * Gemerkt wird, WO sie herkamen und an welcher Stelle - beim
     * Abschalten muessen sie genau dorthin zurueck. Sie einfach
     * irgendwo wieder anzuhaengen hiesse, die obere Leiste in
     * veraenderter Reihenfolge zu hinterlassen.
     */
    _systemUebernehmen() {
        this._entliehen = [];

        for (const name of SYSTEMELEMENTE) {
            const element = Main.panel.statusArea[name];
            if (!element?.container)
                continue;

            const behaelter = element.container;
            const herkunft = behaelter.get_parent();
            if (!herkunft)
                continue;

            const stelle = herkunft.get_children().indexOf(behaelter);
            this._entliehen.push({behaelter, herkunft, stelle});

            herkunft.remove_child(behaelter);
            this._leiste.systembereich.add_child(behaelter);
        }

        /* Die obere Leiste verbergen, sobald sie leer ist. Sie
         * stehen zu lassen hiesse, zwei Leisten zu haben, von denen
         * eine nichts mehr enthaelt. */
        if (this._entliehen.length)
            Main.panel.hide();
    }

    _systemZurueckgeben() {
        for (const {behaelter, herkunft, stelle} of this._entliehen ?? []) {
            behaelter.get_parent()?.remove_child(behaelter);
            herkunft.insert_child_at_index(behaelter, stelle);
        }
        this._entliehen = null;
        Main.panel.show();
    }

    disable() {
        this._systemZurueckgeben();
        for (const {quelle, kennung} of this._signale ?? [])
            quelle.disconnect(kennung);
        this._signale = null;

        if (this._fensterSignal) {
            global.window_manager.disconnect(this._fensterSignal);
            this._fensterSignal = null;
        }
        if (this._fokusSignal) {
            global.display.disconnect(this._fokusSignal);
            this._fokusSignal = null;
        }
        if (this._groesseSignal) {
            Main.layoutManager.disconnect(this._groesseSignal);
            this._groesseSignal = null;
        }

        if (this._leiste) {
            Main.layoutManager.removeChrome(this._leiste);
            this._leiste.destroy();
            this._leiste = null;
        }
    }

    _leistePlatzieren() {
        if (!this._leiste)
            return;
        const bildschirm = Main.layoutManager.primaryMonitor;
        if (!bildschirm)
            return;

        this._leiste.set_position(
            bildschirm.x, bildschirm.y + bildschirm.height - LEISTENHOEHE);
        this._leiste.set_size(bildschirm.width, LEISTENHOEHE);
    }

    _auffrischen() {
        this._leiste?.auffrischen();
    }
}
