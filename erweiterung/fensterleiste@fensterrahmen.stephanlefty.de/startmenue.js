/*
 * FENSTERRahmen: Startmenue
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

import {faerbe} from './faerbung.js';
import {Programmmenue} from './programmmenue.js';
import {darfInsMenue, gruppeFuer} from './menuerechnung.js';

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
 * Sie standen bis zum 19.11.2026 als erste Gruppe in diesem Menue.
 * Jetzt stehen sie gar nicht mehr darin, auf Stephans Entscheidung:
 *
 *   "FENSTERRahmen können wir jetzt bei dem Menü rausnehmen, wenn
 *    du auf den Rechtsklick der Taskleiste auch noch GNOME
 *    einpflegst."
 *
 * Das ist die sauberere Teilung: Alles, was die Oberflaeche
 * betrifft, liegt am Rechtsklick auf die Leiste - Stil, Rand,
 * Sichtbarkeit, Arbeitsflaechen und der Weg zurueck zu GNOME. Das
 * Startmenue zeigt Programme, und nur die.
 *
 * Herausgenommen werden sie ganz und nicht bloss aus der Gruppe:
 * Sonst stuenden sie unter "System" - ihre .desktop-Dateien tragen
 * "Categories=System;Settings;" - und waeren dort zwischen zwei
 * Dutzend Systemwerkzeugen genau das, was sie nicht sein sollen.
 *
 * KEIN WEG GEHT DABEI VERLOREN. Dieses Menue laeuft nur, wenn die
 * eigene Leiste laeuft - und dann ist der Rechtsklick da. Im
 * GNOME-Modus laeuft es nicht, und dort stehen die Eintraege wie
 * bisher in GNOMEs Uebersicht.
 *
 * Erkannt werden sie am Praefix ihrer .desktop-Dateien. Der ist
 * nicht geraten, sondern selbst vergeben: stand.py legt sie als
 * "de.stephanlefty.FENSTERRahmen.<kennung>.desktop" an. Ueber die
 * Kategorie ginge es nicht - die teilen sie sich mit allen anderen
 * Systemwerkzeugen.
 */
const EIGENES_PRAEFIX = 'de.stephanlefty.FENSTERRahmen.';

/*
 * Welche der eigenen Eintraege aus dem Menue bleiben.
 *
 * NICHT alle mit dem Praefix: Das Bildschirmfoto traegt es auch und
 * gehoert trotzdem hinein - es stellt nichts um, sondern schliesst
 * eine Luecke. Seit GNOME 42 steckt das Bildschirmfoto in der Shell
 * und hat kein Programm mehr; wer es sucht, sucht es unter den
 * Programmen.
 *
 * Deshalb eine Liste der Umstellwege statt einer Praefixpruefung.
 * Haette hier weiter "alles mit dem Praefix" gestanden, waere der
 * neue Eintrag unsichtbar gewesen - angelegt, vorhanden, und genau
 * an der Stelle nicht zu sehen, fuer die er gemacht ist.
 */
const UMSTELLWEGE = ['stil-links', 'stil-mittig', 'original'].map(
    k => `${EIGENES_PRAEFIX}${k}.desktop`);

/* Ein Eintrag in der Programmliste. */
const Programmzeile = GObject.registerClass(
class Programmzeile extends St.Button {
    _init(programm, beiKlick, symbolstil = 'bunt', symbolfarbe = '',
          beiNebentaste = null) {
        super._init({
            /* popup-menu-item ist GNOMEs eigene Klasse. Damit kommen
             * Rundung, Hover, Fokus und Abstaende aus dem Thema des
             * Systems - und zwar auch dann, wenn es sich aendert:
             * heller Modus, hoher Kontrast, eine neue GNOME-Fassung.
             * Eigene Farben waeren an genau diesen Tagen falsch. */
            style_class: 'popup-menu-item fw-menue-zeile',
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
        const symbol = programm.create_icon_texture(24);
        faerbe(symbol, symbolstil, symbolfarbe);
        reihe.add_child(symbol);
        reihe.add_child(new St.Label({
            text: programm.get_name(),
            y_align: Clutter.ActorAlign.CENTER,
            style_class: 'fw-menue-zeile-text',
        }));
        this.set_child(reihe);

        this._programm = programm;
        this._beiKlick = beiKlick;
        this.connect('clicked', () => this.starten());

        /*
         * DIE RECHTE MAUSTASTE IM STARTMENUE
         *
         * Gemeldet von Stephan am 19.11.2026: "Ich habe keine Chance,
         * mit einem Rechtsklick ein Programm in der Taskleiste
         * unterzubringen."
         *
         * Zu Recht: In der Leiste gibt es das Menue mit "An die
         * Leiste anheften" - aber nur fuer Programme, die schon dort
         * stehen oder laufen. Wer ein beliebiges Programm anheften
         * will, findet es im Startmenue, und dort war Rechtsklick
         * ohne Wirkung. Die Katze biss sich in den Schwanz.
         */
        if (beiNebentaste) {
            this.connect('button-press-event', (_aktor, ereignis) => {
                if (ereignis.get_button() !== Clutter.BUTTON_SECONDARY)
                    return Clutter.EVENT_PROPAGATE;
                beiNebentaste(this._programm, this);
                return Clutter.EVENT_STOP;
            });
        }
    }

    /* Auch von aussen aufrufbar: Die Eingabetaste im Suchfeld startet
     * damit den ersten Treffer, ohne ihn anklicken zu muessen. */
    starten() {
        this._programm.activate();
        this._beiKlick();
    }
});

/* Ein Eintrag in der Kategorienspalte. */
const Gruppenzeile = GObject.registerClass(
class Gruppenzeile extends St.Button {
    _init(titel, symbolname, beiAuswahl) {
        super._init({
            style_class: 'popup-menu-item fw-menue-gruppe',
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
    _init(symbolpfad, einstellungen, oeffneEinstellungen) {
        /* 0.0 = Menue linksbuendig unter dem Knopf, nicht zentriert. */
        super._init(0.0, 'FENSTERRahmen', false);

        this._symbolpfad = symbolpfad;
        this._eigene = einstellungen;
        this._oeffneEinstellungen = oeffneEinstellungen;
        this.add_style_class_name('fw-startknopf');

        /* DER MENUEKNOPF WAECHST MIT.
         *
         * Gemeldet von Stephan am 20.11.2026: "Das Icon vom Menü
         * muss ja dann auch in unterschiedlichen Größen zur
         * Verfügung stehen."
         *
         * Richtig, und es war vorher fest auf 26 Pixel genagelt -
         * ein Knopf, der neben wachsenden Programmsymbolen stehen
         * bleibt, sieht nach einem Fehler aus und ist einer.
         *
         * Vier Pixel groesser als die Programme: Er ist kein
         * Programm, sondern der Zugang zu allen, und das darf man
         * sehen. Dasselbe Verhaeltnis wie vorher, 26 zu 22.
         *
         * ABER NICHT HOEHER ALS DIE LEISTE. Dieser Knopf hat keinen
         * Laufstrich unter sich und darf deshalb hoeher werden als
         * ein Programmsymbol - nur eben nicht hoeher als der Platz.
         * Bei 36 in einer 44er Leiste stand er in Zeile 3 bis 43 und
         * war unten abgeschnitten (nachgemessen, 20.11.2026).
         *
         * Der Deckel haengt an der Leistendicke, nicht an einer
         * festen Zahl: Seit die Leiste mitwaechst, waere eine feste
         * 32 genau die Grenze, die bei 4K niemand mehr will.
         *
         * Oben bleiben die vier Pixel damit erhalten, wo Platz ist,
         * und fallen weg, wo keiner mehr ist. Bei der Vorgabe 22
         * kommen weiterhin genau 26 heraus - der Wert, der vorher
         * fest im Stylesheet stand.
         *
         * Als Stil, nicht als Eigenschaft: Die Klassenregel im
         * Stylesheet gewaenne sonst, und die Groesse stuende da und
         * taete nichts. */
        const symbolgroesse = einstellungen?.get_int('symbolgroesse') ?? 22;
        const platz = Math.max(44, symbolgroesse + 12) - 12;
        const groesse = Math.min(symbolgroesse + 4, platz);
        this._symbol = new St.Icon({
            gicon: Gio.icon_new_for_string(symbolpfad),
            style_class: 'fw-startknopf-symbol',
            style: `icon-size: ${groesse}px;`,
        });
        this.add_child(this._symbol);

        this._nebentasteVerbinden();
        this._bauen();

        /* Die Programmliste bei jedem Oeffnen neu holen. Ein
         * nachtraeglich installiertes Programm soll da sein, ohne dass
         * man sich abmeldet. */
        this.menu.connect('open-state-changed', (_menu, offen) => {
            if (!offen) {
                this._suchfeld?.set_text('');
                return;
            }

            this._fuellen();

            /*
             * Der Tastaturfokus muss WARTEN.
             *
             * PopupMenu setzt den Fokus beim Oeffnen selbst - auf den
             * ersten bedienbaren Eintrag. Wer ihn vorher aufs
             * Suchfeld legt, verliert ihn eine Umdrehung spaeter
             * wieder, ohne dass irgendwo etwas schiefgeht: Man tippt
             * und nichts erscheint.
             *
             * Deshalb erst, wenn die Shell mit dem Oeffnen fertig
             * ist. Der Zeitgeber wird gemerkt und beim naechsten
             * Oeffnen ersetzt - ein haengender Zeitgeber auf einem
             * zerstoerten Menue ist eine Ausnahme beim Abschalten.
             */
            if (this._fokusZeitgeber)
                GLib.source_remove(this._fokusZeitgeber);

            this._fokusZeitgeber = GLib.idle_add(GLib.PRIORITY_DEFAULT, () => {
                this._fokusZeitgeber = 0;
                if (this.menu.isOpen)
                    this._suchfeld?.grab_key_focus();
                return GLib.SOURCE_REMOVE;
            });
        });
    }

    destroy() {
        if (this._fokusZeitgeber) {
            GLib.source_remove(this._fokusZeitgeber);
            this._fokusZeitgeber = 0;
        }

        /* Das Programmmenue und sein Anker haengen in der uiGroup,
         * nicht an diesem Knopf - sie verschwinden also nicht von
         * selbst, wenn er zerstoert wird. */
        this._programmmenueObjekt?.destroy();
        this._programmmenueObjekt = null;
        this._anker?.destroy();
        this._anker = null;

        super.destroy();
    }

    /*
     * DIE NEBENTASTE AUF DEM MENUEKNOPF
     *
     * Stephan am 19.11.2026: "Auf dem Icon was das Menü öffnet ist
     * die linke und rechte Maustaste identisch. Könnten wir die
     * rechte Maustaste vielleicht frei wählbar machen? Z.B. für das
     * Terminal, oder Software."
     *
     * "Nebentaste" und nicht "rechte Maustaste": Wer auf eine
     * Linkshaender-Maus umstellt, drueckt sie links. Das besorgt
     * libinput auf Treiberebene - bei uns kommt sie so oder so als
     * BUTTON_SECONDARY an. Wuerden wir left-handed selbst auslesen
     * und umdrehen, machten wir den Tausch ein zweites Mal und
     * hoeben ihn damit auf.
     *
     * WARUM vfunc_event UND KEIN connect
     *
     * Erster Versuch war ein connect auf "button-press-event".
     * Ergebnis, gemeldet von Stephan: "Die rechte Maustaste über dem
     * Menü öffnet das Programm + das Menü."
     *
     * Der Grund steht in GObject: Handler, die mit connect angemeldet
     * werden, laufen NACH dem eingebauten. PanelMenu.Button oeffnet
     * sein Menue in vfunc_event - also war es schon offen, bevor
     * unser EVENT_STOP ueberhaupt gelesen wurde. Wer dazwischen
     * will, muss die Methode ueberschreiben und selbst entscheiden,
     * ob er an super weiterreicht.
     */
    /*
     * NACHTRAG VOM 09.12.2026: vfunc_event WAR DER FALSCHE HAKEN.
     *
     * Gemeldet von Stephan: "Die Belegung der rechten Maustaste auf
     * das FENSTERRahmen-Icon kann ich in den Einstellungen
     * vornehmen, greift aber nicht, auch nach Ab- und Anmelden
     * nicht."
     *
     * Im Journal standen 202 Fehler, alle an derselben Zeile:
     *
     *     Virtual function not implemented:
     *     Class StWidget doesn't implement event
     *
     * Unter GNOME 51 gibt es den allgemeinen event-Haken an dieser
     * Klasse nicht mehr. Was ankam, waren nur Bewegung, Ein- und
     * Austritt - daher die hohe Zahl -, und jedes davon lief in den
     * super-Aufruf und warf. Die Tastendruecke reicht Clutter
     * direkt an vfunc_button_press_event weiter; unsere Abfrage sah
     * sie nie.
     *
     * DIESELBE SACHE WIE BEIM SCHREIBTISCH am selben Tag: Dort kam
     * das Loslassen nicht an, hier der Druck. Beide Male half es,
     * den Haken zu nehmen, den die Oberflaeche wirklich benutzt.
     *
     * Die urspruengliche Ueberlegung bleibt richtig: Ein connect
     * liefe NACH dem eingebauten Handler, und PanelMenu.Button
     * haette sein Menue dann laengst geoeffnet. Deshalb weiterhin
     * eine ueberschriebene Methode, nur die passende.
     */
    /*
     * ZWEITER ANLAUF AM 09.12.2026, und diesmal mit Mitschrift.
     *
     * vfunc_button_press_event war der zweite Fehlschlag in Folge:
     * Die 202 Ausnahmen aus vfunc_event sind zwar verschwunden,
     * aber Stephan meldet weiterhin "das funktioniert nicht". Die
     * Methode wird offenbar gar nicht erst gerufen - und ohne
     * Aufruf gibt es auch keinen Fehler, nur Stille.
     *
     * Deshalb jetzt der Weg, der beim Schreibtisch nachweislich
     * ankommt: ein gewoehnliches connect auf button-press-event.
     *
     * Die alte Begruendung dagegen lautete: Handler laufen NACH dem
     * eingebauten, und PanelMenu.Button haette sein Menue dann
     * schon geoeffnet. Das stimmte fuer GNOME 48 - ob es unter 51
     * noch stimmt, weiss ich nicht, weil der eingebaute Weg dort
     * ein anderer ist (den generischen event-Haken gibt es nicht
     * mehr). Also wird es gemessen statt angenommen.
     *
     * DIE ZEILE MIT log() IST ABSICHT UND VORLAEUFIG. Sie schreibt
     * bei jedem Klick auf den Startknopf, welche Taste ankam. Damit
     * steht nach EINEM Rechtsklick im Journal, ob das Ereignis hier
     * eintrifft - statt dass wir ein drittes Mal raten. Sie kommt
     * wieder heraus, sobald die Frage beantwortet ist.
     */
    _nebentasteVerbinden() {
        this.connect('button-press-event', (akteur, ereignis) => {
            const taste = ereignis.get_button();
            log(`FENSTERRahmen: Startknopf, Taste ${taste}`);

            if (taste !== Clutter.BUTTON_SECONDARY)
                return Clutter.EVENT_PROPAGATE;

            const was = this._eigene?.get_string('nebentaste') ?? 'menue';
            log(`FENSTERRahmen: Nebentaste eingestellt auf "${was}"`);
            if (was === 'menue')
                return Clutter.EVENT_PROPAGATE;

            if (was === 'einstellungen')
                this._oeffneEinstellungen?.();
            else if (was === 'uebersicht')
                Main.overview.toggle();
            else if (was === 'programm')
                this._nebenprogrammStarten();

            return Clutter.EVENT_STOP;
        });
    }

    _nebenprogrammStarten() {
        const kennung = this._eigene?.get_string('nebentaste-programm');
        if (!kennung)
            return;

        const programm = Shell.AppSystem.get_default().lookup_app(kennung);
        /* Ein Programm, das es nicht mehr gibt, wird nicht stumm
         * uebergangen: Die Einstellung zeigt dann auf nichts, und
         * genau das soll auffallen. */
        if (programm)
            programm.activate();
        else
            Main.notify('FENSTERRahmen', `Programm nicht gefunden: ${kennung}`);
    }

    /* Das Bild austauschen, ohne den Knopf neu zu bauen.
     *
     * Noetig, wenn die Leistenfarbe wechselt: Das Symbol ist weiss
     * und braucht auf heller Leiste seine dunkle Fassung. Den
     * ganzen Knopf dafuer neu aufzubauen hiesse, beim Ziehen am
     * Farbwaehler das Menue staendig abzureissen.
     */
    symbolWechseln(pfad) {
        this._symbolpfad = pfad;
        this._symbol?.set_gicon(Gio.icon_new_for_string(pfad));
    }

    _bauen() {
        this._suchfeldBauen();

        const rahmen = new PopupMenu.PopupBaseMenuItem({
            reactive: false,
            can_focus: false,
            style_class: 'fw-menue-rahmen',
        });

        const spalten = new St.BoxLayout({style_class: 'fw-menue-spalten'});

        /* Links: Kategorien. */
        this._gruppenspalte = new St.BoxLayout({
            orientation: Clutter.Orientation.VERTICAL,
            style_class: 'fw-menue-gruppenspalte',
        });
        spalten.add_child(this._gruppenspalte);

        /* Rechts: Programme, scrollbar - "Zubehör" hat auf einem
         * frisch installierten Debian ueber zwanzig Eintraege. */
        this._liste = new St.BoxLayout({
            orientation: Clutter.Orientation.VERTICAL,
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

    /*
     * DAS SUCHFELD
     *
     * Es steht ganz oben und hat beim Oeffnen den Tastaturfokus:
     * Startknopf druecken, lostippen, Eingabe - ohne die Maus noch
     * einmal anzufassen. Das ist der Weg, den geuebte Umsteiger
     * gewohnt sind, und fuer alle anderen stoert ein leeres Feld
     * nicht.
     */
    _suchfeldBauen() {
        const zeile = new PopupMenu.PopupBaseMenuItem({
            reactive: false,
            can_focus: false,
            style_class: 'fw-menue-suchzeile',
        });

        this._suchfeld = new St.Entry({
            style_class: 'fw-menue-suche',
            hint_text: 'Programme durchsuchen',
            track_hover: true,
            can_focus: true,
            x_expand: true,
        });
        this._suchfeld.set_primary_icon(new St.Icon({
            style_class: 'fw-menue-suche-symbol',
            icon_name: 'edit-find-symbolic',
        }));

        this._suchfeld.clutter_text.connect('text-changed', () => {
            this._anzeigen();
        });

        /* Eingabetaste startet den ersten Treffer. Ohne das muesste
         * man nach dem Tippen doch wieder zur Maus greifen - und
         * genau das soll das Suchfeld ersparen. */
        this._suchfeld.clutter_text.connect('activate', () => {
            const erstes = this._liste.get_first_child();
            if (erstes?.starten)
                erstes.starten();
        });

        /* Pfeil nach unten springt aus dem Feld in die Liste.
         * Darunter uebernimmt St die Navigation von selbst. */
        this._suchfeld.clutter_text.connect('key-press-event', (_feld, ereignis) => {
            if (ereignis.get_key_symbol() === Clutter.KEY_Down) {
                this._liste.get_first_child()?.grab_key_focus();
                return Clutter.EVENT_STOP;
            }
            return Clutter.EVENT_PROPAGATE;
        });

        zeile.add_child(this._suchfeld);
        this.menu.addMenuItem(zeile);
    }

    /*
     * Suchen mit GNOMEs eigener Suche.
     *
     * Gio.DesktopAppInfo.search() ist dieselbe Funktion, die auch die
     * Uebersicht benutzt. Sie kennt die Schluesselwoerter aus den
     * .desktop-Dateien, deren Uebersetzungen und die generischen
     * Namen - "Browser" findet damit Firefox, "Rechner" den
     * Taschenrechner.
     *
     * Selbst ueber die Programmnamen zu filtern waere drei Zeilen
     * kuerzer und deutlich schlechter: Wer "Tabelle" eingibt, faende
     * dann nichts.
     *
     * Die Rueckgabe ist nach Treffsicherheit gruppiert - die beste
     * Gruppe zuerst. Deshalb wird nur flachgeklopft, nicht sortiert.
     */
    _suchen(text) {
        const verwaltung = Shell.AppSystem.get_default();
        const treffer = [];

        for (const gruppe of Gio.DesktopAppInfo.search(text)) {
            for (const kennung of gruppe) {
                const app = verwaltung.lookup_app(kennung);
                /*
                 * should_show() gehoert Gio.AppInfo, NICHT Shell.App.
                 *
                 * Hier stand app.should_show(), und das warf bei
                 * JEDEM Tastendruck eine Ausnahme - die Trefferliste
                 * blieb leer, als faende die Suche nichts. Auf dem
                 * Bildschirm sah es nach "Suche kaputt" aus, im
                 * Journal stand der Grund (gemeldet von Stephan am
                 * 19.11.2026).
                 *
                 * Die Verwechslung liegt nahe, weil get_installed()
                 * in GNOME 48 Gio.DesktopAppInfo liefert und
                 * lookup_app() ein Shell.App - zwei Arten von
                 * "Programm" in derselben Datei.
                 */
                /* Dieselbe Ausnahme wie in _einlesen(): GNOMEs
                 * Einstellungsseiten tragen NoDisplay und muessen
                 * trotzdem gefunden werden. Ihre .desktop-Dateien
                 * bringen deutsche Stichwoerter mit - die Seite
                 * "Benutzer" kennt "Anmeldung", "Passwort" und
                 * "Kindersicherung" -, und genau danach sucht
                 * jemand, der sie braucht. */
                if (app && darfInsMenue(app.app_info?.get_categories(),
                    app.app_info?.should_show()))
                    treffer.push(app);
            }
        }
        return treffer;
    }

    _fussknopf(symbolname, hinweis, beiKlick) {
        const knopf = new St.Button({
            style_class: 'popup-menu-item fw-menue-fussknopf',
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
     *
     * MIT EINER AUSNAHME SEIT DEM 07.12.2026: GNOMEs
     * Einstellungsseiten. Sie tragen NoDisplay, weil GNOME sie ueber
     * seinen eigenen Suchanbieter in der Uebersicht zeigt - und die
     * blendet FENSTERRahmen aus. Ohne sie fuehrt von hier kein Weg
     * mehr zu "Benutzer", "Bildschirme" oder "Energie". Welche
     * Ausnahme genau gilt, steht in menuerechnung.js und wird dort
     * geprueft.
     */
    _einlesen() {
        const nachGruppe = new Map(GRUPPEN.map(g => [g.schluessel, []]));
        const sonstige = [];
        const schluessel = GRUPPEN.map(g => g.schluessel);

        for (const programm of Shell.AppSystem.get_default().get_installed()) {
            const info = Gio.DesktopAppInfo.new(programm.get_id());
            if (!info)
                continue;

            const kategorien = info.get_categories();
            if (!darfInsMenue(kategorien, programm.should_show()))
                continue;

            const app = Shell.AppSystem.get_default().lookup_app(programm.get_id());
            if (!app)
                continue;

            /* Die Umstellwege gehoeren nicht in dieses Menue - siehe
             * oben. Sie stehen am Rechtsklick auf die Leiste. */
            if (UMSTELLWEGE.includes(programm.get_id()))
                continue;

            const gruppe = gruppeFuer(kategorien, schluessel);
            if (gruppe !== null)
                nachGruppe.get(gruppe).push(app);
            else
                sonstige.push(app);
        }

        /* Was keiner Gruppe angehoert, faellt nicht unter den Tisch.
         * Ein Programm, das im Menue fehlt, ist fuer den Benutzer
         * nicht installiert. */
        if (sonstige.length)
            nachGruppe.set('__rest', sonstige);

        for (const liste of nachGruppe.values())
            liste.sort((a, b) => a.get_name().localeCompare(b.get_name()));

        return nachGruppe;
    }

    _fuellen() {
        const nachGruppe = this._einlesen();

        this._gruppenspalte.destroy_all_children();
        this._zeilen = [];

        const sichtbar = [];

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

        /* Merken, womit die rechte Spalte gefuellt wird, wenn das
         * Suchfeld wieder leer ist. */
        this._nachGruppe = nachGruppe;
        this._erste = sichtbar.length
            ? {schluessel: sichtbar[0].schluessel, zeile: this._zeilen[0]}
            : null;

        this._anzeigen();
    }

    /*
     * Die Weiche: Suchtreffer oder Kategorie.
     *
     * Eine Stelle, an der entschieden wird, was rechts steht. Zwei
     * getrennte Wege - einer fuer die Suche, einer fuer die
     * Kategorien - waeren zwei Gelegenheiten, die Liste in einem
     * Zustand zu hinterlassen, der zur Markierung links nicht passt.
     */
    _anzeigen() {
        const text = this._suchfeld?.get_text()?.trim() ?? '';

        if (!text) {
            if (this._erste) {
                this._gruppeZeigen(
                    this._erste.schluessel, this._nachGruppe, this._erste.zeile);
            }
            return;
        }

        /* Waehrend gesucht wird, ist keine Kategorie gewaehlt: Die
         * Treffer kommen aus allen. Eine stehengebliebene Markierung
         * waere eine falsche Auskunft darueber, was man gerade sieht. */
        for (const z of this._zeilen ?? [])
            z.auswaehlen(false);

        const treffer = this._suchen(text);
        this._liste.destroy_all_children();

        if (!treffer.length) {
            this._liste.add_child(new St.Label({
                text: 'Nichts gefunden',
                style_class: 'fw-menue-leer',
            }));
            return;
        }

        for (const programm of treffer.slice(0, 20)) {
            this._liste.add_child(
                this._zeile(programm));
        }
    }

    /* Eine Programmzeile mit der eingestellten Faerbung.
     *
     * An einer Stelle, nicht an zweien: Die Liste wird von der
     * Kategorie und von der Suche gefuellt, und eine davon haette
     * die Faerbung sonst irgendwann nicht mehr. */
    _zeile(programm) {
        return new Programmzeile(
            programm, () => this.menu.close(),
            this._eigene?.get_string('symbolstil') ?? 'bunt',
            this._eigene?.get_string('symbolfarbe') ?? '',
            (prog, zeile) => this._programmmenue(prog, zeile));
    }

    /*
     * Das Programmmenue aus dem Startmenue heraus oeffnen.
     *
     * DAS STARTMENUE GEHT DABEI ZU, und zwar mit Absicht. Zwei
     * Menues uebereinander waeren beide nur halb bedienbar: GNOMEs
     * Menueverwaltung laesst immer eines offen, und welches, haengt
     * davon ab, welches sich zuletzt angemeldet hat. Lieber eine
     * klare Abfolge - Liste zu, Menue auf.
     *
     * Der Anker merkt sich die Stelle: Das Menue soll dort aufgehen,
     * wo der Eintrag stand, nicht am Bildschirmrand.
     */
    _programmmenue(programm, zeile) {
        const [x, y] = zeile.get_transformed_position();

        this.menu.close();

        if (!this._anker) {
            this._anker = new St.Widget({width: 0, height: 0, opacity: 0});
            Main.layoutManager.uiGroup.add_child(this._anker);
        }
        this._anker.set_position(Math.round(x), Math.round(y));

        /* Jedes Mal neu: Das Menue merkt sich sein Programm, und das
         * ist bei jedem Aufruf ein anderes. */
        this._programmmenueObjekt?.destroy();
        this._programmmenueObjekt = new Programmmenue(
            this._anker, programm, St.Side.LEFT);
        this._programmmenueObjekt.menu.open(true);
    }

    _gruppeZeigen(schluessel, nachGruppe, zeile) {
        /* Wer eine Kategorie waehlt, waehlt sie statt der Suche.
         * Bliebe der Suchtext stehen, zeigte das Feld eine Suche an,
         * deren Ergebnis gerade ueberschrieben wurde.
         *
         * Das Leeren loest text-changed aus und damit _anzeigen() -
         * deshalb erst leeren, dann fuellen, sonst raeumt der
         * Rueckruf die eben gebaute Liste wieder ab. */
        if (this._suchfeld?.get_text())
            this._suchfeld.set_text('');

        for (const z of this._zeilen ?? [])
            z.auswaehlen(z === zeile);

        this._liste.destroy_all_children();
        for (const programm of nachGruppe.get(schluessel) ?? []) {
            this._liste.add_child(
                this._zeile(programm));
        }
    }
});
