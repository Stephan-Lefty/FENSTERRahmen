#!/usr/bin/env gjs -m
/*
 * Tests für die Regel, was ins Startmenü darf.
 *
 * Geprüft wird menuerechnung.js – die Datei ohne `gi://`-Importe.
 * Das ist hier besonders wichtig, weil der Fehler, den sie
 * verhindert, am laufenden Menü **nicht auffällt**: Ein Eintrag,
 * der fehlt, sieht aus wie ein Programm, das nicht installiert ist.
 * Genau so hat Stephan am 07.12.2026 „Nichts gefunden" bekommen,
 * als er nach „benutzer" suchte.
 *
 * Aufruf:
 *
 *     gjs -m tests/menue.test.js
 */

import {kategorienVon, istEinstellungsseite, darfInsMenue, gruppeFuer,
        PANELKATEGORIE} from
    '../erweiterung/fensterleiste@fensterrahmen.stephanlefty.de/menuerechnung.js';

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

/* ECHTE KATEGORIEZEILEN, abgeschrieben aus der Arch-VM am
 * 07.12.2026 – nicht erfunden. Eine erfundene Zeile bestätigt nur
 * die eigene Annahme darüber, wie sie aussieht. */
const BENUTZERSEITE =
    'GNOME;GTK;Settings;X-GNOME-Settings-Panel;X-GNOME-SystemSettings;';
const TEXTEDITOR = 'GNOME;GTK;Utility;TextEditor;';
const DATEIMANAGER = 'GNOME;GTK;Utility;Core;FileManager;';
const OHNE = '';

/* Die Gruppen des Menüs, in ihrer Reihenfolge. */
const GRUPPEN = ['Network', 'Office', 'AudioVideo', 'Graphics', 'Game',
                 'Development', 'Utility', 'System', 'Settings'];

print('Kategorien zerlegen');

pruefe('das leere Feld hinter dem letzten Semikolon zählt nicht',
    kategorienVon(TEXTEDITOR).length === 4);
pruefe('ohne Kategorien bleibt die Liste leer',
    kategorienVon(OHNE).length === 0);
pruefe('null verträgt es auch', kategorienVon(null).length === 0);

print('');
print('Einstellungsseiten erkennen');

pruefe('die Benutzer-Seite ist eine', istEinstellungsseite(BENUTZERSEITE) === true);
pruefe('ein Texteditor ist keine', istEinstellungsseite(TEXTEDITOR) === false);
pruefe('die Kategorie heißt genau so',
    BENUTZERSEITE.includes(PANELKATEGORIE));

print('');
print('Wer darf ins Menü');

/* DER FALL, UM DEN ES GEHT: NoDisplay=true, also should_show() ===
 * false – und trotzdem hinein. GNOMEs 27 Einstellungsseiten sind
 * alle so, weil GNOME sie über seinen eigenen Suchanbieter in der
 * Übersicht zeigt. Die blendet FENSTERRahmen aber aus. */
pruefe('eine Einstellungsseite darf trotz NoDisplay hinein',
    darfInsMenue(BENUTZERSEITE, false) === true);

/* UND DIE GEGENPROBE, die genauso wichtig ist: Alles andere mit
 * NoDisplay bleibt draußen. Sonst stünde im Menü ein Dutzend
 * Hilfsprogramme neben den echten. */
pruefe('ein Hilfsprogramm mit NoDisplay bleibt draußen',
    darfInsMenue(TEXTEDITOR, false) === false);
pruefe('ein sichtbares Programm darf hinein',
    darfInsMenue(TEXTEDITOR, true) === true);
pruefe('ohne Kategorien und unsichtbar: draußen',
    darfInsMenue(OHNE, false) === false);

print('');
print('In welche Gruppe');

/* EINSTELLUNGSSEITEN GEHEN IMMER NACH "Settings" – auch wenn ihre
 * Kategorienzeile andere Gruppen nennt. Ohne diese Regel hinge es
 * an der Reihenfolge der Gruppenliste, wo "Benutzer" landet. */
pruefe('die Benutzer-Seite landet unter Einstellungen',
    gruppeFuer(BENUTZERSEITE, GRUPPEN) === 'Settings');
pruefe('der Texteditor unter Zubehör',
    gruppeFuer(TEXTEDITOR, GRUPPEN) === 'Utility');
pruefe('der Dateimanager auch unter Zubehör',
    gruppeFuer(DATEIMANAGER, GRUPPEN) === 'Utility');
pruefe('ohne passende Kategorie: keine Gruppe',
    gruppeFuer(OHNE, GRUPPEN) === null);

/* Und wenn jemand die Gruppe "Settings" aus dem Menü nähme, dürfen
 * die Seiten nicht still in eine andere rutschen. */
pruefe('ohne Settings-Gruppe landet die Seite nirgends',
    gruppeFuer(BENUTZERSEITE, ['Utility', 'System']) === null);

print('');
print(`${gelaufen - gescheitert} von ${gelaufen} in Ordnung`);
if (gescheitert > 0)
    imports.system.exit(1);
