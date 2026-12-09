/*
 * FENSTERRahmen: Fensterleiste
 *
 * Eine Leiste am unteren Bildschirmrand mit den angehefteten
 * Programmen und den offenen Fenstern - der eigene Unterbau fuer
 * FENSTERRahmen.
 *
 * WARUM DAS HIER STEHT
 *
 * FENSTERRahmen setzte bisher auf Dash to Panel. Das ist ein gutes
 * Projekt - seit 2016 gepflegt, 16.000 Zeilen, zwei Entwickler. Aber
 * es ist fremd, und mit ihm stehen und fallen drei der neun Merkmale.
 * Ziel ist, ohne fremde Erweiterungen auszukommen.
 *
 * Von jenen 16.000 Zeilen brauchen wir einen Bruchteil. Keine
 * Vorschaubilder, keine zwanzig Einstellungen, kein eigener Dialog -
 * die Einstellungen kommen aus gsettings, dort wo FENSTERRahmen sie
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
import GLib from 'gi://GLib';
import GObject from 'gi://GObject';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as DND from 'resource:///org/gnome/shell/ui/dnd.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

import {Startknopf} from './startmenue.js';
import {Leistenmenue} from './leistenmenue.js';
import {Programmmenue} from './programmmenue.js';
import {Flaechenwaehler} from './arbeitsflaechen.js';
import {zeigbar} from './fenster.js';
import {faerbe} from './faerbung.js';
import {Ecken} from './ecken.js';
import {Schreibtisch} from './schreibtisch.js';
import {umsortieren, zielindex, zielOhneSichSelbst, gleich} from
    './leistenrechnung.js';

/* Wie dick die Leiste ist - Hoehe liegend, Breite stehend.
 *
 * Stehend braucht sie mehr: Dort sitzt die Uhr untereinander statt
 * nebeneinander, und unter 56 Pixeln bleibt von "19. Nov" nichts
 * Lesbares uebrig. */
const DICKE_WAAGERECHT = 44;
const DICKE_SENKRECHT = 56;

/*
 * Die Leiste waechst mit, wenn die Symbole nicht mehr hineinpassen.
 *
 * Gemeldet von Stephan am 21.11.2026, nachdem er die VM auf
 * 3840 x 2160 gestellt hatte: "Wir muessen noch mal an die
 * Icongroesse in der Taskleiste ran."
 *
 * 44 Pixel waren fuer einen Schirm mit 1152 Zeilen gedacht - dort
 * sind sie 3,8 % der Hoehe. Auf 2160 Zeilen ohne Skalierung sind es
 * 2,0 %, und die Leiste ist ein Streifen.
 *
 * DIE UNTERGRENZE BLEIBT. Wer nichts umstellt, bekommt weiterhin
 * genau 44 beziehungsweise 56 Pixel - eine Aenderung, die beim
 * bisherigen Wert nichts aendert, ist leichter zu pruefen als eine,
 * die ueberall etwas verschiebt. Erst wenn die Symbole groesser
 * werden als der Platz, waechst die Leiste.
 *
 * Die Zugaben sind nicht geraten: 12 Pixel liegend sind das Polster
 * (zweimal 3) plus der Laufstrich samt Abstand (4) plus zwei Pixel
 * Luft. Stehend kommt der Platz fuer die umbrechende Uhr dazu.
 */
function leistendicke(symbolgroesse, senkrecht, vorgabe = 0) {
    /* Eine eigene Hoehe gewinnt - aber nie gegen den Inhalt. Eine
     * Leiste, die ihre eigenen Symbole abschneidet, waere eine
     * Einstellung, die gesetzt aussieht und das Gegenteil bewirkt. */
    const noetig = senkrecht
        ? Math.max(DICKE_SENKRECHT, symbolgroesse + 24)
        : Math.max(DICKE_WAAGERECHT, symbolgroesse + 12);

    return vorgabe > 0 ? Math.max(vorgabe, noetig) : noetig;
}

/* Die Werte aus dem Schema. Dieselben Woerter wie in backend.py -
 * ein zweites Vokabular fuer dieselbe Sache waere eine
 * Uebersetzungstabelle, die irgendwann auseinanderlaeuft. */
const UNTEN = 'unten';
const OBEN = 'oben';
const LINKS = 'links';
const RECHTS = 'rechts';
const ZENTRIERT = 'zentriert';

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
 * Vertraegt diese Farbe helle Schrift?
 *
 * Gerechnet nach WCAG 2.1: erst die Kanaele linearisieren, dann mit
 * den Gewichten des menschlichen Auges mitteln, dann den
 * Kontrastabstand zu Weiss und zu Schwarz vergleichen.
 *
 * Das ist mehr Rechnung als "Mittelwert groesser 128", und sie
 * lohnt: Gruen wiegt fuer das Auge zehnmal so schwer wie Blau. Ein
 * saftiges Blau (#0000cc) kaeme nach dem Mittelwert als
 * "mittelhell" heraus, obwohl darauf nur Weiss lesbar ist - und ein
 * mittleres Gruen umgekehrt.
 */
function dunkelGenug(r, g, b) {
    const kanal = wert => {
        const s = wert / 255;
        return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
    };
    const leuchten = 0.2126 * kanal(r) + 0.7152 * kanal(g) + 0.0722 * kanal(b);

    /* Kontrastverhaeltnis nach WCAG: (heller + 0,05) / (dunkler + 0,05) */
    const gegenWeiss = 1.05 / (leuchten + 0.05);
    const gegenSchwarz = (leuchten + 0.05) / 0.05;

    return gegenWeiss >= gegenSchwarz;
}

/*
 * WARUM ORIENTATION UND NICHT VERTICAL
 *
 * St.BoxLayout hatte einmal eine Eigenschaft "vertical". GNOME hat
 * sie entfernt - unter GNOME 51 scheitert die Erweiterung sofort:
 *
 *     Error: No property vertical on StBoxLayout
 *
 * Gefunden am 20.11.2026 in der Arch-VM mit GNOME Shell 51.1,
 * angelegt genau zu diesem Zweck. Unter Debians GNOME 48 lief es
 * jahrelang.
 *
 * orientation geht in BEIDEN: GNOMEs eigener Code benutzt es schon
 * unter 48 an 42 Stellen und "vertical" an keiner einzigen. Wer
 * wissen will, was haelt, sieht nach, was der Hersteller selbst
 * benutzt - nicht, was gerade noch funktioniert.
 */

/* Ein Knopf in der Leiste. Er steht fuer ein PROGRAMM, nicht fuer ein
 * Fenster - siehe das Leitbild oben. */
const Programmknopf = GObject.registerClass(
class Programmknopf extends St.Button {
    _init(programm, mitTitel = true, menueseite = St.Side.BOTTOM,
          symbolstil = 'bunt', symbolfarbe = '', symbolgroesse = 22) {
        super._init({
            style_class: 'fensterleiste-knopf',
            can_focus: true,
            x_expand: false,
        });

        this._programm = programm;
        this._menueseite = menueseite;

        const kasten = new St.BoxLayout({
            style_class: 'fensterleiste-knopf-inhalt',
            y_align: Clutter.ActorAlign.CENTER,
            x_align: Clutter.ActorAlign.CENTER,
        });
        const symbol = programm.create_icon_texture(symbolgroesse);
        /* ZUSAETZLICH ALS STIL, nicht nur als Argument.
         *
         * create_icon_texture setzt icon_size - und das Stylesheet
         * setzt es gleich wieder, denn eine Klassenregel gewinnt
         * gegen einen Eigenschaftswert. Die Groesse haette
         * dagestanden und nichts getan, wie schon elf Mal in diesem
         * Projekt. Ein Stil am Aktor selbst gewinnt gegen beides. */
        symbol.set_style(`icon-size: ${symbolgroesse}px;`);
        faerbe(symbol, symbolstil, symbolfarbe);
        kasten.add_child(symbol);

        /* Angeheftete Programme, die nicht laufen, zeigen nur ihr
         * Symbol - wie auf dem gewohnten System. Mit Beschriftung
         * waere die Leiste nach sieben Favoriten voll, bevor das
         * erste Fenster offen ist.
         *
         * An einer senkrechten Leiste gilt das fuer ALLE: Dort ist
         * die Leiste 56 Pixel breit, und ein Fenstertitel braucht
         * das Fuenffache. */
        const offen = this._fenster();
        if (mitTitel && offen.length > 0) {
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
            orientation: Clutter.Orientation.VERTICAL,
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
        this._hinweisAnmelden();

        /*
         * DIE RECHTE MAUSTASTE GEHOERT DEM PROGRAMM, NICHT DER LEISTE
         *
         * Gemeldet von Stephan am 19.11.2026: "Wenn ich z.B. über dem
         * Firefox-Icon die rechte Maustaste bediene, dann will ich ja
         * ein anderes Menü."
         *
         * EVENT_STOP ist hier der ganze Punkt: Ohne das wandert der
         * Klick weiter zur Leiste, und es gingen zwei Menues auf -
         * erst das des Programms, dann das der Leiste darueber.
         */
        this.connect('button-press-event', (_aktor, ereignis) => {
            if (ereignis.get_button() !== Clutter.BUTTON_SECONDARY)
                return Clutter.EVENT_PROPAGATE;

            this._hinweisWeg();
            this._menueOeffnen();
            return Clutter.EVENT_STOP;
        });

        this.connect('destroy', () => {
            this._menue?.destroy();
            this._menue = null;
        });
    }

    /* Das Menue erst beim ersten Rechtsklick bauen.
     *
     * Bei sieben Favoriten plus offenen Fenstern waeren das sonst ein
     * Dutzend Menues, die beim Aufbau der Leiste entstehen und von
     * denen die meisten nie jemand sieht. */
    _menueOeffnen() {
        if (!this._menue)
            this._menue = new Programmmenue(this, this._programm, this._menueseite);
        this._menue.menu.toggle();
    }

    /*
     * DER NAME BEIM DARUEBERFAHREN
     *
     * Gemeldet von Stephan am 19.11.2026: "Wenn ich in der
     * Taskleiste über die Icons fahre wird mir auch nicht angezeigt
     * welches Programm sich dahinter versteckt."
     *
     * Ohne Beschriftung ist das Symbol die einzige Auskunft - und
     * bei der stehenden Leiste gibt es nie eine Beschriftung. Wer
     * zwei aehnliche Symbole hat, raet.
     *
     * GNOME hat dafuer keine fertige Kurzinfo fuer beliebige
     * Actors; die Shell baut ihre eigenen aus einem Label, das an
     * den Bildschirm gehaengt und nach einer Weile gezeigt wird.
     * Genau das steht hier - klein, aber es gibt nichts zum
     * Umhaengen.
     *
     * Der Zeitgeber ist kein Schmuck: Ohne ihn blitzt bei jedem
     * Mausweg ueber die Leiste eine Reihe von Kurzinfos auf.
     */
    _hinweisAnmelden() {
        this.connect('notify::hover', () => {
            if (this.hover)
                this._hinweisPlanen();
            else
                this._hinweisWeg();
        });
        this.connect('destroy', () => this._hinweisWeg());
        /* Beim Klick sofort weg - sonst steht die Kurzinfo noch da,
         * waehrend das Fenster schon nach vorn kommt. */
        this.connect('clicked', () => this._hinweisWeg());
    }

    _hinweisPlanen() {
        this._hinweisWeg();
        this._hinweisZeitgeber = GLib.timeout_add(
            GLib.PRIORITY_DEFAULT, 600, () => {
                this._hinweisZeitgeber = 0;
                this._hinweisZeigen();
                return GLib.SOURCE_REMOVE;
            });
    }

    _hinweisZeigen() {
        if (!this.hover || !this.get_stage())
            return;

        const offen = this._fenster();
        /* Der Fenstertitel sagt mehr als der Programmname - bei drei
         * offenen Dokumenten ist "Texteditor" dreimal dasselbe. */
        const text = offen.length === 1
            ? (offen[0].get_title() || this._programm.get_name())
            : this._programm.get_name();

        this._hinweis = new St.Label({
            style_class: 'fensterleiste-hinweis',
            text: offen.length > 1 ? `${text} (${offen.length})` : text,
        });
        Main.layoutManager.addTopChrome(this._hinweis);

        /* Mittig ueber dem Knopf, aber innerhalb des Bildschirms:
         * Der erste und der letzte Knopf stehen am Rand, und eine
         * Kurzinfo, die halb draussen haengt, ist unlesbar. */
        const [x, y] = this.get_transformed_position();
        const bildschirm = Main.layoutManager.primaryMonitor;
        const breite = this._hinweis.get_width();
        const hoehe = this._hinweis.get_height();

        let links = x + this.get_width() / 2 - breite / 2;
        links = Math.max(bildschirm.x + 4,
            Math.min(links, bildschirm.x + bildschirm.width - breite - 4));

        /* Ueber dem Knopf, wenn darunter kein Platz ist - also bei
         * einer Leiste am unteren Rand. */
        const darunter = y + this.get_height() + 6;
        const oben = darunter + hoehe > bildschirm.y + bildschirm.height
            ? y - hoehe - 6
            : darunter;

        this._hinweis.set_position(Math.round(links), Math.round(oben));
    }

    _hinweisWeg() {
        if (this._hinweisZeitgeber) {
            GLib.source_remove(this._hinweisZeitgeber);
            this._hinweisZeitgeber = 0;
        }
        if (this._hinweis) {
            Main.layoutManager.removeChrome(this._hinweis);
            this._hinweis.destroy();
            this._hinweis = null;
        }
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

/*
 * Die Leiste selbst.
 *
 * ZWEI ACHSEN, EIN AUFBAU
 *
 * Unten und oben ist sie waagerecht, links und rechts senkrecht. Das
 * ist nicht nur eine gedrehte Leiste: An der schmalen Seite haben
 * Fenstertitel keinen Platz, und die Uhr muss umbrechen. Beides
 * steht als "senkrecht" an genau einer Stelle und wird von dort
 * abgefragt - zwei getrennte Aufbauten waeren zwei Orte, an denen
 * eine Aenderung vergessen werden kann.
 *
 * DIE ANORDNUNG LIEGT IM BinLayout, NICHT IN ABSTANDHALTERN
 *
 * BinLayout stapelt seine Kinder uebereinander und laesst jedem
 * seine eigene Ausrichtung. Damit steht die Mitte wirklich in der
 * Mitte des Bildschirms - und nicht in der Mitte des Platzes, der
 * neben den Systemsymbolen uebrig bleibt. Mit Abstandhaltern waere
 * genau das passiert, und bei "zentriert" saesse der Startknopf
 * sichtbar zu weit links.
 */
const Fensterleiste = GObject.registerClass(
class Fensterleiste extends St.Widget {
    _init(platz, stil, symbolstil, symbolfarbe, symbolgroesse = 22) {
        super._init({
            style_class: 'fensterleiste',
            layout_manager: new Clutter.BinLayout(),
            reactive: true,
        });

        this._platz = platz;
        this._stil = stil;
        this._symbolstil = symbolstil;
        this._symbolfarbe = symbolfarbe;
        this._symbolgroesse = symbolgroesse;
        this.senkrecht = platz === LINKS || platz === RECHTS;

        this.add_style_class_name(
            this.senkrecht ? 'fensterleiste-senkrecht' : 'fensterleiste-waagerecht');

        /* Startknopf und Programme bilden eine Gruppe: Sie wandern
         * gemeinsam in die Mitte, wenn der Stil "zentriert" lautet.
         * Getrennt zu zentrieren hiesse, zwei Dinge jeweils mittig zu
         * setzen - sie stuenden dann uebereinander. */
        /*
         * x_expand UND y_expand sind hier PFLICHT, nicht Kosmetik.
         *
         * Clutter wertet die Ausrichtung eines Actors nur aus, wenn
         * er expandiert. Ohne das bekommt er seine Wunschgroesse und
         * landet in der Mitte - egal, was in x_align steht.
         *
         * Gemeldet von Stephan am 19.11.2026: "jetzt sind beide
         * Leisten die rechte und linke zentral in der mitte,
         * übereinander." Genau das war es: Programme und Uhr beide
         * mittig, ineinander geschoben, und beide aligns wirkungslos
         * gesetzt.
         *
         * Wieder dasselbe Muster - ein Wert, der dasteht und nichts
         * tut, weil eine Bedingung daneben fehlt.
         */
        this._gruppe = new St.BoxLayout({
            style_class: 'fensterleiste-reihe',
            orientation: this.senkrecht
                ? Clutter.Orientation.VERTICAL
                : Clutter.Orientation.HORIZONTAL,
            x_expand: true,
            y_expand: true,
        });

        const mittig = stil === ZENTRIERT;
        if (this.senkrecht) {
            this._gruppe.y_align = mittig
                ? Clutter.ActorAlign.CENTER : Clutter.ActorAlign.START;
            this._gruppe.x_align = Clutter.ActorAlign.CENTER;
        } else {
            this._gruppe.x_align = mittig
                ? Clutter.ActorAlign.CENTER : Clutter.ActorAlign.START;
            this._gruppe.y_align = Clutter.ActorAlign.CENTER;
        }
        this.add_child(this._gruppe);

        /* Der Startknopf - die Stelle, an der ihn jeder Umsteiger
         * zuerst sucht. Er wird von aussen eingehaengt, damit die
         * Leiste nichts ueber das Menue wissen muss. */
        this.startbereich = new St.BoxLayout({
            style_class: 'fensterleiste-start',
            orientation: this.senkrecht
                ? Clutter.Orientation.VERTICAL
                : Clutter.Orientation.HORIZONTAL,
        });
        this._gruppe.add_child(this.startbereich);

        this._kasten = new St.BoxLayout({
            style_class: 'fensterleiste-kasten',
            orientation: this.senkrecht
                ? Clutter.Orientation.VERTICAL
                : Clutter.Orientation.HORIZONTAL,
        });
        this._gruppe.add_child(this._kasten);
        this._ablageVorbereiten();

        /* Uhr und Systemsymbole bleiben am ENDE der Leiste, auch bei
         * "zentriert". Sie mitzuzentrieren wuerde die Gewohnheit
         * brechen, auf die es hier ankommt: Die Uhr steht rechts
         * unten, seit es Taskleisten gibt. */
        this.systembereich = new St.BoxLayout({
            style_class: 'fensterleiste-system',
            orientation: this.senkrecht
                ? Clutter.Orientation.VERTICAL
                : Clutter.Orientation.HORIZONTAL,
            /* Siehe oben: ohne expand keine Ausrichtung. */
            x_expand: true,
            y_expand: true,
            x_align: this.senkrecht
                ? Clutter.ActorAlign.CENTER : Clutter.ActorAlign.END,
            y_align: this.senkrecht
                ? Clutter.ActorAlign.END : Clutter.ActorAlign.CENTER,
        });
        this.add_child(this.systembereich);

        /* Die Arbeitsflaechen stehen VOR Uhr und Systemsymbolen -
         * also zwischen den Fenstern und der Uhr. Das ist die
         * Stelle, an der andere Leisten sie auch haben, und sie
         * trennt die beiden Dinge, die man am haeufigsten anfasst. */
        this.flaechenbereich = this.systembereich;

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

        /* Fuer das Umsortieren gemerkt - siehe _abgelegt(). */
        this._angeheftete = [...angeheftete];

        const verwaltung = Shell.AppSystem.get_default();
        const gezeigt = new Set();

        for (const kennung of angeheftete) {
            const programm = verwaltung.lookup_app(kennung);
            if (!programm)
                continue;
            this._knopfAnlegen(programm, true);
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

    /* Wohin die Menues aufklappen.
     *
     * Die Seite benennt, wo der Pfeil sitzt - also an welcher Kante
     * das Menue haengt. Bei einer Leiste unten muss es nach oben
     * gehen, sonst steht es ausserhalb des Bildschirms. */
    get menueseite() {
        return {
            [UNTEN]: St.Side.BOTTOM,
            [OBEN]: St.Side.TOP,
            [LINKS]: St.Side.LEFT,
            [RECHTS]: St.Side.RIGHT,
        }[this._platz] ?? St.Side.BOTTOM;
    }

    _knopfAnlegen(programm, angeheftet = false) {
        const knopf = new Programmknopf(
            programm, !this.senkrecht, this.menueseite,
            this._symbolstil, this._symbolfarbe, this._symbolgroesse);
        this._kasten.add_child(knopf);
        this._knoepfe.set(programm, knopf);

        if (angeheftet)
            this._ziehbarMachen(knopf, programm);
    }

    /*
     * EIN ANGEHEFTETES PROGRAMM LAESST SICH VERSCHIEBEN.
     *
     * Gemeldet von Stephan am 09.12.2026: "In der Leiste kann ich
     * die Icons nicht verschieben."
     *
     * NUR DIE ANGEHEFTETEN. Was dahinter steht, sind laufende
     * Programme in der Reihenfolge, in der ihre Fenster zuletzt
     * benutzt wurden - die kommt von Mutter und waere nicht zu
     * speichern. Ein Symbol, das man schieben kann und das beim
     * naechsten Fensterwechsel zurueckspringt, waere schlimmer als
     * eines, das sich gar nicht schieben laesst.
     *
     * GNOMEs eigenes DND und kein eigenes Gezappel mit
     * Mausereignissen: Es kuemmert sich um den Zeigergriff, das
     * mitlaufende Bild und das Abbrechen mit Escape. Genau an
     * dieser Stelle haben wir heute zweimal gelernt, was passiert,
     * wenn man Ereignisse selbst abfaengt, die St.Button schon
     * verarbeitet.
     */
    _ziehbarMachen(knopf, programm) {
        /* GEZOGEN WIRD EINE KOPIE, NICHT DER KNOPF SELBST.
         *
         * Erster Versuch zog den Knopf. Gemeldet von Stephan am
         * 09.12.2026: "Ziehen geht, aber dann ist das Icon 2x auf
         * der Leiste."
         *
         * Der Grund: DND haengt den gezogenen Aktor aus der Leiste
         * aus und nach dem Ablegen wieder ein. Gleichzeitig schreibt
         * acceptDrop die neue Reihenfolge, GNOME meldet die
         * Aenderung, und die Leiste baut sich komplett neu auf. Das
         * Zurueckhaengen trifft dann auf eine Leiste, die den Knopf
         * schon hat - also zweimal.
         *
         * GNOMEs eigenes Dash macht es deshalb andersherum: Es gibt
         * eine KOPIE zum Ziehen heraus (getDragActor), das Original
         * bleibt liegen. Die Kopie wird am Ende weggeworfen, und
         * der Neuaufbau ist der Einzige, der die Leiste anfasst.
         */
        knopf._delegate = {
            getDragActor: () => {
                const bild = programm.create_icon_texture(
                    this._symbolgroesse);
                bild.set_style(`icon-size: ${this._symbolgroesse}px;`);
                return bild;
            },
            getDragActorSource: () => knopf,
        };

        const zieher = DND.makeDraggable(knopf, {restoreOnSuccess: false});

        zieher.connect('drag-begin', () => {
            this._gezogen = programm.get_id();
            knopf.add_style_pseudo_class('active');
        });
        zieher.connect('drag-end', () => {
            this._gezogen = null;
            knopf.remove_style_pseudo_class('active');
        });
    }

    /*
     * Der Kasten nimmt das Abgelegte an.
     *
     * OHNE ABLAGEZIEL BRICHT GNOMEs DND DAS ZIEHEN AB - das Symbol
     * fliegt an seinen Platz zurueck, und 'drag-end' meldet einen
     * Abbruch. Die Umsortierung muss deshalb hier passieren, im
     * acceptDrop des Ziels, und nicht am Ende des Ziehens.
     *
     * handleDragOver sagt die ganze Zeit MOVE_DROP: Der Zeiger
     * zeigt damit beim Ziehen an, dass hier abgelegt werden kann.
     */
    _ablageVorbereiten() {
        this._kasten._delegate = {
            handleDragOver: () => DND.DragMotionResult.MOVE_DROP,
            acceptDrop: () => {
                const kennung = this._gezogen;
                if (!kennung)
                    return false;
                this._abgelegt(kennung);
                return true;
            },
        };
    }

    /*
     * Das gezogene Programm an die Stelle setzen, auf die der
     * Zeiger zeigt.
     *
     * Gerechnet wird in leistenrechnung.js - hier steht nur, woher
     * die Zahlen kommen. Die Achse haengt am Leistenplatz: Bei
     * einer senkrechten Leiste entscheidet die Hoehe, nicht die
     * Breite.
     */
    _abgelegt(kennung) {
        /* Die Liste kommt aus dem letzten auffrischen() und der
         * Schreibweg von der Erweiterung - die Leiste haelt kein
         * eigenes Einstellungsobjekt. Zwei Zugaenge zu derselben
         * Einstellung waeren zwei Orte, die auseinanderlaufen
         * koennen. */
        const liste = this._angeheftete ?? [];
        const von = liste.indexOf(kennung);
        if (von < 0)
            return;

        const [zx, zy] = global.get_pointer();
        const wo = this.senkrecht ? zy : zx;

        /* Die Mitten der angehefteten Knoepfe, in der Reihenfolge
         * der Liste - und in Bildschirmkoordinaten, denn der Zeiger
         * liegt auch dort. */
        const mitten = [];
        for (const id of liste) {
            const programm = Shell.AppSystem.get_default().lookup_app(id);
            const knopf = programm && this._knoepfe.get(programm);
            if (!knopf)
                continue;
            const [kx, ky] = knopf.get_transformed_position();
            const [kb, kh] = knopf.get_transformed_size();
            mitten.push(this.senkrecht ? ky + kh / 2 : kx + kb / 2);
        }

        const ziel = zielOhneSichSelbst(zielindex(wo, mitten), von);
        const neu = umsortieren(liste, von, ziel);

        /* NUR SCHREIBEN, WENN SICH ETWAS AENDERT. Ein Klick, der
         * versehentlich als winziges Ziehen ankommt, loeste sonst
         * ein Neuzeichnen aus, und das Symbol zuckt unter dem
         * Finger. */
        if (!gleich(liste, neu))
            this.reihenfolgeSpeichern?.(neu);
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
        /* Die eigenen Einstellungen. getSettings() nimmt das Schema
         * aus metadata.json und findet es im Ordner der Erweiterung -
         * ohne dass es im systemweiten Zwischenspeicher liegen muss. */
        this._eigene = this.getSettings();

        /* Die Favoriten kommen aus GNOMEs eigener Einstellung. Eine
         * eigene Liste waere eine zweite Wahrheit: Wer ein Programm
         * in der Uebersicht anheftet, erwartet es auch hier.
         *
         * VOR _leisteAufbauen(), UND DAS IST DER GANZE WITZ. Vorher
         * stand es danach, und _leisteAufbauen() ruft am Ende
         * _auffrischen() - das las dann aus einem Objekt, das es
         * noch nicht gab:
         *
         *     this._einstellungen?.get_strv('favorite-apps') ?? []
         *
         * Also eine leere Liste, also keine angehefteten Programme.
         * Die Leiste stand nach jeder Anmeldung ohne sie da und
         * fuellte sich erst, wenn irgendetwas anderes einen Neuaufbau
         * ausloeste - dann existierte das Objekt.
         *
         * Gesehen in der Debian-VM am 20.11.2026: drei angeheftete
         * Programme gesetzt, Leiste leer. Wieder ein Wert, der
         * dasteht und nichts tut - diesmal versteckt hinter ?. und
         * ??, die genau dafuer da sind, nichts zu melden. */
        this._einstellungen = new Gio.Settings({schema_id: 'org.gnome.shell'});
        this._favoritenSignal = this._einstellungen.connect(
            'changed::favorite-apps', () => this._auffrischen());

        this._leisteAufbauen();
        this._superTasteUebernehmen();
        this._uebersichtNachDemStartSchliessen();

        /* ECKEN-SNAP. Ersetzt die fremde Erweiterung
         * tiling-assistant, von der wir nur die Viertel brauchten.
         * Siehe ecken.js - die Haelften macht GNOME selbst.
         *
         * Der Schalter wird beim Umlegen sofort wirksam; ein
         * Neustart der Shell waere fuer einen Haken zu viel
         * verlangt. */
        this._ecken = new Ecken();
        if (this._eigene.get_boolean('eckensnap'))
            this._ecken.einschalten();
        this._eckenSignal = this._eigene.connect('changed::eckensnap', () => {
            if (this._eigene.get_boolean('eckensnap'))
                this._ecken.einschalten();
            else
                this._ecken.ausschalten();
        });

        /* SCHREIBTISCHSYMBOLE. Ersetzt Desktop Icons NG - siehe
         * schreibtisch.js, einschliesslich der Begruendung fuer die
         * eine private Schnittstelle.
         *
         * Die Symbolgroesse teilen sie sich mit der Leiste; aendert
         * sie sich, wird neu gezeichnet. */
        this._schreibtisch = new Schreibtisch(this._eigene);
        if (this._eigene.get_boolean('schreibtischsymbole'))
            this._schreibtisch.einschalten();
        this._schreibtischSignale = [
            this._eigene.connect('changed::schreibtischsymbole', () => {
                if (this._eigene.get_boolean('schreibtischsymbole'))
                    this._schreibtisch.einschalten();
                else
                    this._schreibtisch.ausschalten();
            }),
            this._eigene.connect('changed::symbolgroesse', () => {
                if (this._eigene.get_boolean('schreibtischsymbole')) {
                    this._schreibtisch.ausschalten();
                    this._schreibtisch.einschalten();
                }
            }),
            /* Die Deckkraft der Flaeche hinter der Beschriftung
             * steckt im Stil jedes einzelnen Symbols. Ohne dieses
             * Neuzeichnen saehe man die Aenderung erst nach der
             * naechsten Anmeldung - und ein Regler, der erst morgen
             * wirkt, ist kein Regler. */
            this._eigene.connect('changed::schreibtischschild', () => {
                if (this._eigene.get_boolean('schreibtischsymbole')) {
                    this._schreibtisch.ausschalten();
                    this._schreibtisch.einschalten();
                }
            }),
        ];

        /*
         * Stil und Leistenplatz aendern den AUFBAU, nicht nur Werte:
         * waagerecht oder senkrecht, mit Titeln oder ohne, Gruppe am
         * Anfang oder in der Mitte. Deshalb wird die Leiste neu
         * gebaut statt umgestellt.
         *
         * Das klingt nach viel und ist das Gegenteil: Ein
         * Umbau-Pfad muesste jeden Zustand in jeden anderen
         * ueberfuehren und jedes Mal auch die entliehenen
         * Systemelemente richtig mitnehmen. Neu bauen geht denselben
         * Weg wie Ein- und Ausschalten - der ist erprobt.
         */
        /* Auch das Knopfbild loest einen Neuaufbau aus: Das Symbol
         * steckt im Startknopf, und der entsteht beim Aufbau. */
        this._umbauSignale = [
            'stil', 'leistenplatz', 'menuesymbol',
            'arbeitsflaechen', 'flaechenanzeige',
            'symbolstil', 'symbolfarbe', 'symbolgroesse', 'leistenhoehe',
        ].map(schluessel => this._eigene.connect(
            `changed::${schluessel}`, () => this._neuBauen()));

        /* Farbe und Deckkraft aendern nur das Aussehen, nicht den
         * Aufbau - dafuer genuegt ein neuer Anstrich. Die Leiste
         * dafuer neu zu bauen waere beim Ziehen am Schieberegler ein
         * Neuaufbau je Pixel. */
        /* Sofort wirksam, ohne Neuaufbau: Die Taste haengt an einer
         * Methode, nicht an einem Aktor. */
        this._superSignal = this._eigene.connect(
            'changed::superoeffnetmenue', () => {
                this._superTasteZurueckgeben();
                this._superTasteUebernehmen();
            });

        this._anstrichSignale = ['farbe', 'deckkraft'].map(schluessel =>
            this._eigene.connect(`changed::${schluessel}`, () => this._anstreichen()));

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
    }

    /*
     * Die Leiste aufbauen - aus enable() und nach jeder Aenderung an
     * Stil oder Leistenplatz.
     *
     * Die Reihenfolge ist nicht beliebig: Erst muss die Leiste
     * haengen und ihren Platz kennen, dann kommen Startknopf und
     * Systemelemente hinein, und erst zuletzt die Programme. Wer die
     * Systemelemente vorher umhaengt, haengt sie in eine Leiste, die
     * noch keine Groesse hat.
     */
    _leisteAufbauen() {
        this._leiste = new Fensterleiste(
            this._eigene.get_string('leistenplatz'),
            this._eigene.get_string('stil'),
            this._eigene.get_string('symbolstil'),
            this._eigene.get_string('symbolfarbe'),
            this._eigene.get_int('symbolgroesse'));

        /* Der Schreibweg fuer das Umsortieren. Die Leiste bekommt
         * ihn gereicht, statt sich ein eigenes Einstellungsobjekt
         * zu halten - es gibt genau eine Liste, und die gehoert
         * GNOME. */
        this._leiste.reihenfolgeSpeichern = (neu) =>
            this._einstellungen?.set_strv('favorite-apps', neu);

        /* In die Ebene der Leisten haengen, nicht in den Fensterbereich:
         * Sonst liegt sie unter den Fenstern. */
        Main.layoutManager.addChrome(this._leiste, {
            affectsStruts: true,
            trackFullscreen: true,
        });

        this._leistePlatzieren();
        this._anstreichen();
        this._startknopfAnlegen();
        this._leistenmenueAnlegen();
        this._flaechenAnlegen();
        this._systemUebernehmen();
        this._auffrischen();
    }

    /* Die Arbeitsflaechen, wenn sie gewuenscht sind.
     *
     * VOR _systemUebernehmen(): Danach wandern GNOMEs Uhr und
     * Systemsymbole in denselben Bereich, und die sollen rechts
     * davon stehen. */
    _flaechenAnlegen() {
        if (!this._eigene.get_boolean('arbeitsflaechen'))
            return;

        this._flaechen = new Flaechenwaehler(
            this._leiste.senkrecht,
            this._eigene.get_string('flaechenanzeige'),
            this._eigene.get_int('symbolgroesse'));
        this._leiste.flaechenbereich.add_child(this._flaechen);
    }

    /*
     * Das Menue der rechten Maustaste auf der Leiste.
     *
     * DIE NEBENTASTE, NICHT "TASTE DREI"
     *
     * Clutter.BUTTON_SECONDARY statt der Zahl 3 - und das ist hier
     * keine Stilfrage. Stephan am 19.11.2026: "Wichtig ist, dass
     * wenn ich die Maus von rechts auf Linkshänder wechsle, dann
     * diese Einstellungen auch mitwandern."
     *
     * libinput tauscht die Tasten auf Treiberebene, sobald
     * org.gnome.desktop.peripherals.mouse left-handed gesetzt ist.
     * Bei uns kommt dann die physisch LINKE Taste als Nebentaste an
     * - genau so, wie es sein soll. Wer stattdessen die Zahl 3
     * abfragt, fragt dasselbe; der Name sagt nur, was gemeint ist.
     *
     * Ein eigenes Umdrehen anhand von left-handed waere falsch: Es
     * wuerde den Tausch ein zweites Mal machen und ihn damit
     * aufheben.
     */
    _leistenmenueAnlegen() {
        this._leistenmenue = new Leistenmenue(
            this._eigene, () => this.openPreferences());

        this._rechtsklick = this._leiste.connect(
            'button-press-event', (_aktor, ereignis) => {
                if (ereignis.get_button() !== Clutter.BUTTON_SECONDARY)
                    return Clutter.EVENT_PROPAGATE;

                const [x, y] = ereignis.get_coords();
                this._leistenmenue.oeffnenBei(x, y);
                return Clutter.EVENT_STOP;
            });
    }

    /*
     * Farbe und Deckkraft auf die Leiste bringen.
     *
     * Ueber set_style und nicht ueber das Stylesheet: Eine
     * CSS-Datei liegt fest, sobald die Erweiterung geladen ist. Was
     * sich zur Laufzeit aendern soll, muss am Objekt stehen.
     *
     * Deckkraft in Prozent, wie Stephan sie genannt hat - 100 ist
     * voll sichtbar. Clutter rechnet in 0 bis 1, also durch 100.
     */
    _anstreichen() {
        if (!this._leiste || this._leiste.istWeg)
            return;

        const farbe = this._eigene.get_string('farbe') || '#000000';
        const deckkraft = this._eigene.get_int('deckkraft') / 100;

        /* Aus "#rrggbb" wird "rgba(r, g, b, a)". Clutter kann
         * Farbnamen und Hex lesen, aber die Deckkraft muss getrennt
         * hinein - und "#rrggbbaa" verstehen nicht alle Fassungen
         * von St gleich. */
        const zahl = stelle => parseInt(farbe.slice(stelle, stelle + 2), 16) || 0;
        const r = zahl(1), g = zahl(3), b = zahl(5);

        this._leiste.set_style(
            `background-color: rgba(${r}, ${g}, ${b}, ${deckkraft.toFixed(2)});`);

        /*
         * DIE SCHRIFT RICHTET SICH NACH DER LEISTE, NICHT NACH DEM
         * SYSTEMSTIL.
         *
         * Weisse Schrift stand hier fest, und solange die Leiste
         * schwarz ist, faellt das nicht auf. Waehlt jemand eine
         * helle Farbe, steht weisse Schrift auf hellem Grund - und
         * niemand kaeme auf die Idee, dass die Farbwahl schuld ist.
         *
         * Nach dem Systemstil zu gehen waere falsch: Die Leistenfarbe
         * hat der Benutzer gewaehlt, der Systemstil sagt nichts ueber
         * sie aus. Eine weisse Leiste im dunklen Stil braucht trotzdem
         * dunkle Schrift.
         *
         * Gerechnet wird mit der relativen Leuchtdichte nach WCAG 2.1
         * und nicht mit dem Mittelwert der drei Kanaele: Gruen wiegt
         * fuer das Auge dreimal so schwer wie Blau, und ein saftiges
         * Blau waere nach dem Mittelwert "mittelhell", obwohl darauf
         * nur Weiss lesbar ist.
         */
        this._leiste.add_style_class_name(
            dunkelGenug(r, g, b) ? 'fensterleiste-aufdunkel' : 'fensterleiste-aufhell');
        this._leiste.remove_style_class_name(
            dunkelGenug(r, g, b) ? 'fensterleiste-aufhell' : 'fensterleiste-aufdunkel');
    }

    /* Die Leiste abraeumen, ohne die Erweiterung abzuschalten.
     *
     * Die entliehenen Systemelemente MUESSEN zuerst zurueck: Sie
     * gehoeren GNOME, und wer sie mit der Leiste zerstoert, hat
     * danach keine Uhr mehr - bis zum naechsten Anmelden. */
    _leisteAbbauen() {
        this._systemZurueckgeben();

        if (this._leistenmenue) {
            this._leistenmenue.destroy();
            this._leistenmenue = null;
        }
        this._rechtsklick = null;

        /* Die Arbeitsflaechen hoeren auf den Arbeitsflaechen-Manager.
         * Die Leiste mit ihnen zu zerstoeren genuegt - ihr
         * destroy-Handler loest die Signale -, aber die Reihenfolge
         * ist sicherer, wenn es hier ausdruecklich steht. */
        if (this._flaechen) {
            this._flaechen.destroy();
            this._flaechen = null;
        }

        if (this._start) {
            Main.panel.menuManager.removeMenu(this._start.menu);
            this._start.destroy();
            this._start = null;
        }

        if (this._leiste) {
            Main.layoutManager.removeChrome(this._leiste);
            this._leiste.destroy();
            this._leiste = null;
        }
    }

    _neuBauen() {
        this._leisteAbbauen();
        this._leisteAufbauen();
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
        /* Das eigene Bild geht vor, wenn eines gewaehlt ist. */
        const eigenes = this._eigene.get_string('menuesymbol');
        /*
         * HELL ODER DUNKEL, JE NACH LEISTE.
         *
         * Das Symbol ist reines Weiss. Auf der dunklen Leiste steht
         * es klar da und auf einer hellen gar nicht - dieselbe
         * Falle wie bei der Schrift, nur dass ein Bild sich nicht
         * per CSS umfaerben laesst. Deshalb zwei Dateien und
         * dieselbe Helligkeitsrechnung, die auch ueber die
         * Schriftfarbe entscheidet.
         */
        const farbe = this._eigene.get_string('farbe') || '#000000';
        const zahl = stelle => parseInt(farbe.slice(stelle, stelle + 2), 16) || 0;
        const aufDunkel = dunkelGenug(zahl(1), zahl(3), zahl(5));

        const symbol = eigenes || `${this.path}/bilder/menuesymbol${
            aufDunkel ? '' : '-dunkel'}.png`;

        this._start = new Startknopf(
            symbol, this._eigene, () => this.openPreferences());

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

        if (this._leiste.senkrecht)
            this._systemAufrichten();

        /* Die obere Leiste verbergen, sobald sie leer ist. Sie
         * stehen zu lassen hiesse, zwei Leisten zu haben, von denen
         * eine nichts mehr enthaelt. */
        if (this._entliehen.length)
            Main.panel.hide();
    }

    /*
     * GNOMEs Elemente stehen fuer eine WAAGERECHTE Leiste.
     *
     * Gemeldet von Stephan am 19.11.2026: "Die drei Icons Netzwerk,
     * Lautsprecher und shutdown liegen aktuell nebeneinander, so wie
     * auch das Datum und die Uhrzeit." In 56 Pixeln Breite heisst
     * nebeneinander: abgeschnitten.
     *
     * Beides sind Eigenschaften der Objekte, keine CSS-Regeln - die
     * Richtung einer St.BoxLayout und der Zeilenumbruch eines Labels
     * lassen sich nur im Code umstellen. Also stellen wir sie um und
     * merken uns jeden Wert, den wir angefasst haben.
     *
     * Das Merken ist nicht Sorgfalt um ihrer selbst willen: Diese
     * Objekte gehoeren GNOME. Wer sie veraendert zuruecklaesst, hat
     * nach dem Abschalten eine obere Leiste mit untereinander
     * stehenden Systemsymbolen - und keine Ahnung, woher das kommt.
     */
    _systemAufrichten() {
        this._umgestellt = [];

        /* Jede Aenderung geht durch diese eine Stelle, damit keine
         * ohne Merkzettel bleibt. */
        const umstellen = (aktor, art, wert) => {
            if (aktor[art] === wert)
                return;
            this._umgestellt.push({aktor, art, vorher: aktor[art]});
            aktor[art] = wert;
        };

        const durchgehen = aktor => {
            if (aktor instanceof St.BoxLayout) {
                umstellen(aktor, 'vertical', true);
                /* Mittig - und dafuer muss der Actor expandieren.
                 * Sonst bleibt die Ausrichtung wirkungslos; dieselbe
                 * Clutter-Regel, die schon die Leiste selbst
                 * ineinandergeschoben hat. */
                umstellen(aktor, 'x_expand', true);
                umstellen(aktor, 'x_align', Clutter.ActorAlign.CENTER);
            }
            if (aktor instanceof St.Label) {
                const text = aktor.clutter_text;
                if (text) {
                    umstellen(text, 'line_wrap', true);
                    umstellen(text, 'ellipsize', 0);  /* Pango: NONE */
                }
                umstellen(aktor, 'x_align', Clutter.ActorAlign.CENTER);
            }
            if (aktor instanceof St.Icon)
                umstellen(aktor, 'x_align', Clutter.ActorAlign.CENTER);

            for (const kind of aktor.get_children?.() ?? [])
                durchgehen(kind);
        };

        for (const {behaelter} of this._entliehen) {
            /* Der Behaelter selbst auch: Er ist das, was im
             * Systembereich steht, und ohne ihn sitzt der ganze
             * Block links statt mittig. */
            umstellen(behaelter, 'x_expand', true);
            umstellen(behaelter, 'x_align', Clutter.ActorAlign.CENTER);
            durchgehen(behaelter);
        }
    }

    _systemHinlegen() {
        for (const {aktor, art, vorher} of this._umgestellt ?? []) {
            try {
                aktor[art] = vorher;
            } catch {
                /* Das Objekt ist schon weg - beim Abmelden der
                 * Normalfall und kein Grund, den Rest stehen zu
                 * lassen. */
            }
        }
        this._umgestellt = null;
    }

    _systemZurueckgeben() {
        /* Ist die Leiste schon abgeraeumt, laeuft kein Abschalten,
         * sondern ein Abmelden - und dann baut die Shell die obere
         * Leiste gerade selbst ab. Dort noch etwas einhaengen zu
         * wollen, holt sich nur eine Ausnahme ab. */
        if (this._leiste?.istWeg) {
            this._entliehen = null;
            this._umgestellt = null;
            return;
        }

        /* Erst hinlegen, dann zurueckhaengen: Die Objekte muessen
         * dorthin zurueck, wie sie kamen - und nicht senkrecht
         * gestellt in einer waagerechten Leiste landen. */
        this._systemHinlegen();

        for (const {behaelter, herkunft, stelle} of this._entliehen ?? []) {
            behaelter.get_parent()?.remove_child(behaelter);
            herkunft.insert_child_at_index(behaelter, stelle);
        }
        this._entliehen = null;
        Main.panel.show();
    }

    disable() {
        this._superTasteZurueckgeben();

        /* Das Startsignal haengt am layoutManager und ueberlebt die
         * Erweiterung sonst - es feuert spaeter in eine Funktion,
         * die es nicht mehr gibt. */
        if (this._startSignal) {
            Main.layoutManager.disconnect(this._startSignal);
            this._startSignal = 0;
        }

        /* Vor dem Abbau der Leiste: Das Signal haengt an
         * global.display und ueberlebt sie sonst. */
        this._ecken?.ausschalten();
        this._ecken = null;
        if (this._eckenSignal) {
            this._eigene?.disconnect(this._eckenSignal);
            this._eckenSignal = null;
        }

        this._schreibtisch?.ausschalten();
        this._schreibtisch = null;
        for (const kennung of this._schreibtischSignale ?? [])
            this._eigene?.disconnect(kennung);
        this._schreibtischSignale = null;

        this._leisteAbbauen();

        for (const {quelle, kennung} of this._signale ?? [])
            quelle.disconnect(kennung);
        this._signale = null;

        for (const kennung of [
            ...(this._umbauSignale ?? []),
            ...(this._anstrichSignale ?? []),
            ...(this._superSignal ? [this._superSignal] : []),
        ])
            this._eigene?.disconnect(kennung);
        this._umbauSignale = null;
        this._anstrichSignale = null;
        this._superSignal = null;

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
        this._eigene = null;
    }

    /*
     * Die Leiste an ihren Rand setzen.
     *
     * Der Platz, den sie den Fenstern wegnimmt, berechnet GNOME
     * selbst aus Lage und Groesse - deshalb genuegt es, beides
     * richtig zu setzen; affectsStruts besorgt den Rest. Ein eigener
     * Strut-Code waere eine zweite Rechnung, die irgendwann von der
     * ersten abweicht.
     */
    _leistePlatzieren() {
        if (!this._leiste)
            return;
        const s = Main.layoutManager.primaryMonitor;
        if (!s)
            return;

        const platz = this._eigene?.get_string('leistenplatz') ?? UNTEN;
        const dicke = leistendicke(
            this._eigene?.get_int('symbolgroesse') ?? 22,
            this._leiste.senkrecht,
            this._eigene?.get_int('leistenhoehe') ?? 0);

        /* Links und rechts enden UNTER der oberen Leiste, wenn es sie
         * noch gibt. Hier gibt es sie nicht - die eigene Leiste
         * blendet sie aus - also laeuft sie ueber die volle Hoehe. */
        const masse = {
            [UNTEN]:  [s.x, s.y + s.height - dicke, s.width, dicke],
            [OBEN]:   [s.x, s.y, s.width, dicke],
            [LINKS]:  [s.x, s.y, dicke, s.height],
            [RECHTS]: [s.x + s.width - dicke, s.y, dicke, s.height],
        }[platz] ?? [s.x, s.y + s.height - dicke, s.width, dicke];

        this._leiste.set_position(masse[0], masse[1]);
        this._leiste.set_size(masse[2], masse[3]);
    }

    /*
     * Die Super-Taste oeffnet unser Startmenue.
     *
     * Gewuenscht von Stephan am 20.11.2026: "Aber die Super-Taste
     * bringt ja den GNOME-Desktop zum Vorschein."
     *
     * UMGEHAENGT, NICHT NACHGEBAUT - derselbe Grundsatz wie bei Uhr
     * und Systemsymbolen. GNOME liest die Taste ueber
     * org.gnome.mutter overlay-key und ruft daraufhin
     * Main.overview.toggle(). Wir ersetzen genau diese eine
     * Methode; die Tastenbehandlung selbst, mit allem, was an
     * Zeitsteuerung und Sperrbildschirm daranhaengt, bleibt GNOMEs
     * Sache.
     *
     * Ein eigenes Tastenkuerzel ginge NICHT: Mutter nimmt nur
     * Kombinationen mit mindestens einer normalen Taste. Eine
     * Modifikatortaste allein laesst sich nicht belegen - genau
     * deshalb hat GNOME dafuer den Sonderweg overlay-key.
     *
     * WENN DIE UEBERSICHT SCHON OFFEN IST, gewinnt GNOME. Sonst
     * waere die Taste eine Falle: Sie oeffnete die Uebersicht
     * (ueber die Aktivitaeten) und koennte sie nicht mehr
     * schliessen.
     */
    /*
     * NACH DER ANMELDUNG KEINE UEBERSICHT.
     *
     * Gemeldet von Stephan am 09.12.2026: "Wenn Arch startet, bleibt
     * der GNOME-Desktop zu sehen und unten ist die
     * FENSTERRahmen-Leiste. Ich muss irgendwo klicken, damit der
     * GNOME-Desktop verschwindet."
     *
     * Was er sieht, ist GNOMEs Uebersicht: Suchfeld, Arbeitsflaechen
     * als Kacheln, das Dash. GNOME zeigt sie seit Fassung 40 nach
     * jeder Anmeldung, bei der kein Fenster offen ist - als
     * Startpunkt gedacht.
     *
     * Fuer einen Umsteiger ist das genau verkehrt herum: Er meldet
     * sich an und will einen Schreibtisch sehen, nicht einen
     * Vollbildschirm, den er erst wegklicken muss. Er weiss ja
     * nicht einmal, dass er klicken soll.
     *
     * Zugeschlagen wird erst bei 'startup-complete' - vorher ist die
     * Uebersicht noch Teil der Startanimation, und sie waehrenddessen
     * zu verstecken ergibt ein Zucken.
     */
    _uebersichtNachDemStartSchliessen() {
        if (!Main.layoutManager._startingUp)
            return;

        this._startSignal = Main.layoutManager.connect(
            'startup-complete', () => {
                Main.overview.hide();
                Main.layoutManager.disconnect(this._startSignal);
                this._startSignal = 0;
            });
    }

    _superTasteUebernehmen() {
        if (!this._eigene.get_boolean('superoeffnetmenue'))
            return;
        if (this._uebersichtToggle)
            return;

        /*
         * DIE TASTE MUSS AUCH BEI OFFENEM MENUE ERLAUBT SEIN.
         *
         * Gemeldet von Stephan am 20.11.2026: "Zweiter Druck,
         * passiert nix, nicht mal ein Zucken."
         *
         * Das "nicht mal ein Zucken" war der Hinweis. GNOME
         * erlaubt die Taste nur in bestimmten Zustaenden
         * (main.js):
         *
         *     wm.allowKeybinding('overlay-key',
         *         Shell.ActionMode.NORMAL | Shell.ActionMode.OVERVIEW);
         *
         * POPUP fehlt - und genau darin ist die Shell, solange ein
         * Menue offen ist. Mutter verschluckt den Druck dann
         * vollstaendig: kein overlay-key-Signal, kein
         * Tastenereignis, nichts, was man abfangen koennte.
         *
         * Ein erster Versuch, die Taste im Menue selbst zu fangen,
         * konnte deshalb gar nicht funktionieren. Er ist wieder
         * draussen - eine Zeile, die nie gerufen wird, ist
         * schlimmer als keine.
         */
        Main.wm.allowKeybinding(
            'overlay-key',
            Shell.ActionMode.NORMAL
            | Shell.ActionMode.OVERVIEW
            | Shell.ActionMode.POPUP);

        this._uebersichtToggle = Main.overview.toggle;
        const eigenes = () => this._start?.menu;

        Main.overview.toggle = () => {
            const menue = eigenes();

            /* Offene Uebersicht schliesst sich selbst, und ein
             * fehlender Startknopf darf die Taste nicht verschlucken. */
            if (Main.overview.visible || !menue) {
                this._uebersichtToggle.call(Main.overview);
                return;
            }

            menue.toggle();
        };
    }

    _superTasteZurueckgeben() {
        if (!this._uebersichtToggle)
            return;

        Main.overview.toggle = this._uebersichtToggle;
        this._uebersichtToggle = null;

        /* Zurueck auf GNOMEs Vorgabe aus main.js. Es gibt keine
         * Abfrage dafuer - der Wert steht dort fest, und ihn hier
         * zu wiederholen ist ehrlicher als ihn zu raten. */
        Main.wm.allowKeybinding(
            'overlay-key',
            Shell.ActionMode.NORMAL | Shell.ActionMode.OVERVIEW);
    }

    _auffrischen() {
        const favoriten = this._einstellungen?.get_strv('favorite-apps') ?? [];
        this._leiste?.auffrischen(favoriten);
    }
}
