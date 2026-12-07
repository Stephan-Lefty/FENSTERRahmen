"""Die Kommandozeile.

Vier Befehle, und der Trockenlauf ist die Vorgabe:

    fensterrahmen bericht      Was ist, was waere zu tun (aendert nichts)
    fensterrahmen erklaeren    Warum jedes Merkmal da ist
    fensterrahmen anwenden     Jetzt wirklich (braucht --wirklich)
    fensterrahmen zurueck      Die Sicherung wieder einspielen

"anwenden" ohne --wirklich zeigt nur die Befehle. Das ist bei einem
Programm, das die Oberflaeche umbaut, ueber die man es bedient, keine
Hoeflichkeit, sondern die Voraussetzung zum Zustimmen.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

from . import __version__
from .backend import LEISTE_UNTEN, LEISTENPLAETZE, STIL_LINKS, STILE, Bericht, Stand
from .erkennung import BACKENDS, EchteUmgebung, erkenne_desktop, erstelle_bericht, unpassender_desktop
from .merkmale import KATALOG, finde
from .stand import (
    ORIGINAL,
    entferne_menueeintraege,
    lege_menueeintraege_an,
    lies_stand,
    schreibe_stand,
)
from .sicherung import (
    hole_gnome_zurueck,
    sichere_gnome,
    sicherungsordner,
)

ZEICHEN = {
    Stand.UMSETZBAR: "→",
    Stand.SCHON_SO: "✓",
    Stand.FEHLT: "!",
    Stand.NICHT_MOEGLICH: "✗",
    Stand.UNGEPRUEFT: "?",
}


def _desktop_bestimmen(gewuenscht: str | None) -> str:
    if gewuenscht:
        if gewuenscht not in BACKENDS:
            raise SystemExit(
                f"Unbekannter Desktop {gewuenscht!r}. "
                f"Möglich: {', '.join(sorted(BACKENDS))}"
            )
        return gewuenscht

    erkannt = erkenne_desktop()
    if erkannt is not None:
        return erkannt

    # EINEN BEKANNTEN DESKTOP BEIM NAMEN NENNEN.
    #
    # Hier stand nur "nicht erkannt" samt dem Vorschlag, es mit
    # --desktop gnome zu versuchen. Auf Cinnamon ergibt das einen
    # Bericht, der überzeugend aussieht – „4 umzustellen" – und
    # GNOME-Schlüssel in eine Sitzung schreibt, die org.cinnamon.*
    # liest. Die Einstellungen stehen dann da und tun nichts.
    #
    # Geprüft an GuideOS 1.1 am 21.11.2026. Ein Vorschlag, der ins
    # Leere führt, ist schlimmer als keiner.
    unpassend = unpassender_desktop()
    if unpassend is not None:
        name, begruendung = unpassend
        text = [
            f"Hier läuft {name}. FENSTERRahmen stellt GNOME ein – "
            "sonst nichts.",
        ]
        if begruendung:
            text += ["", begruendung]
        text += [
            "",
            "Mit --desktop gnome ließe es sich erzwingen. Davon ist "
            f"abzuraten: Die Schlüssel von GNOME bewirken unter {name} "
            "nichts, und der Bericht sähe trotzdem nach getaner Arbeit aus.",
        ]
        raise SystemExit("\n".join(text))

    raise SystemExit(
        "Der Desktop ließ sich nicht erkennen (XDG_CURRENT_DESKTOP ist "
        "leer oder unbekannt).\n"
        "Bitte angeben, zum Beispiel:  fensterrahmen bericht --desktop gnome"
    )


def _zeige_bericht(bericht: Bericht) -> None:
    print(f"Desktop: {bericht.desktop}\n")
    for merkmal in KATALOG:
        antwort = bericht.antworten[merkmal.schluessel]
        print(f"  {ZEICHEN[antwort.stand]} {merkmal.titel}")
        if antwort.stand is Stand.UMSETZBAR:
            for schritt in antwort.schritte:
                print(f"      {schritt.beschreibung}")
        elif antwort.hinweis:
            print(f"      {antwort.hinweis}")
    print()

    offen = bericht.zaehlen(Stand.UMSETZBAR)
    schon = bericht.zaehlen(Stand.SCHON_SO)
    fehlt = bericht.zaehlen(Stand.FEHLT)
    print(
        f"{schon} bereits so, {offen} umzustellen, {fehlt} braucht ein Paket."
    )
    if offen:
        print("\nAusführen mit:  fensterrahmen anwenden --wirklich")


def _warte_auf_eingabe() -> None:
    """Haelt das Fenster offen, bis jemand Enter drueckt.

    Noetig, weil die Menueeintraege Terminal=true haben: Das Fenster
    schliesst sich in dem Moment, in dem das Programm fertig ist.
    Stephan hat es beim Eintrag "Stand anzeigen" gemeldet - Fenster
    auf, Fenster zu, nichts gelesen.

    Betrifft ALLE vier Eintraege, nicht nur den Bericht: Gerade die
    Meldung "abmelden und wieder anmelden" nach dem Umstellen muss
    jemand lesen koennen, sonst wartet er vergeblich auf eine
    Aenderung.

    Der Abbruch per Strg+C darf das Fenster nicht mit einem
    Python-Fehlerbericht vollschreiben, deshalb das try.
    """
    print()
    try:
        input("Zum Schließen die Eingabetaste drücken ... ")
    except (EOFError, KeyboardInterrupt):
        pass


def _befehl_bericht(args) -> int:
    desktop = _desktop_bestimmen(args.desktop)
    gemerkt_stil, gemerkt_leiste = lies_stand()
    stil = getattr(args, "stil", None) or (
        gemerkt_stil if gemerkt_stil != ORIGINAL else STIL_LINKS
    )
    leiste = getattr(args, "leiste", None) or gemerkt_leiste
    _zeige_bericht(erstelle_bericht(desktop, EchteUmgebung(stil, leiste)))
    print(f"\nJetziger Stand: {gemerkt_stil}, Leiste {gemerkt_leiste}")
    return 0


def _befehl_erklaeren(args) -> int:
    print("Was FENSTERRahmen umstellt - und warum:\n")
    for merkmal in KATALOG:
        print(f"  {merkmal.titel}")
        for zeile in _umbrechen(merkmal.begruendung, 72):
            print(f"      {zeile}")
        print()
    return 0


def _umbrechen(text: str, breite: int) -> list[str]:
    worte = text.split()
    zeilen: list[str] = []
    aktuell = ""
    for wort in worte:
        if len(aktuell) + len(wort) + 1 > breite:
            zeilen.append(aktuell)
            aktuell = wort
        else:
            aktuell = f"{aktuell} {wort}".strip()
    if aktuell:
        zeilen.append(aktuell)
    return zeilen


def _befehl_anwenden(args) -> int:
    desktop = _desktop_bestimmen(args.desktop)
    # Was nicht angegeben ist, kommt aus dem Gedächtnis. DAS ist der
    # Grund, warum der Stand beides speichert: Ein Menüeintrag, der
    # nur die Leiste verschiebt, soll den eingestellten Stil behalten
    # - und einer, der den Stil wechselt, den Leistenplatz.
    gemerkt_stil, gemerkt_leiste = lies_stand()
    stil = args.stil or (gemerkt_stil if gemerkt_stil != ORIGINAL else STIL_LINKS)
    leiste = args.leiste or gemerkt_leiste
    bericht = erstelle_bericht(desktop, EchteUmgebung(stil, leiste))
    schritte = bericht.schritte

    if not schritte:
        _zeige_bericht(bericht)
        print("Nichts zu tun.")
        return 0

    if not args.wirklich:
        print("TROCKENLAUF - es wird nichts geändert.\n")
        for schritt in schritte:
            print(f"  {schritt.beschreibung}")
            print(f"      {' '.join(schritt.befehl)}")
        print(f"\n{len(schritte)} Befehle. Ausführen mit --wirklich.")
        return 0

    # Reste aus der Zeit vor der Umbenennung wegräumen, BEVOR etwas
    # Neues angelegt wird. Sonst stünde beides nebeneinander: zwei
    # Leisten, doppelte Menüeinträge - und ein Symbolsatz, auf den
    # die Einstellung zeigt, den es nicht mehr gibt.
    _raeume_alten_namen_weg()

    ordner = sicherungsordner()

    # NUR BEIM ERSTEN MAL SICHERN.
    #
    # Jedes Anwenden zu sichern klingt vorsichtig und ist das
    # Gegenteil: Beim zweiten Lauf ist der "Vorher"-Zustand selbst
    # schon umgestellt, und die echte Ausgangslage ist überschrieben.
    # "zurueck" führt dann zum vorigen Stil zurück statt zum Original.
    #
    # Genau das ist passiert (Stephan, 19.11.2026: "GNOME zurück
    # funktioniert nicht"): In der Sicherung stand bereits
    # enabled-extensions mit allen vier Erweiterungen drin.
    #
    # Die erste Sicherung ist die echte. Solange der Stand nicht
    # ORIGINAL ist, wird nichts überschrieben.
    # NUR DER STIL ZAEHLT, NICHT DAS PAAR.
    #
    # Hier stand: lies_stand() != ORIGINAL. lies_stand() liefert
    # aber ein Paar ("original", "unten"), und ein Paar ist nie
    # gleich einer Zeichenkette - der Vergleich war IMMER wahr.
    #
    # Aufgefallen ist es nie, weil das Ergebnis zufaellig passte:
    # Mit vorhandener Sicherung blieb sie erhalten (richtig), ohne
    # wurde eine angelegt (beim ersten Lauf ebenfalls richtig).
    # Erst der neue Waechter darunter machte daraus einen Abbruch
    # auf einem Schreibtisch, der gar nicht umgestellt war.
    #
    # Wieder ein Wert, der dasteht und etwas anderes tut, als er
    # sagt - diesmal mit jahrelang richtigem Ergebnis.
    schon_umgestellt = gemerkt_stil != ORIGINAL
    vorhanden = ordner.is_dir() and any(ordner.iterdir())

    if schon_umgestellt and not vorhanden:
        # UMGESTELLT UND KEINE SICHERUNG - hier nicht weitermachen.
        #
        # Eine jetzt angelegte Sicherung hielte den UMGESTELLTEN
        # Zustand fest. Sie sähe aus wie eine Sicherung, trüge den
        # richtigen Namen und das richtige Datum - und führte beim
        # nächsten "zurueck" genau dorthin zurück, wo man gerade
        # weg will.
        #
        # Das ist kein erfundener Fall: Er tritt genau dann ein,
        # wenn jemand die alte Sicherung löscht, weil sie veraltet
        # ist - ein vernünftiger Gedanke zum falschen Zeitpunkt.
        # (Stephan, 20.11.2026, nachdem in seiner Sicherung ein
        # Pfad aus der Zeit vor der Umbenennung stand.)
        #
        # Lieber abbrechen und den Weg nennen, als eine Sicherung
        # anlegen, die ihren Namen nicht verdient.
        print(
            "Der Schreibtisch ist bereits umgestellt, und es gibt keine "
            "Sicherung.",
            file=sys.stderr,
        )
        print(
            "Eine jetzt angelegte würde den umgestellten Zustand "
            "festhalten – und »zurueck« führte später genau dorthin.",
            file=sys.stderr,
        )
        print(file=sys.stderr)
        print("Erst zurück, dann neu anwenden:", file=sys.stderr)
        print(file=sys.stderr)
        print("    fensterrahmen zurueck", file=sys.stderr)
        print("    fensterrahmen anwenden --wirklich", file=sys.stderr)
        return 1

    if schon_umgestellt and vorhanden:
        print(
            f"Sicherung von der ersten Umstellung bleibt erhalten ({ordner})."
        )
    else:
        print(f"Sichere den jetzigen Zustand nach {ordner} ...")
        try:
            sichere_gnome(ordner)
        except RuntimeError as fehler:
            print(f"Abbruch: {fehler}", file=sys.stderr)
            return 1

    fehlgeschlagen = 0
    for schritt in schritte:
        print(f"  {schritt.beschreibung}")
        ergebnis = subprocess.run(schritt.befehl, capture_output=True, text=True)
        if ergebnis.returncode != 0:
            fehlgeschlagen += 1
            print(f"      FEHLER: {ergebnis.stderr.strip()}", file=sys.stderr)

    print(f"\n{len(schritte) - fehlgeschlagen} von {len(schritte)} erledigt.")
    if fehlgeschlagen:
        print(f"{fehlgeschlagen} fehlgeschlagen - siehe oben.", file=sys.stderr)

    schreibe_stand(stil, leiste)

    # Die Menüeinträge gehören zum Ergebnis, nicht zu einem eigenen
    # Befehl: Wer umgestellt hat, soll den Weg zurück finden, ohne
    # ein Terminal zu öffnen.
    anzahl = _sorge_fuer_menueeintraege(desktop, stil)
    if anzahl:
        print(f"{anzahl} Einträge unter Systemwerkzeuge angelegt.")
    _sorge_fuer_gruppe(desktop)
    _sorge_fuer_anheftung(desktop)
    _sorge_fuer_hintergruende(desktop)

    if desktop == "gnome":
        _melde_ob_neustart_noetig()
        _erklaere_leiste_verschieben()
    return 1 if fehlgeschlagen else 0


def _erklaere_leiste_verschieben() -> None:
    """Sagt, wo man die Leiste verschiebt - statt es selbst anzubieten.

    Es gab dafür erst vier Menüeinträge, dann einen. Beides ist weg,
    seit Stephan gesehen hat, dass dash-to-panel den Positionswähler
    selbst mitbringt (19.11.2026): auf Deutsch, auf der ersten Seite,
    mit vier Knöpfen und sofortiger Vorschau - samt Leistendicke und
    Länge, die wir gar nicht anbieten.

    "Nein wir erklären ihm lieber die Funktion auf der rechten
    Maustaste!" Genau das. Eine Funktion zu verdoppeln, die das
    Original besser kann, macht ein Programm nicht hilfreicher,
    sondern nur größer.

    Der Wortlaut ist nicht geraten, sondern aus der Übersetzung der
    Erweiterung ausgelesen.
    """
    # Der Tipp muss sagen, was DA ist - nicht, was einmal da war.
    # Läuft die eigene Leiste, gibt es kein Dash to Panel mehr, und
    # ein Verweis darauf schickt jemanden in ein Menü, das er nicht
    # findet.
    from .erkennung import EchteUmgebung
    from .gnome import eigene_leiste_da

    if eigene_leiste_da(EchteUmgebung()):
        print(
            "\nTipp: Rechtsklick auf die Leiste öffnet ihre Einstellungen –\n"
            "Stil, Rand, Sichtbarkeit und die Arbeitsflächen. Farbe und das\n"
            "Icon des Menübuttons stehen unter »Weitere Einstellungen«."
        )
        return

    print(
        "\nTipp: Die Leiste lässt sich verschieben – Rechtsklick auf die\n"
        "Leiste, dann »Einstellungen für Dash to Panel«. Dort stehen oben\n"
        "die vier Knöpfe Unten, Oben, Links und Rechts, daneben die Dicke."
    )


def _melde_ob_neustart_noetig() -> None:
    """Sagt NUR dann "abmelden", wenn es wirklich nötig ist.

    Bis zum 19.11.2026 stand die Meldung pauschal unter jedem Lauf,
    und sie war meistens falsch: gsettings-Werte wirken sofort, und
    "gnome-extensions enable" lädt eine Erweiterung im laufenden
    Betrieb - der Stilwechsel von links auf mittig ist nach zwei
    Sekunden zu sehen.

    Nötig ist ein Neustart der Sitzung nur, wenn die Shell eine
    Erweiterung noch gar nicht kennt, etwa direkt nach der
    Installation. Dann bleibt sie auf "INITIALIZED" stehen.

    Stephan fragte zu Recht, ob es auch ohne geht. Eine Hürde, die
    keine ist, gehört nicht in die Ausgabe - schon gar nicht bei
    einem Programm für Umsteiger.
    """
    from .gnome import EIGENE_LEISTE, PAKETE

    traege = []
    for uuid in (EIGENE_LEISTE, *PAKETE):
        ergebnis = subprocess.run(
            ["gnome-extensions", "info", uuid],
            capture_output=True,
            text=True,
        )
        if ergebnis.returncode != 0:
            continue
        # NACH "INITIALIZED" GEFRAGT, NICHT NACH "NICHT ACTIVE".
        #
        # Bis zum 05.12.2026 stand hier `"ACTIVE" not in ...`, und das
        # war mit den eigenen Erweiterungen falsch geworden: Wer
        # tiling-assistant oder Desktop Icons NG noch liegen hat,
        # bekommt sie von FENSTERRahmen ABGESCHALTET, weil die eigene
        # Erweiterung dieselbe Aufgabe uebernimmt. Sie meldet danach
        # "State: DISABLED" - also nicht ACTIVE - und das Programm
        # forderte eine Neuanmeldung fuer etwas, das es selbst gerade
        # ausgeschaltet hatte.
        #
        # "INITIALIZED" heisst dagegen genau das, was gemeint ist: Die
        # Shell hat die Erweiterung noch gar nicht geladen. Nur dafuer
        # hilft eine Neuanmeldung, und nur dann steht die Aufforderung
        # da. Siehe auch gnome-extensions info: DISABLED ist eine
        # Entscheidung, INITIALIZED ein noch nicht erledigter Schritt.
        if "INITIALIZED" in ergebnis.stdout.upper():
            traege.append(uuid)

    if not traege:
        print("\nFertig - die Änderungen sind sofort sichtbar.")
        return

    print(
        f"\n{len(traege)} Erweiterung(en) kennt die Shell noch nicht. "
        "Dafür einmal abmelden und wieder anmelden:"
    )
    for uuid in traege:
        print(f"  {uuid}")


def _sorge_fuer_menueeintraege(desktop: str = "gnome", stand: str = ORIGINAL) -> int:
    """Legt die Einträge unter Systemwerkzeuge an (oder frischt sie auf).

    Wird nach JEDEM Lauf aufgerufen - auch nach "zurueck". Der Weg
    zwischen den Stilen muss immer erreichbar bleiben.
    """
    try:
        from .gnome import startknopf_symbol

        name = BACKENDS[desktop].NAME if desktop in BACKENDS else "GNOME"
        angelegt = lege_menueeintraege_an(startknopf_symbol(), name, stand)

        # Ohne das zeigt die Oberfläche weiter die alten Namen -
        # siehe index_auffrischen_befehl().
        from .stand import index_auffrischen_befehl

        subprocess.run(
            index_auffrischen_befehl(), capture_output=True, text=True
        )
        return len(angelegt)
    except OSError as fehler:
        print(f"Menüeinträge nicht angelegt: {fehler}", file=sys.stderr)
        return 0


def _sorge_fuer_hintergruende(desktop: str) -> None:
    """Trägt die mitgelieferten Bilder in GNOMEs Hintergrund-Auswahl ein.

    Gewünscht von Stephan am 19.11.2026: "Unsere Wallpaper müssen wir
    zu den GNOME/Debian-Wallpapers dazupacken, damit die am selben
    Ort sind."

    Nur unter GNOME - das ist der einzige Desktop, den dieses
    Programm einstellt.
    """
    if desktop != "gnome":
        return

    try:
        from .hintergruende import trage_ein, wallpaperordner

        trage_ein(wallpaperordner())
    except OSError as fehler:
        print(f"Hintergrundbilder nicht eingetragen: {fehler}", file=sys.stderr)


def _sorge_fuer_gruppe(desktop: str) -> None:
    """Fasst die Einträge in GNOMEs Übersicht zu einer Gruppe zusammen.

    Stephan hat das am 19.11.2026 von Hand gemacht und damit gezeigt,
    dass es geht. Drei einzelne Kacheln zwischen LibreOffice und
    Shotwell sehen nach Zubehör aus; eine Gruppe sieht nach einem
    Programm aus.

    Die Gruppe ersetzt das "FW:" im Namen NICHT - sie gibt es nur in
    GNOMEs eigener Übersicht. Im ArcMenu stehen die Einträge
    weiterhin flach unter Systemwerkzeuge.
    """
    from .stand import fremde_dopplungen, gruppe_eintragen, gruppe_schritte

    for befehl in gruppe_schritte(desktop):
        subprocess.run(befehl, capture_output=True, text=True)

    if desktop != "gnome":
        return

    # Von Hand angelegte Gruppen mit demselben Inhalt entfernen.
    # GNOME vergibt beim Zusammenfassen per Maus eine zufällige UUID;
    # ohne diesen Schritt stünden zwei Gruppen gleichen Namens
    # nebeneinander (Stephan, 19.11.2026: "aber nicht sauber").
    abzug = subprocess.run(
        ["dconf", "dump", "/org/gnome/desktop/app-folders/"],
        capture_output=True, text=True,
    )
    doppelte = fremde_dopplungen(abzug.stdout) if abzug.returncode == 0 else []
    for kennung in doppelte:
        subprocess.run(
            ["dconf", "reset", "-f",
             f"/org/gnome/desktop/app-folders/folders/{kennung}/"],
            capture_output=True, text=True,
        )

    # folder-children ERGÄNZEN, nicht überschreiben: Dort stehen auch
    # System, Utilities und was der Benutzer selbst angelegt hat.
    gelesen = subprocess.run(
        ["gsettings", "get", "org.gnome.desktop.app-folders", "folder-children"],
        capture_output=True,
        text=True,
    )
    if gelesen.returncode != 0:
        return
    roh = gelesen.stdout.strip()
    vorhandene = [t.strip().strip("'\"") for t in roh.strip("[]@as ").split(",") if t.strip()]
    bereinigt = [v for v in vorhandene if v and v not in doppelte]
    neue = gruppe_eintragen(bereinigt)
    if neue is None and bereinigt == vorhandene:
        return
    if neue is None:
        neue = bereinigt
    liste = "[" + ", ".join(f"'{n}'" for n in neue) + "]"
    subprocess.run(
        ["gsettings", "set", "org.gnome.desktop.app-folders", "folder-children", liste],
        capture_output=True,
        text=True,
    )


def _sorge_fuer_anheftung(desktop: str) -> None:
    """Heftet die eigenen Einträge in ArcMenus "Angeheftet" an.

    Nur unter GNOME und nur, wenn ArcMenu da ist. Die Liste wird
    ERGÄNZT - dort stehen Firefox, Dateien und was der Benutzer
    selbst angeheftet hat.
    """
    if desktop != "gnome":
        return

    from .erkennung import EchteUmgebung
    from .gnome import ARCMENU_SCHEMA
    from .stand import anheften

    umgebung = EchteUmgebung()
    ordner = umgebung.schemadir_fuer(ARCMENU_SCHEMA)

    lesen = ["gsettings"]
    if ordner:
        lesen += ["--schemadir", ordner]
    lesen += ["get", ARCMENU_SCHEMA, "pinned-apps"]
    gelesen = subprocess.run(lesen, capture_output=True, text=True)
    if gelesen.returncode != 0:
        return

    # Der GANZE Text geht hinein und ein ergänzter wieder heraus.
    # Die vorhandenen Blöcke bleiben Zeichen für Zeichen erhalten -
    # siehe die Begründung bei anheften().
    from .stand import (
        ANHEFTEN,
        EINTRAEGE,
        eintrag_pfad,
        entferne_arcmenu_eintrag,
        tote_anheftungen,
    )

    # Erst aufräumen. "Gewollt" sind nur die Einträge, die angeheftet
    # gehören - alle anderen fliegen aus der Liste, auch wenn ihre
    # Datei noch existiert. Sonst sammeln sich dort mit der Zeit
    # sieben eigene Kacheln an, und die Namen werden abgeschnitten.
    vorhanden = {eintrag_pfad(k).name for k, *_ in EINTRAEGE if k in ANHEFTEN}
    bereinigt = tote_anheftungen(gelesen.stdout, vorhanden)
    ausgangslage = bereinigt if bereinigt is not None else gelesen.stdout

    # ArcMenus eigener Einstellungs-Eintrag fliegt raus - siehe
    # entferne_arcmenu_eintrag().
    ohne_arcmenu = entferne_arcmenu_eintrag(ausgangslage)
    if ohne_arcmenu is not None:
        ausgangslage = ohne_arcmenu
        bereinigt = ohne_arcmenu

    neu = anheften(ausgangslage)
    if neu is None and bereinigt is None:
        return
    if neu is None:
        neu = bereinigt

    schreiben = ["gsettings"]
    if ordner:
        schreiben += ["--schemadir", ordner]
    schreiben += ["set", ARCMENU_SCHEMA, "pinned-apps", neu]
    subprocess.run(schreiben, capture_output=True, text=True)


def _befehl_wechseln(args) -> int:
    """Hin und zurück, je nachdem, wo man gerade steht.

    Gewünscht von Stephan am 07.12.2026 als Tastenkürzel:
    **Strg+Alt+W**. Dahinter steckt kein neuer Mechanismus, sondern
    eine Weiche – „anwenden" und „zurueck" gibt es längst, und
    `lies_stand()` weiß, welche Richtung dran ist.

    KEIN TROCKENLAUF. Jeder andere Befehl zeigt erst und fragt dann;
    dieser nicht, und das ist Absicht: Er hängt an einer Taste, und
    eine Taste, die einen Bericht druckt, tut nichts. Gefährlich ist
    das nicht – die Gegenrichtung liegt auf derselben Taste.

    Der Stand wird dabei nicht neu erfunden: Welcher Stil und
    welcher Leistenplatz zuletzt galten, steht im Gedächtnis, und
    „anwenden" holt es sich von dort.
    """
    stil, _leiste = lies_stand()

    if stil == ORIGINAL:
        print("GNOME → FENSTERRahmen")
        args.wirklich = True
        args.stil = None
        args.leiste = None
        return _befehl_anwenden(args)

    print("FENSTERRahmen → GNOME")
    return _befehl_zurueck(args)


def _befehl_zurueck(args) -> int:
    ordner = sicherungsordner()
    desktop = _desktop_bestimmen(args.desktop)
    # Den Leistenplatz behalten: Wer zurückgeht und später wieder
    # umstellt, soll seine Leiste dort wiederfinden, wo er sie hatte.
    _, leiste = lies_stand()

    # Unter GNOME geht es auch ohne Sicherung: Die Pfade zu leeren
    # ergibt die Werkseinstellung. Siehe hole_gnome_zurueck().
    dconf = ordner / "dconf-vorher.ini"
    if desktop == "gnome":
        if dconf.is_file():
            print(f"Spiele {dconf} zurück ...")
        else:
            print(
                "Keine Sicherung gefunden – stelle die Werkseinstellung "
                "von GNOME her."
            )
        try:
            geleert, geladen = hole_gnome_zurueck(ordner)
        except (FileNotFoundError, RuntimeError) as fehler:
            print(f"Abbruch: {fehler}", file=sys.stderr)
            return 1
        if geladen:
            print(
                f"{geleert} Bereiche geleert und aus dem Abzug "
                "wiederhergestellt."
            )
        else:
            print(f"{geleert} Bereiche auf die Werkseinstellung zurückgesetzt.")
        # Das Leeren ist der Grund, warum die Erweiterungen danach
        # wirklich aus sind - ohne das blieben sie eingeschaltet,
        # weil ihr Schluessel vorher gar nicht gesetzt war und
        # deshalb nicht im Abzug steht.
        schreibe_stand(ORIGINAL, leiste)

        # Die Menüeinträge bleiben AUSDRÜCKLICH stehen.
        #
        # Sie sind das Bedienelement, nicht ein Nebenprodukt des
        # Zustands: Wer auf die ursprüngliche Oberfläche zurückgeht,
        # braucht genau dort den Weg zurück zum vertrauten Stil.
        # Sie zu löschen hieße, die Tür hinter sich zuzuziehen -
        # danach bliebe nur das Terminal, und wer dieses Programm
        # benutzt, sucht gerade keins (gemeldet von Stephan am
        # 19.11.2026).
        #
        # Entfernen lassen sie sich mit "fensterrahmen menue --entfernen".
        _sorge_fuer_menueeintraege()

        if not geladen:
            # OHNE SICHERUNG WIRD ZURÜCKGESETZT, NICHT GESETZT.
            #
            # Hier stand bis zum 05.12.2026 ein eigenes Bild
            # (hintergrund-gnome.png) mit der Begründung, es sei
            # "freundlicher als ein nacktes Blau". Das Bild ist
            # verworfen worden – es hatte 1672×941 und war auf
            # einem 4K-Schirm sichtbar weich.
            #
            # Der Ersatz ist kein anderes Bild, sondern `reset`:
            # Dann nimmt GNOME sein eigenes Standardbild, und das
            # ist kein nacktes Blau, sondern genau das, was auf
            # einer frischen Installation stünde. Wer »zurueck«
            # ruft, will diesen Zustand – nicht unseren Geschmack
            # davon.
            for schluessel in ("picture-uri", "picture-uri-dark"):
                subprocess.run(
                    ["gsettings", "reset", "org.gnome.desktop.background",
                     schluessel],
                    capture_output=True, text=True,
                )

        _sorge_fuer_menueeintraege("gnome", ORIGINAL)
        _sorge_fuer_gruppe("gnome")
        _sorge_fuer_wechselkuerzel()

        # Die eigenen Hintergrundbilder aus GNOMEs Auswahl nehmen:
        # Wer zurückholt, soll dort nichts mehr von uns finden.
        try:
            # DIE HINTERGRUNDBILDER BLEIBEN IN DER AUSWAHL.
            #
            # Hier stand einmal entferne(). Die Überlegung war: Wer
            # GNOME zurückholt, soll keine Einträge von uns mehr
            # sehen. Gemeldet von Stephan am 20.11.2026: "Unter
            # GNOME sind die Wallpaper nicht zu sehen."
            #
            # Er hat recht, und die Überlegung war falsch. Die
            # Bilder sind kein Eingriff in den Schreibtisch, sondern
            # eine Zugabe - sechs Motive in einer Liste, in der
            # schon dreißig stehen. Sie wegzunehmen hieß: Wer
            # zurückwechselt, kann das Bild, das er mag, nicht mehr
            # auswählen.
            #
            # »Zurück« nimmt EINSTELLUNGEN zurück. Dateien zu
            # entfernen ist Sache von deinstallieren.sh - dort
            # gehört es hin, und dort steht es auch.
            pass
        except OSError:
            pass

        # Dasselbe für die eingefärbten Ordner. Der Symbolsatz steht
        # in /org/gnome/desktop/interface und wird vom dconf-Abzug
        # zurückgesetzt - der Ordner mit den Dateien aber nicht, und
        # der bliebe sonst in jeder Symbolsatz-Auswahl stehen.
        try:
            from .ordnerfarben import entferne_satz

            entferne_satz()
        except OSError:
            pass

        _rette_den_hintergrund()

        # NACH DEM EINSPIELEN NOCH EINMAL AUFRAEUMEN.
        #
        # Die Sicherung stammt aus der Zeit VOR dem ersten Lauf -
        # und auf einem Rechner, auf dem damals noch FENSTERWechsel
        # lief, stand die alte Kennung in enabled-extensions. Das
        # Zurueckholen traegt sie getreulich wieder ein, und GNOME
        # sucht beim naechsten Start wieder eine Erweiterung, die
        # es nicht mehr gibt.
        #
        # Gefunden am 23.11.2026 in der Debian-VM, unmittelbar
        # nachdem "anwenden" sie zum ersten Mal gestrichen hatte:
        # ein "zurueck" genuegte, und sie war zurueck.
        #
        # Eine Sicherung soll den Zustand von damals herstellen -
        # aber nicht einen Eintrag, der schon damals ins Leere
        # zeigte.
        _raeume_alten_namen_weg()

        print("Zurückgeholt - die Änderungen sind sofort sichtbar.")
        # DAS HINTERGRUNDBILD BLEIBT - und das muss dastehen.
        #
        # Es wird nicht zurueckgeholt, weil es nur dort gesetzt
        # wurde, wo vorher keines war (Begruendung bei GNOME_PFADE).
        # Ohne diesen Satz sieht es aus, als haette "zurueck"
        # etwas uebersehen. Gesagt wird es nur, wenn das Bild
        # wirklich von uns ist - sonst waere es verwirrend.
        if _hintergrund_ist_von_uns():
            print(
                "Das Hintergrundbild bleibt – es wurde nur gesetzt, weil "
                "vorher keines eingestellt war. Ändern lässt es sich in "
                "den Einstellungen."
            )
        print(
            "Die Einträge unter Systemwerkzeuge bleiben – darüber geht es "
            "jederzeit wieder zurück."
        )
        return 0

    # HIERHER KOMMT MAN NICHT MEHR.
    #
    # Bis zum 24.11.2026 stand hier der Plasma-Zweig. Seit es nur noch
    # ein Backend gibt, ist "desktop" immer "gnome" und der Zweig
    # darueber kehrt zurueck. Der Rest bleibt als ehrliche Antwort
    # fuer den Fall, dass jemand ein Backend ergaenzt und das
    # Zurueckholen vergisst.
    print(
        f"Für {desktop} gibt es kein Zurückholen.", file=sys.stderr
    )
    return 1


def _hintergrund_ist_von_uns() -> bool:
    """Steht im Hintergrundbild eines unserer Motive?

    Nur dann lohnt der Hinweis in "zurueck". Faellt die Abfrage
    aus irgendeinem Grund aus, wird geschwiegen - ein Hinweis, der
    nicht stimmt, ist schlechter als keiner.
    """
    try:
        from .gnome import _von_uns, _dconf_wert

        wert = _dconf_wert("/org/gnome/desktop/background/picture-uri")
        return bool(wert) and _von_uns(wert)
    except Exception:
        return False


def ergaenze_kuerzelliste(jetzt: str, pfad: str) -> str:
    """Einen Pfad an GNOMEs Liste eigener Tastenkürzel anhängen.

    ``jetzt`` ist, was ``gsettings get`` liefert, und das hat drei
    Gestalten, die alle vorkommen:

        @as []                      noch nie eines angelegt
        []                          angelegt und wieder geleert
        ['/org/.../fensterrahmen-dateimanager/']

    Eine eigene Funktion und keine Zeichenkettenbastelei an Ort und
    Stelle: Wer hier ein Komma oder eine Klammer verliert, schreibt
    eine Liste, die GNOME nicht lesen kann – und dann sind **alle**
    eigenen Kürzel weg, nicht nur das neue. Deshalb steht sie hier,
    wo ein Test sie erreicht.
    """
    kern = jetzt.strip()
    if kern.startswith("@as"):
        kern = kern[3:].strip()
    if not kern.startswith("[") or not kern.endswith("]"):
        # Unlesbar - lieber mit einer frischen Liste weitermachen,
        # als etwas anzuhaengen, das niemand mehr lesen kann.
        return f"['{pfad}']"

    inhalt = kern[1:-1].strip()
    if inhalt == "":
        return f"['{pfad}']"
    if f"'{pfad}'" in inhalt:
        return kern
    return f"[{inhalt}, '{pfad}']"


def _sorge_fuer_wechselkuerzel() -> None:
    """Strg+Alt+W muss den Rückweg überleben.

    SONST WÄRE ES EINE EINBAHNSTRASSE. »zurueck« leert die Pfade aus
    GNOME_PFADE, und darunter ist
    ``/org/gnome/settings-daemon/plugins/media-keys/`` – genau der
    Ort, an dem eigene Tastenkürzel wohnen. Ohne diese Funktion wäre
    das Kürzel nach dem ersten Druck weg: Man käme nach GNOME und
    nicht mehr zurück, und zwar ohne Fehlermeldung.

    Dieselbe Überlegung wie bei den Menüeinträgen, die direkt davor
    wiederhergestellt werden: Das Kürzel gehört zu FENSTERRahmen,
    nicht zu der Oberfläche, die gerade eingestellt ist.

    GESETZT WIRD NUR, WAS FEHLT. Wer die Taste in GNOMEs
    Einstellungen auf etwas anderes gelegt oder den Eintrag gelöscht
    hat, bekommt ihn nicht gegen seinen Willen zurück – deshalb wird
    vorher nachgesehen, ob der Pfad schon in der Liste steht.
    """
    from .gnome import KUERZEL, _KUERZEL_PFAD

    eintrag = next((k for k in KUERZEL if k[0] == "wechseln"), None)
    if eintrag is None:
        return
    _, titel, programm, aufruf, taste = eintrag

    if shutil.which(programm) is None:
        return

    schema = "org.gnome.settings-daemon.plugins.media-keys"
    pfad = _KUERZEL_PFAD.format(name="wechseln")

    def gsettings(*rest) -> str:
        ergebnis = subprocess.run(
            ["gsettings", *rest], capture_output=True, text=True
        )
        return ergebnis.stdout.strip()

    liste = gsettings("get", schema, "custom-keybindings")
    if pfad in liste:
        return

    eigen = f"{schema}.custom-keybinding:{pfad}"
    gsettings("set", eigen, "name", titel)
    gsettings("set", eigen, "command", aufruf)
    gsettings("set", eigen, "binding", taste)

    # Die Liste zuletzt - vorher zeigte sie auf einen leeren Pfad.
    gsettings("set", schema, "custom-keybindings",
              ergaenze_kuerzelliste(liste, pfad))


def _rette_den_hintergrund() -> None:
    """Zeigt das zurückgespielte Hintergrundbild noch irgendwohin?

    Gemeldet von Stephan am 20.11.2026: "Wenn ich wieder zu GNOME
    wechsle, ist der Hintergrund weiß."

    In seiner Sicherung stand ein Pfad nach ``/opt/fensterwechsel``
    – aus der Zeit vor der Umbenennung. Den Ordner gibt es nicht
    mehr. GNOME findet das Bild nicht und zeigt die Grundfarbe,
    hier Weiß, ohne zu sagen warum.

    Eine Sicherung ist nur so gut wie die Welt, in die sie
    zurückgespielt wird. Zeigt sie ins Leere, ist der Schlüssel
    zurückzusetzen besser als ihn zu setzen: Dann nimmt GNOME sein
    eigenes Bild, und der Schreibtisch sieht aus wie ein
    Schreibtisch.
    """
    for schluessel in ("picture-uri", "picture-uri-dark"):
        ergebnis = subprocess.run(
            ["gsettings", "get", "org.gnome.desktop.background", schluessel],
            capture_output=True, text=True,
        )
        wert = ergebnis.stdout.strip().strip("'")
        if not wert.startswith("file://"):
            continue
        if Path(wert[7:]).is_file():
            continue

        subprocess.run(
            ["gsettings", "reset", "org.gnome.desktop.background", schluessel],
            capture_output=True, text=True,
        )
        print(
            f"Hinweis: Das gesicherte Hintergrundbild gibt es nicht mehr "
            f"({wert[7:]}).\n"
            "GNOMEs eigenes ist wieder eingestellt – sonst wäre der "
            "Schreibtisch einfarbig."
        )


def _befehl_menue(args) -> int:
    if args.entfernen:
        entfernt = entferne_menueeintraege()
        print(f"{entfernt} Einträge entfernt.")
        return 0
    anzahl = _sorge_fuer_menueeintraege()
    print(f"{anzahl} Einträge unter Systemwerkzeuge angelegt.")
    return 0


#: Der Schlüssel, über den GNOME den Symbolsatz führt.
ICON_SCHEMA = "org.gnome.desktop.interface"


def _befehl_ordnerfarbe(args) -> int:
    """Ordnersymbole einfärben – alle oder einen einzelnen.

    Gewünscht von Stephan am 19.11.2026: "Entweder alle Ordner in
    eine Farbe oder aber optional einzelne Ordner in einer anderen
    Farbe."

    Zwei verschiedene Wege, und das ist keine Umständlichkeit: Alle
    Ordner einzufärben ist eine Einstellung des Systems (ein
    Symbolsatz), einen einzelnen einzufärben eine Eigenschaft dieses
    Ordners. Das Zweite wandert mit ihm mit und bleibt, wenn
    FENSTERRahmen verschwindet.
    """
    from .ordnerfarben import (
        einzelsymbol_befehl,
        entferne_satz,
        erzeuge_satz,
        faerbe_einzelnen_ordner,
    )

    if args.zuruecksetzen:
        return _ordnerfarbe_zuruecksetzen(entferne_satz)

    if not args.farbe:
        print(
            "Welche Farbe? Zum Beispiel:\n"
            "    fensterrahmen ordnerfarbe '#2ec27e'\n"
            "    fensterrahmen ordnerfarbe '#e66100' --ordner ~/Bilder\n"
            "    fensterrahmen ordnerfarbe --zuruecksetzen",
            file=sys.stderr,
        )
        return 2

    if args.ordner:
        return _ordnerfarbe_einzeln(
            Path(args.ordner).expanduser(), args.farbe,
            faerbe_einzelnen_ordner, einzelsymbol_befehl,
        )

    # AUF DEM GEWAEHLTEN SATZ AUFBAUEN, nicht fest auf Adwaita.
    # Wer Papirus eingestellt hat, soll Papirus-Ordner in seiner
    # Farbe bekommen - sonst haette er nach dem Einfaerben einen
    # halben Satzwechsel im System, den niemand verlangt hat.
    pfad, anzahl = erzeuge_satz(args.farbe, grundsatz=_grundsatz_jetzt())
    if not anzahl:
        print(
            f"In {_grundsatz_jetzt()} ist kein färbbares Ordnersymbol zu "
            "finden – der Satz bleibt, wie er ist.",
            file=sys.stderr,
        )
        return 1

    if not _symbolsatz_setzen(pfad.name):
        return 1

    print(f"{anzahl} Ordnersymbole in {args.farbe} – sofort sichtbar.")
    print("Zurück mit:  fensterrahmen ordnerfarbe --zuruecksetzen")
    return 0


def _grundsatz_jetzt() -> str:
    """Welcher Symbolsatz unter unseren Ordnern liegen soll.

    Normalerweise der eingestellte. Ist aber unser eigener Satz
    eingestellt, zeigt die Einstellung auf uns selbst – dann steht
    der richtige Name in unserer eigenen Beschreibung.

    Ohne diesen Umweg verlöre jeder Farbwechsel den Grundsatz:
    Papirus, dann rot gefärbt, dann grün gefärbt – und beim zweiten
    Mal wäre Adwaita darunter, ohne dass sich sichtbar etwas
    geändert hätte außer der Farbe.
    """
    from .ordnerfarben import SATZNAME, satz_zustand

    eingestellt = subprocess.run(
        ["gsettings", "get", ICON_SCHEMA, "icon-theme"],
        capture_output=True, text=True,
    ).stdout.strip().strip("'")

    if eingestellt == SATZNAME:
        zustand = satz_zustand()
        if zustand:
            return zustand[0]
        return "Adwaita"

    return eingestellt or "Adwaita"


def _symbolsatz_setzen(name: str) -> bool:
    """Den Symbolsatz einstellen – und zwar so, dass es auffällt.

    DER NAME BLEIBT GLEICH, DER INHALT NICHT.

    Gemeldet von Stephan am 19.11.2026: "Die Farbe ändert sich jetzt
    nicht mehr bei dem Ordner auf dem Desktop." Beim ersten Mal
    wirkte es, danach nicht mehr - und das lag nicht am Desktop.

    Unser Symbolsatz heißt immer "FENSTERRahmen-Ordner". Beim
    ersten Lauf ändert sich der Wert von "Adwaita" auf diesen Namen,
    und alle Programme laden neu. Beim zweiten Lauf ändern sich nur
    die Dateien darin - der Name bleibt, also meldet gsettings keine
    Änderung, also lädt niemand neu. Die neuen Symbole liegen da und
    werden nicht angesehen.

    Der Umweg über Adwaita erzwingt es: zweimal eine echte Änderung.
    Das kurze Flackern ist der Preis dafür, dass man das Ergebnis
    sieht, ohne sich abzumelden.

    In meinen eigenen Versuchen hatte ich genau das von Hand getan -
    und deshalb nie bemerkt, dass der Befehl es nicht tut.
    """
    jetzt = subprocess.run(
        ["gsettings", "get", ICON_SCHEMA, "icon-theme"],
        capture_output=True, text=True,
    )
    schon_gesetzt = name in (jetzt.stdout or "")

    if schon_gesetzt:
        subprocess.run(
            ["gsettings", "set", ICON_SCHEMA, "icon-theme", "Adwaita"],
            capture_output=True, text=True,
        )
        # Kurz, aber nicht null: Die Programme brauchen einen Moment,
        # um die Änderung überhaupt zu bemerken. Ohne Pause sehen sie
        # am Ende nur den Endwert - und der ist derselbe wie vorher.
        time.sleep(0.4)

    ergebnis = subprocess.run(
        ["gsettings", "set", ICON_SCHEMA, "icon-theme", name],
        capture_output=True, text=True,
    )
    if ergebnis.returncode != 0:
        print(
            f"Symbolsatz nicht gesetzt: {ergebnis.stderr.strip()}",
            file=sys.stderr,
        )
        return False
    return True


def _ordnerfarbe_einzeln(ordner, farbe, faerben, befehl_bauen) -> int:
    if not ordner.is_dir():
        print(f"Kein Ordner: {ordner}", file=sys.stderr)
        return 1

    symbol = faerben(ordner, farbe)
    if symbol is None:
        print("Die Vorlage fehlt – ohne Adwaita geht es nicht.", file=sys.stderr)
        return 1

    ergebnis = subprocess.run(
        befehl_bauen(ordner, symbol), capture_output=True, text=True
    )
    if ergebnis.returncode != 0:
        print(f"Nicht gesetzt: {ergebnis.stderr.strip()}", file=sys.stderr)
        return 1

    print(f"{ordner.name} ist jetzt {farbe}.")

    # DIE VERKNÜPFUNGEN ZIEHEN MIT.
    #
    # Eine Verknüpfung ist eine eigene Datei mit eigenen
    # Eigenschaften und erbt nichts von ihrem Ziel. Ohne diese
    # Zeilen stünde auf dem Schreibtisch ein blauer Ordner neben
    # einem roten im Dateimanager - und beide wären derselbe.
    #
    # Hier und nicht in der Erweiterung für den Dateimanager: Die
    # wird nur beim Start von Nautilus geladen, und über die
    # Kommandozeile ist sie gar nicht im Spiel.
    from .ordnerfarben import verknuepfungen_zu

    for verknuepfung in verknuepfungen_zu(ordner):
        subprocess.run(
            befehl_bauen(verknuepfung, symbol), capture_output=True, text=True
        )
        print(f"  Verknüpfung auf dem Schreibtisch mitgefärbt.")

    return 0


def _raeume_alten_namen_weg() -> None:
    """Reste aus der Zeit als FENSTERWechsel entfernen.

    Läuft bei jedem "anwenden" und findet beim zweiten Mal nichts
    mehr. Das ist billiger als ein Zustandsmerker, der selbst falsch
    stehen kann - und es greift auch bei dem, der die neue Fassung
    auf einen alten Stand legt.
    """
    try:
        from .umzug import raeume_auf

        getan = raeume_auf()
    except OSError as fehler:
        print(f"Alte Reste nicht entfernt: {fehler}", file=sys.stderr)
        return

    if getan:
        print("Aus der Zeit als FENSTERWechsel entfernt:")
        for eintrag in getan:
            print(f"  {eintrag}")


def _befehl_einstellungen(args) -> int:
    """Das Einstellungsfenster öffnen.

    Es gehört der Erweiterung, nicht diesem Programm – deshalb
    ``gnome-extensions prefs`` und kein eigenes Fenster. Zwei
    Fenster mit denselben Schaltern wären zwei Wahrheiten.

    GEBRAUCHT WIRD DER BEFEHL VOR ALLEM VON AUSSEN: Der Eintrag in
    der Software-Verwaltung muss auf etwas zeigen, das sich
    starten lässt. »fensterrahmen bericht« in einem Terminal wäre
    das falsche Bild für jemanden, der gerade in einer grafischen
    Liste auf »Öffnen« geklickt hat.
    """
    from .gnome import EIGENE_LEISTE

    if not shutil.which("gnome-extensions"):
        print(
            "Das Einstellungsfenster gehört zur GNOME-Erweiterung.\n"
            "Ohne GNOME gibt es sie nicht.",
            file=sys.stderr,
        )
        return 1

    ergebnis = subprocess.run(
        ["gnome-extensions", "prefs", EIGENE_LEISTE],
        capture_output=True, text=True,
    )
    if ergebnis.returncode != 0:
        print(
            "Das Einstellungsfenster ließ sich nicht öffnen – ist die "
            "Erweiterung installiert und eingeschaltet?\n"
            f"    {ergebnis.stderr.strip()}",
            file=sys.stderr,
        )
        return 1
    return 0


def _befehl_symbolsatz(args) -> int:
    """Den Symbolsatz anzeigen oder wechseln.

    Gewünscht von Stephan am 19.11.2026: "Baue noch die Iconsets
    als Optionen ein, aber nur soweit es lizenztechnisch sauber
    ist."

    Angeboten wird, was installiert ist. Was fehlt, wird mit dem
    Befehl für DIESE Distribution genannt – installiert wird
    nichts, wie überall in diesem Programm.
    """
    from .distribution import SYMBOLSAETZE, nachinstallieren
    from .ordnerfarben import SATZNAME, symbolsaetze

    if args.zuruecksetzen:
        subprocess.run(
            ["gsettings", "reset", ICON_SCHEMA, "icon-theme"],
            capture_output=True, text=True,
        )
        print("Symbolsatz zurückgestellt.")
        return 0

    vorhanden = symbolsaetze()

    if args.liste:
        # FUER DAS EINSTELLUNGSFENSTER, nicht für Menschen.
        #
        # Das Fenster könnte die Symbolsätze selbst aufzählen, und
        # genau das soll es nicht: Welcher Ordner ein Satz ist und
        # welcher färbbare Ordner enthält, steht in
        # ordnerfarben.py. Dieselbe Prüfung ein zweites Mal in
        # JavaScript wären zwei Prüfungen, die irgendwann
        # verschiedene Listen ergeben.
        #
        # Tabulator als Trenner, weil kein Satzname einen enthält -
        # anders als Leerzeichen ("Papirus Dark") und Doppelpunkte.
        jetzt = _grundsatz_jetzt()
        for ordner, name in vorhanden:
            if ordner == SATZNAME:
                continue  # Der eigene Satz ist keine Wahl, sondern das Ergebnis.
            marke = "*" if ordner == jetzt else "-"
            print(f"{marke}\t{ordner}\t{name}")
        return 0

    if not args.name:
        jetzt = subprocess.run(
            ["gsettings", "get", ICON_SCHEMA, "icon-theme"],
            capture_output=True, text=True,
        ).stdout.strip().strip("'")

        print("Installierte Symbolsätze:\n")
        for ordner, name in vorhanden:
            marke = "*" if ordner == jetzt else " "
            eigener = "  (von FENSTERRahmen angelegt)" if ordner == SATZNAME else ""
            print(f"  {marke} {ordner:24} {name}{eigener}")

        fehlend = [
            (n, p, art) for n, p, art in SYMBOLSAETZE
            if not any(n.lower() in o.lower() for o, _ in vorhanden)
        ]
        if fehlend:
            print("\nNicht installiert:\n")
            for name, paket, art in fehlend:
                print(f"    {name:10} {art}")
                print(f"               {nachinstallieren(paket)}")

        print("\nWechseln mit:  fensterrahmen symbolsatz <Name>")
        return 0

    bekannt = {o for o, _ in vorhanden}
    if args.name not in bekannt:
        print(f"Kein Symbolsatz namens {args.name!r}.", file=sys.stderr)
        print("Vorhanden: " + ", ".join(sorted(bekannt)), file=sys.stderr)
        return 1

    # DIE ORDNERFARBE ZIEHT MIT UM.
    #
    # Hier lag der eigentliche Widerspruch: Unser Ordnerfarben-Satz
    # IST ein Symbolsatz, also derselbe Schalter. Wer Papirus wählte,
    # verlor die Farbe; wer die Farbe behielt, bekam Adwaita. Eines
    # von beidem verschwand immer, und keines sagte, warum.
    #
    # Gelöst wird es nicht mit einem Hinweis, sondern indem der Satz
    # neu gebaut wird – auf dem gewählten Grundsatz, in derselben
    # Farbe. Ein Hinweis hätte dem Benutzer die Arbeit überlassen,
    # die das Programm selbst tun kann.
    from .ordnerfarben import erzeuge_satz, satz_zustand
    zustand = satz_zustand()

    if zustand and args.name != SATZNAME:
        _, farbe = zustand
        if farbe:
            pfad, anzahl = erzeuge_satz(farbe, grundsatz=args.name)
            if anzahl:
                print(
                    f"{args.name} mit {anzahl} Ordnersymbolen in {farbe}."
                )
                return 0 if _symbolsatz_setzen(pfad.name) else 1
            print(
                f"In {args.name} ist kein färbbares Ordnersymbol zu "
                f"finden – die Ordnerfarbe {farbe} entfällt damit."
            )

    ergebnis = subprocess.run(
        ["gsettings", "set", ICON_SCHEMA, "icon-theme", args.name],
        capture_output=True, text=True,
    )
    if ergebnis.returncode != 0:
        print(f"Nicht gesetzt: {ergebnis.stderr.strip()}", file=sys.stderr)
        return 1

    print(f"Symbolsatz: {args.name}")
    return 0


def _befehl_verknuepfen(args) -> int:
    """Einen Ordner auf dem Schreibtisch verknüpfen oder die
    Verknüpfung entfernen.

    Ein eigener Befehl und keine Zeile in der Erweiterung für den
    Dateimanager: Die wird nur beim Start von Nautilus geladen, also
    läuft dort nach jeder Änderung erst einmal der alte Code. Was
    hier steht, gilt sofort und auf jedem Weg.
    """
    import os

    from .ordnerfarben import schreibtisch, verknuepfe_mit_schreibtisch

    ordner = Path(args.ordner).expanduser()

    if args.entfernen:
        ort = schreibtisch()
        if ort is None:
            print("Kein Schreibtischordner gefunden.", file=sys.stderr)
            return 1

        ziel = ort / ordner.name
        # NUR Verknüpfungen, und nur die auf genau diesen Ordner.
        # Ohne diese Prüfung ließe sich mit einem Tippfehler ein
        # echter Ordner auf dem Schreibtisch löschen.
        if not ziel.is_symlink() or ziel.resolve() != ordner.resolve():
            print(f"Keine Verknüpfung auf {ordner.name} gefunden.",
                  file=sys.stderr)
            return 1

        os.unlink(ziel)
        print(f"{ordner.name} ist nicht mehr auf dem Schreibtisch.")
        return 0

    ziel, mitfarbe = verknuepfe_mit_schreibtisch(ordner)
    if ziel is None:
        print(
            f"Nicht verknüpft: {ordner} ist kein Ordner, oder auf dem "
            "Schreibtisch liegt schon etwas dieses Namens.",
            file=sys.stderr,
        )
        return 1

    print(f"{ordner.name} liegt jetzt auf dem Schreibtisch.")
    if mitfarbe:
        print("  Die Farbe ist mitgekommen.")
    return 0


def _ordnerfarbe_zuruecksetzen(entferne_satz) -> int:
    """Zurück zum Symbolsatz des Systems.

    ERST zurückstellen, DANN löschen. Andersherum zeigte GNOME für
    einen Moment auf einen Satz, den es nicht mehr gibt – und ein
    Symbolsatz, der fehlt, bedeutet: gar keine Symbole.
    """
    subprocess.run(
        ["gsettings", "reset", ICON_SCHEMA, "icon-theme"],
        capture_output=True, text=True,
    )
    geloescht = entferne_satz()
    print(
        "Ordnersymbole zurückgestellt."
        if geloescht else "Es war nichts eingefärbt."
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    zerleger = argparse.ArgumentParser(
        prog="fensterrahmen",
        description="Eine vertraute Oberfläche für Umsteiger - auf GNOME.",
    )
    zerleger.add_argument("--version", action="version", version=__version__)

    # --desktop haengt an beiden Stellen, damit beide Reihenfolgen
    # gehen: "--desktop gnome bericht" UND "bericht --desktop gnome".
    # Nur am Hauptparser waere die zweite - die naheliegendere - ein
    # Fehler mit unverstaendlicher Meldung.
    #
    # ABER: Beide muessen in VERSCHIEDENE Ziele schreiben. Mit
    # demselben dest ueberschreibt der Unterbefehl den Wert des
    # Hauptparsers mit None, sobald dort nichts angegeben wurde - und
    # dann greift die Erkennung des laufenden Systems. Der Benutzer
    # tippt "--desktop gnome" und bekommt den erkannten. Gefunden am
    # 18.11.2026 durch test_desktop_vor_und_nach_dem_unterbefehl; von
    # Hand faellt so etwas nur auf, wenn man beide Reihenfolgen
    # ausprobiert.
    gemeinsam = argparse.ArgumentParser(add_help=False)
    gemeinsam.add_argument(
        "--desktop",
        dest="desktop_unterbefehl",
        choices=sorted(BACKENDS),
        help="Desktop vorgeben statt erkennen lassen",
    )
    gemeinsam.add_argument(
        "--warten",
        action="store_true",
        help=(
            "Am Ende auf die Eingabetaste warten. Für Menüeinträge, "
            "die ein Terminalfenster öffnen"
        ),
    )
    gemeinsam.add_argument(
        "--leiste",
        choices=LEISTENPLAETZE,
        help="Wo die Leiste sitzt (Vorgabe: unten)",
    )
    gemeinsam.add_argument(
        "--stil",
        choices=STILE,
        help=(
            "rand = Symbole am linken Rand (Vorgabe), "
            "zentriert = Symbole in der Leistenmitte"
        ),
    )
    zerleger.add_argument(
        "--desktop",
        dest="desktop_vorn",
        choices=sorted(BACKENDS),
        help=argparse.SUPPRESS,
    )
    unter = zerleger.add_subparsers(dest="befehl", required=True)

    unter.add_parser(
        "bericht", parents=[gemeinsam], help="Zeigen, was ist und was zu tun wäre"
    )
    unter.add_parser(
        "erklaeren", parents=[gemeinsam], help="Begründung für jedes Merkmal"
    )

    anwenden = unter.add_parser(
        "anwenden",
        parents=[gemeinsam],
        help="Umstellen (Trockenlauf ohne --wirklich)",
    )
    anwenden.add_argument(
        "--wirklich",
        action="store_true",
        help="Nicht nur zeigen, sondern ausführen",
    )

    unter.add_parser(
        "zurueck", parents=[gemeinsam], help="Die letzte Sicherung einspielen"
    )

    unter.add_parser(
        "wechseln",
        parents=[gemeinsam],
        help="Zwischen GNOME und FENSTERRahmen hin- und herschalten",
    )

    menue = unter.add_parser(
        "menue",
        parents=[gemeinsam],
        help="Die Einträge unter Systemwerkzeuge anlegen oder entfernen",
    )
    menue.add_argument(
        "--entfernen",
        action="store_true",
        help="Einträge löschen statt anlegen",
    )

    ordner = unter.add_parser(
        "ordnerfarbe",
        parents=[gemeinsam],
        help="Die Ordnersymbole einfärben – alle oder einen einzelnen",
    )
    ordner.add_argument(
        "farbe",
        nargs="?",
        help="Die Farbe als #rrggbb, zum Beispiel '#2ec27e'",
    )
    ordner.add_argument(
        "--ordner",
        metavar="PFAD",
        help="Nur diesen einen Ordner einfärben, nicht alle",
    )
    ordner.add_argument(
        "--zuruecksetzen",
        action="store_true",
        help="Zurück zu den Symbolen des Systems",
    )

    unter.add_parser(
        "einstellungen",
        parents=[gemeinsam],
        help="Das Einstellungsfenster öffnen",
    )

    symbolsatz = unter.add_parser(
        "symbolsatz",
        parents=[gemeinsam],
        help="Den Symbolsatz des Systems anzeigen oder wechseln",
    )
    symbolsatz.add_argument(
        "name",
        nargs="?",
        help="Welcher Satz – ohne Angabe wird die Liste gezeigt",
    )
    symbolsatz.add_argument(
        "--liste",
        action="store_true",
        help="Nur die Namen, einer je Zeile – für das Einstellungsfenster",
    )
    symbolsatz.add_argument(
        "--zuruecksetzen",
        action="store_true",
        help="Zurück zum Satz des Systems",
    )

    verknuepfen = unter.add_parser(
        "verknuepfen",
        parents=[gemeinsam],
        help="Einen Ordner auf dem Schreibtisch verknüpfen – mit seiner Farbe",
    )
    verknuepfen.add_argument("ordner", help="Welcher Ordner")
    verknuepfen.add_argument(
        "--entfernen",
        action="store_true",
        help="Die Verknüpfung wieder löschen",
    )

    args = zerleger.parse_args(argv)

    # Beide Stellen zusammenfuehren. Der Unterbefehl gewinnt, wenn dort
    # etwas steht - sonst gilt, was vorn angegeben wurde.
    args.desktop = getattr(args, "desktop_unterbefehl", None) or args.desktop_vorn

    ergebnis = {
        "bericht": _befehl_bericht,
        "erklaeren": _befehl_erklaeren,
        "anwenden": _befehl_anwenden,
        "zurueck": _befehl_zurueck,
        "wechseln": _befehl_wechseln,
        "menue": _befehl_menue,
        "ordnerfarbe": _befehl_ordnerfarbe,
        "verknuepfen": _befehl_verknuepfen,
        "symbolsatz": _befehl_symbolsatz,
        "einstellungen": _befehl_einstellungen,
    }[args.befehl](args)

    if getattr(args, "warten", False):
        _warte_auf_eingabe()
    return ergebnis


if __name__ == "__main__":
    raise SystemExit(main())
