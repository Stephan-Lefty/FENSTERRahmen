/*
 * FENSTERWechsel: Das Menü der rechten Maustaste über einem Programm
 *
 * Gemeldet von Stephan am 19.11.2026: "Wenn ich z.B. über dem
 * Firefox-Icon die rechte Maustaste bediene, dann will ich ja ein
 * anderes Menü."
 *
 * Richtig: Auf der Leiste geht es um die Leiste, auf einem Symbol um
 * das Programm. Dieses Menue faengt den Klick deshalb ab, bevor er
 * die Leiste erreicht.
 *
 * WAS DRINSTEHT, UND WOHER ES KOMMT
 *
 * Die oberen Eintraege sind nicht ausgedacht: Jedes Programm bringt
 * in seiner .desktop-Datei eigene Aktionen mit - Firefox zum
 * Beispiel "Neues Fenster" und "Neues privates Fenster". Sie sind
 * uebersetzt und werden vom Programm selbst gepflegt. Eine eigene
 * Liste waere kuerzer und aermer.
 */

import Gio from 'gi://Gio';
import St from 'gi://St';

import * as AppFavorites from 'resource:///org/gnome/shell/ui/appFavorites.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';

export class Programmmenue {
    /*
     * knopf   der Actor, an dem das Menue haengt
     * seite   wohin es aufklappt - haengt vom Leistenplatz ab
     */
    constructor(knopf, programm, seite, fensterHolen) {
        this._programm = programm;
        this._fensterHolen = fensterHolen;

        this.menu = new PopupMenu.PopupMenu(knopf, 0.5, seite);
        this.menu.actor.add_style_class_name('fw-programmmenue');
        Main.layoutManager.uiGroup.add_child(this.menu.actor);
        this.menu.actor.hide();

        /* Beim Menuemanager der Leiste anmelden: Sonst bleiben zwei
         * Menues gleichzeitig offen, und ein Klick daneben schliesst
         * nur eines davon. */
        Main.panel.menuManager.addMenu(this.menu);

        /* Der Inhalt wird bei jedem Oeffnen neu gebaut. Er haengt
         * davon ab, was gerade gilt: ob das Programm laeuft, wie
         * viele Fenster offen sind, ob es angeheftet ist. Ein einmal
         * gebautes Menue wuerde all das von vorgestern zeigen. */
        this.menu.connect('open-state-changed', (_m, offen) => {
            if (offen)
                this._fuellen();
        });
    }

    _fuellen() {
        this.menu.removeAll();

        const offen = this._fensterHolen();
        const info = this._programm.get_app_info();

        /* Zuerst der Programmname als Ueberschrift - bei einem Menue,
         * das ueber einem Symbol aufgeht, ist das die Antwort auf
         * "wovon reden wir hier eigentlich". */
        const kopf = new PopupMenu.PopupMenuItem(this._programm.get_name(), {
            reactive: false,
            style_class: 'fw-programmmenue-kopf',
        });
        this.menu.addMenuItem(kopf);
        this.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

        /* Die Aktionen aus der .desktop-Datei. */
        for (const aktion of info?.list_actions() ?? []) {
            const eintrag = new PopupMenu.PopupMenuItem(
                info.get_action_name(aktion));
            eintrag.connect('activate', () => {
                info.launch_action(aktion, global.create_app_launch_context(0, -1));
                this.menu.close();
            });
            this.menu.addMenuItem(eintrag);
        }

        /* "Neues Fenster" gibt es nur, wenn das Programm es kann und
         * nicht ohnehin schon als Aktion anbietet. Ein Eintrag, der
         * nichts tut, ist schlimmer als keiner. */
        if (this._programm.can_open_new_window() && !info?.list_actions()?.length) {
            const neu = new PopupMenu.PopupMenuItem('Neues Fenster');
            neu.connect('activate', () => {
                this._programm.open_new_window(-1);
                this.menu.close();
            });
            this.menu.addMenuItem(neu);
        }

        if (this.menu.numMenuItems > 2)
            this.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

        /* Anheften und Loesen.
         *
         * Ueber AppFavorites und nicht ueber gsettings: Jene Klasse
         * gehoert GNOME, pflegt dieselbe Liste und zeigt die gewohnte
         * Meldung samt Rueckgaengig-Knopf. Die Liste selbst zu
         * schreiben waere eine zweite Hand an derselben Einstellung. */
        const favoriten = AppFavorites.getAppFavorites();
        const kennung = this._programm.get_id();
        const angeheftet = favoriten.isFavorite(kennung);

        const heften = new PopupMenu.PopupMenuItem(
            angeheftet ? 'Von der Leiste lösen' : 'An die Leiste anheften');
        heften.connect('activate', () => {
            if (angeheftet)
                favoriten.removeFavorite(kennung);
            else
                favoriten.addFavorite(kennung);
            this.menu.close();
        });
        this.menu.addMenuItem(heften);

        /* Schliessen steht unten und nur, wenn es etwas zu schliessen
         * gibt. Oben waere es die Stelle, an die man versehentlich
         * klickt. */
        if (offen.length > 0) {
            this.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

            const text = offen.length > 1
                ? `Alle ${offen.length} Fenster schließen`
                : 'Fenster schließen';
            const schliessen = new PopupMenu.PopupMenuItem(text);
            schliessen.connect('activate', () => {
                const jetzt = global.get_current_time();
                for (const fenster of offen)
                    fenster.delete(jetzt);
                this.menu.close();
            });
            this.menu.addMenuItem(schliessen);
        }
    }

    destroy() {
        Main.panel.menuManager.removeMenu(this.menu);
        this.menu.destroy();
    }
}
