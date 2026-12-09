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
 * WAS IM KONTEXTMENUE STEHT - und warum es das ueberhaupt gibt.
 *
 * Bis zum 07.12.2026 kannte der Schreibtisch nur den Doppelklick.
 * Gefunden hat die Luecke Stephan, auf dem Umweg ueber eine falsche
 * Vermutung: "die kann ich nicht mehr loeschen". Die Rechte
 * stimmten - es gab schlicht keinen Weg.
 *
 * Beim Ersetzen von Desktop Icons NG ist das stillschweigend
 * verschwunden, weil geprueft wurde, ob GEZEICHNET wird. Eine
 * ersetzte Fremderweiterung ist aber erst dann ersetzt, wenn man
 * ihre Bedienung durchgegangen ist, nicht ihr Aussehen.
 *
 * Die Zuordnung steht hier und nicht im Shell-Code, weil genau sie
 * falsch sein kann - und zwar folgenschwer: Ein "In den Papierkorb"
 * am persoenlichen Ordner waere ein Klick, der ein Heimatverzeichnis
 * verschiebt.
 */
export function menueFuer(eintrag) {
    /* Der Papierkorb wird nicht in sich selbst geworfen. */
    if (eintrag.art === 'papierkorb')
        return ['oeffnen', 'leeren'];

    /* DER PERSOENLICHE ORDNER BEKOMMT NUR "OEFFNEN".
     *
     * Er ist kein Eintrag auf dem Schreibtisch, sondern ein Zugang
     * zu einem Ort. Umbenennen hiesse, das Heimatverzeichnis
     * umzubenennen; "In den Papierkorb" waere ein einziger Klick
     * zwischen dem Benutzer und seinen Daten. */
    if (eintrag.fest)
        return ['oeffnen'];

    if (eintrag.art === 'starter')
        return ['starten', 'umbenennen', 'papierkorb'];

    /* ORDNER BEKOMMEN EINE FARBE, DATEIEN NICHT.
     *
     * Gewuenscht von Stephan am 09.12.2026: "Vielleicht koennen wir
     * die Ordnerfarbe auch in den Rechtsklick einpflegen."
     *
     * Es gibt sie laengst - im Dateimanager und auf der
     * Befehlszeile. Auf dem Schreibtisch fehlte sie, obwohl dort
     * die Ordner liegen, die man am ehesten auseinanderhalten will.
     *
     * Nur fuer Ordner: Das eingefaerbte Symbol ist ein Ordnerbild.
     * Eine Textdatei damit zu belegen ergaebe einen Ordner, der
     * keiner ist.
     */
    if (eintrag.art === 'ordner')
        return ['oeffnen', 'farbe', 'umbenennen', 'papierkorb'];

    return ['oeffnen', 'umbenennen', 'papierkorb'];
}

/*
 * Die Farben, die der Schreibtisch anbietet.
 *
 * DIESELBE LISTE WIE IM DATEIMANAGER. Sie steht ein zweites Mal
 * in erweiterung/nautilus/fensterrahmen-ordnerfarbe.py, weil das
 * Python ist und dies GJS - ein gemeinsamer Ort ginge nur ueber
 * eine Datei, die beide lesen, und das waere fuer acht Paare mehr
 * Umstand als Nutzen.
 *
 * Damit die beiden nicht auseinanderlaufen, vergleicht
 * tests/test_ordnerfarben.py sie miteinander. Zwei Orte fuer
 * dieselbe Sache sind zwei Orte, die auseinanderlaufen koennen -
 * also wird es gemessen statt gehofft.
 */
export const ORDNERFARBEN = [
    ['Blau', '#3584e4'],
    ['Grün', '#33d17a'],
    ['Gelb', '#f6d32d'],
    ['Orange', '#ff7800'],
    ['Rot', '#e01b24'],
    ['Lila', '#9141ac'],
    ['Braun', '#986a44'],
    ['Grau', '#77767b'],
];

/*
 * Und was auf dem freien Schreibtisch steht.
 *
 * DIE DREI EINSTELLUNGS-EINTRAEGE SIND KEIN BEIWERK. Stephan am
 * 07.12.2026: "Wir muessen die Einstellmoeglichkeiten von GNOME
 * natuerlich auch unter FENSTERRahmen zur Verfuegung stellen. Sonst
 * muss man ja immer zu GNOME wechseln."
 *
 * Hier ist der Ort, an dem ein Umsteiger sie sucht: Unter Windows
 * fuehrt der Rechtsklick auf den Schreibtisch zu "Anzeigeeinstellungen"
 * und "Anpassen". Beides sind in GNOME eigene Seiten der
 * Systemeinstellungen, und beide lassen sich direkt oeffnen - man
 * muss also nichts nachbauen, nur hinzeigen.
 *
 * "einstellungen" ist dabei die Systemsteuerung von GNOME, nicht
 * unsere: Die eigene liegt am Rechtsklick auf die Leiste, wo sie
 * hingehoert.
 */
export function menueLeer() {
    return ['neuerOrdner', 'neueDatei', 'hintergrund', 'anzeige',
            'einstellungen'];
}

/*
 * Ein Name fuer einen neuen Ordner, der noch nicht vergeben ist.
 *
 * "Neuer Ordner", dann "Neuer Ordner 2", "Neuer Ordner 3" - so
 * zaehlen GNOME und Windows. Ohne diese Zaehlung schlaege das
 * Anlegen beim zweiten Mal fehl, und zwar wortlos.
 */
export function naechsterOrdnername(vorhandene, grundform = 'Neuer Ordner',
                                    endung = '') {
    const belegt = new Set(vorhandene);
    if (!belegt.has(grundform + endung))
        return grundform + endung;
    for (let i = 2; i < 1000; i++) {
        const versuch = `${grundform} ${i}${endung}`;
        if (!belegt.has(versuch))
            return versuch;
    }
    return `${grundform} ${Date.now()}${endung}`;
}

/*
 * Taugt dieser Name fuer eine Datei auf dem Schreibtisch?
 *
 * Drei Faelle, und jeder hat einen eigenen Grund:
 *
 *   leer           Es gaebe keine Datei mehr, nur einen Fehler.
 *   mit "/"        Ein Schraegstrich ist im Dateinamen kein
 *                  Zeichen, sondern ein Verzeichniswechsel.
 *   "." oder ".."  Das sind der Ordner selbst und sein Elternteil.
 *
 * UND EIN VIERTER, DER NICHT OFFENSICHTLICH IST: ein fuehrender
 * Punkt. Der Name waere gueltig, die Datei verschwaende aber vom
 * Schreibtisch - zeigbar() blendet versteckte Dateien aus. Fuer
 * den Benutzer saehe das Umbenennen wie ein Loeschen aus.
 */
export function nameGueltig(name) {
    if (typeof name !== 'string')
        return false;
    const sauber = name.trim();
    if (sauber === '' || sauber === '.' || sauber === '..')
        return false;
    if (sauber.includes('/'))
        return false;
    return !sauber.startsWith('.');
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
