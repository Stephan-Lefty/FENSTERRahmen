#!/usr/bin/env gjs -m
/*
 * Tests für die Rechnung hinter dem Ecken-Snap.
 *
 * Der erste JavaScript-Test in diesem Repository. Bis zum
 * 24.11.2026 war die Erweiterung mit rund 3.800 Zeilen GJS
 * vollständig ungeprüft – jeder Fehler darin fiel erst in einer VM
 * auf, und Tastenkürzel und Mausgesten nicht einmal dort.
 *
 * Geprüft wird nur eckenrechnung.js. Das ist Absicht und keine
 * Bescheidenheit: Diese Datei bindet kein `gi://` ein und braucht
 * deshalb keine laufende Shell. Alles andere in der Erweiterung
 * schon – ein Test dafür müsste GNOME starten und wäre auf einem
 * Läufer ohne Desktop nicht ausführbar.
 *
 * Aufruf:
 *
 *     gjs -m tests/ecken.test.js
 */

import {welcheEcke, viertel, ECKE} from
    '../erweiterung/fensterleiste@fensterrahmen.stephanlefty.de/eckenrechnung.js';

let gelaufen = 0;
let gescheitert = 0;

function pruefe(was, bedingung) {
    gelaufen++;
    if (bedingung) {
        print(`  ok    ${was}`);
    } else {
        print(`  FEHLT ${was}`);
        gescheitert++;
    }
}

function gleich(was, ist, soll) {
    pruefe(`${was}: ${JSON.stringify(ist)}`,
        JSON.stringify(ist) === JSON.stringify(soll));
}

/* Ein Arbeitsbereich, der NICHT bei 0,0 beginnt und eine ungerade
 * Größe hat. Beides mit Absicht: Ein Fehler im Verrechnen des
 * Ursprungs fällt bei 0,0 nicht auf, und bei gerader Größe bliebe
 * das Abrunden unbemerkt. */
const FLAECHE = {x: 100, y: 50, width: 1921, height: 1081};

print('Ecken erkennen');

pruefe('links oben',
    JSON.stringify(welcheEcke(110, 60, FLAECHE)) ===
    JSON.stringify({links: true, oben: true}));
pruefe('rechts oben',
    JSON.stringify(welcheEcke(2010, 60, FLAECHE)) ===
    JSON.stringify({links: false, oben: true}));
pruefe('links unten',
    JSON.stringify(welcheEcke(110, 1120, FLAECHE)) ===
    JSON.stringify({links: true, oben: false}));
pruefe('rechts unten',
    JSON.stringify(welcheEcke(2010, 1120, FLAECHE)) ===
    JSON.stringify({links: false, oben: false}));

/* DAS IST DER WICHTIGSTE FALL. Am linken Rand in halber Höhe ist
 * keine Ecke, sondern Mutters Hälfte. Wer das nicht trennt, nimmt
 * Mutter das Rand-Snap weg. */
pruefe('linker Rand, halbe Höhe: keine Ecke',
    welcheEcke(110, 590, FLAECHE) === null);
pruefe('oberer Rand, halbe Breite: keine Ecke',
    welcheEcke(1060, 60, FLAECHE) === null);
pruefe('Bildschirmmitte: keine Ecke',
    welcheEcke(1060, 590, FLAECHE) === null);

/* Genau auf der Grenze zählt noch als Ecke - <= und >=, nicht < und >. */
pruefe('genau auf der Grenze links oben',
    welcheEcke(100 + ECKE, 50 + ECKE, FLAECHE) !== null);
pruefe('einen Pixel daneben nicht mehr',
    welcheEcke(100 + ECKE + 1, 50 + ECKE + 1, FLAECHE) === null);

/* Außerhalb der Fläche - kann vorkommen, wenn der Zeiger beim
 * Loslassen schon auf dem Nachbarschirm steht. */
pruefe('links von der Fläche zählt als links',
    welcheEcke(0, 0, FLAECHE) !== null);

print('');
print('Viertel berechnen');

gleich('links oben', viertel(FLAECHE, {links: true, oben: true}),
    {x: 100, y: 50, width: 960, height: 540});
gleich('rechts oben', viertel(FLAECHE, {links: false, oben: true}),
    {x: 1061, y: 50, width: 960, height: 540});
gleich('links unten', viertel(FLAECHE, {links: true, oben: false}),
    {x: 100, y: 591, width: 960, height: 540});
gleich('rechts unten', viertel(FLAECHE, {links: false, oben: false}),
    {x: 1061, y: 591, width: 960, height: 540});

/* KEIN VIERTEL DARF ÜBER DEN RAND RAGEN. Bei ungerader Breite wäre
 * das der nächstliegende Fehler: zweimal aufgerundet, und das rechte
 * Fenster steht einen Pixel zu weit draußen. */
for (const ecke of [{links: true, oben: true}, {links: false, oben: true},
                    {links: true, oben: false}, {links: false, oben: false}]) {
    const v = viertel(FLAECHE, ecke);
    pruefe(`bleibt im Arbeitsbereich ${JSON.stringify(ecke)}`,
        v.x >= FLAECHE.x &&
        v.y >= FLAECHE.y &&
        v.x + v.width <= FLAECHE.x + FLAECHE.width &&
        v.y + v.height <= FLAECHE.y + FLAECHE.height);
}

/* Die beiden Hälften dürfen sich nicht überlappen - sonst läge ein
 * Fenster über dem anderen, und zwar um genau einen Pixel. */
const linksOben = viertel(FLAECHE, {links: true, oben: true});
const rechtsOben = viertel(FLAECHE, {links: false, oben: true});
pruefe('linkes und rechtes Viertel überlappen nicht',
    linksOben.x + linksOben.width <= rechtsOben.x);

print('');
print(`${gelaufen - gescheitert} von ${gelaufen} in Ordnung`);
if (gescheitert > 0)
    imports.system.exit(1);
