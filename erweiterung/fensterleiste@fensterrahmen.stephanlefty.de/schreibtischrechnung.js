/*
 * FENSTERRahmen: die Rechnung hinter den Schreibtischsymbolen
 *
 * Kein gi-Import, kein Zustand - dieselbe Trennung wie bei
 * eckenrechnung.js und aus demselben Grund: Was hier steht, laesst
 * sich ohne laufende GNOME Shell pruefen, und genau das ist der
 * Teil, der falsch sein kann.
 *
 * Hier liegt: wie die Symbole angeordnet werden, was ein Eintrag
 * ueberhaupt ist und in welcher Reihenfolge sie stehen. Das Zeichnen
 * und Anklicken steht in schreibtisch.js.
 */

/*
 * WARUM DIESES MODUL UEBERHAUPT GEBRAUCHT WIRD
 *
 * Bis zum 25.11.2026 stand im Rezept die fremde Erweiterung
 * ding@rastersoft.com - 1.337 Zeilen. Gebraucht wird davon ein
 * Bruchteil: Papierkorb, persoenlicher Ordner und der Inhalt des
 * Schreibtisch-Ordners.
 *
 * "Nur Papierkorb und persoenlicher Ordner" waere zu wenig gewesen,
 * und das zeigte ein Blick auf einen echten Schreibtisch (Stephans,
 * 25.11.2026):
 *
 *     7 Programmstarter (.desktop)
 *     5 Ordner
 *
 * Eine Fassung, die nur zwei feste Symbole zeichnet, haette diese
 * zwoelf Eintraege verschwinden lassen - schlimmer als gar keine.
 * Und "fensterrahmen verknuepfen" legt selbst Eintraege dorthin.
 */

/*
 * Die Zellengroesse zu einer Symbolgroesse.
 *
 * Die Zelle traegt Symbol UND Beschriftung, deshalb ist sie hoeher
 * als breit. Die Zuschlaege sind nicht geraten: 24 Pixel Luft links
 * und rechts, damit zwei Namen nebeneinander nicht zusammenstossen,
 * und 44 Pixel unter dem Symbol fuer zwei Zeilen Text.
 *
 * Die Symbolgroesse kommt aus derselben Einstellung wie die der
 * Leiste. Zwei Regler fuer dasselbe Gefuehl waeren zwei Regler zu
 * viel - wer die Leiste groesser stellt, sieht schlechter, und das
 * gilt auf dem Schreibtisch genauso.
 */
export function zelleFuer(symbolgroesse) {
    return {
        breite: Math.max(88, symbolgroesse * 2 + 24),
        hoehe: Math.max(84, symbolgroesse + 44),
    };
}

/*
 * Wie viele Zeilen in die Hoehe passen - mindestens eine.
 *
 * Mindestens eine, weil sonst durch null geteilt wuerde: Auf einem
 * sehr flachen Arbeitsbereich (oder bei sehr grossen Symbolen) waere
 * das Ergebnis sonst 0, und die Spaltenrechnung liefe ins Leere.
 */
export function zeilen(flaeche, zelle) {
    return Math.max(1, Math.floor(flaeche.height / zelle.hoehe));
}

/*
 * Der Platz des n-ten Symbols, von links oben.
 *
 * SPALTENWEISE, nicht zeilenweise: erst nach unten, dann die
 * naechste Spalte. So fuellen Windows und auch DING den
 * Schreibtisch - und es ist die richtige Wahl, weil der Platz nach
 * unten knapp ist und nach rechts reichlich. Zeilenweise waere
 * nach zwoelf Eintraegen eine Zeile quer ueber den Bildschirm.
 */
export function platz(index, flaeche, zelle) {
    const proSpalte = zeilen(flaeche, zelle);
    const spalte = Math.floor(index / proSpalte);
    const zeile = index % proSpalte;
    return {
        x: flaeche.x + spalte * zelle.breite,
        y: flaeche.y + zeile * zelle.hoehe,
    };
}

/*
 * WIE EIN DOPPELKLICK ERKANNT WIRD - und warum von Hand.
 *
 * Die erste Fassung fragte das Ereignis selbst:
 *
 *     if (ereignis.get_click_count() === 2)
 *
 * Unter GNOME 51 gibt es die Methode nicht mehr, und der Doppelklick
 * warf jedes Mal:
 *
 *     TypeError: ereignis.get_click_count is not a function
 *
 * Gemeldet von Stephan am 07.12.2026: "Der Persoenliche Ordner und
 * Papierkorb kann auch nicht geoeffnet werden!" Fuer ihn sah es aus
 * wie "tut nichts" - die Ausnahme landete im Journal, also nirgends,
 * wo sie jemand sieht. Derselbe Fehlertyp wie get_maximized() beim
 * Ecken-Snap, und derselbe Grund: eine Schnittstelle, die zwischen
 * zwei GNOME-Fassungen verschwindet.
 *
 * NACHGESEHEN STATT GERATEN, in Clutter-51.typelib: Es gibt weder
 * click_count noch ClutterClickAction. Vom Ereignis bleiben
 * get_button, get_coords_abs, get_source, get_state, get_time und
 * get_time_us. Mit get_time und der Zeigerposition laesst sich ein
 * Doppelklick sauber selbst erkennen - mehr tut das Toolkit auch
 * nicht.
 */

/*
 * Wie lange zwei Klicks auseinanderliegen duerfen.
 *
 * 400 ms ist nicht geraten, sondern GNOMEs eigener Wert
 * (org.gnome.desktop.peripherals.mouse double-click, nachgesehen in
 * der Pruef-VM). Wer ihn in den Einstellungen aendert - etwa weil
 * ihm die Hand zittert -, soll das auch hier spueren; deshalb wird
 * er zur Laufzeit gelesen und gilt dieser Wert nur als Rueckfall.
 */
export const DOPPELKLICK_MS = 400;

/*
 * Wie weit der Zeiger dazwischen wandern darf.
 *
 * Ohne diese Pruefung waeren zwei Klicks auf ZWEI VERSCHIEDENE
 * Symbole innerhalb von 400 ms ein Doppelklick - und es oeffnete
 * sich das zweite. Acht Pixel lassen das Wackeln der Hand durch und
 * sind auf jedem Schirm kleiner als ein Symbol.
 */
export const DOPPELKLICK_PIXEL = 8;

/*
 * Sind diese beiden Klicks ein Doppelklick?
 *
 * Beide Angaben sind {zeit, x, y}; `vorher` darf null sein.
 */
export function istDoppelklick(vorher, jetzt, dauer = DOPPELKLICK_MS,
                               abstand = DOPPELKLICK_PIXEL) {
    if (!vorher)
        return false;

    /* RUECKWAERTS LAUFENDE ZEIT IST KEIN DOPPELKLICK.
     *
     * get_time() liefert eine 32-Bit-Zahl in Millisekunden, die nach
     * rund 49 Tagen Laufzeit ueberlaeuft. Ohne diese Zeile waere die
     * Differenz dann negativ - also kleiner als jede Schranke - und
     * der naechste Einfachklick oeffnete etwas. */
    const verstrichen = jetzt.zeit - vorher.zeit;
    if (verstrichen < 0 || verstrichen > dauer)
        return false;

    return Math.abs(jetzt.x - vorher.x) <= abstand &&
           Math.abs(jetzt.y - vorher.y) <= abstand;
}

/*
 * Was ist das fuer ein Eintrag?
 *
 * 'starter'  eine .desktop-Datei - sie wird AUSGEFUEHRT, nicht
 *            geoeffnet, und ihr Name steht drin statt im Dateinamen
 * 'ordner'   wird im Dateimanager geoeffnet
 * 'datei'    wird mit dem zustaendigen Programm geoeffnet
 *
 * Die Unterscheidung ist nicht kosmetisch: Ein Doppelklick auf eine
 * .desktop-Datei, die wie eine Datei behandelt wird, oeffnet einen
 * Texteditor mit dem Starter darin. Das ist die haeufigste
 * Enttaeuschung bei selbstgebauten Schreibtischen.
 */
export function artVon(name, istOrdner) {
    if (istOrdner)
        return 'ordner';
    if (name.toLowerCase().endsWith('.desktop'))
        return 'starter';
    return 'datei';
}

/*
 * Gehoert der Eintrag ueberhaupt auf den Schreibtisch?
 *
 * Versteckte Dateien nicht - und .directory schon gar nicht: Die
 * legen Dateimanager selbst an, um sich die Ansicht zu merken. Sie
 * anzuzeigen hiesse, dem Benutzer die Buchfuehrung seines
 * Dateimanagers auf den Schreibtisch zu legen.
 */
export function zeigbar(name) {
    return !name.startsWith('.') && name !== '.directory';
}

/*
 * Die Reihenfolge: Ordner zuerst, dann alles andere, beides
 * alphabetisch.
 *
 * Ordner zuerst, weil Dateimanager es so halten und die Erwartung
 * von dort kommt. Alphabetisch mit localeCompare und nicht mit "<":
 * Sonst stuende "Ärger" hinter "Zettel", und auf einem deutschen
 * Schreibtisch faellt das sofort auf.
 */
export function sortiert(eintraege) {
    return [...eintraege].sort((a, b) => {
        const aOrdner = a.art === 'ordner';
        const bOrdner = b.art === 'ordner';
        if (aOrdner !== bOrdner)
            return aOrdner ? -1 : 1;
        return a.anzeige.localeCompare(b.anzeige, 'de');
    });
}
