"""Tests fuer das GNOME-Backend.

Der wichtigste Test hier ist test_layout_wird_aus_dem_schema_geholt.
Er bewacht den Befund vom 18.11.2026: ArcMenu hat die Layout-Namen
zwischen v65 und master von Gross- auf Kleinschreibung umbenannt. Ein
fest eingetragener Name laesst das Startmenue still auf Default
zurueckfallen - und wer den Bildschirm nicht sieht, merkt davon nichts.
"""

from __future__ import annotations

import shutil
import pytest

from fensterrahmen import gnome
from fensterrahmen.backend import Stand

from .attrappe import (
    ARCMENU_ORDNER,
    Attrappe,
    gnome_mit_eigener_leiste,
    gnome_nackt,
    gnome_vollstaendig,
)

ARCMENU = "org.gnome.shell.extensions.arcmenu"


def _nur_arcmenu(werte: tuple[str, ...]) -> Attrappe:
    return Attrappe(
        befehle={"gsettings"},
        schemata={ARCMENU: {"menu-layout": werte}},
    )


# ----------------------------------------------- ArcMenu-Umbenennungsfalle


@pytest.mark.parametrize(
    "schema_werte,erwartet",
    [
        (("Default", "Mint", "Redmond", "Eleven"), "Mint"),
        (("arcmenu", "mint", "redmond", "11"), "mint"),
        # Ohne Mint faellt es auf Redmond zurueck - auch das zeigt die
        # Programmliste sofort.
        (("Default", "Redmond", "Eleven"), "Redmond"),
        (("arcmenu", "redmond", "11"), "redmond"),
    ],
    ids=["v65-gross", "master-klein", "v65-ohne-mint", "master-ohne-mint"],
)
def test_layout_wird_aus_dem_schema_geholt(schema_werte, erwartet):
    antwort = gnome.startmenue_mit_programmliste(_nur_arcmenu(schema_werte))
    assert antwort.stand is Stand.UMSETZBAR
    gesetzt = [s for s in antwort.schritte if s.befehl[-2] == "menu-layout"]
    assert gesetzt, "Es wird gar kein Layout gesetzt"
    assert gesetzt[0].befehl[-1] == f"'{erwartet}'"


def test_eleven_wird_nie_gewaehlt():
    """Windows 11 versteckt die Programmliste - das ist der Kern.

    Selbst wenn Eleven das einzige Windows-artige Layout waere, darf es
    nicht gewaehlt werden: Es verfehlt genau das Merkmal, um das es
    geht.
    """
    antwort = gnome.startmenue_mit_programmliste(
        _nur_arcmenu(("Default", "Mint", "Redmond", "Eleven"))
    )
    alle_werte = [s.befehl[-1] for s in antwort.schritte]
    assert "'Eleven'" not in alle_werte
    assert "'11'" not in alle_werte


def test_unbekannte_layoutnamen_setzen_nichts():
    """Lieber nichts tun als einen Wert, der still verworfen wird."""
    antwort = gnome.startmenue_mit_programmliste(
        _nur_arcmenu(("voellig", "andere", "namen"))
    )
    assert antwort.stand is Stand.UNGEPRUEFT
    assert not antwort.schritte
    assert "umbenannt" in antwort.hinweis


def test_fehlendes_arcmenu_nennt_das_paket():
    """Der Name richtet sich nach der Distribution.

    Auf Debian heißt das Paket gnome-shell-extension-arc-menu, auf
    Arch gnome-shell-extension-arcmenu. Der Test lief vorher nur
    auf Debian durch - und wäre auf Stephans Manjaro rot gewesen,
    obwohl alles stimmt.
    """
    antwort = gnome.startmenue_mit_programmliste(gnome_nackt())
    assert antwort.stand is Stand.FEHLT
    assert "arc" in antwort.hinweis.lower()
    assert "menu" in antwort.hinweis.lower()


# ------------------------------------------------------------ Alt+Tab


def test_alt_tab_fasst_beide_schluessel_an():
    """Nur switch-windows zu setzen genuegt nicht.

    Alt+Tab waere dann doppelt vergeben, und GNOME entscheidet die
    Kollision zugunsten von switch-applications - die Einstellung
    saehe richtig aus und taete nichts.
    """
    antwort = gnome.alt_tab_einzelne_fenster(gnome_vollstaendig())
    angefasst = {s.befehl[-2] for s in antwort.schritte}
    assert "switch-applications" in angefasst
    assert "switch-windows" in angefasst


def test_alt_tab_laesst_alt_tab_bei_den_fenstern():
    antwort = gnome.alt_tab_einzelne_fenster(gnome_vollstaendig())
    fenster = [s for s in antwort.schritte if s.befehl[-2] == "switch-windows"]
    assert "<Alt>Tab" in fenster[0].befehl[-1]


# ------------------------------------------------------- Tastenkuerzel


def test_kuerzel_nur_fuer_vorhandene_programme():
    """Eine Taste, die ins Leere greift, ist schlimmer als keine."""
    nur_nautilus = Attrappe(befehle={"gsettings", "nautilus"})
    antwort = gnome.tastenkuerzel(nur_nautilus)
    assert antwort.stand is Stand.UMSETZBAR
    befehle = " ".join(" ".join(s.befehl) for s in antwort.schritte)
    assert "nautilus" in befehle
    assert "gnome-system-monitor" not in befehle


def test_kuerzelliste_steht_am_ende():
    """Die Liste zeigt auf Unterpfade - die muessen vorher gefuellt sein."""
    antwort = gnome.tastenkuerzel(gnome_vollstaendig())
    assert antwort.schritte[-1].befehl[-2] == "custom-keybindings"


def test_ohne_zielprogramme_bleibt_super_d():
    """Super+D hängt an keinem Programm.

    Vorher meldete das Merkmal NICHT_MOEGLICH, sobald weder
    Nautilus noch die Systemüberwachung da waren. Das war richtig,
    solange es nur aus Kürzeln auf Programme bestand – jetzt wäre
    es eine Auskunft, die stimmt und in die Irre führt.
    """
    leer = Attrappe(befehle={"gsettings"})
    antwort = gnome.tastenkuerzel(leer)

    assert antwort.stand is Stand.UMSETZBAR
    assert antwort.hinweis and "Super+D" in antwort.hinweis
    assert len(antwort.schritte) == 1
    assert antwort.schritte[0].befehl[-1] == "['<Super>d']"


def test_super_d_zeigt_den_schreibtisch():
    """Am Gerät geprüft, nachdem meine eigene Messung log.

    Tasten über QEMU einzuspeisen ist zu langsam: GNOME öffnet die
    Übersicht, sobald Super allein losgelassen wird. Eine
    Prüfmethode, die langsamer ist als die geprüften Ereignisse,
    misst sich selbst.
    """
    antwort = gnome.tastenkuerzel(gnome_vollstaendig())
    gesetzt = [s for s in antwort.schritte if "show-desktop" in s.befehl]

    assert len(gesetzt) == 1
    assert gesetzt[0].befehl[-1] == "['<Super>d']"


# ---------------------------------------------------------- Dateimanager


def test_doppelklick_prueft_die_erlaubten_werte():
    antwort = gnome.dateimanager_doppelklick(gnome_vollstaendig())
    assert antwort.stand is Stand.UMSETZBAR
    assert antwort.schritte[0].befehl[-1] == "'double'"


def test_doppelklick_ohne_nautilus():
    ohne = Attrappe(befehle={"gsettings"})
    antwort = gnome.dateimanager_doppelklick(ohne)
    assert antwort.stand is Stand.FEHLT


def test_doppelklick_wenn_nautilus_den_wert_nicht_mehr_kennt():
    """Vorsorge fuer den Fall, dass GNOME die Einstellung abschafft."""
    geaendert = Attrappe(
        befehle={"gsettings", "nautilus"},
        schemata={"org.gnome.nautilus.preferences": {"click-policy": ("single",)}},
    )
    antwort = gnome.dateimanager_doppelklick(geaendert)
    assert antwort.stand is Stand.UNGEPRUEFT
    assert not antwort.schritte


# ------------------------------------------------------------ Allgemein


def test_arcmenu_befehle_tragen_den_schemadir():
    """Der Bericht darf nichts versprechen, was das Anwenden nicht hält.

    Gefunden am 19.11.2026 beim ersten Lauf auf echtem GNOME: Die
    Erkennung fand ArcMenus Schema über --schemadir und meldete brav
    "Startmenü auf Layout Mint". Die erzeugten BEFEHLE trugen den
    Parameter aber nicht, und das Anwenden scheiterte mit "Kein
    derartiges Schema". 25 von 27 Schritten liefen, zwei nicht - und
    ausgerechnet die beiden, um die es geht.

    Ursache ist Debians Paket gnome-shell-extension-arc-menu (65-2),
    das sein Schema nach /usr/share/glib-2/schemas/ legt statt nach
    /usr/share/glib-2.0/schemas/.
    """
    antwort = gnome.startmenue_mit_programmliste(gnome_vollstaendig())
    assert antwort.stand is Stand.UMSETZBAR

    # Nur die gsettings-Aufrufe; der erste Schritt ist das Einschalten
    # der Erweiterung und braucht kein --schemadir.
    # Nur die ArcMenu-Aufrufe; der Hauptschalter geht an
    # org.gnome.shell und braucht kein --schemadir.
    gsettings_schritte = [
        s for s in antwort.schritte
        if s.befehl[0] == "gsettings" and ARCMENU in s.befehl
    ]
    assert gsettings_schritte, "Es wird gar nichts gesetzt"

    for schritt in gsettings_schritte:
        assert "--schemadir" in schritt.befehl, schritt.beschreibung
        stelle = schritt.befehl.index("--schemadir")
        assert schritt.befehl[stelle + 1] == ARCMENU_ORDNER
        # Reihenfolge zählt: --schemadir muss VOR "set" stehen.
        assert stelle < schritt.befehl.index("set")


def test_ohne_schemadir_kein_ueberfluessiger_parameter():
    """Liegt das Schema im Cache, bleibt der Aufruf schlank."""
    im_cache = Attrappe(
        befehle={"gsettings"},
        schemata={ARCMENU: {"menu-layout": ("Default", "Mint")}},
        schemadirs={},
    )
    antwort = gnome.startmenue_mit_programmliste(im_cache)
    for schritt in antwort.schritte:
        assert "--schemadir" not in schritt.befehl


def test_kein_schritt_ruft_eine_shell():
    """Befehle sind argv-Listen, nie Shell-Zeichenketten.

    Das Arbeitsverzeichnis heisst "eigene Daten" - mit Leerzeichen.
    Eine Shell-Zeichenkette ist genau die Stelle, an der das schiefgeht.
    """
    for schluessel, handler in gnome.HANDLER.items():
        antwort = handler(gnome_vollstaendig())
        for schritt in antwort.schritte:
            assert schritt.befehl[0] != "sh", schluessel
            assert schritt.befehl[0] != "bash", schluessel
            assert not any("&&" in teil for teil in schritt.befehl), schluessel


def test_jede_erweiterung_wird_auch_eingeschaltet():
    """Konfigurieren genügt nicht - die Erweiterung muss AN sein.

    Der schwerwiegendste Fund beim ersten Lauf auf echtem GNOME
    (19.11.2026): Das Backend setzte 27 Werte korrekt in dconf und
    schaltete keine einzige Erweiterung ein. enabled-extensions blieb
    leer, der Bildschirm zeigte unverändertes GNOME - und das Programm
    meldete "27 von 27 erledigt".

    Dieser Test prüft, dass jedes Merkmal, das auf einer Erweiterung
    beruht, sie auch aktiviert, und zwar als ERSTEN Schritt.
    """
    # ZWEI UMGEBUNGEN, WEIL ES ZWEI WEGE GIBT.
    #
    # Ohne die eigene Erweiterung greift FENSTERRahmen zu den
    # fremden; mit ihr zu sich selbst. Beide Wege müssen die
    # Erweiterung auch einschalten - genau das war der Fund vom
    # 19.11.2026.
    #
    # Das Startmenü fehlt in der zweiten Liste: Mit der eigenen
    # Erweiterung ist es SCHON_SO, weil die Leiste sie bereits
    # einschaltet. Zweimal dieselbe Erweiterung einzuschalten wäre
    # ein Schritt, der nichts tut.
    # OHNE die eigene Erweiterung bleiben zwei Merkmale, die zu einer
    # fremden greifen. Die Schreibtischsymbole stehen seit dem
    # 25.11.2026 nicht mehr dabei: Es gibt keinen Rueckfall auf DING
    # mehr, sie kommen nur noch aus der eigenen Erweiterung.
    auf_erweiterung = {
        "taskleiste_unten": "dash-to-panel@jderose9.github.com",
        "startmenue_mit_programmliste": "arcmenu@arcmenu.com",
    }
    # Mit der eigenen Erweiterung beruhen DREI Merkmale auf ihr:
    # Leiste (24.11.), Ecken (24.11.) und Schreibtischsymbole
    # (25.11.). Das Startmenue fehlt, weil es dann SCHON_SO ist -
    # die Leiste schaltet sie bereits ein.
    mit_eigener = {
        "taskleiste_unten": gnome.EIGENE_LEISTE,
        "fenster_an_den_rand": gnome.EIGENE_LEISTE,
        "schreibtisch_symbole": gnome.EIGENE_LEISTE,
    }
    for umgebung, liste in ((gnome_vollstaendig(), auf_erweiterung),
                            (gnome_mit_eigener_leiste(), mit_eigener)):
        for schluessel, uuid in liste.items():
            antwort = gnome.HANDLER[schluessel](umgebung)
            assert antwort.stand is Stand.UMSETZBAR, schluessel
            # Nur das EINSCHALTEN zaehlt. Die Leiste schaltet vorher
            # zwei fremde Erweiterungen ab, damit nicht zwei Leisten
            # uebereinanderliegen - das ist ein anderer Schritt.
            einschalten = [s.befehl for s in antwort.schritte
                           if s.befehl[:2] == ("gnome-extensions", "enable")]
            assert einschalten, f"{schluessel}: {uuid} wird nicht eingeschaltet"
            assert einschalten[0] == ("gnome-extensions", "enable", uuid), schluessel


def test_merkmale_ohne_erweiterung_schalten_nichts_ein():
    """Umgekehrt: Was ohne Erweiterung auskommt, fasst keine an."""
    for schluessel in ("fensterknoepfe_rechts", "alt_tab_einzelne_fenster",
                       "dateimanager_doppelklick", "dateimanager_liste"):
        antwort = gnome.HANDLER[schluessel](gnome_vollstaendig())
        for schritt in antwort.schritte:
            assert schritt.befehl[0] != "gnome-extensions", schluessel


def test_startknopf_bekommt_ein_eigenes_symbol():
    """Custom_Icon UND Pfad - eins allein wirkt nicht.

    menu-button-icon ist ein Enum (Menu_Icon, Distro_Icon,
    Custom_Icon). custom-menu-button-icon wird nur gelesen, wenn der
    Modus auf Custom_Icon steht. Nur den Pfad zu setzen bliebe
    wirkungslos, und zwar ohne Fehlermeldung.
    """
    antwort = gnome.startmenue_mit_programmliste(gnome_vollstaendig())
    werte = {s.befehl[-2]: s.befehl[-1] for s in antwort.schritte if s.befehl[0] == "gsettings"}
    assert werte.get("menu-button-icon") == "'Custom_Icon'"
    assert "custom-menu-button-icon" in werte
    assert werte["custom-menu-button-icon"].endswith("menuesymbol.png'")


def test_startknopf_traegt_das_graue_symbol_nicht_das_bunte():
    """In der Leiste grau, in der Programmliste bunt.

    Stephan am 19.11.2026: Das graue Symbol passt besser zu Uhr und
    Systemsymbolen am anderen Ende der Leiste. Die Menüeinträge
    behalten das bunte - sie stehen zwischen anderen Programmen, und
    dort ist Farbe das Übliche.

    Der Test hält beide auseinander: Würde irgendwann wieder dieselbe
    Datei für beides genommen, fiele es hier auf und nicht erst auf
    dem Bildschirm.
    """
    assert gnome.menuesymbol() != gnome.startknopf_symbol()
    assert gnome.menuesymbol().endswith("menuesymbol.png")
    assert gnome.startknopf_symbol().endswith("startknopf.png")


def test_beide_symbole_liegen_wirklich_im_paket():
    """Ein Pfad auf eine fehlende Datei ergäbe einen leeren Knopf."""
    from pathlib import Path

    assert Path(gnome.startknopf_symbol()).is_file()
    assert Path(gnome.menuesymbol()).is_file()


def test_punkteraster_und_aktivitaeten_sind_aus():
    """Beide öffnen GNOMEs Übersicht - genau das, wovon wir wegführen.

    Zwei Startknöpfe nebeneinander, die Verschiedenes tun, sind
    schlimmer als keiner.
    """
    antwort = gnome.taskleiste_unten(gnome_vollstaendig())
    elemente = [s for s in antwort.schritte if s.befehl[-2] == "panel-element-positions"]
    assert elemente, "Die Leisten-Aufteilung wird gar nicht gesetzt"
    wert = elemente[0].befehl[-1]
    assert '"element":"showAppsButton","visible":false' in wert
    assert '"element":"activitiesButton","visible":false' in wert


def test_leiste_ist_durchsichtig():
    antwort = gnome.taskleiste_unten(gnome_vollstaendig())
    werte = {s.befehl[-2]: s.befehl[-1] for s in antwort.schritte if s.befehl[0] == "gsettings"}
    # Ohne den Schalter greift der Wert nicht - dash-to-panel nimmt
    # dann die Farbe des Themas.
    assert werte.get("trans-use-custom-opacity") == "true"
    assert 0.0 <= float(werte["trans-panel-opacity"]) <= 0.3


@pytest.mark.skipif(
    shutil.which("magick") is None,
    reason="ImageMagick fehlt - der CI-Lauf installiert es,\nlokal ist der Test dann uebersprungen statt rot",
)
@pytest.mark.parametrize("hole", [gnome.startknopf_symbol, gnome.menuesymbol])
def test_symbole_haben_durchsichtige_ecken(hole):
    """Sonst sitzt ein weißes Quadrat in der Leiste.

    Gemeldet von Stephan am 19.11.2026: "Das Icon hat weiße Ecken."
    Die Vorlage war ein PNG ohne Alphakanal - die abgerundeten Ecken
    waren weiß ausgemalt, was auf einer fast durchsichtigen Leiste
    sofort auffällt.

    Geprüft werden beide Symbole: Das graue kam später dazu, und eine
    zweite Datei ist eine zweite Gelegenheit für denselben Fehler.
    """
    import subprocess
    from pathlib import Path

    pfad = Path(hole())
    assert pfad.is_file()

    ergebnis = subprocess.run(
        ["magick", str(pfad), "-format", "%[pixel:p{1,1}]", "info:"],
        capture_output=True,
        text=True,
    )
    if ergebnis.returncode != 0:
        pytest.skip("ImageMagick nicht vorhanden")
    # Die Ecke muss vollständig durchsichtig sein.
    assert "a(0,0,0,0)" in ergebnis.stdout, ergebnis.stdout


# ----------------------------------------------------- Die zwei Stile


def test_stil_rand_setzt_symbole_an_den_rand():
    antwort = gnome.taskleiste_unten(gnome_vollstaendig())
    wert = [s for s in antwort.schritte if s.befehl[-2] == "panel-element-positions"][0].befehl[-1]
    assert '"element":"taskbar","visible":true,"position":"stackedTL"' in wert


def test_stil_zentriert_auf_dem_bildschirm():
    """centerMonitor, nicht centerBox.

    centerBox zentriert zwischen den Nachbarelementen, nicht auf dem
    Bildschirm - bei einer Uhr rechts säße die Leiste sichtbar schief.
    """
    umgebung = gnome_vollstaendig()
    umgebung.stil = "zentriert"
    antwort = gnome.taskleiste_unten(umgebung)
    wert = [s for s in antwort.schritte if s.befehl[-2] == "panel-element-positions"][0].befehl[-1]
    assert '"element":"taskbar","visible":true,"position":"centerMonitor"' in wert


def test_stil_rand_waehlt_mint():
    antwort = gnome.startmenue_mit_programmliste(gnome_vollstaendig())
    gesetzt = [s for s in antwort.schritte if s.befehl[-2] == "menu-layout"][0]
    assert gesetzt.befehl[-1] == "'Mint'"


def test_stil_zentriert_waehlt_eleven():
    """Nur hier ist Eleven richtig - als Vorgabe wäre es falsch.

    Eleven versteckt die Programmliste hinter einem Knopf. Wer den
    Windows-11-Stil ausdrücklich wählt, will genau das; wer nichts
    wählt, bekommt die Liste sofort.
    """
    umgebung = gnome_vollstaendig()
    umgebung.stil = "zentriert"
    antwort = gnome.startmenue_mit_programmliste(umgebung)
    gesetzt = [s for s in antwort.schritte if s.befehl[-2] == "menu-layout"][0]
    assert gesetzt.befehl[-1] == "'Eleven'"


def test_fehlende_menuesymbole_werden_gemeldet():
    """Ein Menü mit halben Symbolen sieht nach Fehler aus."""
    ohne = Attrappe(
        befehle={"gsettings"},
        schemata={ARCMENU: {"menu-layout": ("Default", "Mint")}},
        dateien=set(),
    )
    antwort = gnome.startmenue_mit_programmliste(ohne)
    assert "adwaita-icon-theme-legacy" in antwort.hinweis


def test_startknopf_wandert_mit_der_leiste():
    """Er gehört dorthin, wo auch die Symbole sind.

    Sonst steht er allein in der Ecke, während alles andere in der
    Mitte sitzt - gemeldet von Stephan am 19.11.2026.

    Der Weg führt NICHT über ArcMenus 'Center': Das legt den Knopf in
    dash-to-panels centerBox, und die ist rechts gestapelt - der Knopf
    landete dann vor der Uhr. Stattdessen bleibt er in der leftBox,
    und die wandert gemeinsam mit der Fensterliste.
    """
    for stil, erwartet in (("rand", "stackedTL"), ("zentriert", "centerMonitor")):
        umgebung = gnome_vollstaendig()
        umgebung.stil = stil

        menue = gnome.startmenue_mit_programmliste(umgebung)
        werte = {s.befehl[-2]: s.befehl[-1] for s in menue.schritte if s.befehl[0] == "gsettings"}
        assert werte["position-in-panel"] == "'Left'", stil

        leiste = gnome.taskleiste_unten(umgebung)
        aufteilung = [s for s in leiste.schritte if s.befehl[-2] == "panel-element-positions"][0].befehl[-1]
        assert f'"element":"leftBox","visible":true,"position":"{erwartet}"' in aufteilung, stil
        assert f'"element":"taskbar","visible":true,"position":"{erwartet}"' in aufteilung, stil


def test_hauptschalter_kommt_vor_dem_einschalten():
    """disable-user-extensions legt ALLE Erweiterungen still.

    Steht er auf true, bleibt jede Erweiterung bei
    "Status: INITIALIZED" - eingetragen, geladen, aber nicht aktiv.
    Gefunden am 19.11.2026: "37 von 37 erledigt" und auf dem
    Bildschirm unverändertes GNOME.

    Er muss VOR dem Einschalten der einzelnen Erweiterungen kommen.
    """
    # Jedes Merkmal in beiden Umgebungen - geprüft wird nur dort, wo
    # überhaupt eine Erweiterung angefasst wird. So bleibt der Test
    # richtig, wenn ein Merkmal den Weg wechselt: Genau das ist am
    # 24.11.2026 mit fenster_an_den_rand geschehen.
    geprueft = 0
    for umgebung in (gnome_vollstaendig(), gnome_mit_eigener_leiste()):
        for schluessel in gnome.HANDLER:
            befehle = [s.befehl for s in gnome.HANDLER[schluessel](umgebung).schritte]
            einschalten = [i for i, b in enumerate(befehle)
                           if b[0] == "gnome-extensions"]
            if not einschalten:
                continue
            hauptschalter = [i for i, b in enumerate(befehle)
                             if "disable-user-extensions" in b]
            assert hauptschalter, f"{schluessel}: Hauptschalter fehlt"
            assert hauptschalter[0] < einschalten[0], schluessel
            assert befehle[hauptschalter[0]][-1] == "false"
            geprueft += 1
    assert geprueft >= 4, f"nur {geprueft} Merkmale geprüft - zu wenig"


def test_hintergrund_haengt_am_stil():
    from fensterrahmen.gnome import hintergrund

    # Für die vertrauten Stile das erste der mitgelieferten Motive,
    # hell und dunkel getrennt - GNOME 48 führt beide Felder, und
    # dort dasselbe Bild einzutragen wäre eine verschenkte Hälfte.
    #
    # Die Endung kommt aus HELL/DUNKEL und steht hier nicht ein
    # zweites Mal: Am 05.12.2026 wurden die Bilder von PNG auf JPEG
    # umgestellt, und ein hier eingetipptes ".png" hätte den Test
    # rot gemacht, ohne dass etwas kaputt war.
    from fensterrahmen.hintergruende import DUNKEL, HELL

    assert hintergrund("rand").endswith(HELL)
    assert hintergrund("zentriert").endswith(HELL)
    assert hintergrund("rand", dunkel=True).endswith(DUNKEL)

    # KEIN BILD FÜR DEN STIL "ORIGINAL", seit dem 05.12.2026.
    #
    # Hier lag ein eigenes Bild im Paket. Es hatte 1672×941 und war
    # auf einem 4K-Schirm sichtbar weich; Stephan hat es verworfen.
    # „original" heißt „so wie GNOME es meint" – dann ist GNOMEs
    # eigenes Bild die richtige Antwort, und das bekommt man, indem
    # man nichts setzt.
    assert hintergrund("original") is None
    assert hintergrund("original", dunkel=True) is None


def test_eigene_wahl_wird_nicht_ueberschrieben():
    """Gemeldet von Stephan: »Dann erscheinen nicht die eingestellten
    Wallpaper.«

    »anwenden« setzte den Hintergrund bei jedem Lauf neu – auch wenn
    längst eines der mitgelieferten Motive gewählt war. Ein Vorschlag
    darf einmal gemacht werden; ihn bei jedem Lauf zu wiederholen ist
    keine Voreinstellung mehr, sondern eine Korrektur des Benutzers.
    """
    from fensterrahmen.gnome import darf_setzen, hintergrund

    # Eines von uns: darf durch das aktuelle ersetzt werden.
    assert darf_setzen(f"'file://{hintergrund('rand')}'")

    # Gar keines: ein Vorschlag ist willkommen.
    assert darf_setzen("")
    assert darf_setzen("''")

    # Zeigt ins Leere - GNOME zeigt sonst die Grundfarbe, meist
    # Weiß, und sagt nicht warum. Genau das stand in Stephans
    # Sicherung: ein Pfad nach /opt/fensterwechsel.
    assert darf_setzen("'file:///opt/fensterwechsel/bilder/weg.png'")

    # ABER: Ein fremdes Bild, das es gibt, bleibt stehen. Sonst
    # bekäme der Benutzer bei jedem Wechsel ein anderes. Als
    # vorhandene Datei dient diese Testdatei selbst - sie ist
    # garantiert da und garantiert nicht von uns.
    assert not darf_setzen(f"'file://{__file__}'")


def test_hintergrundbilder_liegen_im_paket():
    """Was hintergrund() nennt, muss es auch geben.

    Geprüft werden nur die Stile, die überhaupt ein Bild liefern.
    „original" gehört seit dem 05.12.2026 nicht dazu – dort kommt
    bewusst None, siehe test_hintergrund_haengt_am_stil.
    """
    from pathlib import Path

    from fensterrahmen.gnome import hintergrund

    geprueft = 0
    for stil in ("rand", "zentriert"):
        for dunkel in (False, True):
            pfad = hintergrund(stil, dunkel=dunkel)
            assert pfad is not None, stil
            assert Path(pfad).is_file(), f"{stil}, dunkel={dunkel}"
            geprueft += 1
    assert geprueft == 4


def test_ohne_bild_wird_der_hintergrund_nicht_angefasst():
    """»file://None« ist der Fehler, der hier lauert.

    hintergrund() darf None liefern – für den Stil „original" und
    wenn die Motive nicht installiert sind. Wer das nicht abfängt,
    schreibt die Zeichenkette »file://None« in dconf. GNOME nimmt
    sie klaglos an und zeigt die Grundfarbe: ein weißer oder
    schwarzer Schreibtisch, ohne eine einzige Fehlermeldung.

    Deshalb wird hier nicht geprüft, dass der richtige Pfad gesetzt
    wird, sondern dass GAR NICHTS gesetzt wird.
    """
    from fensterrahmen import gnome as g

    umgebung = gnome_vollstaendig()
    umgebung.stil = g.ORIGINAL_STIL

    assert g._hintergrundschritte(umgebung) == ()


def test_hintergrund_wird_hell_und_dunkel_gesetzt():
    """GNOME 48 führt zwei Bilder - picture-uri und picture-uri-dark.

    Wer nur das erste setzt, sieht im Dunkelmodus weiter das alte.
    Wieder eine Einstellung, die gesetzt aussieht und nicht wirkt.
    """
    antwort = gnome.taskleiste_unten(gnome_vollstaendig())
    gesetzt = {s.befehl[-2] for s in antwort.schritte if s.befehl[0] == "gsettings"}
    assert "picture-uri" in gesetzt
    assert "picture-uri-dark" in gesetzt


# --------------------------------------------------- Wo die Leiste sitzt


@pytest.mark.parametrize(
    "leiste,erwartet",
    [("unten", "BOTTOM"), ("oben", "TOP"), ("links", "LEFT"), ("rechts", "RIGHT")],
)
def test_leiste_an_allen_vier_raendern(leiste, erwartet):
    """Geprüft gegen dash-to-panels Quelltext: BOTTOM = 'BOTTOM'."""
    umgebung = gnome_vollstaendig()
    umgebung.leiste = leiste
    antwort = gnome.taskleiste_unten(umgebung)
    werte = {s.befehl[-2]: s.befehl[-1] for s in antwort.schritte if s.befehl[0] == "gsettings"}
    assert werte["panel-positions"] == '{"0":"' + erwartet + '"}'
    # Die Markierung offener Fenster gehört an dieselbe Kante.
    assert werte["dot-position"] == f"'{erwartet}'"


def test_senkrechte_leiste_ist_breiter():
    """Bei 44 Pixeln wäre die Uhr abgeschnitten - sie steht dort
    übereinander statt nebeneinander."""
    from fensterrahmen.gnome import leistenbreite

    assert leistenbreite("unten") == leistenbreite("oben") == 44
    assert leistenbreite("links") == leistenbreite("rechts") == 64


def test_monitorschluessel_wird_uebernommen():
    """dash-to-panel ersetzt "0" durch die Kennung des Monitors.

    Gefunden am 19.11.2026: Die Leiste blieb unten, obwohl "links"
    gesetzt war. In dconf stand {"RHT-0x00000000":"BOTTOM"} - mein
    {"0":"LEFT"} war samt Wert verworfen. Der dokumentierte Rückfall
    auf den Index gilt nur beim Lesen.
    """
    umgebung = gnome_vollstaendig()
    umgebung.leiste = "links"
    umgebung.werte = {
        "org.gnome.shell.extensions.dash-to-panel.panel-positions":
            '\'{"RHT-0x00000000":"BOTTOM"}\'',
    }
    antwort = gnome.taskleiste_unten(umgebung)
    werte = {s.befehl[-2]: s.befehl[-1] for s in antwort.schritte if s.befehl[0] == "gsettings"}

    assert werte["panel-positions"] == '{"RHT-0x00000000":"LEFT"}'
    assert "RHT-0x00000000" in werte["panel-sizes"]
    assert "RHT-0x00000000" in werte["panel-element-positions"]


def test_ohne_vorherigen_wert_bleibt_null():
    """Beim allerersten Lauf hat dash-to-panel noch nie gespeichert."""
    umgebung = gnome_vollstaendig()
    umgebung.werte = {}
    antwort = gnome.taskleiste_unten(umgebung)
    werte = {s.befehl[-2]: s.befehl[-1] for s in antwort.schritte if s.befehl[0] == "gsettings"}
    assert werte["panel-positions"].startswith('{"0":')


def test_startsymbol_passt_zur_leistenstaerke():
    """Fest 26 Pixel fielen neben den anderen Symbolen ab.

    Gemeldet am 19.11.2026: "bis auf das FENSTERRahmen Icon sind
    alle anderen größer". Bei einer senkrechten Leiste mit 64 Pixeln
    wäre der Unterschied noch deutlicher.
    """
    from fensterrahmen.gnome import leistenbreite, startsymbol_groesse

    for leiste in ("unten", "oben", "links", "rechts"):
        groesse = startsymbol_groesse(leiste)
        # Es muss in die Leiste passen und darf nicht verschwinden.
        assert groesse < leistenbreite(leiste), leiste
        assert groesse > leistenbreite(leiste) * 0.5, leiste


def test_versionsmeldung_wird_abgeschaltet():
    """Sie erschien bei jedem Umstellen - und schuld war zurueck.

    update-notifier-project-version liegt unter /org/gnome/shell/,
    und das Zurückholen leert genau diesen Bereich. Danach hält
    ArcMenu sich für frisch installiert.
    """
    antwort = gnome.startmenue_mit_programmliste(gnome_vollstaendig())
    werte = {s.befehl[-2]: s.befehl[-1] for s in antwort.schritte if s.befehl[0] == "gsettings"}
    assert werte.get("update-notifier-enabled") == "false"


# ===================================================================
# DIE EIGENE LEISTE HAT VORRANG
#
# Gemeldet von Stephan am 19.11.2026: "Beim erneuten Anmelden haben
# wir wieder 2 Leisten übereinander."
#
# Die Ursache war kein Fehler, sondern ein Widerspruch: FENSTERRahmen
# schaltete dash-to-panel ein, weil die Taskleiste eines der neun
# Merkmale ist – und die eigene Erweiterung lief daneben auch. Jedes
# Umstellen brachte beide zurück.
# ===================================================================


def test_eigene_leiste_schaltet_die_fremde_ab():
    """Abschalten, nicht übergehen.

    Wer FENSTERRahmen schon einmal mit dash-to-panel benutzt hat, hat
    es in enabled-extensions stehen. Es nur nicht einzuschalten ließe
    beide Leisten nebeneinander laufen – genau der gemeldete Fall.
    """
    antwort = gnome.taskleiste_unten(gnome_mit_eigener_leiste())
    befehle = [s.befehl for s in antwort.schritte]

    assert (
        "gnome-extensions",
        "disable",
        "dash-to-panel@jderose9.github.com",
    ) in befehle


def test_eigene_leiste_schaltet_auch_arcmenu_ab():
    """Das Startmenü steckt in derselben Erweiterung.

    ArcMenus Knopf sitzt in der oberen Leiste, und die blendet die
    eigene Erweiterung aus: Er wäre eingeschaltet und unsichtbar.
    """
    antwort = gnome.taskleiste_unten(gnome_mit_eigener_leiste())
    befehle = [s.befehl for s in antwort.schritte]

    assert ("gnome-extensions", "disable", "arcmenu@arcmenu.com") in befehle


def test_eigene_leiste_wird_eingeschaltet():
    antwort = gnome.taskleiste_unten(gnome_mit_eigener_leiste())
    befehle = [s.befehl for s in antwort.schritte]

    assert ("gnome-extensions", "enable", gnome.EIGENE_LEISTE) in befehle


def test_eigene_leiste_setzt_nichts_an_dash_to_panel():
    """Keine Einstellung an einer Erweiterung, die gerade ausgeht.

    Sie wäre wirkungslos – und damit genau die Art Zeile, an der
    dieses Programm sich schon dreimal verschluckt hat.
    """
    antwort = gnome.taskleiste_unten(gnome_mit_eigener_leiste())
    schemata = [s.befehl[2] for s in antwort.schritte if s.befehl[0] == "gsettings"]

    assert not any("dash-to-panel" in s for s in schemata)


def test_eigene_leiste_sagt_dass_der_leistenplatz_nicht_wirkt():
    """Lieber eine Lücke im Bericht als eine stille Nichtwirkung.

    Die eigene Leiste sitzt bisher immer unten. Würde „--leiste links“
    kommentarlos durchlaufen, stünde am Ende „erledigt“ und die Leiste
    säße weiter unten.
    """
    antwort = gnome.taskleiste_unten(gnome_mit_eigener_leiste(leiste="links"))

    assert "links" in antwort.hinweis
    assert antwort.stand is Stand.UMSETZBAR


def test_eigene_leiste_sagt_dass_der_stil_nicht_wirkt():
    antwort = gnome.taskleiste_unten(gnome_mit_eigener_leiste(stil="zentriert"))

    assert "Stile" in antwort.hinweis


def test_ohne_eigene_leiste_bleibt_alles_wie_vorher():
    """Der alte Weg darf sich nicht verändert haben.

    Wer die eigene Erweiterung nicht installiert hat, bekommt
    dash-to-panel wie bisher – samt seiner Einstellungen.
    """
    antwort = gnome.taskleiste_unten(gnome_vollstaendig())
    befehle = [s.befehl for s in antwort.schritte]
    schemata = [s.befehl[2] for s in antwort.schritte if s.befehl[0] == "gsettings"]

    assert (
        "gnome-extensions",
        "enable",
        "dash-to-panel@jderose9.github.com",
    ) in befehle
    assert any("dash-to-panel" in s for s in schemata)
    assert not any(b[:2] == ("gnome-extensions", "disable") for b in befehle)


def test_startmenue_kommt_aus_der_eigenen_erweiterung():
    """Nicht zweimal dasselbe einschalten.

    Alles Nötige steht schon im Taskleisten-Merkmal; hier wäre es
    derselbe Schritt ein zweites Mal.
    """
    antwort = gnome.startmenue_mit_programmliste(gnome_mit_eigener_leiste())

    assert antwort.stand is Stand.SCHON_SO
    assert not antwort.schritte


def test_hintergrundbild_kommt_auf_beiden_wegen():
    """Der Hintergrund gehört zum Stil, nicht zur Leiste.

    Er darf nicht davon abhängen, welcher Unterbau gerade läuft.
    """
    for umgebung in (gnome_vollstaendig(), gnome_mit_eigener_leiste()):
        werte = {
            s.befehl[-2]: s.befehl[-1]
            for s in gnome.taskleiste_unten(umgebung).schritte
            if s.befehl[0] == "gsettings"
        }
        assert "picture-uri" in werte
        assert "picture-uri-dark" in werte, "Im Dunkelmodus bliebe das alte Bild"


def test_ohne_eigene_erweiterung_keine_schreibtischsymbole():
    """Kein Rückfall auf DING - und das muss der Bericht auch sagen.

    Bis zum 25.11.2026 griff dieses Merkmal zu
    ding@rastersoft.com. Seither kommt es aus der eigenen
    Erweiterung, und ohne sie gibt es nichts.

    Ein stilles FEHLT ohne Hinweis wäre hier das Schlechteste: Der
    Benutzer sähe einen leeren Schreibtisch und keinen Grund.
    """
    antwort = gnome.HANDLER["schreibtisch_symbole"](gnome_vollstaendig())

    assert antwort.stand is Stand.FEHLT
    assert antwort.hinweis, "Ein FEHLT ohne Begründung hilft niemandem"
    assert "erweiterung/installieren.sh" in antwort.hinweis


def test_kuerzel_bekommen_den_vollen_pfad():
    """Sonst geht die Taste ins Leere – wortlos.

    Ein eigenes Tastenkürzel startet nicht die Anmelde-Shell,
    sondern der Sitzungsdienst, und dessen PATH ist ein anderer.
    Nach einer Benutzerinstallation liegt `fensterrahmen` in
    ~/.local/bin – in der Login-Shell drin, im Umfeld des Dienstes
    nicht zwingend. Gefunden am 07.12.2026 in der Debian-VM.
    """
    from fensterrahmen.gnome import _mit_vollem_pfad

    # Ein Programm, das es auf jedem Linux gibt.
    assert _mit_vollem_pfad("ls").startswith("/")
    assert _mit_vollem_pfad("ls").endswith("/ls")

    # MIT ARGUMENTEN: Nur das erste Wort wird ersetzt. Wer den
    # ganzen Aufruf durch which() schickt, bekommt None – und das
    # Kürzel hieße dann „fensterrahmen wechseln" ohne Pfad.
    assert _mit_vollem_pfad("ls -la").endswith("/ls -la")

    # Was es nicht gibt, bleibt stehen: Das ist der Zustand von
    # vorher und nicht schlechter. Etwa, wenn das Rezept auf einem
    # Rechner läuft, auf dem erst noch installiert wird.
    assert _mit_vollem_pfad("gibtsnichtxyz wechseln") == "gibtsnichtxyz wechseln"
