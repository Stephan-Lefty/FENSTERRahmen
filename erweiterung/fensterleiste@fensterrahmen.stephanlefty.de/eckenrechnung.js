/*
 * FENSTERRahmen: die Rechnung hinter dem Ecken-Snap
 *
 * Zwei Funktionen, kein Zustand, KEIN EINZIGER gi-Import. Genau
 * deshalb gibt es diese Datei: Alles, was `gi://Meta` oder
 * `resource:///org/gnome/shell/...` einbindet, laeuft nur innerhalb
 * einer laufenden GNOME Shell. Es liesse sich also weder auf einem
 * Laeufer ohne Desktop pruefen noch hier auf dem Arbeitsrechner.
 *
 * Die Arithmetik ist aber genau der Teil, der falsch sein kann -
 * ein verwechseltes Vorzeichen, eine Ecke, die am rechten Rand nicht
 * erkannt wird, ein Viertel, das einen Pixel zu breit ist. Hier
 * steht sie, von der Shell getrennt, und tests/ecken.test.js prueft
 * sie mit gjs.
 *
 * Dasselbe Muster wie im Python-Teil: Die Backends geben Befehle
 * zurueck, statt sie auszufuehren - deshalb laufen die Tests ohne
 * Desktop.
 */

/*
 * Wie nah an zwei Raendern zugleich eine Ecke beginnt.
 *
 * 48 Pixel sind etwa eine Fingerbreite auf einem gewoehnlichen
 * Bildschirm. Groesser gewaehlt wuerde die Ecke Mutters Rand-Snap
 * verdraengen; kleiner muesste man zielen.
 */
export const ECKE = 48;

/*
 * In welcher Ecke steht der Zeiger - oder in keiner?
 *
 * Liefert {links, oben} mit Wahrheitswerten, oder null.
 *
 * BEIDE Bedingungen muessen zutreffen. Am linken Rand in halber
 * Hoehe ist keine Ecke, sondern Mutters Haelfte - wer das nicht
 * trennt, nimmt Mutter das Rand-Snap weg und ersetzt es durch ein
 * Viertel, das niemand wollte.
 */
export function welcheEcke(x, y, flaeche, rand = ECKE) {
    const links = x <= flaeche.x + rand;
    const rechts = x >= flaeche.x + flaeche.width - rand;
    const oben = y <= flaeche.y + rand;
    const unten = y >= flaeche.y + flaeche.height - rand;

    if (!(links || rechts) || !(oben || unten))
        return null;
    return {links, oben};
}

/*
 * Das Viertel zu einer Ecke, in Bildschirmkoordinaten.
 *
 * Math.floor und nicht Math.round: Bei ungerader Breite waere die
 * Summe zweier gerundeter Haelften ein Pixel zu breit, und das
 * rechte Fenster ragte ueber den Rand. Lieber eine Spalte
 * unbenutzt als eines, das nicht passt.
 *
 * Die rechte und die untere Haelfte rechnen vom Rand zurueck,
 * nicht von der Mitte vorwaerts - sonst bliebe bei ungerader
 * Groesse eine Luecke am Rand.
 */
export function viertel(flaeche, ecke) {
    const breite = Math.floor(flaeche.width / 2);
    const hoehe = Math.floor(flaeche.height / 2);
    return {
        x: ecke.links ? flaeche.x : flaeche.x + flaeche.width - breite,
        y: ecke.oben ? flaeche.y : flaeche.y + flaeche.height - hoehe,
        width: breite,
        height: hoehe,
    };
}
