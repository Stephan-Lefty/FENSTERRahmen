/*
 * FENSTERWechsel: Fensterleiste
 *
 * Eine Leiste am unteren Bildschirmrand mit den angehefteten
 * Programmen und den offenen Fenstern - der eigene Unterbau fuer
 * FENSTERWechsel.
 *
 * WARUM DAS HIER STEHT
 *
 * FENSTERWechsel setzte bisher auf Dash to Panel. Das ist ein gutes
 * Projekt - seit 2016 gepflegt, 16.000 Zeilen, zwei Entwickler. Aber
 * es ist fremd, und mit ihm stehen und fallen drei der neun Merkmale.
 * Ziel ist, ohne fremde Erweiterungen auszukommen.
 *
 * Von jenen 16.000 Zeilen brauchen wir einen Bruchteil. Keine
 * Vorschaubilder, keine zwanzig Einstellungen, kein eigener Dialog -
 * die Einstellungen kommen aus gsettings, dort wo FENSTERWechsel sie
 * ohnehin setzt.
 *
 * DAS LEITBILD: EIN SYMBOL JE PROGRAMM
 *
 * Nicht je Fenster. Ein angeheftetes Programm steht immer an
 * derselben Stelle - ob es laeuft oder nicht. Laeuft es, bekommt es
 * eine Markierung; ein Klick holt es nach vorn statt es noch einmal
 * zu starten. Genau so verhaelt sich die Leiste auf dem gewohnten
 * System, und darauf kommt es an: Wer sein Programm sucht, soll
 * immer an dieselbe Stelle greifen.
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
import Gio from 'gi://Gio';
import GObject from 'gi://GObject';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

import {Startknopf} from './startmenue.js';

/* Hoehe der Leiste in Pixeln. Spaeter aus gsettings; fuer den
 * Prototyp fest, damit die Machbarkeit nicht an Nebensachen haengt. */
const LEISTENHOEHE = 44;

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

/*
 * Gehoert dieses Fenster in die Leiste?
 *
 * Drei Bedingungen, und die zweite ist der Grund, warum diese
 * Funktion ueberhaupt existiert:
 *
 * 1. NORMAL - Dialoge und Werkzeugfenster haengen an ihrem
 *    Hauptfenster und brauchen keinen eigenen Knopf.
 *
 * 2. Nicht das Fenster von Desktop Icons NG. Jene Erweiterung malt
 *    die Schreibtischsymbole in ein gewoehnliches Fenster und bittet
 *    mit set_skip_taskbar_hint(), es zu uebergehen. Das ist ein
 *    X11-Hinweis, und unter Wayland tut er nichts - in der ersten
 *    Fassung stand deshalb ein Knopf namens "@!0,0;BDHF" ganz links
 *    in der Leiste (19.11.2026, Debian-VM).
 *    Wo der Hinweis nicht ankommt, bleibt die Markierung, die DING
 *    selbst an sein Fenster haengt. Dash to Panel prueft sie an drei
 *    Stellen - das ist kein geratener Name, sondern der Weg, den das
 *    Projekt seit Jahren geht.
 *
 * 3. skip_taskbar fuer alles uebrige, das sich korrekt meldet.
 */
function zeigbar(fenster) {
    return fenster.get_window_type() === Meta.WindowType.NORMAL &&
        !fenster.customJS_ding &&
        !fenster.skip_taskbar;
}

/* Ein Knopf in der Leiste. Er steht fuer ein PROGRAMM, nicht fuer ein
 * Fenster - siehe das Leitbild oben. */
const Programmknopf = GObject.registerClass(
class Programmknopf extends St.Button {
    _init(programm) {
        super._init({
            style_class: 'fensterleiste-knopf',
            can_focus: true,
            x_expand: false,
        });

        this._programm = programm;

        const kasten = new St.BoxLayout({
            style_class: 'fensterleiste-knopf-inhalt',
            y_align: Clutter.ActorAlign.CENTER,
        });
        kasten.add_child(programm.create_icon_texture(22));

        /* Angeheftete Programme, die nicht laufen, zeigen nur ihr
         * Symbol - wie auf dem gewohnten System. Mit Beschriftung
         * waere die Leiste nach sieben Favoriten voll, bevor das
         * erste Fenster offen ist. */
        const offen = this._fenster();
        if (offen.length > 0) {
            this._beschriftung = new St.Label({
                text: this._kurzerTitel(offen),
                y_align: Clutter.ActorAlign.CENTER,
                style_class: 'fensterleiste-titel',
            });
            kasten.add_child(this._beschriftung);
        }

        /* Ein schmaler Strich an der Leistenkante zeigt "laeuft" -
         * so, wie man es kennt. */
        /* Kein y_expand: Der Stapel soll genau so hoch sein wie sein
         * Inhalt und als Ganzes mittig stehen. Mit y_expand verteilt
         * St den Restplatz selbst, und das Symbol sass 6,5 Pixel
         * ueber der Uhr (nachgemessen am Bildschirm, 19.11.2026).
         *
         * Den Rest besorgt das Polster ueber dem Symbol: Es ist so
         * hoch wie der Laufstrich samt Abstand darunter. Ohne das
         * zieht der Strich das Symbol nach oben - er zaehlt zur Hoehe
         * des Stapels, obwohl er optisch zur Leistenkante gehoert. */
        const stapel = new St.BoxLayout({
            vertical: true,
            y_align: Clutter.ActorAlign.CENTER,
        });
        stapel.add_child(kasten);
        stapel.add_child(new St.Widget({
            style_class: offen.length > 0
                ? 'fensterleiste-punkt aktiv-punkt'
                : 'fensterleiste-punkt',
            x_align: Clutter.ActorAlign.CENTER,
        }));
        this.set_child(stapel);

        this.connect('clicked', () => this._umschalten());
        this.hervorhebung();
    }

    /* Nur die Fenster auf der aktuellen Arbeitsflaeche. */
    _fenster() {
        const flaeche = global.workspace_manager.get_active_workspace();
        return this._programm.get_windows().filter(
            f => zeigbar(f) && f.get_workspace() === flaeche);
    }

    _kurzerTitel(offen) {
        const titel = offen.length > 1
            ? `${this._programm.get_name()} (${offen.length})`
            : (offen[0]?.get_title() || this._programm.get_name());
        return titel.length > 26 ? `${titel.slice(0, 25)}…` : titel;
    }

    /*
     * Ein Klick tut dreierlei, je nach Lage - und das ist kein
     * Zufall, sondern das gewohnte Verhalten:
     *
     *   laeuft nicht         starten
     *   laeuft, nicht vorn   nach vorn holen
     *   laeuft und vorn      minimieren
     *
     * Bei mehreren Fenstern wird durchgeschaltet statt minimiert:
     * Wer dreimal auf dasselbe Symbol klickt, will seine drei
     * Fenster sehen, nicht dreimal dasselbe.
     */
    _umschalten() {
        const offen = this._fenster();

        if (offen.length === 0) {
            this._programm.activate();
            return;
        }

        if (offen.length > 1) {
            const vorn = offen.find(f => f.has_focus());
            const naechstes = vorn
                ? offen[(offen.indexOf(vorn) + 1) % offen.length]
                : offen[0];
            naechstes.activate(global.get_current_time());
            return;
        }

        const fenster = offen[0];
        if (fenster.has_focus() && !fenster.minimized)
            fenster.minimize();
        else
            fenster.activate(global.get_current_time());
    }

    hervorhebung() {
        if (this._fenster().some(f => f.has_focus()))
            this.add_style_class_name('aktiv');
        else
            this.remove_style_class_name('aktiv');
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

        /* Zwei Bereiche: links die Programme, rechts Uhr und
         * Systemsymbole. */
        this._reihe = new St.BoxLayout({
            style_class: 'fensterleiste-reihe',
            x_expand: true,
            y_expand: true,
        });
        this.add_child(this._reihe);

        /* Ganz links der Startknopf - die Stelle, an der ihn jeder
         * Umsteiger zuerst sucht. Er wird von aussen eingehaengt,
         * damit die Leiste nichts ueber das Menue wissen muss. */
        this.startbereich = new St.BoxLayout({
            style_class: 'fensterleiste-start',
            x_expand: false,
            y_align: Clutter.ActorAlign.FILL,
        });
        this._reihe.add_child(this.startbereich);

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

        /* ABMELDEN IST KEIN ABSCHALTEN.
         *
         * Beim Abmelden raeumt die Shell ihre Oberflaeche ab, BEVOR
         * sie den Erweiterungen Bescheid sagt. Dazwischen sterben die
         * Fenster, unsere Signale feuern ein letztes Mal, und
         * auffrischen() greift auf einen Kasten zu, den es auf der
         * C-Seite nicht mehr gibt:
         *
         *   Object St.BoxLayout has been already disposed
         *   - impossible to access it
         *
         * Sichtbar wurde das erst im Journal, nicht auf dem
         * Bildschirm (19.11.2026). Harmlos war es trotzdem nicht: Es
         * sind zwei Ausnahmen in einem Ablauf, in dem GNOME ohnehin
         * genug zu tun hat.
         *
         * "destroy" kommt, solange das Objekt noch benutzbar ist -
         * danach ist dieses Kennzeichen die einzige verlaessliche
         * Auskunft darueber, dass es weg ist. */
        this._abgeraeumt = false;
        this.connect('destroy', () => {
            this._abgeraeumt = true;
        });
    }

    get istWeg() {
        return this._abgeraeumt;
    }

    /*
     * Die Liste von Grund auf neu aufbauen.
     *
     * Einzelne Knoepfe zu ergaenzen und zu entfernen waere sparsamer
     * und deutlich fehleranfaelliger: Fenster wechseln die
     * Arbeitsflaeche, Programme starten und enden waehrend des
     * Aufbaus. Bei einer Handvoll Programmen kostet ein Neuaufbau
     * nichts.
     *
     * REIHENFOLGE: erst die angehefteten in der Reihenfolge der
     * Favoriten, dann die uebrigen laufenden. Die angehefteten
     * stehen damit immer an derselben Stelle - das ist der ganze
     * Sinn des Anheftens.
     */
    auffrischen(angeheftete) {
        if (this._abgeraeumt)
            return;

        this._kasten.destroy_all_children();
        this._knoepfe.clear();

        const verwaltung = Shell.AppSystem.get_default();
        const gezeigt = new Set();

        for (const kennung of angeheftete) {
            const programm = verwaltung.lookup_app(kennung);
            if (!programm)
                continue;
            this._knopfAnlegen(programm);
            gezeigt.add(programm);
        }

        /* Alles, was laeuft und nicht angeheftet ist, kommt dahinter -
         * in der Reihenfolge, in der die Fenster zuletzt benutzt
         * wurden. */
        const flaeche = global.workspace_manager.get_active_workspace();
        for (const fenster of global.display.get_tab_list(
                 Meta.TabList.NORMAL, flaeche)) {
            if (!zeigbar(fenster))
                continue;
            const programm =
                Shell.WindowTracker.get_default().get_window_app(fenster);
            if (!programm || gezeigt.has(programm))
                continue;
            this._knopfAnlegen(programm);
            gezeigt.add(programm);
        }
    }

    _knopfAnlegen(programm) {
        const knopf = new Programmknopf(programm);
        this._kasten.add_child(knopf);
        this._knoepfe.set(programm, knopf);
    }

    hervorhebungen() {
        if (this._abgeraeumt)
            return;
        for (const knopf of this._knoepfe.values())
            knopf.hervorhebung();
    }
});

export default class FensterleisteExtension extends Extension {
    enable() {
        this._leiste = new Fensterleiste();

        /* In die Ebene der Leisten haengen, nicht in den Fensterbereich:
         * Sonst liegt sie unter den Fenstern. */
        Main.layoutManager.addChrome(this._leiste, {
            affectsStruts: true,
            trackFullscreen: true,
        });

        /* Die Favoriten kommen aus GNOMEs eigener Einstellung. Eine
         * eigene Liste waere eine zweite Wahrheit: Wer ein Programm
         * in der Uebersicht anheftet, erwartet es auch hier. */
        this._einstellungen = new Gio.Settings({schema_id: 'org.gnome.shell'});
        this._favoritenSignal = this._einstellungen.connect(
            'changed::favorite-apps', () => this._auffrischen());

        this._leistePlatzieren();

        /* Auf alles hoeren, was die Liste veraendert. Jede dieser
         * Verbindungen wird in disable() wieder geloest - eine
         * vergessene haelt die Erweiterung im Speicher und laesst sie
         * beim naechsten Einschalten doppelt laufen. */
        this._signale = [
            [global.display, 'window-created'],
            [global.display, 'grab-op-end'],
            [global.workspace_manager, 'active-workspace-changed'],
            [Shell.AppSystem.get_default(), 'app-state-changed'],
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

        this._startknopfAnlegen();
        this._systemUebernehmen();
        this._auffrischen();
    }

    /*
     * Der Startknopf mit dem eigenen Symbol.
     *
     * Er haengt in der Leiste, gehoert aber zu GNOMEs Menuesystem:
     * PanelMenu.Button muss dem Menuemanager bekannt sein, sonst
     * schliesst sich das Menue nicht, wenn man danebenklickt, und
     * zwei geoeffnete Menues wissen nichts voneinander.
     *
     * Deshalb die Anmeldung bei Main.panel.menuManager - sie ist der
     * Grund, warum man einen PanelMenu.Button nicht einfach
     * irgendwohin haengen kann.
     */
    _startknopfAnlegen() {
        /* Das graue Symbol, nicht das bunte Programmsymbol: In der
         * Leiste steht es neben Uhr und Systemsymbolen, und die sind
         * einfarbig. Ein buntes Bild daneben liest sich wie ein
         * weiteres Programm, nicht wie der Zugang zum Menue. */
        const symbol = `${this.path}/bilder/menuesymbol.png`;
        this._start = new Startknopf(symbol);

        /* container ist die Huelle, die PanelMenu.Button sich selbst
         * gibt. Sie muss mit umziehen - der Knopf allein liesse das
         * Menue an der falschen Stelle aufgehen. */
        this._start.container.get_parent()?.remove_child(this._start.container);
        this._leiste.startbereich.add_child(this._start.container);

        Main.panel.menuManager.addMenu(this._start.menu);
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
        /* Ist die Leiste schon abgeraeumt, laeuft kein Abschalten,
         * sondern ein Abmelden - und dann baut die Shell die obere
         * Leiste gerade selbst ab. Dort noch etwas einhaengen zu
         * wollen, holt sich nur eine Ausnahme ab. */
        if (this._leiste?.istWeg) {
            this._entliehen = null;
            return;
        }

        for (const {behaelter, herkunft, stelle} of this._entliehen ?? []) {
            behaelter.get_parent()?.remove_child(behaelter);
            herkunft.insert_child_at_index(behaelter, stelle);
        }
        this._entliehen = null;
        Main.panel.show();
    }

    disable() {
        this._systemZurueckgeben();

        if (this._start) {
            Main.panel.menuManager.removeMenu(this._start.menu);
            this._start.destroy();
            this._start = null;
        }

        for (const {quelle, kennung} of this._signale ?? [])
            quelle.disconnect(kennung);
        this._signale = null;

        for (const [halter, name] of [
            [global.window_manager, '_fensterSignal'],
            [global.display, '_fokusSignal'],
            [Main.layoutManager, '_groesseSignal'],
            [this._einstellungen, '_favoritenSignal'],
        ]) {
            if (this[name]) {
                halter?.disconnect(this[name]);
                this[name] = null;
            }
        }
        this._einstellungen = null;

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
        const favoriten = this._einstellungen?.get_strv('favorite-apps') ?? [];
        this._leiste?.auffrischen(favoriten);
    }
}
