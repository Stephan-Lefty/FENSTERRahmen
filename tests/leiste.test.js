#!/usr/bin/env gjs -m
/*
 * Tests für das Umsortieren der Leiste.
 *
 * Geprüft wird leistenrechnung.js – ohne `gi://`-Import und damit
 * ohne laufende Shell. Das ist hier wichtiger als es klingt: Ein um
 * eins verschobenes Ziel fällt beim Ziehen kaum auf. Das Symbol
 * landet neben der Stelle, an die man wollte, man schiebt noch
 * einmal, und erst beim dritten Mal merkt man, dass es System hat.
 *
 * Aufruf:
 *
 *     gjs -m tests/leiste.test.js
 */

import {umsortieren, zielindex, zielOhneSichSelbst, gleich} from
    '../erweiterung/fensterleiste@fensterrahmen.stephanlefty.de/leistenrechnung.js';

let gelaufen = 0;
let gescheitert = 0;

function pruefe(was, bedingung) {
    gelaufen++;
    if (bedingung)
        print(`  ok    ${was}`);
    else {
        print(`  FEHLT ${was}`);
        gescheitert++;
    }
}

/* Stephans angeheftete Programme, gekürzt. */
const LISTE = ['firefox.desktop', 'thunderbird.desktop',
               'org.gnome.Nautilus.desktop', 'org.gimp.GIMP.desktop'];

print('Umsortieren');

pruefe('das erste ans Ende',
    umsortieren(LISTE, 0, 4).join() ===
    'thunderbird.desktop,org.gnome.Nautilus.desktop,org.gimp.GIMP.desktop,firefox.desktop');

pruefe('das letzte nach vorn',
    umsortieren(LISTE, 3, 0).join() ===
    'org.gimp.GIMP.desktop,firefox.desktop,thunderbird.desktop,org.gnome.Nautilus.desktop');

pruefe('eines um einen Platz nach rechts',
    umsortieren(LISTE, 1, 2).join() ===
    'firefox.desktop,org.gnome.Nautilus.desktop,thunderbird.desktop,org.gimp.GIMP.desktop');

pruefe('auf denselben Platz ändert nichts',
    umsortieren(LISTE, 2, 2).join() === LISTE.join());

/* DIE EINGABE BLEIBT UNBERÜHRT. Sonst änderte sich die Liste, aus
 * der GNOME gerade liest, mitten im Ziehen. */
umsortieren(LISTE, 0, 3);
pruefe('die übergebene Liste wird nicht verändert',
    LISTE[0] === 'firefox.desktop' && LISTE.length === 4);

pruefe('ein Ziel jenseits des Endes hängt hinten an',
    umsortieren(LISTE, 0, 99)[3] === 'firefox.desktop');
pruefe('ein ungültiger Start lässt die Liste in Ruhe',
    umsortieren(LISTE, 9, 0).join() === LISTE.join());
pruefe('eine leere Liste bleibt leer', umsortieren([], 0, 1).length === 0);

print('');
print('Wohin das Symbol gehört');

/* Vier Knöpfe, je 48 Pixel breit, ab x=100: Mitten bei 124, 172,
 * 220, 268. */
const MITTEN = [124, 172, 220, 268];

pruefe('links vom ersten: ganz nach vorn', zielindex(100, MITTEN) === 0);
pruefe('knapp vor der ersten Mitte: noch davor', zielindex(123, MITTEN) === 0);
pruefe('auf der Mitte: dahinter', zielindex(124, MITTEN) === 1);
pruefe('zwischen zweitem und drittem', zielindex(200, MITTEN) === 2);
pruefe('rechts vom letzten: ans Ende', zielindex(400, MITTEN) === 4);
pruefe('ohne Knöpfe immer Platz null', zielindex(50, []) === 0);

print('');
print('Die Lücke, die man selbst noch einnimmt');

/* DER FEHLER, DER OHNE DIESE KORREKTUR ENTSTEHT: Wer von Platz 1
 * auf Platz 3 zieht, zeigt auf eine Lücke, die das Symbol selbst
 * noch mit einnimmt – es landete auf Platz 2, also immer eins zu
 * früh, und zwar nur beim Ziehen nach hinten. */
pruefe('nach hinten gezogen: eins abziehen',
    zielOhneSichSelbst(3, 1) === 2);
pruefe('nach vorn gezogen: unverändert',
    zielOhneSichSelbst(1, 3) === 1);
pruefe('auf dieselbe Stelle: unverändert',
    zielOhneSichSelbst(2, 2) === 2);

print('');
print('Hat sich etwas geändert?');

/* Ein Klick, der versehentlich als winziges Ziehen ankommt, darf
 * die Einstellung nicht neu schreiben – sonst zeichnet die Leiste
 * neu und das Symbol zuckt unter dem Finger. */
pruefe('gleiche Listen sind gleich', gleich(LISTE, [...LISTE]) === true);
pruefe('andere Reihenfolge ist nicht gleich',
    gleich(LISTE, umsortieren(LISTE, 0, 2)) === false);
pruefe('andere Länge ist nicht gleich',
    gleich(LISTE, LISTE.slice(1)) === false);

print('');
print(`${gelaufen - gescheitert} von ${gelaufen} in Ordnung`);
if (gescheitert > 0)
    imports.system.exit(1);
