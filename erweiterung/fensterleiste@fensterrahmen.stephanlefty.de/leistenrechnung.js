/*
 * FENSTERRahmen: die Rechnung hinter dem Umsortieren der Leiste
 *
 * Kein gi-Import, kein Zustand - dieselbe Trennung wie bei
 * eckenrechnung.js und schreibtischrechnung.js, und aus demselben
 * Grund: Was hier steht, kann falsch sein, ohne dass man es am
 * Bildschirm sieht.
 *
 * Ein um eins verschobenes Ziel faellt beim Ziehen naemlich kaum
 * auf - das Symbol landet neben der Stelle, an die man wollte, und
 * man schiebt eben noch einmal. Erst nach dem dritten Mal merkt
 * man, dass es System hat.
 */

/*
 * WARUM DIE LEISTE UEBERHAUPT UMSORTIERT WERDEN MUSS
 *
 * Die Reihenfolge der angehefteten Programme kommt aus GNOMEs
 * eigener Liste (org.gnome.shell favorite-apps). Das ist eine
 * bewusste Entscheidung: Eine eigene Liste waere eine zweite
 * Wahrheit, und wer ein Programm in GNOME anheftet, erwartet es
 * auch hier.
 *
 * Nur fehlte bis zum 09.12.2026 der Weg, diese Liste VON DER
 * LEISTE AUS zu aendern. Gemeldet von Stephan: "In der Leiste kann
 * ich die Icons nicht verschieben." Der einzige Weg war
 *
 *     gsettings set org.gnome.shell favorite-apps "[...]"
 *
 * und das ist nichts, was man einem Umsteiger zumutet.
 *
 * Verglichen mit den Schreibtischsymbolen ist es wenig Arbeit: Dort
 * braeuchte jedes Symbol eigene Koordinaten, eine Ablage dafuer und
 * eine Regel fuers Zurueckholen. Hier gibt es nur eine LISTE.
 */

/*
 * Einen Eintrag von einer Stelle an eine andere schieben.
 *
 * Liefert eine neue Liste; die uebergebene bleibt unberuehrt.
 *
 * DIE TUECKE STECKT IM ZIELINDEX. Wird ein Eintrag von vorne nach
 * hinten geschoben, rutscht alles dazwischen um eins nach vorne -
 * das Ziel verschiebt sich also, waehrend man es berechnet. Deshalb
 * wird erst entfernt und dann eingefuegt, und der Index bezieht
 * sich auf die Liste NACH dem Entfernen.
 */
export function umsortieren(liste, von, nach) {
    if (!Array.isArray(liste))
        return [];
    if (von < 0 || von >= liste.length)
        return [...liste];

    const neu = [...liste];
    const [eintrag] = neu.splice(von, 1);

    /* Nach dem Entfernen ist die Liste um eins kuerzer - ein Ziel
     * jenseits des Endes haengt hinten an. */
    const ziel = Math.max(0, Math.min(nach, neu.length));
    neu.splice(ziel, 0, eintrag);
    return neu;
}

/*
 * An welche Stelle gehoert ein Symbol, das gerade hier losgelassen
 * wird?
 *
 * `mitten` sind die Mittelpunkte der vorhandenen Knoepfe auf der
 * Achse der Leiste - bei einer waagerechten die x-Werte, bei einer
 * senkrechten die y-Werte. Sie muessen aufsteigend sein.
 *
 * GEMESSEN WIRD GEGEN DIE MITTE, NICHT GEGEN DEN RAND. Wer auf die
 * linke Haelfte eines Knopfes zielt, will davor; wer auf die rechte
 * zielt, dahinter. Gegen den Rand gemessen gaebe es eine tote Zone
 * in der Mitte jedes Knopfes, in der nichts passiert.
 */
export function zielindex(wo, mitten) {
    let index = 0;
    for (const mitte of mitten) {
        if (wo < mitte)
            break;
        index++;
    }
    return index;
}

/*
 * Der Zielindex, umgerechnet auf die Liste OHNE den gezogenen
 * Eintrag.
 *
 * Wer ein Symbol von Platz 1 auf Platz 3 zieht, zeigt auf eine
 * Luecke, die das Symbol selbst noch mit einnimmt. Ohne diese
 * Korrektur landet es auf Platz 2 - immer eins zu frueh, und zwar
 * nur beim Ziehen nach hinten.
 */
export function zielOhneSichSelbst(ziel, von) {
    return ziel > von ? ziel - 1 : ziel;
}

/*
 * Hat sich ueberhaupt etwas geaendert?
 *
 * Ein Klick, der versehentlich als winziges Ziehen ankommt, darf
 * die Einstellung nicht neu schreiben - sonst meldet GNOME eine
 * Aenderung, die Leiste zeichnet neu, und das Symbol zuckt unter
 * dem Finger.
 */
export function gleich(a, b) {
    return a.length === b.length && a.every((x, i) => x === b[i]);
}
