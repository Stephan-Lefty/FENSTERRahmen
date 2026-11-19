/*
 * FENSTERWechsel: Welche Fenster zählen
 *
 * Eine Funktion, zwei Benutzer - die Leiste und die
 * Arbeitsflächenvorschau. Sie steht in einer eigenen Datei, weil
 * beide sie brauchen und ein gegenseitiger Import zwischen ihnen
 * ein Kreis wäre.
 *
 * Dass sie ueberhaupt getrennt steht, hat einen handfesten Grund:
 * In der Vorschau fehlte die Pruefung auf den Fenstertyp, und
 * prompt stand dort ein Rechteck, das zu keinem sichtbaren Fenster
 * gehoerte (19.11.2026). Zwei Listen desselben Begriffs laufen
 * auseinander, sobald man eine davon anfasst.
 */

import Meta from 'gi://Meta';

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
export function zeigbar(fenster) {
    return fenster.get_window_type() === Meta.WindowType.NORMAL &&
        !fenster.customJS_ding &&
        !fenster.skip_taskbar;
}
