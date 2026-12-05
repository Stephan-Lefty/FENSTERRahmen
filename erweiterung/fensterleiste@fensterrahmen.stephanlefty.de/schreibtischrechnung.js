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
