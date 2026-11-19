/*
 * FENSTERWechsel: Das Menü der rechten Maustaste über einem Programm
 *
 * Gemeldet von Stephan am 19.11.2026: "Wenn ich z.B. über dem
 * Firefox-Icon die rechte Maustaste bediene, dann will ich ja ein
 * anderes Menü." - und kurz darauf: "Die ursprünglichen bei
 * Rechtsklick z.B. auf Firefox bieten keine Funktionen. Sind die
 * nicht von GNOME irgendwie als Standard vorgegeben?"
 *
 * JA, UND GENAU DAS BENUTZEN WIR JETZT.
 *
 * Die erste Fassung war selbst gebaut und las die Aktionen aus der
 * .desktop-Datei des Programms. Das klang vernuenftig und war zu
 * wenig: Debians firefox-esr.desktop hat gar keine Aktionen, also
 * blieben Name und "Anheften" uebrig.
 *
 * GNOME hat dafuer AppMenu - dieselbe Klasse, die das Dash und die
 * Programmuebersicht benutzen. Sie bringt mit, was ein Programm an
 * dieser Stelle braucht, auch wenn die .desktop-Datei nichts sagt:
 *
 *   - die offenen Fenster, einzeln anwaehlbar
 *   - Neues Fenster
 *   - die Aktionen aus der .desktop-Datei, falls es welche gibt
 *   - App-Details (fuehrt in die Software-Verwaltung)
 *   - Zu Favoriten hinzufuegen / entfernen
 *   - Beenden
 *
 * Alles uebersetzt, alles gepflegt, alles genau so wie an jeder
 * anderen Stelle des Systems. Das ist derselbe Grundsatz wie bei
 * Uhr und Systemsymbolen: umhaengen statt nachbauen.
 */

import * as AppMenu from 'resource:///org/gnome/shell/ui/appMenu.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

export class Programmmenue {
    /*
     * knopf   der Actor, an dem das Menue haengt
     * seite   wohin es aufklappt - haengt vom Leistenplatz ab
     */
    constructor(knopf, programm, seite) {
        /*
         * favoritesSection: true schaltet "Zu Favoriten hinzufuegen"
         * frei. In der Uebersicht laesst GNOME es weg, weil man dort
         * zieht; in einer Leiste ist das Menue der einzige Weg.
         *
         * showSingleWindows: true listet auch ein einzelnes Fenster
         * auf. Bei einem Programm mit genau einem Fenster waere die
         * Liste sonst leer, und der Eintrag "Fenster" fehlte
         * ausgerechnet im haeufigsten Fall.
         */
        this.menu = new AppMenu.AppMenu(knopf, seite, {
            favoritesSection: true,
            showSingleWindows: true,
        });
        this.menu.setApp(programm);

        Main.layoutManager.uiGroup.add_child(this.menu.actor);
        this.menu.actor.hide();

        /* Beim Menuemanager der Leiste anmelden: Sonst bleiben zwei
         * Menues gleichzeitig offen, und ein Klick daneben schliesst
         * nur eines davon. */
        Main.panel.menuManager.addMenu(this.menu);
    }

    destroy() {
        Main.panel.menuManager.removeMenu(this.menu);
        this.menu.destroy();
    }
}
