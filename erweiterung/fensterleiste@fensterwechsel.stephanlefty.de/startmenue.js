/*
 * FENSTERWechsel: Startmenue
 *
 * Der Knopf ganz links in der Leiste und das Menue, das er oeffnet.
 *
 * WARUM NICHT DIE UEBERSICHT
 *
 * GNOME hat ein Startmenue: die Aktivitaeten-Uebersicht. Sie ist gut,
 * aber sie ist bildschirmfuellend, und genau daran scheitern
 * Umsteiger. Wer auf "Start" drueckt, erwartet ein Fenster in der
 * Ecke, keinen Moduswechsel des ganzen Systems.
 *
 * DIE STRUKTUR
 *
 * Links die Kategorien, rechts die Programme darin. Das ist die
 * Anordnung, die Umsteiger kennen - nicht weil sie die beste waere,
 * sondern weil sie die vertraute ist. Darum geht es in diesem
 * Programm.
 *
 * Die Kategorien kommen aus den .desktop-Dateien selbst, nach dem
 * XDG-Menue-Standard. Keine eigene Liste, die gepflegt werden muss:
 * Jedes Programm bringt mit, wo es hingehoert.
 */

import St from 'gi://St';
import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import Shell from 'gi://Shell';
import GObject from 'gi://GObject';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';

/*
 * Die Kategorien des XDG-Standards, uebersetzt in die Gruppen, die
 * Umsteiger erwarten.
 *
 * Die Schluessel sind NICHT frei gewaehlt: Es sind die
 * Hauptkategorien aus der XDG Menu Specification, die in jeder
 * .desktop-Datei unter "Categories=" stehen. Wer hier einen Namen
 * erfindet, bekommt eine leere Gruppe - ohne Fehlermeldung.
 *
 * "AudioVideo" deckt Audio und Video mit ab; der Standard verlangt,
 * dass beide zusaetzlich AudioVideo setzen.
 */
const GRUPPEN = [
    {schluessel: 'Network',     titel: 'Internet',        symbol: 'network-workgroup-symbolic'},
    {schluessel: 'Office',      titel: 'Büro',            symbol: 'x-office-document-symbolic'},
    {schluessel: 'AudioVideo',  titel: 'Multimedia',      symbol: 'audio-x-generic-symbolic'},
    {schluessel: 'Graphics',    titel: 'Grafik',          symbol: 'image-x-generic-symbolic'},
    {schluessel: 'Game',        titel: 'Spiele',          symbol: 'applications-games-symbolic'},
    {schluessel: 'Development', titel: 'Entwicklung',     symbol: 'applications-engineering-symbolic'},
    {schluessel: 'Utility',     titel: 'Zubehör',         symbol: 'applications-utilities-symbolic'},
    {schluessel: 'System',      titel: 'System',          symbol: 'applications-system-symbolic'},
    {schluessel: 'Settings',    titel: 'Einstellungen',   symbol: 'preferences-system-symbolic'},
];

/*
 * Die eigenen Eintraege - Klassisch, Modern, zurueck.
 *
 * Sie stehen als erste Gruppe im Menue, nicht unter "System". Wer
 * die Oberflaeche umstellen will, sucht sie nicht unter
 * Systemwerkzeugen; und wer gerade erst umgestiegen ist, findet sie
 * dort erst recht nicht.
 *
 * Erkannt werden sie am Praefix ihrer .desktop-Dateien. Der ist
 * nicht geraten, sondern selbst vergeben: stand.py legt sie als
 * "de.stephanlefty.FENSTERWechsel.<kennung>.desktop" an. Ueber die
 * Kategorie ginge es nicht - dort steht "System;Settings;", und das
 * teilen sie sich mit zwei Dutzend anderen.
 */
const EIGENES_PRAEFIX = 'de.stephanlefty.FENSTERWechsel.';
const EIGENE_GRUPPE = '__fensterwechsel';

/* Ein Eintrag in der Programmliste. */
const Programmzeile = GObject.registerClass(
class Programmzeile extends St.Button {
    _init(programm, beiKlick) {
        super._init({
            style_class: 'fw-menue-zeile',
            can_focus: true,
            x_expand: true,
            x_align: Clutter.ActorAlign.FILL,
        });

        /* x_expand und x_align START gehoeren zusammen: Ohne das
         * Ausdehnen ist die Reihe nur so breit wie ihr Inhalt und
         * sitzt mittig in der Spalte - im ersten Lauf stand das ganze
         * Menue zentriert statt linksbuendig (19.11.2026). */
        const reihe = new St.BoxLayout({
            style_class: 'fw-menue-zeile-inhalt',
            x_expand: true,
            x_align: Clutter.ActorAlign.START,
        });
        reihe.add_child(programm.create_icon_texture(24));
        reihe.add_child(new St.Label({
            text: programm.get_name(),
            y_align: Clutter.ActorAlign.CENTER,
            style_class: 'fw-menue-zeile-text',
        }));
        this.set_child(reihe);

        this.connect('clicked', () => {
            programm.activate();
            beiKlick();
        });
    }
});

/* Ein Eintrag in der Kategorienspalte. */
const Gruppenzeile = GObject.registerClass(
class Gruppenzeile extends St.Button {
    _init(titel, symbolname, beiAuswahl) {
        super._init({
            style_class: 'fw-menue-gruppe',
            can_focus: true,
            x_expand: true,
            x_align: Clutter.ActorAlign.FILL,
        });

        /* x_expand und x_align START gehoeren zusammen: Ohne das
         * Ausdehnen ist die Reihe nur so breit wie ihr Inhalt und
         * sitzt mittig in der Spalte - im ersten Lauf stand das ganze
         * Menue zentriert statt linksbuendig (19.11.2026). */
        const reihe = new St.BoxLayout({
            style_class: 'fw-menue-zeile-inhalt',
            x_expand: true,
            x_align: Clutter.ActorAlign.START,
        });

        /* Ein Dateipfad oder ein Symbolname - die eigene Gruppe
         * bringt ihr Bild mit, die uebrigen holen es aus dem
         * Symbolsatz. Gio.icon_new_for_string() kennt beides. */
        reihe.add_child(new St.Icon({
            gicon: Gio.icon_new_for_string(symbolname),
            style_class: 'fw-menue-gruppe-symbol',
        }));
        reihe.add_child(new St.Label({
            text: titel,
            y_align: Clutter.ActorAlign.CENTER,
            style_class: 'fw-menue-zeile-text',
        }));
        this.set_child(reihe);

        this.connect('clicked', () => beiAuswahl());
        this.connect('notify::hover', () => {
            if (this.hover)
                beiAuswahl();
        });
    }

    auswaehlen(ja) {
        if (ja)
            this.add_style_class_name('gewaehlt');
        else
            this.remove_style_class_name('gewaehlt');
    }
});

/*
 * Der Startknopf samt Menue.
 *
 * PanelMenu.Button bringt das mit, was ein Menue bedienbar macht:
 * Schliessen beim Klick daneben, Escape, Tastaturnavigation, die
 * richtige Ebene ueber allen Fenstern. Das alles selbst zu schreiben
 * waere Arbeit ohne Gegenwert - es ist GNOMEs eigener Unterbau, kein
 * fremdes Projekt.
 */
export const Startknopf = GObject.registerClass(
class Startknopf extends PanelMenu.Button {
    _init(symbolpfad) {
        /* 0.0 = Menue linksbuendig unter dem Knopf, nicht zentriert. */
        super._init(0.0, 'FENSTERWechsel', false);

        this._symbolpfad = symbolpfad;
        this.add_style_class_name('fw-startknopf');

        this.add_child(new St.Icon({
            gicon: Gio.icon_new_for_string(symbolpfad),
            style_class: 'fw-startknopf-symbol',
        }));

        this._bauen();

        /* Die Programmliste bei jedem Oeffnen neu holen. Ein
         * nachtraeglich installiertes Programm soll da sein, ohne dass
         * man sich abmeldet. */
        this.menu.connect('open-state-changed', (_menu, offen) => {
            if (offen)
                this._fuellen();
        });
    }

    _bauen() {
        const rahmen = new PopupMenu.PopupBaseMenuItem({
            reactive: false,
            can_focus: false,
            style_class: 'fw-menue-rahmen',
        });

        const spalten = new St.BoxLayout({style_class: 'fw-menue-spalten'});

        /* Links: Kategorien. */
        this._gruppenspalte = new St.BoxLayout({
            vertical: true,
            style_class: 'fw-menue-gruppenspalte',
        });
        spalten.add_child(this._gruppenspalte);

        /* Rechts: Programme, scrollbar - "Zubehör" hat auf einem
         * frisch installierten Debian ueber zwanzig Eintraege. */
        this._liste = new St.BoxLayout({
            vertical: true,
            style_class: 'fw-menue-liste',
        });
        const rollbar = new St.ScrollView({
            style_class: 'fw-menue-rollbar',
            x_expand: true,
            y_expand: true,
            hscrollbar_policy: St.PolicyType.NEVER,
        });
        rollbar.set_child(this._liste);
        spalten.add_child(rollbar);

        rahmen.add_child(spalten);
        this.menu.addMenuItem(rahmen);

        this.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

        /* Unten die Knopfreihe: Einstellungen und Ausschalten.
         *
         * Beides ueber die Programme, nicht ueber eigene Aufrufe:
         * "gnome-control-center" ist ein Programm wie jedes andere,
         * und der Abmeldedialog gehoert der Shell. */
        const fusszeile = new PopupMenu.PopupBaseMenuItem({
            reactive: false,
            can_focus: false,
            style_class: 'fw-menue-fuss',
        });
        const knoepfe = new St.BoxLayout({x_expand: true});

        knoepfe.add_child(this._fussknopf(
            'preferences-system-symbolic', 'Einstellungen', () => {
                const prog = Shell.AppSystem.get_default()
                    .lookup_app('org.gnome.Settings.desktop');
                prog?.activate();
            }));

        knoepfe.add_child(new St.Widget({x_expand: true}));

        knoepfe.add_child(this._fussknopf(
            'system-shutdown-symbolic', 'Ein/Aus', () => {
                /* Der Abmelde- und Ausschaltdialog der Shell. Ihn
                 * selbst nachzubauen hiesse, logind-Aufrufe und die
                 * Frage nach ungesicherten Dokumenten nachzubauen. */
                Main.panel.statusArea.quickSettings?.menu.toggle();
            }));

        fusszeile.add_child(knoepfe);
        this.menu.addMenuItem(fusszeile);
    }

    _fussknopf(symbolname, hinweis, beiKlick) {
        const knopf = new St.Button({
            style_class: 'fw-menue-fussknopf',
            can_focus: true,
            child: new St.Icon({icon_name: symbolname, icon_size: 18}),
        });
        knopf.set_accessible_name(hinweis);
        knopf.connect('clicked', () => {
            this.menu.close();
            beiKlick();
        });
        return knopf;
    }

    /*
     * Alle Programme einlesen und auf die Gruppen verteilen.
     *
     * NoDisplay bleibt draussen - das ist der Weg, mit dem ein
     * Programm sagt: "Ich bin ein Helfer, kein Eintrag im Menue."
     * Wer das uebergeht, hat ein Menue voller Dinge wie
     * "GNOME-Einstellungen: Netzwerk" neben den echten Programmen.
     */
    _einlesen() {
        const nachGruppe = new Map(GRUPPEN.map(g => [g.schluessel, []]));
        nachGruppe.set(EIGENE_GRUPPE, []);
        const sonstige = [];

        for (const programm of Shell.AppSystem.get_default().get_installed()) {
            if (!programm.should_show())
                continue;

            const info = Gio.DesktopAppInfo.new(programm.get_id());
            if (!info)
                continue;

            const kategorien = (info.get_categories() ?? '').split(';');
            const app = Shell.AppSystem.get_default().lookup_app(programm.get_id());
            if (!app)
                continue;

            /* Die eigenen Eintraege kommen in ihre Gruppe und NUR
             * dorthin. Sie zusaetzlich unter "System" zu fuehren
             * hiesse, denselben Eintrag zweimal anzubieten - und wer
             * zwei findet, fragt sich, worin sie sich unterscheiden. */
            if (programm.get_id().startsWith(EIGENES_PRAEFIX)) {
                nachGruppe.get(EIGENE_GRUPPE).push(app);
                continue;
            }

            let untergebracht = false;
            for (const gruppe of GRUPPEN) {
                if (kategorien.includes(gruppe.schluessel)) {
                    nachGruppe.get(gruppe.schluessel).push(app);
                    untergebracht = true;
                    break;
                }
            }
            if (!untergebracht)
                sonstige.push(app);
        }

        /* Was keiner Gruppe angehoert, faellt nicht unter den Tisch.
         * Ein Programm, das im Menue fehlt, ist fuer den Benutzer
         * nicht installiert. */
        if (sonstige.length)
            nachGruppe.set('__rest', sonstige);

        for (const [schluessel, liste] of nachGruppe) {
            if (schluessel === EIGENE_GRUPPE)
                continue;
            liste.sort((a, b) => a.get_name().localeCompare(b.get_name()));
        }

        /* Die eigenen Eintraege NICHT alphabetisch: Dann stuende
         * "zurück" vor "Klassisch" und "Modern", und der Ausstieg
         * waere der erste Vorschlag. Die Reihenfolge ist dieselbe
         * wie in stand.py - erst die beiden Stile, dann zurueck. */
        const RANG = ['stil-links', 'stil-mittig', 'original'];
        nachGruppe.get(EIGENE_GRUPPE).sort((a, b) => {
            const platz = kennung => {
                const i = RANG.findIndex(
                    r => kennung === `${EIGENES_PRAEFIX}${r}.desktop`);
                return i < 0 ? RANG.length : i;
            };
            return platz(a.get_id()) - platz(b.get_id());
        });

        return nachGruppe;
    }

    _fuellen() {
        const nachGruppe = this._einlesen();

        this._gruppenspalte.destroy_all_children();
        this._zeilen = [];

        const sichtbar = [];

        /* Die eigene Gruppe steht oben - aber nur, wenn es sie gibt.
         * Vor dem ersten Lauf von FENSTERWechsel ist sie leer, und
         * eine leere Gruppe ist eine Sackgasse. */
        if ((nachGruppe.get(EIGENE_GRUPPE) ?? []).length > 0) {
            sichtbar.push({
                schluessel: EIGENE_GRUPPE,
                titel: 'FENSTERWechsel',
                symbol: this._symbolpfad,
            });
        }

        sichtbar.push(...GRUPPEN.filter(
            g => (nachGruppe.get(g.schluessel) ?? []).length > 0));

        if (nachGruppe.has('__rest')) {
            sichtbar.push({
                schluessel: '__rest',
                titel: 'Weitere',
                symbol: 'application-x-executable-symbolic',
            });
        }

        for (const gruppe of sichtbar) {
            const zeile = new Gruppenzeile(
                gruppe.titel, gruppe.symbol,
                () => this._gruppeZeigen(gruppe.schluessel, nachGruppe, zeile));
            this._gruppenspalte.add_child(zeile);
            this._zeilen.push(zeile);
        }

        if (sichtbar.length) {
            this._gruppeZeigen(
                sichtbar[0].schluessel, nachGruppe, this._zeilen[0]);
        }
    }

    _gruppeZeigen(schluessel, nachGruppe, zeile) {
        for (const z of this._zeilen ?? [])
            z.auswaehlen(z === zeile);

        this._liste.destroy_all_children();
        for (const programm of nachGruppe.get(schluessel) ?? []) {
            this._liste.add_child(
                new Programmzeile(programm, () => this.menu.close()));
        }
    }
});
