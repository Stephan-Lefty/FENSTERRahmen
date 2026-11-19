/*
 * FENSTERWechsel: Die Arbeitsflächen in der Leiste
 *
 * Gewuenscht von Stephan am 19.11.2026: ein Schalter dafuer, ob die
 * Arbeitsflaechen in der Leiste stehen, und ein Klick darauf soll
 * hinueberwechseln.
 *
 * WARUM AUS ALS VORGABE
 *
 * Wer von Windows kommt, kennt keine Arbeitsflaechen. Eine Reihe
 * Zahlen neben der Uhr, die er nicht einordnen kann, ist fuer ihn
 * kein Gewinn, sondern eine Frage. Wer sie dagegen kennt, vermisst
 * sie - und findet den Schalter.
 *
 * DYNAMISCHE ARBEITSFLAECHEN
 *
 * GNOME legt sie standardmaessig selbst an und weg: Es gibt immer
 * genau eine leere am Ende. Die Anzahl aendert sich also waehrend
 * des Arbeitens, ohne dass jemand etwas einstellt. Darum wird die
 * Reihe nicht einmal gebaut, sondern bei jeder Aenderung neu - und
 * darum haengt sie an notify::n-workspaces und nicht nur am Wechsel.
 */

import Clutter from 'gi://Clutter';
import GObject from 'gi://GObject';
import St from 'gi://St';

export const Flaechenwaehler = GObject.registerClass(
class Flaechenwaehler extends St.BoxLayout {
    _init(senkrecht) {
        super._init({
            style_class: 'fensterleiste-flaechen',
            vertical: senkrecht,
            x_align: Clutter.ActorAlign.CENTER,
            y_align: Clutter.ActorAlign.CENTER,
        });

        this._signale = [
            global.workspace_manager.connect(
                'notify::n-workspaces', () => this.auffrischen()),
            global.workspace_manager.connect(
                'active-workspace-changed', () => this.auffrischen()),
        ];

        this.connect('destroy', () => {
            for (const kennung of this._signale)
                global.workspace_manager.disconnect(kennung);
            this._signale = [];
        });

        this.auffrischen();
    }

    auffrischen() {
        this.destroy_all_children();

        const verwaltung = global.workspace_manager;
        const jetzt = verwaltung.get_active_workspace_index();
        const anzahl = verwaltung.get_n_workspaces();

        for (let i = 0; i < anzahl; i++) {
            const knopf = new St.Button({
                style_class: i === jetzt
                    ? 'fensterleiste-flaeche aktiv'
                    : 'fensterleiste-flaeche',
                can_focus: true,
                label: `${i + 1}`,
            });

            /* Die Nummer allein sagt nicht, was passiert. Beim
             * Darueberfahren steht es da - die Leiste hat dafuer
             * keinen Platz, der Hinweis schon. */
            knopf.set_accessible_name(`Zur Arbeitsfläche ${i + 1} wechseln`);

            knopf.connect('clicked', () => {
                const flaeche = verwaltung.get_workspace_by_index(i);
                flaeche?.activate(global.get_current_time());
            });

            this.add_child(knopf);
        }
    }
});
