"""Tests fuer die Kommandozeile.

Der wichtigste Test hier ist test_anwenden_ohne_wirklich_aendert_nichts.
Bei einem Programm, das die Oberflaeche umbaut, ueber die der Benutzer
es bedient, ist der Trockenlauf keine Bequemlichkeit, sondern die
Voraussetzung zum Zustimmen.
"""

from __future__ import annotations

import subprocess

import pytest

from fensterrahmen.__main__ import main


def test_version(capsys):
    with pytest.raises(SystemExit) as abbruch:
        main(["--version"])
    assert abbruch.value.code == 0
    assert capsys.readouterr().out.strip()


def test_bericht_laeuft_ohne_desktop(capsys):
    """--desktop ersetzt die Erkennung - so laeuft es auch in der CI."""
    assert main(["bericht", "--desktop", "gnome"]) == 0
    ausgabe = capsys.readouterr().out
    assert "GNOME" in ausgabe
    assert "Taskleiste" in ausgabe


def test_desktop_vor_und_nach_dem_unterbefehl(capsys):
    """Beide Reihenfolgen müssen gehen.

    Nur am Hauptparser wäre "bericht --desktop plasma" - die
    naheliegendere Schreibweise - ein Fehler mit unverständlicher
    Meldung.
    """
    assert main(["bericht", "--desktop", "gnome"]) == 0
    erste = capsys.readouterr().out
    assert main(["--desktop", "gnome", "bericht"]) == 0
    zweite = capsys.readouterr().out
    assert erste == zweite


def test_unbekannter_desktop_wird_abgewiesen():
    with pytest.raises(SystemExit):
        main(["bericht", "--desktop", "windows"])


#: Was einen Zustand VERAENDERT. Alles andere liest nur.
SCHREIBENDE_BEFEHLE = (
    ("gsettings", "set"),
    ("gsettings", "reset"),
    ("dconf", "write"),
    ("dconf", "load"),
    ("dconf", "reset"),
    ("gnome-extensions", "enable"),
    ("gnome-extensions", "disable"),
)


def test_anwenden_ohne_wirklich_aendert_nichts(capsys, monkeypatch):
    """Der Trockenlauf darf nichts verändern.

    Geprüft wird das scharf: subprocess.run wird ersetzt, und jeder
    SCHREIBENDE Befehl bringt den Test zum Scheitern.

    LESEN IST ERLAUBT, und das ist der Unterschied zur ersten
    Fassung. Die verbot jeden Unterprozess - das ging nur, solange
    der Test gegen Plasma lief, wo der Bericht sich mit shutil.which
    begnügt. Das GNOME-Backend fragt gsettings, was eingestellt ist;
    ohne diese Abfrage gäbe es gar keinen Bericht. Ein Verbot des
    Lesens hätte also nicht den Trockenlauf geprüft, sondern ihn
    unmöglich gemacht.
    """
    import subprocess as sp

    echt = sp.run

    def wachen(befehl, *args, **kwargs):
        teile = list(befehl) if isinstance(befehl, (list, tuple)) else [str(befehl)]
        for erstes, zweites in SCHREIBENDE_BEFEHLE:
            if teile[:2] == [erstes, zweites]:
                raise AssertionError(
                    f"Der Trockenlauf hat geschrieben: {' '.join(teile)}"
                )
        return echt(befehl, *args, **kwargs)

    monkeypatch.setattr("fensterrahmen.__main__.subprocess.run", wachen)

    assert main(["anwenden", "--desktop", "gnome"]) == 0
    ausgabe = capsys.readouterr().out
    assert "TROCKENLAUF" in ausgabe
    assert "--wirklich" in ausgabe


def test_trockenlauf_zeigt_die_vollstaendigen_befehle(capsys):
    """Zustimmen kann nur, wer sieht, wozu."""
    main(["anwenden", "--desktop", "gnome"])
    ausgabe = capsys.readouterr().out
    assert "gsettings" in ausgabe


def test_erklaeren_nennt_jedes_merkmal(capsys):
    from fensterrahmen.merkmale import KATALOG

    assert main(["erklaeren"]) == 0
    ausgabe = capsys.readouterr().out
    for merkmal in KATALOG:
        assert merkmal.titel in ausgabe


def test_ohne_unterbefehl_ist_ein_fehler():
    with pytest.raises(SystemExit):
        main([])


def test_zurueck_laesst_die_menueeintraege_stehen(tmp_path, monkeypatch, capsys):
    """Sonst zieht man die Tür hinter sich zu.

    Gemeldet von Stephan am 19.11.2026: "Wenn ich auf Gnome
    umschalte, dann brauche ich auch den Wechsler zurück unter
    Gnome." Der erste Entwurf löschte die Einträge beim Zurückholen -
    danach blieb nur das Terminal, und wer dieses Programm benutzt,
    sucht gerade keins.

    Die Einträge sind das Bedienelement, nicht ein Nebenprodukt des
    Zustands.
    """
    from fensterrahmen import stand as stand_modul

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))

    # Sicherung mit dconf-Abzug vortäuschen.
    sicherung = tmp_path / "fensterrahmen" / "sicherung"
    sicherung.mkdir(parents=True)
    (sicherung / "dconf-vorher.ini").write_text("[org/gnome/shell]\n")

    stand_modul.lege_menueeintraege_an("/irgendwo/icon.png", "GNOME", "rand")
    vorher = sorted(p.name for p in (tmp_path / "applications").iterdir())
    assert vorher, "Vorbedingung: Einträge müssen existieren"

    def harmlos(befehl, **kwargs):
        return subprocess.CompletedProcess(befehl, 0, stdout="", stderr="")

    monkeypatch.setattr("fensterrahmen.sicherung.subprocess.run", harmlos)
    # Auch __main__ ruft dconf auf (Abzug der App-Ordner, Leeren der
    # Pfade). Fehlt es, bricht "zurueck" vorher ab - und genau die
    # Menueeintraege, um die es hier geht, werden dann nie
    # aufgefrischt. Derselbe Grund wie oben: Der Test soll das
    # Programm pruefen, nicht die Paketliste des Rechners.
    monkeypatch.setattr("fensterrahmen.__main__.subprocess.run", harmlos)

    main(["zurueck", "--desktop", "gnome"])

    nachher = {p.name for p in (tmp_path / "applications").iterdir()}
    # Der Weg zurück zum vertrauten Stil MUSS bleiben.
    assert any("stil-links" in n for n in nachher), "Kein Weg zurück"
    assert any("stil-mittig" in n for n in nachher), "Kein Weg zurück"
    # "GNOME zurück" verschwindet dagegen - man ist schon dort.
    assert not any("original" in n for n in nachher)
    assert "bleiben" in capsys.readouterr().out


def test_menue_entfernen_geht_ausdruecklich(tmp_path, monkeypatch, capsys):
    """Wer sie loswerden will, sagt es - und zwar ausdrücklich."""
    from fensterrahmen import stand as stand_modul

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    stand_modul.lege_menueeintraege_an("/irgendwo/icon.png", "GNOME", "rand")
    assert list((tmp_path / "applications").iterdir())

    main(["menue", "--entfernen"])
    assert not list((tmp_path / "applications").iterdir())


def test_menuenamen_bleiben_kurz():
    """Lange Namen werden im Startmenü abgeschnitten.

    Mit "FENSTERRahmen:" davor blieb von zwei Einträgen genau
    "FENSTERRahmen: Windows..." übrig - zweimal dasselbe, nicht
    unterscheidbar (Stephan, 19.11.2026, mit Bildschirmfoto).

    24 Zeichen ist die Grenze, ab der es in der Praxis eng wurde.
    """
    from fensterrahmen.stand import EINTRAEGE

    for _, name, *_ in EINTRAEGE:
        assert len(name) <= 24, f"{name!r} ist {len(name)} Zeichen lang"


def test_menuenamen_sind_am_anfang_unterscheidbar():
    """Was abgeschnitten wird, darf nicht das Wesentliche sein."""
    from fensterrahmen.stand import EINTRAEGE

    anfaenge = [name[:16] for _, name, *_ in EINTRAEGE]
    assert len(set(anfaenge)) == len(anfaenge), (
        f"Nicht unterscheidbar nach 16 Zeichen: {anfaenge}"
    )


def test_jeder_menueeintrag_wartet():
    """Sonst klappt das Terminalfenster zu, bevor man gelesen hat.

    Gemeldet von Stephan am 19.11.2026 beim Eintrag "Stand anzeigen":
    Fenster auf, Fenster zu, nichts gelesen. Betrifft alle vier -
    gerade die Meldung "abmelden und wieder anmelden" nach dem
    Umstellen muss jemand sehen können, sonst wartet er vergeblich
    auf eine Änderung.

    Gilt nur für unsere eigenen Befehle. Das Bildschirmfoto ruft die
    Shell über D-Bus, hat gar kein Terminalfenster und könnte darin
    auch nichts zeigen.
    """
    from fensterrahmen.stand import EINTRAEGE, EXTERNE_BEFEHLE

    for kennung, _, _, befehl, _ in EINTRAEGE:
        if kennung in EXTERNE_BEFEHLE:
            continue
        assert befehl is not None, kennung
        assert "--warten" in befehl, f"{kennung} wartet nicht"


def test_warten_haengt_an_allen_unterbefehlen(monkeypatch, capsys):
    """--warten muss überall angenommen werden, nicht nur beim Bericht."""
    eingaben = []
    monkeypatch.setattr("builtins.input", lambda *a: eingaben.append(a) or "")

    main(["bericht", "--desktop", "gnome", "--warten"])
    assert eingaben, "Es wurde nicht gewartet"


def test_ohne_warten_wird_nicht_gewartet(monkeypatch):
    def niemals(*args, **kwargs):
        raise AssertionError("Es wurde gewartet, obwohl --warten fehlt")

    monkeypatch.setattr("builtins.input", niemals)
    main(["bericht", "--desktop", "gnome"])


def test_zurueck_eintrag_nennt_den_desktop(tmp_path, monkeypatch):
    """"FW: Original" sagte niemandem, wohin es zurückgeht.

    Stephan fragte am 19.11.2026: "Was genau bedeutet FW: Original
    [...] und mir fehlt der Befehl FW: Gnome". Der Eintrag WAR der
    GNOME-Befehl - man sah es ihm nur nicht an.
    """
    from fensterrahmen.stand import lege_menueeintraege_an

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))

    for desktop, erwartet in (("GNOME", "FW: GNOME zurück"),
                              ("KDE Plasma", "FW: KDE Plasma zurück")):
        lege_menueeintraege_an("/irgendwo.png", desktop, "rand")
        inhalt = (tmp_path / "applications"
                  / "de.stephanlefty.FENSTERRahmen.original.desktop").read_text()
        assert f"Name={erwartet}" in inhalt, desktop


def test_kein_eintrag_heisst_wie_standard():
    """"Stand anzeigen" war zu nah an "Standard".

    Ein Eintrag, der nur anzeigt, darf nicht klingen wie einer, der
    etwas umstellt.
    """
    from fensterrahmen.stand import EINTRAEGE

    for _, name, *_ in EINTRAEGE:
        assert "Standard" not in name
        assert "Stand anzeigen" not in name


def test_abgeschaffte_eintraege_verschwinden(tmp_path, monkeypatch):
    """Eine Leiche im Menü ist schlimmer als ein Eintrag zu wenig.

    Wer eine ältere Fassung benutzt hat, hat noch den Eintrag "Stand
    anzeigen" im Menü. Beim nächsten Anlegen muss er weg - sonst
    klickt jemand darauf und bekommt einen Befehl, den es nicht mehr
    gibt.
    """
    from fensterrahmen.stand import (
        ABGESCHAFFT,
        eintrag_pfad,
        lege_menueeintraege_an,
    )

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    (tmp_path / "applications").mkdir(parents=True)

    # Eine Leiche aus einer älteren Fassung vortäuschen.
    alt = eintrag_pfad(ABGESCHAFFT[0])
    alt.write_text("[Desktop Entry]\nName=FW: Stand anzeigen\n")
    assert alt.is_file()

    lege_menueeintraege_an("/irgendwo.png", "GNOME", "rand")
    assert not alt.exists(), "Der abgeschaffte Eintrag steht noch da"


def test_nur_drei_umstell_eintraege():
    """Klassisch, modern, zurück - mehr Umstellwege braucht es nicht.

    Die vier Leistenplätze gab es zwischendurch als eigene Einträge
    und danach als einen Sammel-Eintrag zu dash-to-panels Dialog.
    Beides ist weg: Stephan hat gesehen, dass die Erweiterung den
    Positionswähler selbst mitbringt - auf Deutsch, mit vier Knöpfen,
    erreichbar per Rechtsklick auf die Leiste.

    "Also brauchen wir bei FENSTERRahmen nur klassisch, modern und
    Gnome." Ein Menüeintrag, der zu einer Tür führt, vor der man
    ohnehin steht, ist keiner.

    Das Bildschirmfoto zählt hier nicht mit: Es stellt nichts um,
    sondern schließt eine Lücke im System - seit GNOME 42 gibt es
    dafür kein Programm mehr, nur eine Taste.
    """
    from fensterrahmen.stand import EINTRAEGE, EXTERNE_BEFEHLE

    umstellen = {e[0] for e in EINTRAEGE} - set(EXTERNE_BEFEHLE)
    assert umstellen == {"stil-links", "stil-mittig", "original"}


def test_bildschirmfoto_ruft_die_shell_und_kein_programm():
    """Es gibt kein Programm, das wir aufrufen könnten.

    Seit GNOME 42 steckt das Bildschirmfoto in der Shell selbst und
    hat keine .desktop-Datei - deshalb taucht es in keiner
    Programmliste auf. Der Eintrag ruft die Shell über D-Bus.

    InteractiveScreenshot und nicht Screenshot: Das Erste öffnet das
    Aufnahmefenster mit der Auswahl Bereich / Fenster / Bildschirm,
    das Zweite knipst sofort. Wer auf ein Programmsymbol klickt,
    erwartet das Erste.
    """
    from fensterrahmen.stand import EXTERNE_BEFEHLE

    aufruf = EXTERNE_BEFEHLE["bildschirmfoto"]

    # Über das Portal, nicht über die Shell: Deren eigene Methode
    # InteractiveScreenshot weist fremde Aufrufer ab ("is not
    # allowed") - probiert am 19.11.2026 in der Debian-VM.
    assert "org.freedesktop.portal.Screenshot" in aufruf
    assert "org.gnome.Shell.Screenshot" not in aufruf, (
        "Die Shell lässt sich von fremden Programmen nicht direkt "
        "zum Bildschirmfoto auffordern"
    )

    # Der Unterschied zwischen "frag, was aufgenommen werden soll"
    # und "knips sofort".
    assert "interactive" in aufruf

    assert "gnome-screenshot" not in aufruf, (
        "Das alte Programm ist seit GNOME 42 abgelöst und in Debian 13 "
        "nicht installiert"
    )


def test_bildschirmfoto_oeffnet_kein_terminalfenster():
    """Es zeigt seine eigene Oberfläche und meldet nichts.

    Die Umstell-Einträge haben Terminal=true, weil sie berichten, was
    sie getan haben. Hier wäre ein schwarzes Fenster nur im Weg - und
    es stünde mit auf dem Bildschirmfoto.
    """
    from fensterrahmen.stand import EXTERNE_BEFEHLE, eintrag_text

    text = eintrag_text(
        "Bildschirmfoto", "Test", EXTERNE_BEFEHLE["bildschirmfoto"],
        "applets-screenshooter", terminal=False,
    )
    assert "Terminal=false" in text


def test_stil_eintraege_geben_keine_leiste_vor():
    """Wer den Stil wechselt, behält seinen Leistenplatz."""
    from fensterrahmen.stand import EINTRAEGE

    for kennung, _, _, befehl, _ in EINTRAEGE:
        if kennung.startswith("stil-"):
            assert "--leiste" not in befehl, kennung


def test_im_urzustand_nur_die_beiden_stile():
    """Ohne Leiste gibt es nichts zu verschieben, und "zurück" wäre
    ein Klick ins Leere - man ist schon dort."""
    from fensterrahmen.stand import ORIGINAL, passende_eintraege

    kennungen = {e[0] for e in passende_eintraege(ORIGINAL)}
    assert kennungen == {"stil-links", "stil-mittig"}


def test_nach_dem_umstellen_kommt_zurueck_dazu():
    from fensterrahmen.stand import passende_eintraege

    kennungen = {e[0] for e in passende_eintraege("rand")}
    assert "original" in kennungen


def test_stand_merkt_sich_beides(tmp_path, monkeypatch):
    from fensterrahmen.stand import lies_stand, schreibe_stand

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    schreibe_stand("zentriert", "links")
    assert lies_stand() == ("zentriert", "links")


def test_stand_ohne_datei_ist_original(tmp_path, monkeypatch):
    from fensterrahmen.stand import lies_stand

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "leer"))
    assert lies_stand() == ("original", "unten")


def test_gruppe_nimmt_alle_eintraege_auf():
    from fensterrahmen.stand import EINTRAEGE, gruppe_schritte

    schritte = gruppe_schritte("gnome")
    apps = [s for s in schritte if s[-2] == "apps"][0][-1]
    for kennung, *_ in EINTRAEGE:
        assert kennung in apps, kennung


def test_gruppe_nur_unter_gnome():
    """app-folders gibt es nur unter GNOME.

    Fuer jeden anderen Wert kommen keine Schritte heraus - sonst
    liefe ein gsettings-Aufruf ins Leere.
    """
    from fensterrahmen.stand import gruppe_schritte

    assert gruppe_schritte("irgendwas-anderes") == []


def test_gruppe_ueberschreibt_andere_nicht():
    """folder-children trägt auch System, Utilities und Eigenes.

    Die Liste zu überschreiben statt zu ergänzen würde all das
    mitreißen.
    """
    from fensterrahmen.stand import GRUPPE, gruppe_eintragen

    assert gruppe_eintragen(["System", "Utilities"]) == [
        "System", "Utilities", GRUPPE,
    ]
    # Schon drin: nichts zu tun.
    assert gruppe_eintragen(["System", GRUPPE]) is None


def test_anheften_erhaelt_name_und_icon():
    """Der Kern des Fehlers vom 19.11.2026.

    Der erste Versuch las nur die ids heraus und baute daraus eine
    neue Liste - dabei gingen name und icon verloren. Aus ArcMenus
    eigenem Eintrag wurde {'id': ...} ohne Namen, und die Oberfläche
    zeigte stattdessen den Kopf der Übersetzungsdatei an:
    "Project-Id-Version: Ar...".
    """
    from fensterrahmen.stand import anheften

    bestand = (
        "[{'id': 'firefox.desktop'}, "
        "{'id': 'gnome-extensions prefs arcmenu@arcmenu.com', "
        "'name': 'ArcMenu Settings', 'icon': 'ArcMenu_ArcMenuIcon'}]"
    )
    neu = anheften(bestand)

    assert "'name': 'ArcMenu Settings'" in neu, "name ist verloren gegangen"
    assert "'icon': 'ArcMenu_ArcMenuIcon'" in neu, "icon ist verloren gegangen"
    assert "firefox.desktop" in neu
    assert "stil-links" in neu


def test_anheften_doppelt_tut_nichts():
    from fensterrahmen.stand import EINTRAEGE, anheften, eintrag_pfad

    alle = "[" + ", ".join(
        "{'id': '" + eintrag_pfad(k).name + "'}" for k, *_ in EINTRAEGE
    ) + "]"
    assert anheften(alle) is None


def test_anheften_bei_leerer_liste():
    from fensterrahmen.stand import anheften

    for leer in ("[]", "@aa{ss} []"):
        neu = anheften(leer)
        assert neu.startswith("[{") and neu.endswith("}]"), leer


def test_doppelte_gruppen_werden_erkannt():
    """GNOME legt beim Zusammenfassen per Maus eine UUID-Gruppe an.

    Wer das von Hand gemacht hat, hat danach zwei Gruppen gleichen
    Namens nebeneinander (Stephan: "aber nicht sauber").
    """
    from fensterrahmen.stand import GRUPPE, fremde_dopplungen

    abzug = """[folders/19d2eb73-78d1-4206-9166-c43ccdd29541]
apps=['de.stephanlefty.FENSTERRahmen.original.desktop']
name='FENSTERRahmen'

[folders/System]
apps=['org.gnome.Logs.desktop']

[folders/fensterrahmen]
apps=['de.stephanlefty.FENSTERRahmen.stil-links.desktop']
"""
    gefunden = fremde_dopplungen(abzug)
    assert gefunden == ["19d2eb73-78d1-4206-9166-c43ccdd29541"]
    assert GRUPPE not in gefunden, "Die eigene Gruppe ist keine Dopplung"
    assert "System" not in gefunden, "Fremde Gruppen bleiben unberührt"


def test_keine_fremdmarke_in_der_oberflaeche():
    """Markennamen gehören nicht in Menüeinträge.

    Beschreibend ("für Leute, die von X umsteigen") ist zulässig -
    das ist eine Tatsachenbehauptung über die Zielgruppe. Als
    Produktbezeichnung wirkt es wie eine Herkunftsangabe, und das ist
    das Heikle. Eine Abkürzung hilft nicht: Wer eine Marke abkürzt,
    benutzt sie trotzdem.
    """
    from fensterrahmen.stand import EINTRAEGE

    verboten = ("windows", "win ", "win(", "win-", "microsoft")
    for kennung, name, beschreibung, *_ in EINTRAEGE:
        sichtbar = f"{name} {beschreibung}".lower()
        for wort in verboten:
            assert wort not in sichtbar, f"{kennung}: {wort!r} in {sichtbar!r}"


def test_keine_fremdmarke_in_den_merkmalen():
    """Dieselbe Regel für "fensterrahmen erklaeren"."""
    from fensterrahmen.merkmale import KATALOG

    for merkmal in KATALOG:
        text = f"{merkmal.titel} {merkmal.begruendung}".lower()
        assert "windows" not in text, merkmal.schluessel
        assert "microsoft" not in text, merkmal.schluessel


def test_index_wird_aufgefrischt():
    """Ohne update-desktop-database zeigt die Oberfläche alte Namen.

    Stephan am 19.11.2026: "Warum ist immer wieder die Übersicht hier
    zerschossen?" Die .desktop-Dateien zu schreiben genügt nicht -
    umbenannte Einträge erscheinen sonst unter ihrem früheren Namen,
    gelöschte bleiben stehen. Es sah aus, als habe das Programm sie
    kaputtgemacht; tatsächlich hatte es nur vergessen, Bescheid zu
    sagen.
    """
    from fensterrahmen.stand import index_auffrischen_befehl

    befehl = index_auffrischen_befehl()
    assert befehl[0] == "update-desktop-database"
    assert befehl[1].endswith("applications")


def test_tote_anheftungen_fliegen_raus():
    """Eine Anheftung auf eine gelöschte Datei wird zur leeren Kachel."""
    from fensterrahmen.stand import tote_anheftungen

    roh = (
        "[{'id': 'firefox.desktop'}, "
        "{'id': 'de.stephanlefty.FENSTERRahmen.bericht.desktop'}, "
        "{'id': 'de.stephanlefty.FENSTERRahmen.original.desktop'}]"
    )
    neu = tote_anheftungen(
        roh, {"de.stephanlefty.FENSTERRahmen.original.desktop"}
    )
    assert neu is not None
    assert "bericht" not in neu
    assert "original.desktop" in neu
    assert "firefox.desktop" in neu, "Fremde Einträge bleiben unberührt"


def test_tote_anheftungen_fasst_fremdes_nicht_an():
    """Auch wenn ein fremder Eintrag ins Leere zeigt - nicht unsere Sache."""
    from fensterrahmen.stand import tote_anheftungen

    roh = "[{'id': 'gibt-es-nicht.desktop'}]"
    assert tote_anheftungen(roh, set()) is None


def test_nur_stile_und_rueckweg_werden_angeheftet():
    """Sieben eigene Kacheln machen die Spalte unlesbar.

    Stephan am 19.11.2026 mit Bildschirmfoto: "links sind die Worte
    abgeschnitten" - aus "Dateien" wurde "ateien". Angeheftet gehört,
    was man oft braucht; wo die Leiste sitzt, stellt man einmal ein.
    """
    from fensterrahmen.stand import ANHEFTEN, EINTRAEGE, anheften

    assert ANHEFTEN == ("stil-links", "stil-mittig", "original")

    neu = anheften("[{'id': 'firefox.desktop'}]")
    assert neu.count("de.stephanlefty") == 3, neu
    assert "leiste-" not in neu, "Leisten-Einträge gehören nicht angeheftet"


def test_arcmenu_eintrag_fliegt_aus_den_anheftungen():
    """"ArcMenu-Einstellungen" gehört nicht ins Menü eines Umsteigers.

    Der Eintrag stand dort ab Werk und war an zwei Stellen kaputt:
    'icon' zeigte auf eine Datei, die es nirgends gibt, und 'name'
    fehlte zeitweise - dann erschien der Kopf der Übersetzungsdatei.

    Erst habe ich versucht, beides zu flicken. Stephan hatte die
    bessere Antwort (19.11.2026): "ArcMenü kann auch aus den
    angehefteten raus!" Was nicht da ist, kann auch nicht kaputt
    dargestellt werden.
    """
    from fensterrahmen.stand import entferne_arcmenu_eintrag

    roh = (
        "[{'id': 'org.gnome.Nautilus.desktop'}, "
        "{'id': 'gnome-extensions prefs arcmenu@arcmenu.com', "
        "'name': 'ArcMenu Settings', 'icon': 'ArcMenu_ArcMenuIcon'}, "
        "{'id': 'org.gnome.Terminal.desktop'}]"
    )
    neu = entferne_arcmenu_eintrag(roh)

    assert neu is not None
    assert "arcmenu@arcmenu.com" not in neu
    assert "ArcMenu_ArcMenuIcon" not in neu
    # Die anderen bleiben, in ihrer Reihenfolge.
    assert neu.index("Nautilus") < neu.index("Terminal")


def test_ohne_arcmenu_eintrag_keine_aenderung():
    """Nicht anfassen, was nicht da ist."""
    from fensterrahmen.stand import entferne_arcmenu_eintrag

    assert entferne_arcmenu_eintrag("[{'id': 'firefox.desktop'}]") is None


def test_letzter_eintrag_laesst_gueltige_liste_zurueck():
    """Ein Komma vor der schließenden Klammer wäre ungültig."""
    from fensterrahmen.stand import entferne_arcmenu_eintrag

    neu = entferne_arcmenu_eintrag(
        "[{'id': 'firefox.desktop'}, "
        "{'id': 'gnome-extensions prefs arcmenu@arcmenu.com'}]"
    )
    assert neu == "[{'id': 'firefox.desktop'}]"


def test_nur_stile_und_rueckweg_werden_angeheftet():
    """Sieben eigene Kacheln machen die Spalte unlesbar.

    Stephan am 19.11.2026 mit Bildschirmfoto: "links sind die Worte
    abgeschnitten" - aus "Dateien" wurde "ateien". Angeheftet gehört,
    was man oft braucht; wo die Leiste sitzt, stellt man einmal ein.
    """
    from fensterrahmen.stand import ANHEFTEN, EINTRAEGE, anheften

    assert ANHEFTEN == ("stil-links", "stil-mittig", "original")

    neu = anheften("[{'id': 'firefox.desktop'}]")
    assert neu.count("de.stephanlefty") == 3, neu
    assert "leiste-" not in neu, "Leisten-Einträge gehören nicht angeheftet"





def test_tipp_zum_verschieben_der_leiste(capsys, monkeypatch, tmp_path):
    """Erklären statt verdoppeln.

    dash-to-panel bringt den Positionswähler selbst mit - auf
    Deutsch, mit vier Knöpfen, per Rechtsklick erreichbar. Statt
    eigener Menüeinträge nennt das Programm den Weg dorthin
    (Stephan, 19.11.2026: "Nein wir erklären ihm lieber die Funktion
    auf der rechten Maustaste!").
    """
    from fensterrahmen.__main__ import _erklaere_leiste_verschieben

    _erklaere_leiste_verschieben()
    ausgabe = capsys.readouterr().out

    # Der Wortlaut stammt aus der Übersetzung der Erweiterung,
    # nicht aus dem Gedächtnis.
    assert "Rechtsklick" in ausgabe
    assert "Einstellungen für Dash to Panel" in ausgabe
