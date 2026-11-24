/*
 * FENSTERRahmen: Fenster in den Ecken einrasten
 *
 * GNOME rastet Fenster an den RAENDERN ein - links oder rechts die
 * halbe Flaeche, oben maximiert. Das macht Mutter selbst, und zwar
 * gut. Was fehlt, sind die ECKEN: Wer ein Fenster nach links oben
 * zieht, erwartet ein Viertel. Unter Windows ist das seit Jahren so.
 *
 * Genau dafuer stand bisher die fremde Erweiterung
 * tiling-assistant@leleat-on-github im Rezept - 671 Zeilen, von denen
 * wir einen Bruchteil brauchen. Dieses Modul ersetzt diesen
 * Bruchteil.
 *
 * WARUM NICHT MEHR ALS DIE VIERTEL
 *
 * Die Haelften kann Mutter. Sie nachzubauen hiesse, zwei Mechaniken
 * nebeneinander zu haben, die dasselbe tun und sich gegenseitig ins
 * Gehege kommen. Dieses Modul fasst deshalb nur an, was Mutter
 * liegen laesst.
 *
 * WIE ES ARBEITET
 *
 * Beim Loslassen eines gezogenen Fensters wird geschaut, wo der
 * Mauszeiger steht. Liegt er in einer Ecke des Arbeitsbereichs,
 * bekommt das Fenster das Viertel dieser Ecke.
 *
 * Das geschieht NACH Mutters eigenem Einrasten. Wer in die linke
 * obere Ecke zieht, dessen Fenster hat Mutter da schon auf die linke
 * Haelfte gelegt; wir machen daraus das obere Viertel. Die
 * Reihenfolge ist Absicht - andersherum wuerde Mutter unsere Groesse
 * gleich wieder ueberschreiben.
 *
 * KEINE VORSCHAU, UND DAS IST EINE LUECKE
 *
 * Mutter zeigt beim Ziehen an den Rand einen halbdurchsichtigen
 * Umriss. Fuer die Ecken gibt es den nicht - der Umriss gehoert
 * Mutter (Main.wm._tilePreview), und das ist eine private Schnitt-
 * stelle, die zwischen zwei GNOME-Fassungen verschwinden kann. Ein
 * Nachbau waere ein zweiter Umriss neben dem echten.
 *
 * Der Preis: Man sieht erst beim Loslassen, dass es klappt. Das
 * steht in TODO.md, damit es nicht in Vergessenheit geraet.
 */

import Meta from 'gi://Meta';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

import {welcheEcke, viertel} from './eckenrechnung.js';

/*
 * Die Arithmetik steht in eckenrechnung.js - ohne gi-Importe und
 * deshalb ohne laufende Shell pruefbar. Siehe dort.
 *
 * NICHT skaliert: get_pointer() liefert Geraetepixel, und die
 * Arbeitsflaeche aus getWorkAreaForMonitor ebenfalls. Beides im
 * selben Massstab zu lassen ist richtiger, als einen Faktor
 * einzubauen, den man nicht pruefen kann.
 */

export class Ecken {
    constructor() {
        this._ende = null;
    }

    /*
     * Anschalten. Ein einziges Signal genuegt - "grab-op-end" meldet
     * jedes beendete Ziehen, egal ob mit Maus oder Tastatur.
     */
    einschalten() {
        if (this._ende !== null)
            return;
        this._ende = global.display.connect(
            'grab-op-end', (display, fenster, art) =>
                this._losgelassen(fenster, art));
    }

    /*
     * Ausschalten. Was enable() anlegt, muss disable() wieder
     * loesen - sonst bleibt die Verbindung ueber das Abschalten
     * hinaus bestehen und greift mit altem Code weiter.
     *
     * Die Kennung wird auf null gesetzt, nicht nur getrennt: Ein
     * zweiter disconnect auf dieselbe Zahl waere eine Warnung im
     * Protokoll, und GObject wirft dabei nicht, sondern meckert nur.
     * Solche Stellen findet man spaeter nie wieder.
     */
    ausschalten() {
        if (this._ende === null)
            return;
        global.display.disconnect(this._ende);
        this._ende = null;
    }

    _losgelassen(fenster, art) {
        /* Nur beim Verschieben. Wer die Groesse zieht, will keine
         * Ecke - er will genau die Groesse, die er gerade zieht. */
        if (art !== Meta.GrabOp.MOVING && art !== Meta.GrabOp.KEYBOARD_MOVING)
            return;
        if (!fenster || !this._darfEinrasten(fenster))
            return;

        const [zeigerX, zeigerY] = global.get_pointer();
        const bildschirm = fenster.get_monitor();
        const flaeche = Main.layoutManager.getWorkAreaForMonitor(bildschirm);
        if (!flaeche)
            return;

        /* Das Fenster wird mitgegeben: Hat Mutter es schon auf eine
         * Haelfte gelegt, entscheidet nur noch die Hoehe des
         * Zeigers. Siehe die Begruendung in eckenrechnung.js. */
        const ecke = welcheEcke(
            zeigerX, zeigerY, flaeche, undefined, undefined,
            fenster.get_frame_rect());
        if (ecke === null)
            return;

        this._legeInsViertel(fenster, flaeche, ecke);
    }

    /*
     * Welche Fenster duerfen das?
     *
     * Nur gewoehnliche, die sich auch von Hand in der Groesse
     * aendern lassen. Ein Dialog, den sein Programm auf eine feste
     * Groesse festgelegt hat, wuerde sonst verschoben, aber nicht
     * verkleinert - und laege dann halb aus dem Viertel heraus.
     */
    _darfEinrasten(fenster) {
        return fenster.get_window_type() === Meta.WindowType.NORMAL &&
            fenster.resizeable &&
            !fenster.is_fullscreen();
    }

    _legeInsViertel(fenster, flaeche, ecke) {
        /* ERST AUFHEBEN, DANN SETZEN.
         *
         * Mutter hat das Fenster beim Ziehen an den Rand bereits auf
         * eine Haelfte gelegt - das ist ein eigener Zustand, nicht
         * nur eine Groesse. Ein move_resize_frame darauf wird
         * stillschweigend verworfen, sobald Mutter den Zustand das
         * naechste Mal durchsetzt. Das Fenster sprang dann nach
         * einem Augenblick in die Haelfte zurueck.
         *
         * DIE METHODE HEISST NICHT AUF JEDER FASSUNG GLEICH.
         *
         * Hier stand get_maximized(). Unter GNOME 51 gibt es die
         * nicht mehr, und die Shell meldete beim ersten Versuch am
         * Gerät:
         *
         *     TypeError: fenster.get_maximized is not a function
         *
         * Das Fenster blieb daraufhin halb neben dem Bildschirm
         * liegen (24.11.2026, Arch-VM, Spur: fenster=-218,0). Ein
         * Absturz mitten im Einrasten sieht fuer den Benutzer
         * genauso aus wie "tut nichts".
         *
         * Dieselbe Lage wie bei St.BoxLayout.vertical, das zwischen
         * 48 und 49 verschwand: Eine Edition soll 48 bis 51 tragen,
         * also wird gefragt statt angenommen. */
        _hebeAuf(fenster);

        const platz = viertel(flaeche, ecke);

        /* false: Die Angabe gilt fuer den Rahmen, nicht fuer die
         * Zeichenflaeche darin. Mit true laege das Fenster um die
         * Breite seiner Dekoration daneben. */
        fenster.move_resize_frame(
            false, platz.x, platz.y, platz.width, platz.height);
    }
}

/*
 * Maximieren und Einrasten aufheben - auf jeder Fassung.
 *
 * GNOME 48 kennt get_maximized() und unmaximize(flags),
 * GNOME 51 is_maximized() und unmaximize() ohne Angabe. Geprueft
 * wird, was da ist; geraten wird nichts.
 *
 * Der letzte Versuch ohne Argument steht im catch und nicht in
 * einem weiteren if: Welche Signatur unmaximize() auf einer
 * kuenftigen Fassung hat, laesst sich von hier aus nicht sehen -
 * wohl aber, ob der Aufruf durchging.
 */
function _hebeAuf(fenster) {
    let maximiert = false;
    if (typeof fenster.is_maximized === 'function')
        maximiert = fenster.is_maximized();
    else if (typeof fenster.get_maximized === 'function')
        maximiert = fenster.get_maximized() !== 0;

    if (!maximiert)
        return;

    try {
        fenster.unmaximize(Meta.MaximizeFlags.BOTH);
    } catch (e) {
        fenster.unmaximize();
    }
}
