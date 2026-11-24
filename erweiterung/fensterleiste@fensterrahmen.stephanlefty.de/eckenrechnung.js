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
 */

/*
 * WIE EINE ECKE ERKANNT WIRD - und warum nicht als Quadrat.
 *
 * Die erste Fassung vom 24.11.2026 nahm ein Quadrat von 48x48
 * Pixeln in jeder Bildschirmecke. Das war unbrauchbar, und Stephan
 * hat es beim ersten Versuch gemerkt: "als wenn ich den Texteditor
 * als Fenster offen habe und in die Ecke ziehe, dann will er die
 * Haelfte vom Bildschirm."
 *
 * Die Spur aus der VM zeigte warum:
 *
 *     zeiger=2621,0   flaeche=0,0,3840,2116
 *
 * Er hatte das FENSTER in die Ecke geschoben - der ZEIGER stand
 * dabei in der Mitte der Titelleiste, also bei 2621 von 3840. Zwei
 * Fehler auf einmal:
 *
 *   1. Der Benutzer zielt mit dem Fenster, gemessen wird der Zeiger.
 *   2. 48 Pixel sind auf einem 4K-Schirm 1,25 % der Breite. Das ist
 *      kein Ziel, das ist eine Nadel.
 *
 * DIE REGEL JETZT: am Rand sein wie bei Mutter, und die Position
 * auf der ANDEREN Achse entscheidet zwischen Haelfte und Viertel.
 *
 *     linker Rand, oberes Viertel der Hoehe   -> Viertel links oben
 *     linker Rand, mittlere Haelfte           -> Mutters linke Haelfte
 *     linker Rand, unteres Viertel            -> Viertel links unten
 *     oberer Rand, linkes Viertel der Breite  -> Viertel links oben
 *     oberer Rand, mittlere Haelfte           -> maximieren
 *
 * Damit ist das Ziel auf 3840x2116 rund 530 Pixel hoch statt 48 -
 * und die Regel arbeitet mit Mutter statt gegen sie: Wo wir nichts
 * sagen, bleibt es bei dem, was GNOME ohnehin tut.
 */

/*
 * Wie nah am Rand "am Rand" ist.
 *
 * Mutter loest sein Einrasten aus, wenn der Zeiger den Bildschirm-
 * rand beruehrt. 48 Pixel Toleranz fangen den Fall ab, dass das
 * Loslassen einen Lidschlag zu frueh kommt.
 */
export const RAND = 48;

/*
 * Welcher Anteil der anderen Achse zur Ecke gehoert.
 *
 * Ein Viertel oben, ein Viertel unten, die Haelfte dazwischen
 * bleibt Mutters. Mehr waere es nicht wert, Mutters Haelfte
 * zusammenzudruecken; weniger waere wieder schwer zu treffen.
 */
export const ANTEIL = 0.25;

/*
 * Liegt dieses Fenster genau auf einer halben Flaeche?
 *
 * Mutter rastet beim Ziehen an den Rand selbst ein: volle Hoehe,
 * halbe Breite, buendig am linken oder rechten Rand. Danach ist das
 * Fenster kein gewoehnliches mehr, sondern "gekachelt".
 *
 * Liefert 'links', 'rechts' oder null.
 *
 * TOLERANZ, WEIL ABGERUNDET WIRD: Bei ungerader Breite ist die
 * Haelfte nicht exakt die Haelfte. Mutter rundet, wir runden - und
 * ein Pixel Unterschied darf die Erkennung nicht kippen.
 */
export function halbeSeite(fenster, flaeche, toleranz = 4) {
    if (!fenster)
        return null;
    const nah = (a, b) => Math.abs(a - b) <= toleranz;
    if (!nah(fenster.height, flaeche.height) || !nah(fenster.y, flaeche.y))
        return null;
    if (!nah(fenster.width, Math.floor(flaeche.width / 2)))
        return null;
    if (nah(fenster.x, flaeche.x))
        return 'links';
    if (nah(fenster.x + fenster.width, flaeche.x + flaeche.width))
        return 'rechts';
    return null;
}

/*
 * In welcher Ecke steht der Zeiger - oder in keiner?
 *
 * Liefert {links, oben} mit Wahrheitswerten, oder null.
 *
 * ZWEI WEGE, UND DER ZWEITE IST DER WICHTIGE.
 *
 * Der erste fragt, ob der Zeiger an einem Rand steht. Das ist die
 * Lehrbuchantwort und deckt den Fall ab, dass jemand das Fenster
 * frei zieht.
 *
 * Der zweite deckt ab, was Stephan am 24.11.2026 tatsaechlich tat -
 * und was die erste Fassung dreimal verpasste. Die Spur:
 *
 *     zeiger=1921,31   fenster=0,0 1920x2116
 *
 * Mutter hatte das Fenster bereits zur linken HAELFTE gemacht. Der
 * Zeiger stand bei 1921, weil er die Titelleiste in der Mitte
 * gepackt hatte - also nirgends an einem Rand. Nach der ersten
 * Regel: keine Ecke. Gewollt war aber genau das obere Viertel.
 *
 * Das ist die Windows-Geste: erst an den Rand, und wer dabei oben
 * ist, bekommt oben. Liegt das Fenster also schon auf einer
 * Haelfte, entscheidet nur noch die HOEHE des Zeigers - die Seite
 * steht ja bereits fest.
 */
export function welcheEcke(x, y, flaeche, rand = RAND, anteil = ANTEIL,
                           fenster = null) {
    const seite = halbeSeite(fenster, flaeche);
    if (seite !== null) {
        const band = Math.floor(flaeche.height * anteil);
        if (y <= flaeche.y + band)
            return {links: seite === 'links', oben: true};
        if (y >= flaeche.y + flaeche.height - band)
            return {links: seite === 'links', oben: false};
        return null;
    }

    return _amRand(x, y, flaeche, rand, anteil);
}

function _amRand(x, y, flaeche, rand, anteil) {
    const amLinken = x <= flaeche.x + rand;
    const amRechten = x >= flaeche.x + flaeche.width - rand;
    const amOberen = y <= flaeche.y + rand;
    const amUnteren = y >= flaeche.y + flaeche.height - rand;

    const band = Math.floor(flaeche.height * anteil);
    const spalte = Math.floor(flaeche.width * anteil);
    const imOberenBand = y <= flaeche.y + band;
    const imUnterenBand = y >= flaeche.y + flaeche.height - band;
    const inLinkerSpalte = x <= flaeche.x + spalte;
    const inRechterSpalte = x >= flaeche.x + flaeche.width - spalte;

    /* Senkrechter Rand: Das Band entscheidet. */
    if (amLinken || amRechten) {
        if (imOberenBand)
            return {links: amLinken, oben: true};
        if (imUnterenBand)
            return {links: amLinken, oben: false};
        return null;
    }

    /* Waagerechter Rand: Die Spalte entscheidet. */
    if (amOberen || amUnteren) {
        if (inLinkerSpalte)
            return {links: true, oben: amOberen};
        if (inRechterSpalte)
            return {links: false, oben: amOberen};
        return null;
    }

    return null;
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
