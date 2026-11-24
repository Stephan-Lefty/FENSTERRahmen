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

import {welcheEcke, viertel, halbeSeite} from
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

/* Der Arbeitsbereich aus der Arch-VM, 24.11.2026: 3840x2116, bei
 * 0,0 beginnend. Genau der, auf dem die erste Fassung durchfiel -
 * deshalb nicht erfunden, sondern abgeschrieben.
 *
 * Band und Spalte sind damit 529 bzw. 960 Pixel. */
const FLAECHE = {x: 0, y: 0, width: 3840, height: 2116};

/* Und ein zweiter, der NICHT bei 0,0 beginnt und ungerade ist: Ein
 * Fehler im Verrechnen des Ursprungs faellt bei 0,0 nicht auf. */
const VERSETZT = {x: 100, y: 50, width: 1921, height: 1081};

print('Ecken erkennen - senkrechter Rand entscheidet ueber das Band');

pruefe('linker Rand, ganz oben',
    JSON.stringify(welcheEcke(0, 0, FLAECHE)) ===
    JSON.stringify({links: true, oben: true}));
pruefe('linker Rand, im oberen Band (400)',
    JSON.stringify(welcheEcke(10, 400, FLAECHE)) ===
    JSON.stringify({links: true, oben: true}));
pruefe('rechter Rand, im unteren Band',
    JSON.stringify(welcheEcke(3839, 2000, FLAECHE)) ===
    JSON.stringify({links: false, oben: false}));

/* DER WICHTIGSTE FALL: Mitten am Rand bleibt es Mutters Haelfte. */
pruefe('linker Rand, halbe Hoehe: keine Ecke',
    welcheEcke(0, 1058, FLAECHE) === null);
pruefe('rechter Rand, halbe Hoehe: keine Ecke',
    welcheEcke(3839, 1058, FLAECHE) === null);

print('');
print('Ecken erkennen - waagerechter Rand entscheidet ueber die Spalte');

/* GENAU DER FALL, DER AM 24.11.2026 DURCHFIEL.
 * zeiger=2621,0 bei flaeche=0,0,3840,2116: oberer Rand, aber in der
 * mittleren Haelfte der Breite. Das MUSS maximieren bleiben. */
pruefe('oberer Rand bei x=2621: keine Ecke (der gemeldete Fall)',
    welcheEcke(2621, 0, FLAECHE) === null);

pruefe('oberer Rand, linke Spalte',
    JSON.stringify(welcheEcke(500, 0, FLAECHE)) ===
    JSON.stringify({links: true, oben: true}));
pruefe('oberer Rand, rechte Spalte',
    JSON.stringify(welcheEcke(3400, 0, FLAECHE)) ===
    JSON.stringify({links: false, oben: true}));
pruefe('unterer Rand, linke Spalte',
    JSON.stringify(welcheEcke(500, 2115, FLAECHE)) ===
    JSON.stringify({links: true, oben: false}));

print('');
print('Ecken erkennen - weder noch');

pruefe('Bildschirmmitte: keine Ecke',
    welcheEcke(1920, 1058, FLAECHE) === null);
pruefe('weit oben, aber nicht am Rand: keine Ecke',
    welcheEcke(500, 300, FLAECHE) === null);

print('');
print('Ecken erkennen - versetzter Arbeitsbereich');

pruefe('linker Rand des versetzten Bereichs',
    JSON.stringify(welcheEcke(100, 50, VERSETZT)) ===
    JSON.stringify({links: true, oben: true}));
pruefe('links von x=100 zaehlt noch als linker Rand',
    welcheEcke(60, 60, VERSETZT) !== null);
pruefe('Mitte des versetzten Bereichs: keine Ecke',
    welcheEcke(1060, 590, VERSETZT) === null);

print('');
print('Schon halbiert - dann entscheidet nur die Hoehe');

/* GENAU DIE SPUR VOM 24.11.2026, DIE DREIMAL DURCHFIEL:
 *
 *     zeiger=1921,31   fenster=0,0 1920x2116
 *
 * Mutter hatte links halbiert, der Zeiger stand in der Mitte der
 * Titelleiste. Nach der alten Regel: keine Ecke. Gewollt: oben links. */
const LINKE_HAELFTE = {x: 0, y: 0, width: 1920, height: 2116};
const RECHTE_HAELFTE = {x: 1920, y: 0, width: 1920, height: 2116};

pruefe('halbeSeite erkennt links', halbeSeite(LINKE_HAELFTE, FLAECHE) === 'links');
pruefe('halbeSeite erkennt rechts', halbeSeite(RECHTE_HAELFTE, FLAECHE) === 'rechts');
pruefe('ein gewoehnliches Fenster ist keine Haelfte',
    halbeSeite({x: 380, y: 621, width: 890, height: 550}, FLAECHE) === null);
pruefe('ohne Fenster kein Treffer', halbeSeite(null, FLAECHE) === null);

pruefe('linke Haelfte + Zeiger oben = Viertel links oben (der gemeldete Fall)',
    JSON.stringify(welcheEcke(1921, 31, FLAECHE, undefined, undefined,
        LINKE_HAELFTE)) === JSON.stringify({links: true, oben: true}));
pruefe('linke Haelfte + Zeiger unten = Viertel links unten',
    JSON.stringify(welcheEcke(1921, 2000, FLAECHE, undefined, undefined,
        LINKE_HAELFTE)) === JSON.stringify({links: true, oben: false}));
pruefe('rechte Haelfte + Zeiger oben = Viertel rechts oben',
    JSON.stringify(welcheEcke(2000, 31, FLAECHE, undefined, undefined,
        RECHTE_HAELFTE)) === JSON.stringify({links: false, oben: true}));

/* UND DIE GEGENPROBE: In der Mitte der Hoehe bleibt es die Haelfte.
 * Sonst koennte man eine Haelfte nie mehr nur verschieben. */
pruefe('linke Haelfte + Zeiger mittig = bleibt Haelfte',
    welcheEcke(1921, 1058, FLAECHE, undefined, undefined, LINKE_HAELFTE) === null);

print('');
print('Viertel berechnen');

gleich('links oben', viertel(VERSETZT, {links: true, oben: true}),
    {x: 100, y: 50, width: 960, height: 540});
gleich('rechts oben', viertel(VERSETZT, {links: false, oben: true}),
    {x: 1061, y: 50, width: 960, height: 540});
gleich('links unten', viertel(VERSETZT, {links: true, oben: false}),
    {x: 100, y: 591, width: 960, height: 540});
gleich('rechts unten', viertel(VERSETZT, {links: false, oben: false}),
    {x: 1061, y: 591, width: 960, height: 540});

/* KEIN VIERTEL DARF ÜBER DEN RAND RAGEN. Bei ungerader Breite wäre
 * das der nächstliegende Fehler: zweimal aufgerundet, und das rechte
 * Fenster steht einen Pixel zu weit draußen. */
for (const ecke of [{links: true, oben: true}, {links: false, oben: true},
                    {links: true, oben: false}, {links: false, oben: false}]) {
    const v = viertel(VERSETZT, ecke);
    pruefe(`bleibt im Arbeitsbereich ${JSON.stringify(ecke)}`,
        v.x >= VERSETZT.x &&
        v.y >= VERSETZT.y &&
        v.x + v.width <= VERSETZT.x + VERSETZT.width &&
        v.y + v.height <= VERSETZT.y + VERSETZT.height);
}

/* Die beiden Hälften dürfen sich nicht überlappen - sonst läge ein
 * Fenster über dem anderen, und zwar um genau einen Pixel. */
const linksOben = viertel(VERSETZT, {links: true, oben: true});
const rechtsOben = viertel(VERSETZT, {links: false, oben: true});
pruefe('linkes und rechtes Viertel überlappen nicht',
    linksOben.x + linksOben.width <= rechtsOben.x);

print('');
print(`${gelaufen - gescheitert} von ${gelaufen} in Ordnung`);
if (gescheitert > 0)
    imports.system.exit(1);
