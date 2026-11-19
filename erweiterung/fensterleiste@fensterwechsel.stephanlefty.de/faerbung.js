/*
 * FENSTERWechsel: Programmsymbole einfärben
 *
 * Gefragt von Stephan am 19.11.2026: "Grundsätzlich sind ja die
 * Icons immer in unterschiedlichen Farben. Gibt es technisch die
 * Möglichkeit, dass man z.B. alle Icons in Grau oder Blau oder einer
 * Wunschfarbe darstellt?"
 *
 * Ja - und zwar ohne ein einziges Bild anzufassen. Clutter bringt
 * dafuer Effekte mit, die beim Zeichnen wirken:
 *
 *   DesaturateEffect   nimmt die Farbe heraus, Graustufen bleiben
 *   ColorizeEffect     faerbt nach Helligkeit in einen Ton ein
 *
 * Beide sind seit Jahren Teil von Clutter und in der Fassung der
 * Debian-VM vorhanden (Clutter-16, nachgesehen in der Typelib).
 *
 * WIE WEIT ES REICHT - UND WIE WEIT NICHT
 *
 * Ein Effekt haengt an einem Actor. Er wirkt dort, wo WIR zeichnen:
 * in der Leiste und im Startmenue. Nicht im Dateimanager, nicht in
 * den Einstellungen, nicht auf den Schreibtischsymbolen - die malt
 * Desktop Icons NG in einem eigenen Prozess mit eigenem Fenster.
 *
 * Das ist keine Nachlaessigkeit, sondern die Grenze der Bauart. Wer
 * einfarbige Symbole im ganzen System will, braucht einen
 * monochromen Symbolsatz und stellt ihn ueber
 * org.gnome.desktop.interface icon-theme ein - eine Einstellung, die
 * ein Upgrade ueberlebt, genau wie alles andere hier.
 *
 * WARUM EIN EFFEKT UND KEIN UMGEZEICHNETES BILD
 *
 * Man koennte die Symbole beim Laden einfaerben und das Ergebnis
 * behalten. Das waere schneller zu zeichnen und an jeder anderen
 * Stelle schlechter: Ein Zwischenspeicher muesste geleert werden,
 * wenn ein Programm sein Symbol wechselt, wenn der Symbolsatz
 * wechselt, wenn die Aufloesung wechselt. Ein Effekt kennt diese
 * Fragen nicht - er wirkt auf das, was gerade gezeichnet wird.
 */

import Clutter from 'gi://Clutter';
import Cogl from 'gi://Cogl';

/*
 * Den eingestellten Stil auf ein Symbol legen.
 *
 * Vorhandene Effekte werden vorher entfernt: Die Funktion wird auch
 * beim Umstellen aufgerufen, und zwei Faerbungen uebereinander
 * ergaeben einen Farbton, den niemand gewaehlt hat.
 */
export function faerbe(symbol, stil, farbe) {
    if (!symbol)
        return;

    for (const name of ['fw-grau', 'fw-farbe'])
        symbol.remove_effect_by_name(name);

    if (stil === 'grau') {
        /* factor 1.0 = ganz entsaettigt. Zwischenwerte gingen auch,
         * aber "halb bunt" ist kein Zustand, den jemand gezielt
         * einstellt. */
        symbol.add_effect_with_name(
            'fw-grau', new Clutter.DesaturateEffect({factor: 1.0}));
        return;
    }

    if (stil === 'farbe') {
        const ton = leseFarbe(farbe);
        if (ton) {
            symbol.add_effect_with_name(
                'fw-farbe', new Clutter.ColorizeEffect({tint: ton}));
        }
    }
}

/*
 * "#rrggbb" in eine Farbe.
 *
 * COGL.COLOR, NICHT CLUTTER.COLOR.
 *
 * In GNOME 48 (Mutter 16) gibt es Clutter.Color nicht mehr - in der
 * Typelib stehen nur noch clutter_color_state_*, und das sind
 * Farbraeume, nicht Farben. Die Farbe selbst ist nach Cogl gewandert.
 *
 * Der erste Versuch stand hier mit Clutter.Color und einem try/catch
 * darum. Ergebnis: Die Symbole blieben bunt, und zwar lautlos - das
 * catch hat die Ausnahme verschluckt, und im Journal stand nichts.
 * Also genau der Fehlertyp, vor dem die halbe Datei warnt, selbst
 * eingebaut (19.11.2026).
 *
 * Deshalb steht hier jetzt kein catch mehr. Ein ungueltiger Farbtext
 * ergibt "kein Effekt" ueber den Rueckgabewert, und alles andere
 * soll auffallen.
 *
 * from_string() liefert ein Paar aus Erfolg und Farbe. Der Erfolg
 * wird geprueft: Ein ungueltiger Text ergaebe sonst eine Farbe aus
 * uninitialisiertem Speicher - einen zufaelligen Ton, der aussieht
 * wie eine Entscheidung.
 */
function leseFarbe(text) {
    if (!text)
        return null;
    const [gelungen, farbe] = Cogl.Color.from_string(text);
    return gelungen ? farbe : null;
}
