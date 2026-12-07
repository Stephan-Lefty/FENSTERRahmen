/*
 * FENSTERRahmen: welcher Eintrag ins Startmenue gehoert
 *
 * Kein gi-Import, kein Zustand - dieselbe Trennung wie bei
 * eckenrechnung.js und schreibtischrechnung.js. Hier steht die eine
 * Regel, die man sonst nur am laufenden Menue sieht, und die
 * stillschweigend falsch sein kann: Wer darf trotz NoDisplay hinein?
 */

/*
 * WARUM NoDisplay NICHT MEHR ALLES AUSSCHLIESST
 *
 * Bis zum 07.12.2026 galt hier eine einfache Regel: NoDisplay=true
 * heisst "ich bin ein Helfer, kein Eintrag im Menue" - und wer das
 * uebergeht, bekommt ein Menue voller Dinge wie
 * "GNOME-Einstellungen: Netzwerk" neben den echten Programmen.
 *
 * Die Regel war richtig und hat trotzdem etwas Wichtiges mit
 * ausgesperrt. Stephan am 07.12.2026, nachdem er im Menue nach
 * "benutzer" gesucht und "Nichts gefunden" bekommen hatte:
 *
 *   "Wir muessen die Einstellmoeglichkeiten von GNOME natuerlich
 *    auch unter FENSTERRahmen zur Verfuegung stellen. Sonst muss
 *    man ja immer zu GNOME wechseln."
 *
 * GNOMEs Systemeinstellungen bestehen aus 27 Seiten, und jede hat
 * eine eigene .desktop-Datei mit deutschem Namen und deutschen
 * Stichwoertern - gnome-users-panel.desktop heisst "Benutzer" und
 * kennt "Anmeldung", "Passwort", "Kindersicherung". Alle 27 tragen
 * NoDisplay=true, weil GNOME sie ueber seinen eigenen Suchanbieter
 * in der Uebersicht zeigt. Diese Uebersicht blendet FENSTERRahmen
 * aber aus - und damit war der Weg dorthin zu.
 *
 * DIE AUFLOESUNG IST NICHT, NoDisplay ZU IGNORIEREN, sondern genau
 * eine Kategorie zuzulassen: X-GNOME-Settings-Panel. Die tragen nur
 * die Einstellungsseiten, und sie landen damit ausschliesslich in
 * der Gruppe "Einstellungen" - also dort, wo ein Umsteiger die
 * Systemsteuerung sucht, und nicht zwischen den Programmen.
 *
 * Und es ist automatisch: Was GNOME in einer kuenftigen Fassung an
 * Seiten hinzufuegt, steht am naechsten Tag im Menue, ohne dass
 * hier eine Liste gepflegt werden muesste. Eine Liste von Hand
 * waere genau die Art Pflegefall, die beim naechsten Upgrade
 * unbemerkt veraltet.
 */
export const PANELKATEGORIE = 'X-GNOME-Settings-Panel';

/*
 * Die Kategorien einer .desktop-Datei als Liste.
 *
 * "Categories=" endet laut Standard auf einem Semikolon, also
 * erzeugt das Zerlegen einen leeren letzten Eintrag. Der wird
 * weggeworfen - sonst zaehlte eine Datei ohne Kategorien als eine
 * mit einer leeren.
 */
export function kategorienVon(text) {
    return (text ?? '').split(';').filter(k => k !== '');
}

/*
 * Ist das eine Seite der GNOME-Systemeinstellungen?
 */
export function istEinstellungsseite(text) {
    return kategorienVon(text).includes(PANELKATEGORIE);
}

/*
 * Darf dieser Eintrag ins Menue?
 *
 * `sichtbar` ist das Ergebnis von should_show() - es deckt
 * NoDisplay, Hidden und OnlyShowIn ab und wird deshalb nicht
 * nachgebaut, sondern uebergeben.
 */
export function darfInsMenue(text, sichtbar) {
    return Boolean(sichtbar) || istEinstellungsseite(text);
}

/*
 * In welche Gruppe gehoert der Eintrag?
 *
 * `schluessel` ist die Reihenfolge der Gruppen, wie sie im Menue
 * stehen - die erste passende gewinnt. Liefert null fuer "in keine",
 * dann faellt der Eintrag unter "Weitere".
 *
 * EINSTELLUNGSSEITEN GEHEN IMMER NACH "Settings", auch wenn ihre
 * Kategorien etwas anderes zuerst nennen. Sonst haengt es von der
 * Reihenfolge der Gruppenliste ab, ob "Bildschirme" unter System
 * oder unter Einstellungen landet - und das waere eine Zuordnung,
 * die sich beim naechsten Umsortieren der Liste still aendert.
 */
export function gruppeFuer(text, schluessel) {
    if (istEinstellungsseite(text))
        return schluessel.includes('Settings') ? 'Settings' : null;

    const kategorien = kategorienVon(text);
    for (const s of schluessel) {
        if (kategorien.includes(s))
            return s;
    }
    return null;
}
