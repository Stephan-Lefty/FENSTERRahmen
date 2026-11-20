/*
 * FENSTERRahmen: Die Arbeitsflächen in der Leiste
 *
 * Gewuenscht von Stephan am 19.11.2026: ein Schalter dafuer, ob die
 * Arbeitsflaechen in der Leiste stehen, und ein Klick darauf soll
 * hinueberwechseln.
 *
 * WARUM AUS ALS VORGABE
 *
 * Wer von Windows kommt, kennt keine Arbeitsflaechen. Eine Reihe
 * Zahlen neben der Uhr, die er nicht einordnen kann, ist fuer ihn
 * kein Gewinn, sondern eine Frage. Wer sie dagegen kennt, vermisst
 * sie - und findet den Schalter.
 *
 * DYNAMISCHE ARBEITSFLAECHEN
 *
 * GNOME legt sie standardmaessig selbst an und weg: Es gibt immer
 * genau eine leere am Ende. Die Anzahl aendert sich also waehrend
 * des Arbeitens, ohne dass jemand etwas einstellt. Darum wird die
 * Reihe nicht einmal gebaut, sondern bei jeder Aenderung neu - und
 * darum haengt sie an notify::n-workspaces und nicht nur am Wechsel.
 */

import Clutter from 'gi://Clutter';
import GLib from 'gi://GLib';
import GObject from 'gi://GObject';
import St from 'gi://St';

import * as DND from 'resource:///org/gnome/shell/ui/dnd.js';

import {zeigbar} from './fenster.js';

/*
 * Ein Kaestchen mit den Fenstern darin.
 *
 * Gewuenscht von Stephan: "Können wir zwischen dieser Anzeige und
 * der Anzeige, dass die Fenster zu sehen sind und man sieht, wo ein
 * Programm offen ist - wie bei Windows 11."
 *
 * Gezeichnet wird kein Vorschaubild, sondern ein Grundriss: fuer
 * jedes Fenster ein Rechteck an seiner Stelle, verkleinert auf
 * Kaestchengroesse. Echte Vorschaubilder waeren bei dieser Groesse
 * ein Farbbrei, und sie kosten bei jedem Neuzeichnen eine Kopie des
 * Bildschirminhalts.
 */
const Flaechenbild = GObject.registerClass(
class Flaechenbild extends St.Widget {
    _init(flaeche, breite, hoehe) {
        super._init({
            style_class: 'fensterleiste-flaechenbild',
            layout_manager: new Clutter.FixedLayout(),
            width: breite,
            height: hoehe,
        });

        this._flaeche = flaeche;

        const schirm = global.display.get_monitor_geometry(
            global.display.get_primary_monitor());
        if (!schirm?.width || !schirm?.height)
            return;

        const xMass = breite / schirm.width;
        const yMass = hoehe / schirm.height;

        for (const fenster of flaeche.list_windows()) {
            /* Dieselbe Pruefung wie in der Leiste - sonst steht
             * hier ein Rechteck fuer ein Fenster, das dort keinen
             * Knopf hat. Genau das war beim ersten Lauf zu sehen. */
            if (!zeigbar(fenster) || fenster.minimized)
                continue;

            const r = fenster.get_frame_rect();
            const kasten = new St.Widget({
                style_class: 'fensterleiste-flaechenfenster',
            });

            /*
             * GROESSE UEBER set_size, NICHT UEBER DIE EIGENSCHAFTEN
             * IM KONSTRUKTOR.
             *
             * In einem FixedLayout fragt Clutter jedes Kind nach
             * seiner Wunschgroesse. Ein St.Widget ohne Inhalt
             * wuenscht sich nichts - und bekommt nichts, egal was in
             * width und height stand. Beim ersten Lauf waren die
             * Fensterrechtecke deshalb 1 Pixel gross (gemeldet von
             * Stephan: "zeigt aber nicht an, wo was geöffnet ist").
             *
             * set_size setzt die Groesse fest, statt sie zu
             * wuenschen.
             *
             * Mindestens 4 Pixel: Ein schmales Fenster waere sonst
             * nicht zu sehen, und "kein Rechteck" heisst in dieser
             * Anzeige "nichts offen".
             */
            kasten.set_size(
                Math.max(4, Math.round(r.width * xMass)),
                Math.max(4, Math.round(r.height * yMass)));
            kasten.set_position(
                Math.round((r.x - schirm.x) * xMass),
                Math.round((r.y - schirm.y) * yMass));

            this._ziehbarMachen(kasten, fenster, flaeche);
            this.add_child(kasten);
        }
    }

    /*
     * Ein Fensterrechteck zum Ziehen hergeben.
     *
     * Gewuenscht von Stephan am 20.11.2026: "Koennte man auch wie
     * unter KDE in den zwei Anzeigen die rechteckigen Flaechen zur
     * naechsten Arbeitsflaeche verschieben?"
     *
     * Benutzt wird GNOMEs eigener Unterbau (dnd.js) - derselbe,
     * mit dem man in der Uebersicht Fenster zwischen Flaechen
     * zieht. Ihn nachzubauen hiesse, Mausfang, Schwellwert,
     * Zielsuche und Rueckflug noch einmal zu schreiben, und zwar
     * schlechter.
     *
     * DAS GEZOGENE BILD IST EIN KLON DES ECHTEN FENSTERS, nicht
     * das Rechteck. Das Rechteck ist bei 32 Pixel grossen Symbolen
     * rund 20 x 12 Pixel gross - am Mauszeiger waere das kaum zu
     * sehen, und man wuesste beim Ziehen nicht, was man in der
     * Hand hat.
     */
    _ziehbarMachen(kasten, fenster, flaeche) {
        kasten.reactive = true;

        /* DND sucht das Ziel ueber _delegate des Aktors unter dem
         * Zeiger - und gibt genau dieses Objekt als "Quelle" an den
         * Empfaenger weiter. Deshalb haengt das Fenster hier dran:
         * Der Empfaenger braucht es und kommt sonst nicht heran. */
        kasten._delegate = {
            fenster,
            getDragActorSource: () => kasten,
            getDragActor: () => {
                const echt = fenster.get_compositor_private();
                const breite = 180;
                if (!echt || !echt.width) {
                    return new St.Widget({
                        style_class: 'fensterleiste-flaechenfenster',
                        width: breite,
                        height: 110,
                    });
                }
                return new Clutter.Clone({
                    source: echt,
                    width: breite,
                    height: Math.max(
                        40, Math.round(echt.height * breite / echt.width)),
                });
            },
        };

        DND.makeDraggable(kasten, {restoreOnSuccess: true});

        /* DER KLICK MUSS WEITER WECHSELN.
         *
         * Ein reaktives Kind faengt den Druck ab, und der Knopf
         * darunter bekommt sein "clicked" nicht mehr. Ohne diese
         * Zeilen waere ausgerechnet die Stelle tot, auf die man
         * zielt - das Fenster, zu dem man will.
         *
         * EVENT_STOP, damit der Knopf nicht zusaetzlich reagiert
         * und zweimal gewechselt wird. */
        kasten.connect('button-release-event', () => {
            flaeche.activate(global.get_current_time());
            return Clutter.EVENT_STOP;
        });
    }
});

export const Flaechenwaehler = GObject.registerClass(
class Flaechenwaehler extends St.BoxLayout {
    _init(senkrecht, anzeige = 'zahlen', symbolgroesse = 22) {
        super._init({
            style_class: 'fensterleiste-flaechen',
            vertical: senkrecht,
            x_align: Clutter.ActorAlign.CENTER,
            y_align: Clutter.ActorAlign.CENTER,
        });

        this._anzeige = anzeige;

        /* DIE VORSCHAU WAECHST MIT DEN SYMBOLEN.
         *
         * Gemeldet von Stephan am 20.11.2026: "Die Unterkante der
         * Icons sollte mit der Ansicht der Arbeitsflaechen auf
         * gleicher Hoehe sein."
         *
         * Nachgemessen in der 44 Pixel hohen Leiste: Die Symbole
         * standen in Zeile 3 bis 40, die Arbeitsflaechen in 8 bis
         * 35. Beide mittig - die Symbole nur hoeher, und damit
         * ragten sie oben wie unten weiter heraus.
         *
         * Vorher stand hier fest 34 x 20. Das passte zu 22 Pixel
         * grossen Symbolen und sonst zu nichts. Jetzt ist die Hoehe
         * zwei Pixel kleiner als ein Symbol, und die Breite behaelt
         * das Seitenverhaeltnis 34:20 - bei der Vorgabe 22 kommen
         * damit genau wieder 34 x 20 heraus. Eine Aenderung, die
         * beim bisherigen Wert nichts aendert, ist leichter zu
         * pruefen als eine, die ueberall etwas verschiebt. */
        this._bildhoehe = Math.max(12, symbolgroesse - 2);
        this._bildbreite = Math.round(this._bildhoehe * 34 / 20);

        /* QUELLE UND KENNUNG ZUSAMMEN. Vorher stand hier eine
         * Liste nur mit Kennungen, und beim Abraeumen wurde geraten:
         * erst am workspace_manager versuchen, im catch am display.
         *
         * Das ist nie gelaufen. GObject wirft beim Loesen einer
         * fremden Kennung keine Ausnahme, sondern meldet eine
         * Warnung und tut nichts. Der catch-Zweig war also toter
         * Code, die display-Verbindungen blieben offen - und ein
         * neues Fenster rief danach auffrischen() auf einem
         * abgeraeumten Objekt auf:
         *
         *     Object Flaechenwaehler has been already disposed
         *     arbeitsflaechen.js:195, aufgerufen von :127
         *
         * Gesehen beim Aus- und Wiedereinschalten der Erweiterung
         * (20.11.2026). Wieder ein Aufraeumen, das vollstaendig
         * aussieht und es nicht ist. */
        this._signale = [
            [global.workspace_manager, global.workspace_manager.connect(
                'notify::n-workspaces', () => this.auffrischen())],
            [global.workspace_manager, global.workspace_manager.connect(
                'active-workspace-changed', () => this.auffrischen())],
        ];

        /* In der Vorschau muss sich das Bild mitbewegen, wenn
         * Fenster entstehen, verschwinden oder umziehen. Bei den
         * Zahlen waere das Arbeit ohne sichtbares Ergebnis.
         *
         * SIEBEN SIGNALE, NICHT VIER.
         *
         * Gemeldet von Stephan am 20.11.2026: "Aber immer nur,
         * wenn man die Arbeitsflaeche wechselt - bzw. wenn man ein
         * anderes Programm oeffnet."
         *
         * Genau das stand vorher hier: window-created, grab-op-end,
         * destroy, minimize. Ein Fenster zu maximieren, wieder
         * herzustellen oder aus dem Symbol zu holen loeste nichts
         * aus - die Vorschau zeigte weiter den Stand von vorhin und
         * sah aus, als sei sie fest.
         *
         * Was dazukam und warum:
         *
         *   map          Ein Fenster wird sichtbar. window-created
         *                kommt frueher - da hat es noch keine
         *                endgueltige Groesse, und das Rechteck
         *                stand falsch, bis etwas anderes kam.
         *   unminimize   Der Gegenpart zu minimize. Er fehlte
         *                schlicht.
         *   size-change  Maximieren, Wiederherstellen, Einrasten.
         *                Das ist der Fall, den Stephan gesehen hat.
         *   size-changed Das Ende einer Groessenaenderung, auch
         *                einer ohne Maus - etwa per Tastatur.
         *
         * grab-op-end bleibt: Es deckt das Ziehen mit der Maus ab,
         * das keines der anderen Signale meldet. */
        if (anzeige === 'vorschau') {
            for (const name of ['window-created', 'grab-op-end']) {
                this._signale.push([global.display,
                    global.display.connect(name, () => this._bald())]);
            }
            for (const name of ['destroy', 'minimize', 'unminimize',
                                'map', 'size-change', 'size-changed']) {
                this._signale.push([global.window_manager,
                    global.window_manager.connect(name, () => this._bald())]);
            }
        }

        /* Jede Verbindung haengt an einer anderen Quelle - deshalb
         * steht sie neben der Kennung. Raten geht nicht, siehe oben. */
        this.connect('destroy', () => {
            this._abgeraeumt = true;

            for (const [quelle, kennung] of this._signale)
                quelle.disconnect(kennung);
            this._signale = [];

            /* Ein wartender Aufschub wuerde sonst auf ein
             * abgeraeumtes Objekt treffen - genau der Fehler, der
             * oben beschrieben steht. */
            if (this._aufschub) {
                GLib.source_remove(this._aufschub);
                this._aufschub = 0;
            }
        });

        this.auffrischen();
    }

    /*
     * Gleich, aber nicht sofort.
     *
     * Sieben Signale koennen bei einem einzigen Handgriff
     * nacheinander kommen: Wer ein Fenster maximiert, loest
     * size-change und size-changed aus, und beim Oeffnen kommen
     * window-created und map hintereinander. Jedes Mal neu zu
     * zeichnen hiesse, dieselbe Vorschau vier Mal zu bauen.
     *
     * 120 Millisekunden sind kurz genug, dass es sofort aussieht,
     * und lang genug, dass die Welle vorbei ist. Ein laufender
     * Aufschub wird nicht erneuert, sondern stehen gelassen -
     * sonst schoebe eine Folge von Signalen die Auffrischung
     * immer weiter vor sich her und sie kaeme nie.
     */
    _bald() {
        if (this._aufschub)
            return;

        this._aufschub = GLib.timeout_add(GLib.PRIORITY_DEFAULT, 120, () => {
            this._aufschub = 0;
            this.auffrischen();
            return GLib.SOURCE_REMOVE;
        });
    }

    auffrischen() {
        /* Ein letzter Rueckhalt: Kommt ein Signal trotzdem zu spaet
         * an, soll es nicht die ganze Shell mit einem Rueckverfolg
         * im Journal belaestigen.
         *
         * HIER STAND get_stage(), UND DAS WAR FALSCH. Gemeint war
         * "schon abgeraeumt?", geprueft wurde "haengt am
         * Bildschirm?" - und beim ERSTEN Aufruf haengt die Anzeige
         * noch nirgends: _init() ruft auffrischen() am Ende, in die
         * Leiste gehaengt wird sie erst danach vom Aufrufer.
         *
         * Also zeichnete sie beim Aufbau nie. Aufgefallen ist es
         * erst mit FESTEN Arbeitsflaechen: Bei dynamischen loest
         * jedes geoeffnete Fenster ein Signal aus, und der zweite
         * Aufruf kam dann von selbst. Wer eine feste Anzahl
         * einstellt, sah dauerhaft nichts (Stephan, 20.11.2026).
         *
         * Eine Pruefung, die fast immer dasselbe ergibt wie die
         * gemeinte, ist schlimmer als gar keine - sie faellt nur
         * dort auf, wo niemand hinsieht. */
        if (this._abgeraeumt)
            return;

        this.destroy_all_children();

        const verwaltung = global.workspace_manager;
        const jetzt = verwaltung.get_active_workspace_index();
        const anzahl = verwaltung.get_n_workspaces();
        const vorschau = this._anzeige === 'vorschau';

        for (let i = 0; i < anzahl; i++) {
            /*
             * KEIN St.Button, SONDERN St.Widget MIT KLICK-AKTION.
             *
             * Gemeldet von Stephan am 20.11.2026: "Ziehen
             * funktioniert nicht."
             *
             * St.Button fasst den Zeiger beim Druck selbst an.
             * Ein ziehbares Kind darin bekommt die folgende
             * Bewegung nie zu sehen - der Zug beginnt gar nicht
             * erst. Nachgelesen in GNOMEs dnd.js: Dort wird beim
             * Druck sofort global.stage.grab() gerufen, und zwei
             * Griffe auf denselben Zeiger vertragen sich nicht.
             *
             * GNOME loest das in seiner eigenen Uebersicht genauso:
             * Die Arbeitsflaechen dort sind St.Widget mit einer
             * Clutter.ClickAction, und die Fensterbilder darin sind
             * ziehbar. Wir bauen jetzt dasselbe.
             *
             * track_hover ersetzt, was St.Button mitbrachte - ohne
             * das bliebe die Kachel beim Ueberfahren stumm.
             */
            const knopf = new St.Widget({
                style_class: i === jetzt
                    ? 'fensterleiste-flaeche aktiv'
                    : 'fensterleiste-flaeche',
                can_focus: true,
                reactive: true,
                track_hover: true,
                layout_manager: new Clutter.BinLayout(),
            });

            if (vorschau) {
                knopf.add_style_class_name('vorschau');
                /* ALS STIL, NICHT NUR ALS KINDGROESSE.
                 *
                 * Das Stylesheet nagelt .vorschau auf 38 x 24
                 * fest, und eine Klassenregel gewinnt gegen die
                 * Groesse, die das Kind sich wuenscht. Beim ersten
                 * Versuch wuchs deshalb nur das Bild im Knopf, und
                 * der Knopf blieb, wie er war - nachgemessen am
                 * Bildschirm: Zeile 8 bis 35, unveraendert.
                 *
                 * Die vier Pixel sind das Polster aus dem
                 * Stylesheet, zweimal zwei. */
                knopf.set_style(
                    `width: ${this._bildbreite + 4}px; ` +
                    `height: ${this._bildhoehe + 4}px;`);
                const flaeche = verwaltung.get_workspace_by_index(i);
                if (flaeche)
                    knopf.add_child(new Flaechenbild(
                        flaeche, this._bildbreite, this._bildhoehe));
            } else {
                /* St.Widget hat kein label - die Zahl kommt als
                 * eigenes Kind, mittig durch das BinLayout. */
                knopf.add_child(new St.Label({
                    text: `${i + 1}`,
                    x_align: Clutter.ActorAlign.CENTER,
                    y_align: Clutter.ActorAlign.CENTER,
                    x_expand: true,
                    y_expand: true,
                }));
            }

            /* Die Nummer allein sagt nicht, was passiert. Beim
             * Darueberfahren steht es da - die Leiste hat dafuer
             * keinen Platz, der Hinweis schon. */
            knopf.set_accessible_name(`Zur Arbeitsfläche ${i + 1} wechseln`);

            const klick = new Clutter.ClickAction();
            klick.connect('clicked', () => {
                const flaeche = verwaltung.get_workspace_by_index(i);
                flaeche?.activate(global.get_current_time());
            });
            knopf.add_action(klick);

            /*
             * HIER DARF MAN EIN FENSTER FALLEN LASSEN.
             *
             * Die Gegenseite zu _ziehbarMachen(). DND fragt beim
             * Ueberfahren handleDragOver und beim Loslassen
             * acceptDrop - beide ueber _delegate des Aktors unter
             * dem Zeiger.
             *
             * handleDragOver MUSS antworten, auch mit "nein":
             * Ohne Antwort zeigt der Zeiger weiter das
             * Verbotsschild, und es sieht aus, als ginge es nicht.
             *
             * ZIEL IST DIESES i, nicht das zur Laufzeit aktuelle -
             * deshalb hier und nicht in einer gemeinsamen Methode.
             * Mit var statt let waere i am Ende der Schleife bei
             * allen Kacheln dieselbe Zahl, und jedes Fenster landete
             * auf der letzten Flaeche.
             */
            const ziel = i;
            knopf._delegate = {
                handleDragOver: quelle =>
                    quelle?.fenster
                        ? DND.DragMotionResult.MOVE_DROP
                        : DND.DragMotionResult.CONTINUE,

                acceptDrop: quelle => {
                    if (!quelle?.fenster)
                        return false;

                    /* false = nicht anhaengen, sondern auf genau
                     * diese Flaeche. Mit true landete das Fenster
                     * auf einer neuen dahinter. */
                    quelle.fenster.change_workspace_by_index(ziel, false);

                    /* Die Vorschau zeigt sonst weiter den Stand von
                     * vorher: Ein Umzug per Programm loest keines
                     * der sieben Signale aus, auf die sie hoert. */
                    this._bald();
                    return true;
                },
            };

            this.add_child(knopf);
        }
    }
});
