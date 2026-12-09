#!/usr/bin/env gjs -m
/*
 * Tests für die Rechnung hinter den Schreibtischsymbolen.
 *
 * Geprüft wird nur schreibtischrechnung.js – die Datei ohne
 * `gi://`-Importe. Das Zeichnen und Anklicken braucht eine laufende
 * Shell und fällt in der VM auf; die Anordnung und die Einordnung
 * der Einträge fallen dort gerade *nicht* auf, weil ein falsch
 * sortierter Schreibtisch immer noch wie ein Schreibtisch aussieht.
 *
 * Aufruf:
 *
 *     gjs -m tests/schreibtisch.test.js
 */

import {zelleFuer, zeilen, platz, artVon, zeigbar, sortiert,
        istDoppelklick, DOPPELKLICK_MS, DOPPELKLICK_PIXEL,
        menueFuer, menueLeer, naechsterOrdnername, nameGueltig} from
    '../erweiterung/fensterleiste@fensterrahmen.stephanlefty.de/schreibtischrechnung.js';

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

function gleich(was, ist, soll) {
    pruefe(`${was}: ${JSON.stringify(ist)}`,
        JSON.stringify(ist) === JSON.stringify(soll));
}

/* Der Arbeitsbereich aus der Arch-VM, abgeschrieben statt erfunden. */
const FLAECHE = {x: 0, y: 0, width: 3840, height: 2116};

print('Zellengröße folgt der Symbolgröße');

pruefe('kleine Symbole bekommen trotzdem Platz für zwei Zeilen Text',
    zelleFuer(16).hoehe >= 84);
pruefe('große Symbole machen die Zelle größer',
    zelleFuer(64).hoehe > zelleFuer(22).hoehe);
pruefe('die Zelle ist höher als das Symbol - Beschriftung braucht Platz',
    zelleFuer(48).hoehe > 48);

print('');
print('Anordnung - spaltenweise, wie bei Windows');

const ZELLE = zelleFuer(22);

gleich('das erste Symbol sitzt links oben', platz(0, FLAECHE, ZELLE),
    {x: 0, y: 0});

const proSpalte = zeilen(FLAECHE, ZELLE);
pruefe(`auf 2116 Pixel Höhe passen ${proSpalte} Zeilen`, proSpalte >= 10);

/* DER ENTSCHEIDENDE TEST: Das zweite Symbol steht UNTER dem ersten,
 * nicht daneben. Zeilenweise gefüllt stünde nach zwölf Einträgen
 * eine Reihe quer über den Bildschirm. */
pruefe('das zweite Symbol steht unter dem ersten',
    platz(1, FLAECHE, ZELLE).x === platz(0, FLAECHE, ZELLE).x &&
    platz(1, FLAECHE, ZELLE).y > platz(0, FLAECHE, ZELLE).y);

pruefe('nach einer vollen Spalte geht es rechts weiter',
    platz(proSpalte, FLAECHE, ZELLE).x > platz(0, FLAECHE, ZELLE).x &&
    platz(proSpalte, FLAECHE, ZELLE).y === FLAECHE.y);

/* Ein versetzter Arbeitsbereich - die Leiste sitzt ja unten, und
 * bei einer Leiste oben beginnt die Fläche nicht bei y=0. */
const VERSETZT = {x: 0, y: 44, width: 3840, height: 2072};
pruefe('der Ursprung wird mitgerechnet',
    platz(0, VERSETZT, ZELLE).y === 44);

/* Eine absurd flache Fläche darf nicht durch null teilen. */
pruefe('eine flache Fläche ergibt mindestens eine Zeile',
    zeilen({x: 0, y: 0, width: 800, height: 10}, ZELLE) === 1);

print('');
print('Einordnung der Einträge');

pruefe('ein Ordner ist ein Ordner', artVon('Gaming', true) === 'ordner');
pruefe('eine .desktop-Datei ist ein Starter',
    artVon('guideos-vm.desktop', false) === 'starter');
pruefe('Großschreibung zählt nicht',
    artVon('Starter.DESKTOP', false) === 'starter');
pruefe('alles andere ist eine Datei',
    artVon('MAIL EML → PDF', false) === 'datei');

/* WARUM DAS WICHTIG IST: Ein Doppelklick auf eine .desktop-Datei,
 * die als Datei behandelt wird, öffnet einen Texteditor mit dem
 * Starter darin - statt das Programm zu starten. */
pruefe('ein Ordner namens x.desktop bleibt ein Ordner',
    artVon('x.desktop', true) === 'ordner');

print('');
print('Was nicht auf den Schreibtisch gehört');

pruefe('versteckte Dateien nicht', zeigbar('.bashrc') === false);
pruefe('.directory schon gar nicht', zeigbar('.directory') === false);
pruefe('gewöhnliche Namen schon', zeigbar('Gaming') === true);

print('');
print('Reihenfolge');

/* Stephans echter Schreibtisch vom 25.11.2026, gekürzt. */
const EINTRAEGE = [
    {anzeige: 'Thunderbird-Hauptprofil', art: 'starter'},
    {anzeige: 'offen.digital', art: 'ordner'},
    {anzeige: 'arch-gnome-vm', art: 'starter'},
    {anzeige: 'Gaming', art: 'ordner'},
    {anzeige: 'Ärger', art: 'datei'},
    {anzeige: 'Zettel', art: 'datei'},
];
const reihe = sortiert(EINTRAEGE).map(e => e.anzeige);

pruefe('Ordner stehen vorn',
    reihe.indexOf('Gaming') < reihe.indexOf('arch-gnome-vm') &&
    reihe.indexOf('offen.digital') < reihe.indexOf('arch-gnome-vm'));
gleich('Ordner alphabetisch', reihe.slice(0, 2), ['Gaming', 'offen.digital']);

/* MIT UMLAUTEN. Ein schlichtes "<" setzt "Ärger" hinter "Zettel",
 * weil Ä einen höheren Codepunkt hat als Z. Auf einem deutschen
 * Schreibtisch fällt das sofort auf. */
pruefe('Ärger steht vor Zettel, nicht dahinter',
    reihe.indexOf('Ärger') < reihe.indexOf('Zettel'));

pruefe('sortiert verändert die Eingabe nicht',
    EINTRAEGE[0].anzeige === 'Thunderbird-Hauptprofil');

print('');
print('Doppelklick ohne Clutters Hilfe');

/* WARUM DAS HIER STEHT UND NICHT IM SHELL-CODE.
 *
 * Bis zum 07.12.2026 fragte die Erweiterung ereignis.get_click_count().
 * Unter GNOME 51 gibt es das nicht mehr – der Doppelklick warf jedes
 * Mal eine Ausnahme ins Journal, und auf dem Bildschirm passierte
 * nichts. Gemeldet hat es Stephan, nicht ein Test: Gezeichnet wurde
 * ja richtig, und mehr hatte ich geprüft.
 *
 * Die Ersatzrechnung steht deshalb hier, wo sie ohne Shell läuft. */

const ERSTER = {zeit: 10_000, x: 500, y: 300};

pruefe('ohne vorigen Klick kein Doppelklick',
    istDoppelklick(null, ERSTER) === false);

pruefe('zwei Klicks kurz hintereinander am selben Fleck',
    istDoppelklick(ERSTER, {zeit: 10_150, x: 502, y: 301}) === true);

pruefe('genau an der Zeitgrenze zählt noch',
    istDoppelklick(ERSTER, {zeit: 10_000 + DOPPELKLICK_MS, x: 500, y: 300}) === true);

pruefe('eine Millisekunde zu spät zählt nicht mehr',
    istDoppelklick(ERSTER, {zeit: 10_001 + DOPPELKLICK_MS, x: 500, y: 300}) === false);

/* DER FALL, DER OHNE ORTSPRÜFUNG DAS FALSCHE ÖFFNET: zwei schnelle
 * Klicks auf ZWEI Symbole. Ohne diese Schranke gälte das als
 * Doppelklick, und es ginge der zweite Eintrag auf. */
pruefe('zwei schnelle Klicks auf verschiedene Symbole zählen nicht',
    istDoppelklick(ERSTER, {zeit: 10_100, x: 620, y: 300}) === false);

pruefe('genau am Rand der erlaubten Entfernung zählt noch',
    istDoppelklick(ERSTER, {zeit: 10_100, x: 500 + DOPPELKLICK_PIXEL, y: 300}) === true);

pruefe('ein Pixel weiter nicht mehr',
    istDoppelklick(ERSTER, {zeit: 10_100, x: 501 + DOPPELKLICK_PIXEL, y: 300}) === false);

/* ÜBERLAUF DER UHR. get_time() ist eine 32-Bit-Zahl in Millisekunden
 * und springt nach rund 49 Tagen Laufzeit auf null zurück. Ohne die
 * Prüfung auf negative Differenz wäre jeder Einfachklick danach ein
 * Doppelklick – einmal, aber genau dann sitzt niemand am Gerät, der
 * es erklären kann. */
pruefe('rückwärts laufende Zeit ist kein Doppelklick',
    istDoppelklick({zeit: 4_294_967_000, x: 500, y: 300},
        {zeit: 120, x: 500, y: 300}) === false);

/* Und die eigene Zeitvorgabe schlägt durch – GNOME lässt sie
 * einstellen, etwa für Leute mit zittriger Hand. */
pruefe('eine längere eigene Frist greift',
    istDoppelklick(ERSTER, {zeit: 10_700, x: 500, y: 300}, 800) === true);

print('');
print('Das Kontextmenü');

/* WARUM ES DAS GIBT: Bis zum 07.12.2026 kannte der Schreibtisch nur
 * den Doppelklick. Gefunden hat die Lücke Stephan, über eine
 * falsche Vermutung – „die kann ich nicht mehr löschen". Die Rechte
 * stimmten; es gab schlicht keinen Weg. */

const ORDNER = {anzeige: 'Gaming', art: 'ordner'};
const DATEI = {anzeige: 'Zettel.txt', art: 'datei'};
const STARTER = {anzeige: 'Texteditor', art: 'starter'};
const ZUHAUSE = {anzeige: 'Persönlicher Ordner', art: 'ordner', fest: true};
const PAPIERKORB = {anzeige: 'Papierkorb', art: 'papierkorb', fest: true};

pruefe('ein Ordner lässt sich öffnen, färben, umbenennen, wegwerfen',
    menueFuer(ORDNER).join() === 'oeffnen,farbe,umbenennen,papierkorb');

/* DIE FARBE GIBT ES NUR FÜR ORDNER. Das eingefärbte Symbol ist ein
 * Ordnerbild; eine Textdatei damit zu belegen ergäbe einen Ordner,
 * der keiner ist. */
pruefe('eine Datei bekommt keine Ordnerfarbe',
    menueFuer(DATEI).join() === 'oeffnen,umbenennen,papierkorb');
pruefe('ein Starter auch nicht',
    menueFuer(STARTER).includes('farbe') === false);
pruefe('der Papierkorb erst recht nicht',
    menueFuer(PAPIERKORB).includes('farbe') === false);
pruefe('ein Starter wird gestartet, nicht geöffnet',
    menueFuer(STARTER)[0] === 'starten');

/* DER WICHTIGSTE TEST HIER, und er schützt vor einem einzigen
 * Klick zwischen dem Benutzer und seinen Daten: Der persönliche
 * Ordner darf NICHT in den Papierkorb und nicht umbenannt werden.
 * Er ist kein Eintrag auf dem Schreibtisch, sondern ein Zugang. */
pruefe('der persönliche Ordner lässt sich nur öffnen',
    menueFuer(ZUHAUSE).join() === 'oeffnen');
pruefe('und ganz sicher nicht wegwerfen',
    menueFuer(ZUHAUSE).includes('papierkorb') === false);

pruefe('der Papierkorb wird nicht in sich selbst geworfen',
    menueFuer(PAPIERKORB).includes('papierkorb') === false);
pruefe('dafür lässt er sich leeren',
    menueFuer(PAPIERKORB).includes('leeren') === true);

/* Der freie Schreibtisch führt zu GNOMEs Einstellungen – gewünscht
 * von Stephan am 07.12.2026: „Sonst muss man ja immer zu GNOME
 * wechseln." Unter Windows führt derselbe Rechtsklick zu
 * „Anzeigeeinstellungen" und „Anpassen". */
pruefe('der freie Schreibtisch bietet einen neuen Ordner an',
    menueLeer().includes('neuerOrdner'));

/* UND EINE NEUE DATEI. Gemeldet von Stephan am 09.12.2026: „Da
 * fehlt neue Datei!" Unter Windows ist „Neu > Textdokument" der
 * häufigste Eintrag im Schreibtischmenü. */
pruefe('und eine neue Textdatei', menueLeer().includes('neueDatei'));
pruefe('und den Weg zu GNOMEs Einstellungen',
    menueLeer().includes('hintergrund') &&
    menueLeer().includes('anzeige') &&
    menueLeer().includes('einstellungen'));

print('');
print('Name für einen neuen Ordner');

pruefe('auf dem leeren Schreibtisch heißt er schlicht so',
    naechsterOrdnername([]) === 'Neuer Ordner');
pruefe('beim zweiten Mal wird gezählt',
    naechsterOrdnername(['Neuer Ordner']) === 'Neuer Ordner 2');
pruefe('und die Lücke dazwischen wird genutzt',
    naechsterOrdnername(['Neuer Ordner', 'Neuer Ordner 3']) === 'Neuer Ordner 2');
pruefe('fremde Namen stören nicht',
    naechsterOrdnername(['Gaming', 'Urlaub']) === 'Neuer Ordner');

/* MIT ENDUNG – für die neue Textdatei. Die Zahl gehört VOR die
 * Endung: „Neue Textdatei 2.txt", nicht „Neue Textdatei.txt 2". */
pruefe('eine neue Textdatei heißt so',
    naechsterOrdnername([], 'Neue Textdatei', '.txt') === 'Neue Textdatei.txt');
pruefe('die zweite bekommt die Zahl vor der Endung',
    naechsterOrdnername(['Neue Textdatei.txt'], 'Neue Textdatei', '.txt')
        === 'Neue Textdatei 2.txt');

print('');
print('Welcher Name beim Umbenennen durchgeht');

pruefe('ein gewöhnlicher Name', nameGueltig('Urlaub 2027') === true);
pruefe('leer nicht', nameGueltig('   ') === false);
pruefe('ein Schrägstrich nicht', nameGueltig('a/b') === false);
pruefe('der Ordner selbst nicht', nameGueltig('.') === false);
pruefe('und sein Elternteil auch nicht', nameGueltig('..') === false);

/* DER NICHT OFFENSICHTLICHE FALL: Ein führender Punkt wäre ein
 * gültiger Dateiname – die Datei verschwände aber vom Schreibtisch,
 * weil zeigbar() versteckte ausblendet. Für den Benutzer sähe das
 * Umbenennen wie ein Löschen aus. */
pruefe('ein führender Punkt nicht, sonst verschwindet die Datei',
    nameGueltig('.heimlich') === false);

print('');
print(`${gelaufen - gescheitert} von ${gelaufen} in Ordnung`);
if (gescheitert > 0)
    imports.system.exit(1);
