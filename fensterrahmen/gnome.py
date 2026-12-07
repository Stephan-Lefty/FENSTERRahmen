"""Backend fuer GNOME (Debian 13, GNOME 48).

Alles hier laeuft ueber gsettings. Kein Theme, keine Datei in
/usr/share, kein Eingriff in GNOME selbst - das ist der Punkt, an dem
dieses Programm sich von den ueblichen Umbau-Anleitungen
unterscheidet. Eine dconf-Einstellung ueberlebt ein GNOME-Upgrade; ein
ersetztes Stylesheet nicht.

Herkunft der Schluessel: Alle Werte unten sind am 18.11.2026 gegen die
tatsaechlichen Schemata geprueft (gsettings range beziehungsweise die
Schema-Datei der Erweiterung), nicht aus dem Gedaechtnis geschrieben.
Wo das nicht moeglich war, steht Stand.UNGEPRUEFT.
"""

from __future__ import annotations

import re
from pathlib import Path

from .distribution import nachinstallieren
from .backend import (
    LEISTE_NACH_D2P,
    LEISTE_LINKS,
    LEISTE_RECHTS,
    LEISTE_UNTEN,
    STIL_LINKS,
    STIL_MITTIG,
    Antwort,
    Schritt,
    Stand,
    Umgebung,
)

NAME = "GNOME"


def bild(name: str) -> str:
    """Pfad zu einer mitgelieferten Bilddatei.

    Liegt im Paket, nicht im Repo: Die Werte sind DATEIPFADE, die
    GNOME zur Laufzeit liest. Ein Pfad ins Quellverzeichnis waere
    nach einer Installation ungueltig - der Startknopf bliebe leer,
    der Hintergrund schwarz.
    """
    return str(Path(__file__).parent / "bilder" / name)


def hintergrund(stil: str, dunkel: bool = False) -> str | None:
    """Das Hintergrundbild zum Stil - oder None fuer "keines".

    Es gehoert zum Stil wie die Leiste, nicht zur Optik im Sinne
    eines Themes: Ein Hintergrundbild ueberschreibt nichts und
    laesst sich mit zwei Klicks aendern.

    HELL UND DUNKEL SIND VERSCHIEDENE BILDER. Vorher stand in
    beiden Feldern dasselbe - kein Fehler, aber eine verschenkte
    Haelfte, seit es die Motive als Paare gibt.

    ZWEI FAELLE LIEFERN SEIT DEM 05.12.2026 None, UND DAS IST EINE
    ENTSCHEIDUNG, KEINE LUECKE.

    Hier lagen zwei weitere Bilder im Paket: hintergrund-gnome.png
    fuer den Stil "original" und hintergrund-vertraut.png als
    Rueckfall. Beide hatten 1672x941 - ein knappes Viertel von 4K,
    auf einem 4K-Schirm also um das 2,3-fache hochgerechnet und
    sichtbar weich. Stephan hat sie verworfen, statt sie neu
    erzeugen zu lassen.

    Was an ihre Stelle tritt, ist nicht ein anderes Bild, sondern
    GAR KEINES - und das trifft die Sache besser:

      "original"  heisst "so wie GNOME es meint". Dann ist GNOMEs
                  eigenes Bild die richtige Antwort und nicht unseres.
      Rueckfall   greift, wenn die Motive nicht installiert sind.
                  Ein Pfad ins Leere waere ein schwarzer Schreibtisch;
                  nichts zu setzen laesst stehen, was da ist.

    Wer None bekommt, setzt den Schluessel NICHT - weder auf einen
    Pfad noch auf eine leere Zeichenkette. Siehe
    _hintergrundschritte().
    """
    if stil == ORIGINAL_STIL:
        return None

    from .hintergruende import BILDER, DUNKEL, HELL, wallpaperordner

    ordner = wallpaperordner()
    stamm = BILDER[0][0]
    datei = ordner / f"{stamm}{DUNKEL if dunkel else HELL}"
    if datei.is_file():
        return str(datei)

    return None


def _dconf_wert(pfad: str) -> str:
    """Was unter diesem dconf-Pfad WIRKLICH steht. Leer, wenn nichts.

    Der Unterschied zu gsettings: Dort kommt notfalls der Wert aus
    dem Schema zurueck, und der sieht aus wie eine Entscheidung des
    Benutzers, obwohl nie jemand etwas eingestellt hat.
    """
    import subprocess

    try:
        ergebnis = subprocess.run(
            ["dconf", "read", pfad],
            capture_output=True, text=True, timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return ""

    return ergebnis.stdout.strip()


def darf_setzen(wert: str) -> bool:
    """Darf FENSTERRahmen das Hintergrundbild setzen?

    NUR DREI FAELLE SAGEN JA:

      leer            Es gibt keines - dann ist ein Vorschlag
                      willkommen.
      zeigt ins Leere Das Bild existiert nicht mehr. GNOME zeigt
                      dann die Grundfarbe, meist Weiss, und sagt
                      nicht warum. Genau das ist Stephan am
                      20.11.2026 passiert: In seiner Sicherung
                      stand noch ein Pfad nach /opt/fensterwechsel,
                      aus der Zeit vor der Umbenennung.
      eines von uns   Dann aendert ein neuer Vorschlag nichts, aber
                      ein aelteres eigenes Bild darf durch das
                      aktuelle ersetzt werden.

    IN ALLEN ANDEREN FAELLEN NEIN. Wer sich ein Bild ausgesucht
    hat, soll es behalten - auch beim Hin- und Herwechseln.
    Stephan dazu: "Ich habe ein Wallpaper von GNOME genommen und
    bei GNOME und Windows hinterlegt" - und bekam beim Wechseln
    jedes Mal ein anderes.

    Ein Vorschlag darf einmal gemacht werden. Ihn bei jedem Lauf zu
    wiederholen ist keine Voreinstellung mehr, sondern eine
    Korrektur des Benutzers.
    """
    if not wert or wert.strip("'\"") in ("", "file://"):
        return True

    pfad = wert.strip("'\"")
    if pfad.startswith("file://"):
        if not Path(pfad[7:]).is_file():
            return True

    return _von_uns(pfad)


def _von_uns(wert: str) -> bool:
    """Steht dort schon eines unserer Bilder?

    Gemeldet von Stephan am 20.11.2026: "Wenn man wieder
    zurueckwechselt, dann erscheinen nicht die eingestellten
    Wallpaper."

    Richtig - "anwenden" setzte den Hintergrund jedes Mal neu, auch
    wenn der Benutzer laengst eines der sechs mitgelieferten Motive
    gewaehlt hatte. Seine Wahl wurde bei jedem Hinwechseln
    weggeworfen, und zwar auf ein Bild, das es vor den sechs gab.

    Ein Vorschlag darf einmal gemacht werden; ihn bei jedem Lauf zu
    wiederholen ist keine Voreinstellung mehr, sondern eine
    Korrektur des Benutzers.
    """
    if not wert:
        return False

    from .hintergruende import wallpaperordner

    ort = str(wallpaperordner())
    # Der alte Name gehoert dazu: Ein Bild aus der Zeit als
    # FENSTERWechsel ist genauso unseres, und es darf ersetzt
    # werden - sonst bliebe ein toter Pfad fuer immer stehen.
    return (
        ort in wert
        or "fensterrahmen/bilder/hintergrund" in wert
        or "fensterwechsel/bilder/hintergrund" in wert
        or "/backgrounds/fensterrahmen/" in wert
    )


#: Kennung fuer "kein vertrauter Stil" - hier nur, um den Hintergrund
#: zuzuordnen, ohne stand.py zu importieren (das wuerde einen Kreis
#: ergeben: stand -> backend -> gnome -> stand).
ORIGINAL_STIL = "original"


def startknopf_symbol() -> str:
    """Pfad zum Symbol der Menueeintraege.

    Das bunte Programmsymbol: Klassisch, Modern und zurueck stehen in
    der Programmliste neben anderen Programmen, und dort ist Farbe das
    Uebliche.

    Liegt im Paket, nicht im Repo: Es wird ein DATEIPFAD gesetzt, und
    die Datei wird bei jedem Start gelesen. Ein Pfad ins
    Quellverzeichnis waere nach einer Installation ungueltig, und der
    Eintrag bliebe leer.
    """
    return bild("startknopf.png")


def menuesymbol() -> str:
    """Pfad zum Symbol fuer den Startknopf in der Leiste.

    Das graue: In der Leiste steht der Knopf neben Uhr und
    Systemsymbolen, und die sind einfarbig. Ein buntes Bild daneben
    liest sich wie ein weiteres Programm, nicht wie der Zugang zum
    Menue (Stephan, 19.11.2026).
    """
    return bild("menuesymbol.png")

# Die eigene Erweiterung. Sie liegt in diesem Repository unter
# erweiterung/ und ersetzt zwei der vier fremden: die Leiste
# (dash-to-panel) und das Startmenue (ArcMenu).
#
# WARUM SIE EINEN VORRANG BRAUCHT
#
# Gemeldet von Stephan am 19.11.2026: "Beim erneuten Anmelden haben
# wir wieder 2 Leisten uebereinander." Die Ursache war kein Fehler,
# sondern ein Widerspruch - FENSTERRahmen schaltete dash-to-panel
# ein, weil die Taskleiste eines der neun Merkmale ist, und die
# eigene Erweiterung war daneben auch an. Jedes Umstellen brachte
# beide zurueck.
#
# Deshalb gilt ab hier: Ist die eigene Leiste installiert, gewinnt
# sie, und die fremde wird ABGESCHALTET statt uebergangen. Sie nur
# nicht einzuschalten genuegt nicht - sie war ja schon an.
EIGENE_LEISTE = "fensterleiste@fensterrahmen.stephanlefty.de"

#: Das Schema der eigenen Erweiterung. Es liegt in ihrem Ordner und
#: nicht im systemweiten Zwischenspeicher - _setze() findet es ueber
#: umgebung.schemadir_fuer(), genau wie bei ArcMenu.
EIGENES_SCHEMA = "org.gnome.shell.extensions.fensterleiste"

# Die vier fremden Erweiterungen, auf denen das Ganze einmal stand.
#
# GEBRAUCHT WIRD KEINE DAVON MEHR. Leiste und Startmenue kommen seit
# dem 20.11.2026 aus der eigenen Erweiterung, das Einrasten in den
# Ecken seit dem 24.11.2026, die Schreibtischsymbole seit dem
# 25.11.2026. Die Tabelle bleibt aus zwei Gruenden stehen:
#
#   1. Fehlt die eigene Erweiterung, gibt es fuer Leiste und
#      Startmenue weiterhin den Weg ueber dash-to-panel und ArcMenu.
#      Dann wird auch das Paket genannt (_fehlt_hinweis).
#   2. Wer eine davon liegen hat, bekommt sie ABGESCHALTET - und
#      dafuer muss man ihre Namen kennen.
#
# Was hier steht, wird also nicht mehr empfohlen, sondern erkannt.
PAKETE = {
    "dash-to-panel@jderose9.github.com": "gnome-shell-extension-dash-to-panel",
    "arcmenu@arcmenu.com": "gnome-shell-extension-arc-menu",
    "tiling-assistant@leleat-on-github": "gnome-shell-extension-tiling-assistant",
    "ding@rastersoft.com": "gnome-shell-extension-desktop-icons-ng",
}

# Das Schema zu jeder fremden Erweiterung. Daran laesst sich erkennen,
# ob sie ueberhaupt installiert ist - eine nicht installierte
# abschalten zu wollen, gaebe nur eine Fehlermeldung.
#: Fremde Erweiterungen und ihr Schema. Gebraucht wird das an zwei
#: Stellen: um zu erkennen, ob eine davon ueberhaupt installiert ist,
#: und um sie abzuschalten, sobald die eigene dieselbe Aufgabe
#: uebernimmt.
PAKETE_SCHEMA = {
    "dash-to-panel@jderose9.github.com": "org.gnome.shell.extensions.dash-to-panel",
    "arcmenu@arcmenu.com": "org.gnome.shell.extensions.arcmenu",
    "tiling-assistant@leleat-on-github": "org.gnome.shell.extensions.tiling-assistant",
    "ding@rastersoft.com": "org.gnome.shell.extensions.ding",
}

# ArcMenus Layout-Namen sind NICHT stabil. Geprueft am 18.11.2026:
#
#     v65 (Debian trixie, Paket 65-2):  Mint  Redmond  Eleven  Default
#     master (neuer):                   mint  redmond  11      arcmenu
#
# Ein ungueltiger Wert wird nicht abgewiesen - das Menue faellt still
# auf Default zurueck. Wer den Bildschirm nicht sieht, merkt davon
# nichts. Deshalb wird der Name zur Laufzeit aus dem Schema geholt und
# nicht hier hineingeschrieben.
#
# Reihenfolge = Vorliebe. Mint zuerst, weil es Kategorien UND
# Programmliste gleichzeitig zeigt; Redmond als Rueckfall, weil es die
# Liste ebenfalls sofort zeigt. "Eleven"/"11" steht bewusst NICHT hier:
# Es versteckt die Programmliste hinter einem Knopf und verfehlt damit
# das Merkmal, um das es geht.
LAYOUT_WUNSCH = {
    # Klassisch: Kategorien UND Programmliste, beides sofort da.
    STIL_LINKS: ("Mint", "mint", "Redmond", "redmond"),
    # Neuerer Stil: angeheftete Programme als Raster. Die Programmliste
    # steckt hier hinter einem Knopf - fuer dieses Layout ist das
    # richtig, weil es genau das nachbildet, was neuere Umsteiger
    # kennen. Als VORGABE waere es falsch, deshalb steht es nur hier.
    # Die Namen hier sind ArcMenus EIGENE Layout-Werte, keine
    # Bezeichnungen von uns. Sie stehen so im Schema der Erweiterung
    # und muessen woertlich uebereinstimmen - ein geaenderter Wert
    # faellt still auf Default zurueck.
    STIL_MITTIG: ("Eleven", "11", "Windows", "windows"),
}

ARCMENU_SCHEMA = "org.gnome.shell.extensions.arcmenu"

# Woran sich erkennen laesst, ob die Kategorie-Symbole fuer das
# Startmenue vorhanden sind. Eine einzelne Datei als Stellvertreter -
# sie kommt aus adwaita-icon-theme-legacy und ist genau dann da, wenn
# auch die anderen da sind.
MENUESYMBOL_PROBE = "/usr/share/icons/AdwaitaLegacy/index.theme"

# Woran sich erkennen laesst, ob ArcMenus Oberflaeche uebersetzt ist.
#
# Debians Paket legt die Uebersetzungen nach po/<sprache>.mo. GNOME
# sucht sie aber unter locale/<sprache>/LC_MESSAGES/<domain>.mo - die
# Dateien sind also DA und werden trotzdem nicht gefunden. Das Menue
# bleibt englisch ("Search...", "Pinned", "All Apps"), obwohl das
# System auf Deutsch steht (gemeldet von Stephan am 19.11.2026).
#
# Dieselbe Sorte Paketfehler wie beim Schema-Tippfehler, nur eine
# Ebene weiter. Beheben laesst es sich nur mit Schreibrechten in
# /usr/share - deshalb wird es gemeldet und nicht getan.
UEBERSETZUNG_PROBE = (
    "/usr/share/gnome-shell/extensions/arcmenu@arcmenu.com"
    "/locale/de/LC_MESSAGES/arcmenu.mo"
)
UEBERSETZUNG_QUELLE = (
    "/usr/share/gnome-shell/extensions/arcmenu@arcmenu.com/po"
)

# Was in der Leiste liegt und wo. dash-to-panel legt das pro Bildschirm
# ab und benutzt seit Fassung 56 die Seriennummer des Monitors als
# Schluessel, faellt aber ausdruecklich auf den Index zurueck
# (panelSettings.js, getMonitorSetting). "0" ist der Hauptbildschirm.
#
# Zwei Dinge sind hier Absicht:
#
#   showAppsButton visible=false   Das Punkteraster ganz links. Es
#       oeffnet GNOMEs Programmuebersicht - also genau die Ansicht,
#       von der FENSTERRahmen wegfuehren soll. Zwei Startknoepfe
#       nebeneinander, die Verschiedenes tun, sind schlimmer als
#       keiner.
#   activitiesButton visible=false Dasselbe fuer "Aktivitaeten".
#
# Die Reihenfolge der Eintraege ist die Reihenfolge in der Leiste:
# links die Programme, rechts Uhr und Systemmenue - wie gewohnt.
def monitorschluessel(umgebung: Umgebung, schema: str, schluessel: str) -> str:
    """Unter welchem Schluessel dash-to-panel diesen Monitor fuehrt.

    DIE FALLE (19.11.2026, Stephan: die Leiste blieb unten, obwohl
    "links" gesetzt war):

    dash-to-panel speichert pro Bildschirm und benutzt seit Fassung
    56 die Kennung des Monitors als Schluessel - etwa
    "RHT-0x00000000". Im Quelltext steht, dass es beim LESEN auf den
    Index "0" zurueckfaellt, und darauf hatte ich mich verlassen.
    Beim SCHREIBEN gilt das nicht: Sobald die Erweiterung selbst
    speichert, ersetzt sie {"0":"LEFT"} durch
    {"RHT-0x00000000":"BOTTOM"} - mit ihrem eigenen Wert. Die
    Einstellung war gesetzt und wirkungslos.

    Deshalb wird der Schluessel aus dem JETZIGEN Wert geholt. Nur
    wenn dort nichts steht, bleibt "0" als Rueckfall - beim allerersten
    Lauf, bevor dash-to-panel je gespeichert hat, ist das richtig.
    """
    jetzt = umgebung.schema_wert(schema, schluessel)
    if jetzt:
        # '{"RHT-0x00000000":"BOTTOM"}' -> RHT-0x00000000
        treffer = re.search(r'\{\s*"([^"]+)"\s*:', jetzt)
        if treffer:
            return treffer.group(1)
    return "0"


def startsymbol_groesse(leiste: str) -> float:
    """Wie gross das Startsymbol sein muss, damit es zu den anderen passt.

    Fest 26 Pixel waren zu klein (Stephan, 19.11.2026: "bis auf das
    FENSTERRahmen Icon sind alle anderen groesser"). Die
    Programmsymbole richten sich nach der Leiste, das Startsymbol
    nicht - und bei einer senkrechten Leiste mit 64 Pixeln faellt der
    Unterschied noch deutlicher aus.

    dash-to-panel laesst je Seite einen Rand von appicon-margin
    (8 Pixel in der Vorgabe). Dieselbe Rechnung hier ergibt ein
    Symbol, das neben den anderen nicht abfaellt.
    """
    return float(leistenbreite(leiste) - 2 * 8)


def leistenbreite(leiste: str) -> int:
    """Wie stark die Leiste ist - quer gemessen.

    Eine senkrechte Leiste braucht mehr: Dort steht die Uhr
    uebereinander statt nebeneinander, und bei 44 Pixeln waere sie
    abgeschnitten. 64 ist der kleinste Wert, bei dem sie in der
    Debian-VM vollstaendig lesbar blieb.
    """
    return 64 if leiste in (LEISTE_LINKS, LEISTE_RECHTS) else 44


def elemente(stil: str, leiste: str = LEISTE_UNTEN, monitor: str = "0") -> str:
    """Die Aufteilung der Leiste - je nach Stil.

    Der einzige Unterschied ist die Position der Fensterliste:

        STIL_LINKS   "stackedTL"    Symbole am linken Rand (klassisch)
        STIL_MITTIG  "centerMonitor" Symbole in der Mitte (neuer)

    "centerMonitor" statt "centerBox": Letzteres zentriert zwischen
    den Nachbarelementen, nicht auf dem Bildschirm - bei einer Uhr
    rechts saesse die Leiste dann sichtbar schief.

    leftBox UND taskbar wandern GEMEINSAM. In der leftBox sitzt
    ArcMenus Startknopf; stuende nur die Fensterliste in der Mitte,
    bliebe er allein am linken Rand zurueck.

    ArcMenus eigenes position-in-panel='Center' hilft dabei NICHT -
    im Gegenteil: Es legt den Knopf in dash-to-panels centerBox, und
    die ist hier rechts gestapelt. Der Knopf landet dann VOR DER UHR.
    Beides am 19.11.2026 nacheinander passiert und von Stephan
    gemeldet ("jetzt ist das Icon rechts").
    """
    mitte = "centerMonitor" if stil == STIL_MITTIG else "stackedTL"

    # Bei einer SENKRECHTEN Leiste (links oder rechts) bedeutet
    # "stackedTL" oben und "stackedBR" unten - die Begriffe sind
    # relativ zur Leiste, nicht zum Bildschirm. Die Aufteilung passt
    # dadurch von selbst: Startknopf und Programme oben, Uhr und
    # Systemmenue unten. Genau so sitzt eine seitliche Leiste auch
    # auf dem gewohnten System.
    #
    # "centerMonitor" ergibt dort eine senkrecht zentrierte
    # Programmliste - auch das stimmt.
    return (
        '{"' + monitor + '":['
        '{"element":"showAppsButton","visible":false,"position":"stackedTL"},'
        '{"element":"activitiesButton","visible":false,"position":"stackedTL"},'
        f'{{"element":"leftBox","visible":true,"position":"{mitte}"}},'
        f'{{"element":"taskbar","visible":true,"position":"{mitte}"}},'
        '{"element":"centerBox","visible":true,"position":"stackedBR"},'
        '{"element":"rightBox","visible":true,"position":"stackedBR"},'
        '{"element":"dateMenu","visible":true,"position":"stackedBR"},'
        '{"element":"systemMenu","visible":true,"position":"stackedBR"},'
        '{"element":"desktopButton","visible":true,"position":"stackedBR"}'
        "]}"
    )

# Super+E und Freunde gibt es in GNOME nicht ab Werk; sie werden als
# eigene Kuerzel angelegt. Jedes braucht drei Schluessel in einem
# eigenen Unterpfad - deshalb die Dreiteilung je Eintrag.
#
# Strg+Alt+Entf fehlt hier absichtlich: Der Weg ueber
# custom-keybindings funktioniert, aber GNOME belegt die Tastenfolge
# selbst mit dem Abmeldedialog, und welche Belegung gewinnt, war im
# Trockenlauf nicht eindeutig. Steht in TODO.md.
# Je Eintrag: Kennung, Beschriftung, das PROGRAMM (daran wird
# geprueft, ob es ueberhaupt da ist), der vollstaendige AUFRUF und
# die Taste. Programm und Aufruf sind getrennt, seit es einen
# Eintrag mit Unterbefehl gibt - "fensterrahmen wechseln" ist kein
# Programmname, und die Pruefung auf Vorhandensein liefe ins Leere.
KUERZEL = (
    ("dateimanager", "Dateimanager", "nautilus", "nautilus", "<Super>e"),
    (
        "systemueberwachung",
        "Systemüberwachung",
        "gnome-system-monitor",
        "gnome-system-monitor",
        "<Primary><Shift>Escape",
    ),
    # ZWISCHEN GNOME UND FENSTERRAHMEN UMSCHALTEN.
    #
    # Gewuenscht von Stephan am 07.12.2026. Die Taste ist nicht
    # geraten: Strg+Alt+Buchstabe laesst GNOME frei (es nimmt dort
    # nur Pfeiltasten, Tab, Esc und Entf), und W steht fuer
    # Wechsel.
    #
    # NICHT Strg+Alt+D, obwohl es Stephans erster Vorschlag war:
    # Auf Cinnamon, MATE und Xfce heisst das seit Jahren "Desktop
    # anzeigen", und unter Windows ist es Windows+D. Wer es drueckt,
    # erwartet kurz den Schreibtisch - und bekaeme eine andere
    # Oberflaeche. Eine Taste, die etwas Bekanntes tut, nur viel
    # groesser, ist die unangenehmste Sorte Ueberraschung.
    #
    # DER BENUTZER KANN ES AENDERN ODER ABSCHALTEN, ohne uns zu
    # fragen: Eigene Kuerzel stehen in GNOMEs Einstellungen unter
    # "Tastatur - Eigene Tastenkombinationen", mit Namen und allem.
    # Deshalb braucht es dafuer keinen eigenen Schalter.
    (
        "wechseln",
        "Oberfläche wechseln (GNOME ↔ FENSTERRahmen)",
        "fensterrahmen",
        "fensterrahmen wechseln",
        "<Primary><Alt>w",
    ),
)

_KUERZEL_PFAD = (
    "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/fensterrahmen-{name}/"
)


def _mit_vollem_pfad(aufruf: str) -> str:
    """Den Programmnamen durch seinen vollen Pfad ersetzen, wenn moeglich.

    WARUM NICHT EINFACH DER NAME. Ein eigenes Tastenkuerzel wird
    nicht von der Anmelde-Shell gestartet, sondern vom
    Sitzungsdienst - und dessen PATH ist ein anderer. Auf Debian
    liegt `fensterrahmen` nach einer Benutzerinstallation in
    ~/.local/bin; das steht in der Login-Shell drin (dafuer sorgt
    ~/.profile), im Umfeld des Dienstes aber nicht zwingend.

    Das Kuerzel taete dann nichts, und zwar wortlos: Kein Fenster,
    keine Meldung, nur eine Taste, die ins Leere geht. Mit dem
    vollen Pfad stellt sich die Frage gar nicht.

    Gefunden am 07.12.2026 in der Debian-Testing-VM, bevor es
    jemandem auffallen konnte.

    Faellt die Aufloesung aus - etwa weil das Programm erst noch
    installiert wird -, bleibt der Name stehen. Das ist der
    bisherige Zustand und nicht schlechter.
    """
    import shutil

    teile = aufruf.split(" ", 1)
    voll = shutil.which(teile[0])
    if voll is None:
        return aufruf
    return voll if len(teile) == 1 else f"{voll} {teile[1]}"


def _setze(
    schema: str,
    schluessel: str,
    wert: str,
    was: str,
    umgebung: Umgebung | None = None,
) -> Schritt:
    """Baut einen gsettings-Aufruf - mit --schemadir, wo noetig.

    Das --schemadir ist kein Luxus, sondern auf Debian 13 die
    Voraussetzung dafuer, dass ArcMenu ueberhaupt eingestellt werden
    kann: Das Paket gnome-shell-extension-arc-menu (65-2) legt sein
    Schema nach /usr/share/glib-2/schemas/ statt
    /usr/share/glib-2.0/schemas/ - ein Tippfehler im Paket. Dadurch
    landet es nie im systemweiten Zwischenspeicher, und ein nacktes
    "gsettings set" antwortet mit "Kein derartiges Schema".

    Gefunden am 19.11.2026 beim ersten Lauf auf echtem GNOME, und
    zwar in der unangenehmsten Form: Die Erkennung kannte den Umweg
    schon, das Setzen nicht. Der Bericht meldete "Startmenue auf
    Layout Mint", und beim Anwenden scheiterten genau diese beiden
    Befehle. Ein Bericht, der etwas verspricht, das das Anwenden nicht
    halten kann, ist schlimmer als eine ehrliche Fehlanzeige.
    """
    befehl = ["gsettings"]
    if umgebung is not None:
        ordner = umgebung.schemadir_fuer(schema)
        if ordner:
            befehl += ["--schemadir", ordner]
    befehl += ["set", schema, schluessel, wert]
    return Schritt(was, tuple(befehl))


def _aktiviere(uuid: str) -> Schritt:
    """Schaltet eine Erweiterung ein.

    DER WICHTIGSTE SCHRITT ÜBERHAUPT, und er hat beim ersten Lauf auf
    echtem GNOME komplett gefehlt (19.11.2026).

    Eine installierte Erweiterung ist nicht eingeschaltet. GNOME fuehrt
    die eingeschalteten in org.gnome.shell enabled-extensions, und die
    Liste war nach einem vollstaendigen Lauf immer noch leer. Das
    Ergebnis war das denkbar schlechteste: "27 von 27 erledigt", jeder
    einzelne Wert korrekt in dconf - und auf dem Bildschirm
    unveraendertes GNOME mit Aktivitaeten-Uebersicht. Ein Programm, das
    Vollzug meldet, ohne etwas bewirkt zu haben.

    "gnome-extensions enable" statt die Liste selbst zu schreiben: Der
    Befehl pflegt enabled-extensions korrekt und kennt die Faelle, in
    denen eine Erweiterung in mehreren Ordnern liegt.
    """
    return Schritt(
        f"Erweiterung {uuid} einschalten",
        ("gnome-extensions", "enable", uuid),
    )


def _erweiterungen_zulassen() -> Schritt:
    """Den Hauptschalter umlegen, der alle Erweiterungen stilllegt.

    org.gnome.shell disable-user-extensions ist EIN Schalter fuer
    ALLE. Steht er auf true, bleibt jede Erweiterung bei
    "Status: INITIALIZED" stehen - eingetragen in enabled-extensions,
    geladen, aber nicht aktiv. Auf dem Bildschirm: unveraendertes
    GNOME.

    GNOME legt ihn selbst um, etwa nachdem die Shell einmal
    abgestuerzt ist, und er ueberlebt in einem dconf-Abzug.
    Gefunden am 19.11.2026, nachdem ein zurueckgespielter Abzug ihn
    auf true zuruecksetzte und danach nichts mehr wirkte - obwohl
    "37 von 37 erledigt" dastand.

    Das ist zum dritten Mal dasselbe Muster in diesem Programm:
    richtig gesetzte Werte, die nichts bewirken, weil eine Ebene
    darueber zu ist. Deshalb steht dieser Schritt VOR allen anderen.
    """
    return Schritt(
        "Erweiterungen überhaupt zulassen",
        (
            "gsettings",
            "set",
            "org.gnome.shell",
            "disable-user-extensions",
            "false",
        ),
    )


def _fehlt_hinweis(uuid: str) -> str:
    """Welches Paket fehlt - und wie man es hier nachinstalliert.

    "Hier" ist der Punkt: Der Satz "sudo apt install
    gnome-shell-extension-arc-menu" ist auf Arch doppelt falsch. Es
    gibt kein apt, und das Paket heisst dort anders. Ein Hinweis,
    der nicht funktioniert, ist schlimmer als keiner - wer ihn
    abtippt, bekommt eine Fehlermeldung und haelt das Programm fuer
    kaputt.
    """
    from .distribution import nachinstallieren

    return f"Erweiterung {uuid} fehlt. {nachinstallieren(PAKETE[uuid])}"


def _erweiterung_da(umgebung: Umgebung, uuid: str, schema: str) -> bool:
    """Ist die Erweiterung installiert?

    Geprueft wird ueber ihr Schema, nicht ueber "gnome-extensions list".
    Grund: Eine Erweiterung, deren Schema fehlt, laesst sich nicht
    einstellen - und genau darum geht es hier. Ob die Shell sie schon
    kennt, ist eine andere Frage und wird beim Anwenden behandelt.
    """
    return umgebung.schema_werte(schema, "menu-layout") is not None or umgebung.befehl_da(
        "gnome-extensions"
    ) and _schema_bekannt(umgebung, schema)


def _schema_bekannt(umgebung: Umgebung, schema: str) -> bool:
    return umgebung.schema_werte(schema, "__gibt_es_nicht__") is not None


def _abschalten(uuid: str, grund: str) -> Schritt:
    """Eine fremde Erweiterung ausschalten.

    Nicht "nicht einschalten" - ausschalten. Wer FENSTERRahmen schon
    einmal mit dash-to-panel benutzt hat, hat es in
    enabled-extensions stehen; es zu uebergehen liesse beide Leisten
    nebeneinander laufen.
    """
    return Schritt(grund, ("gnome-extensions", "disable", uuid))


def eigene_leiste_pfade() -> tuple[str, ...]:
    """Wo die eigene Erweiterung liegen kann.

    Zwei Orte, weil beide ueblich sind: der Heimatordner bei einer
    Installation fuer einen Benutzer, /usr/share bei einem Paket.
    Geprueft wird die metadata.json und nicht der Ordner - ein
    leerer Ordner bleibt stehen, wenn man eine Erweiterung von Hand
    loescht, und waere dann eine falsche Auskunft.
    """
    return (
        str(
            Path.home()
            / ".local/share/gnome-shell/extensions"
            / EIGENE_LEISTE
            / "metadata.json"
        ),
        f"/usr/share/gnome-shell/extensions/{EIGENE_LEISTE}/metadata.json",
    )


def eigene_leiste_da(umgebung: Umgebung) -> bool:
    """Ist die eigene Erweiterung installiert?

    Nicht ueber ihr Schema wie bei den fremden: Sie hat keines. Das
    ist Absicht - eine Erweiterung mit settings-schema in der
    metadata.json laedt gar nicht erst, solange das Schema nicht
    mitgeliefert und uebersetzt ist.
    """
    return any(umgebung.datei_da(pfad) for pfad in eigene_leiste_pfade())


def _eigene_taskleiste(umgebung: Umgebung) -> Antwort:
    """Die eigene Leiste statt dash-to-panel.

    Sie bringt Leiste, Fensterliste, angeheftete Programme, Uhr und
    Systemsymbole mit - und das Startmenue gleich mit, weshalb auch
    ArcMenu hier ausgeschaltet wird. Beide stehen sonst doppelt da,
    und ArcMenus Knopf sitzt in der oberen Leiste, die die eigene
    Erweiterung ausblendet: Er waere eingeschaltet und unsichtbar.

    WAS SIE NOCH NICHT KANN, und das gehoert in den Bericht statt in
    eine Ueberraschung: Leistenplatz und Stil. Die Leiste sitzt
    unten, die Symbole stehen am Rand. --leiste und --stil wirken
    hier also nicht - anders als mit dash-to-panel.
    """
    schritte = [_erweiterungen_zulassen()]

    for fremd, grund in (
        (
            "dash-to-panel@jderose9.github.com",
            "Fremde Leiste abschalten (die eigene übernimmt)",
        ),
        ("arcmenu@arcmenu.com", "Fremdes Startmenü abschalten (die eigene übernimmt)"),
    ):
        if _schema_bekannt(umgebung, PAKETE_SCHEMA[fremd]):
            schritte.append(_abschalten(fremd, grund))

    schritte.append(_aktiviere(EIGENE_LEISTE))

    # Der Hintergrund gehoert zum Stil und haengt nicht an der Leiste.
    schritte.extend(_hintergrundschritte(umgebung))

    hinweise = []
    if umgebung.leiste != LEISTE_UNTEN:
        hinweise.append(
            f"Die eigene Leiste sitzt immer unten – „--leiste {umgebung.leiste}“ "
            "wirkt hier nicht."
        )
    if umgebung.stil != STIL_LINKS:
        hinweise.append(
            "Die eigene Leiste kennt die Stile noch nicht – die Symbole "
            "stehen am Rand."
        )

    return Antwort(Stand.UMSETZBAR, tuple(schritte), hinweis="\n".join(hinweise))


def _hintergrundschritte(umgebung: Umgebung) -> tuple[Schritt, ...]:
    """Das Hintergrundbild zum Stil.

    picture-uri UND picture-uri-dark: GNOME 48 fuehrt zwei Bilder,
    und wer nur das erste setzt, sieht im Dunkelmodus weiter das alte
    - wieder eine Einstellung, die gesetzt aussieht und nicht wirkt.
    """
    # DIE EIGENE WAHL BLEIBT STEHEN - siehe darf_setzen().
    #
    # GELESEN WIRD AUS DCONF, NICHT UEBER GSETTINGS. Der Unterschied
    # ist hier der ganze Punkt: gsettings liefert IMMER einen Wert,
    # notfalls den des Schemas. Damit sieht jeder frische Desktop so
    # aus, als haette der Benutzer sich ein Bild ausgesucht - und
    # FENSTERRahmen schlaege nie eines vor.
    #
    # dconf liefert nur, was WIRKLICH geschrieben wurde. Leer heisst
    # also: noch nichts gewaehlt, ein Vorschlag ist willkommen.
    jetzt = _dconf_wert("/org/gnome/desktop/background/picture-uri")
    if jetzt and not darf_setzen(jetzt):
        return ()

    # KEIN BILD HEISST KEIN SCHRITT.
    #
    # hintergrund() liefert None fuer den Stil "original" und wenn
    # die Motive nicht installiert sind. Frueher kam dort ein
    # Rueckfallbild aus dem Paket; seit es das nicht mehr gibt
    # (05.12.2026), bleibt stehen, was der Benutzer hat.
    #
    # Ohne diese Pruefung stuende hier "file://None" - ein Pfad, den
    # GNOME klaglos annimmt und als Grundfarbe zeigt. Also ein
    # weisser oder schwarzer Schreibtisch, ohne Fehlermeldung.
    hell = hintergrund(umgebung.stil)
    dunkel = hintergrund(umgebung.stil, dunkel=True)
    if hell is None or dunkel is None:
        return ()

    return (
        _setze(
            "org.gnome.desktop.background",
            "picture-uri",
            f"'file://{hell}'",
            "Hintergrundbild",
            umgebung,
        ),
        _setze(
            "org.gnome.desktop.background",
            "picture-uri-dark",
            f"'file://{dunkel}'",
            "Hintergrundbild (Dunkelmodus)",
            umgebung,
        ),
        _setze(
            "org.gnome.desktop.background",
            "picture-options",
            "'zoom'",
            "Hintergrund bildschirmfüllend",
            umgebung,
        ),
    )


def taskleiste_unten(umgebung: Umgebung) -> Antwort:
    # Die eigene Leiste hat Vorrang - sonst laufen zwei uebereinander.
    if eigene_leiste_da(umgebung):
        return _eigene_taskleiste(umgebung)

    uuid = "dash-to-panel@jderose9.github.com"
    schema = "org.gnome.shell.extensions.dash-to-panel"
    if not _schema_bekannt(umgebung, schema):
        return Antwort(Stand.FEHLT, hinweis=_fehlt_hinweis(uuid))

    # dash-to-panel legt diese Einstellungen PRO BILDSCHIRM ab und
    # benutzt seit Fassung 56 die Seriennummer des Monitors als
    # Schluessel, faellt aber ausdruecklich auf den Index zurueck
    # (panelSettings.js, getMonitorSetting). "0" ist der
    # Hauptbildschirm. Ein zweiter Monitor bleibt auf dem Standard -
    # bewusst, statt fuer eine Kosmetik die Monitorerkennung
    # nachzubauen.
    #
    # Symbole links, nicht mittig: Mittig ist der neuere Stil, links
    # der klassische - und damit das, was mehr Umsteiger kennen.
    # Umstellbar ueber --stil mittig.
    mk = monitorschluessel(umgebung, schema, "panel-positions")

    return Antwort(
        Stand.UMSETZBAR,
        (
            _erweiterungen_zulassen(),
            _aktiviere(uuid),
            _setze(
                schema,
                "panel-positions",
                '{"' + mk + '":"' + LEISTE_NACH_D2P[umgebung.leiste] + '"}',
                f"Leiste nach {umgebung.leiste}",
                umgebung,
            ),
            _setze(
                schema,
                "panel-sizes",
                '{"' + mk + '":' + str(leistenbreite(umgebung.leiste)) + "}",
                "Leistenstärke",
                umgebung,
            ),
            _setze(schema, "panel-element-positions", elemente(umgebung.stil, umgebung.leiste, mk), "Leiste aufteilen, Punkteraster ausblenden", umgebung),
            _setze(schema, "group-apps", "true", "Fenster eines Programms zusammenfassen", umgebung),
            _setze(schema, "show-favorites", "true", "Angepinnte Programme zeigen", umgebung),
            _setze(schema, "show-running-apps", "true", "Offene Fenster zeigen", umgebung),
            _setze(
                schema,
                "dot-position",
                "'" + LEISTE_NACH_D2P[umgebung.leiste] + "'",
                "Markierung offener Fenster an der Leistenkante",
                umgebung,
            ),
            # Halbtransparente Leiste. dash-to-panel bringt das selbst
            # mit, es braucht kein zusaetzliches Paket:
            #   trans-use-custom-opacity  schaltet die Themenfarbe ab
            #   trans-panel-opacity       0.0 ganz durchsichtig, 1.0 deckend
            _setze(schema, "trans-use-custom-opacity", "true", "Eigene Durchsichtigkeit statt Themenfarbe", umgebung),
            _setze(schema, "trans-panel-opacity", "0.15", "Leiste fast durchsichtig", umgebung),
            # Der Hintergrund gehoert zum Stil, nicht zur Leiste -
            # deshalb dieselben Schritte wie bei der eigenen Leiste.
            *_hintergrundschritte(umgebung),
        ),
    )


def startmenue_mit_programmliste(umgebung: Umgebung) -> Antwort:
    # Die eigene Erweiterung bringt das Startmenue mit. Alles Noetige
    # dafuer steht schon in _eigene_taskleiste() - hier waere es
    # derselbe Schritt ein zweites Mal.
    if eigene_leiste_da(umgebung):
        return Antwort(
            Stand.SCHON_SO,
            hinweis=(
                "Das Startmenü kommt aus der eigenen Erweiterung: "
                "Kategorien links, Programme rechts, Suchfeld oben."
            ),
        )

    uuid = "arcmenu@arcmenu.com"
    werte = umgebung.schema_werte(ARCMENU_SCHEMA, "menu-layout")
    if werte is None:
        return Antwort(Stand.FEHLT, hinweis=_fehlt_hinweis(uuid))

    # Die Kategorien im Startmenue brauchen Symbole, und GNOME 48 hat
    # sie aus Adwaita entfernt. Die .directory-Dateien verlangen
    # "applications-office", "applications-internet" und so weiter;
    # Adwaita liefert nur noch einen Teil davon als -symbolic. Das
    # Ergebnis ist ein Menue, in dem die Haelfte der Kategorien ein
    # Symbol hat und die andere nicht - was nach einem Fehler aussieht
    # und nicht nach einer Entscheidung (gemeldet von Stephan am
    # 19.11.2026).
    #
    # Das Paket adwaita-icon-theme-legacy schliesst die Luecke, ohne
    # dass ein Theme umgestellt werden muss: Adwaitas index.theme hat
    # "Inherits=AdwaitaLegacy,hicolor" - installieren genuegt. Deshalb
    # wird es gemeldet und nicht gesetzt.
    hinweise = []
    if not umgebung.datei_da(MENUESYMBOL_PROBE):
        hinweise.append(
            "Die Kategorie-Symbole im Menü fehlen (GNOME 48 hat sie aus "
            "Adwaita entfernt). "
            + nachinstallieren("adwaita-icon-theme-legacy")
        )
    if not umgebung.datei_da(UEBERSETZUNG_PROBE) and umgebung.datei_da(
        UEBERSETZUNG_QUELLE
    ):
        hinweise.append(
            "Das Startmenü bleibt englisch: Debian legt ArcMenus "
            "Übersetzungen nach po/, GNOME sucht sie unter locale/. "
            "Beheben mit:  sudo sh -c 'E=/usr/share/gnome-shell/"
            "extensions/arcmenu@arcmenu.com; mkdir -p "
            "$E/locale/de/LC_MESSAGES && cp $E/po/de.mo "
            "$E/locale/de/LC_MESSAGES/arcmenu.mo'"
        )
    menue_hinweis = " ".join(hinweise)

    wunsch = LAYOUT_WUNSCH.get(umgebung.stil, LAYOUT_WUNSCH[STIL_LINKS])
    layout = next((w for w in wunsch if w in werte), None)
    if layout is None:
        # Kein bekanntes Layout - lieber nichts setzen als einen Wert,
        # bei dem das Menue still auf Default zurueckfaellt.
        return Antwort(
            Stand.UNGEPRUEFT,
            hinweis=(
                "Keines der bekannten Layout-Namen (Mint/Redmond) steht in diesem "
                f"ArcMenu-Schema. Gefunden: {', '.join(werte) or 'nichts'}. "
                "Bitte melden - ArcMenu hat die Namen zwischen v65 und master "
                "schon einmal umbenannt."
            ),
        )

    return Antwort(
        Stand.UMSETZBAR,
        (
            _erweiterungen_zulassen(),
            # DIESER SCHRITT MUSS VOR DEM EINSCHALTEN KOMMEN.
            #
            # ArcMenu zeigt seinen Spendenaufruf beim Start, also in
            # dem Moment, in dem die Erweiterung aktiviert wird. Stand
            # der Schalter danach, war die Meldung längst auf dem
            # Bildschirm - sie verschwand erst beim übernächsten Mal.
            # Stephan hat genau das gemeldet ("kommt weiterhin"),
            # nachdem ich den Schalter ans Ende gesetzt hatte.
            #
            # Nötig ist er überhaupt nur, weil "zurueck" den Bereich
            # /org/gnome/shell/ leert - darin liegt auch ArcMenus
            # Merker für die zuletzt gesehene Fassung. Danach hält die
            # Erweiterung sich für frisch installiert.
            _setze(
                ARCMENU_SCHEMA,
                "update-notifier-enabled",
                "false",
                "Versionsmeldung von ArcMenu abschalten",
                umgebung,
            ),
            _aktiviere(uuid),
            _setze(
                ARCMENU_SCHEMA,
                "menu-layout",
                f"'{layout}'",
                f"Startmenü auf Layout {layout} (Kategorien und Programmliste)",
                umgebung,
            ),
            # Der Startknopf gehoert dorthin, wo auch die Symbole
            # sind. Beim mittigen Stil ist er Teil der zentrierten
            # Gruppe, nicht ein einzelnes Symbol am linken Rand -
            # sonst steht er allein in der Ecke, waehrend alles
            # andere in der Mitte sitzt (gemeldet von Stephan am
            # 19.11.2026).
            #
            # Geprueft: position-in-panel ist ein Enum mit genau
            # Left, Center und Right.
            _setze(
                ARCMENU_SCHEMA,
                "position-in-panel",
                "'Left'",
                "Startknopf in die linke Box (wandert mit der Leiste)",
                umgebung,
            ),
            # Eigenes Startsymbol statt des GNOME-Fusses.
            #
            # Geprueft am 19.11.2026 gegen das Schema in der Debian-VM:
            # menu-button-icon ist ein Enum mit genau drei Werten -
            # Menu_Icon, Distro_Icon (der Fuss) und Custom_Icon. Nur
            # bei Custom_Icon wird custom-menu-button-icon ueberhaupt
            # gelesen; den Pfad allein zu setzen bliebe wirkungslos,
            # und zwar ohne Fehlermeldung.
            _setze(
                ARCMENU_SCHEMA,
                "menu-button-icon",
                "'Custom_Icon'",
                "Eigenes Startsymbol statt des GNOME-Fußes",
                umgebung,
            ),
            _setze(
                ARCMENU_SCHEMA,
                "custom-menu-button-icon",
                f"'{menuesymbol()}'",
                "Symbol für den Startknopf",
                umgebung,
            ),
            _setze(
                ARCMENU_SCHEMA,
                "custom-menu-button-icon-size",
                f"{startsymbol_groesse(umgebung.leiste):.1f}",
                "Größe des Startsymbols",
                umgebung,
            ),
        ),
        hinweis=menue_hinweis.strip(),
    )


def fensterknoepfe_rechts(umgebung: Umgebung) -> Antwort:
    # Geprueft: org.gnome.desktop.wm.preferences button-layout ist ein
    # String, kein Enum. GNOMEs Vorgabe ist ':close' - nur das Kreuz.
    return Antwort(
        Stand.UMSETZBAR,
        (
            _setze(
                "org.gnome.desktop.wm.preferences",
                "button-layout",
                "'appmenu:minimize,maximize,close'",
                "Minimieren, Maximieren und Schließen rechts oben",
            ),
        ),
    )


def alt_tab_einzelne_fenster(umgebung: Umgebung) -> Antwort:
    # Geprueft am 18.11.2026:
    #   switch-applications  Vorgabe ['<Super>Tab', '<Alt>Tab']  (gruppiert)
    #   switch-windows       Vorgabe []                          (einzeln)
    #
    # Beide muessen angefasst werden. Nur switch-windows zu belegen
    # genuegt nicht: Alt+Tab waere dann doppelt vergeben, und GNOME
    # entscheidet die Kollision zugunsten von switch-applications.
    schema = "org.gnome.desktop.wm.keybindings"
    return Antwort(
        Stand.UMSETZBAR,
        (
            _setze(
                schema,
                "switch-applications",
                "['<Super>Tab']",
                "Programmweises Umschalten auf Super+Tab verschieben",
            ),
            _setze(
                schema,
                "switch-applications-backward",
                "['<Shift><Super>Tab']",
                "Dasselbe rückwärts",
            ),
            _setze(
                schema,
                "switch-windows",
                "['<Alt>Tab']",
                "Alt+Tab schaltet einzelne Fenster",
            ),
            _setze(
                schema,
                "switch-windows-backward",
                "['<Shift><Alt>Tab']",
                "Alt+Umschalt+Tab rückwärts",
            ),
        ),
    )


def fenster_an_den_rand(umgebung: Umgebung) -> Antwort:
    """Die Viertel - die Haelften kann GNOME selbst.

    SEIT DEM 24.11.2026 OHNE FREMDE ERWEITERUNG.

    Hier stand tiling-assistant@leleat-on-github. Von seinen 671
    Zeilen brauchte FENSTERRahmen genau einen Gedanken: Zieht man ein
    Fenster in eine Ecke, soll es ein Viertel bekommen. Das steht
    jetzt in der eigenen Erweiterung, in ecken.js, und kostet dort
    rund 90 Zeilen.

    Das Einrasten an den RAENDERN kommt weiterhin von Mutter. Es
    nachzubauen waere zwei Mechaniken fuer dieselbe Sache - siehe die
    Begruendung in ecken.js.
    """
    if not eigene_leiste_da(umgebung):
        # Kein harter Mangel: GNOME kann die Haelften selbst, nur die
        # Viertel fehlen. Das gehoert in den Hinweis, sonst sucht der
        # Benutzer einen Fehler, den es nicht gibt.
        return Antwort(
            Stand.FEHLT,
            hinweis=(
                "Die eigene Erweiterung ist nicht installiert - ohne sie "
                "rasten Fenster nur an den Rändern ein (halbe Fläche), "
                "nicht in den Ecken (Viertel). "
                "Nachinstallieren mit: erweiterung/installieren.sh"
            ),
        )
    schritte = [_erweiterungen_zulassen()]

    # LIEGT TILING-ASSISTANT NOCH DA, WIRD ES AUSGESCHALTET.
    #
    # Dieselbe Ueberlegung wie bei dash-to-panel und ArcMenu: Wer
    # FENSTERRahmen frueher mit der fremden Erweiterung benutzt hat,
    # hat sie in enabled-extensions stehen. Beide reagieren dann auf
    # dasselbe Ziehen, und welche zuletzt schreibt, entscheidet der
    # Zufall - ein Fenster, das mal ein Viertel wird und mal nicht,
    # ist schlimmer als eines, das es nie wird.
    fremd = "tiling-assistant@leleat-on-github"
    if _schema_bekannt(umgebung, PAKETE_SCHEMA[fremd]):
        schritte.append(
            _abschalten(fremd, "Fremdes Einrasten abschalten (die eigene übernimmt)")
        )

    schritte.append(_aktiviere(EIGENE_LEISTE))

    # DIE RAENDER GEHOEREN AUCH DAZU - und wurden nie eingeschaltet.
    #
    # Das Merkmal heisst "Fenster rasten am Rand UND in den Ecken
    # ein". Um die Ecken kuemmert sich die eigene Erweiterung, um die
    # Raender Mutter - aber nur, wenn edge-tiling an ist.
    #
    # Gefunden am 24.11.2026 in der Arch-VM: Der Schluessel stand auf
    # false, und am Rand geschah gar nichts. In der GuideOS-VM
    # ebenso. Die halbe Zusage des Merkmalsnamens war also nie
    # eingeloest - und niemandem aufgefallen, weil tiling-assistant
    # sein eigenes Einrasten mitbrachte und Mutters gar nicht
    # brauchte.
    schritte.append(
        _setze(
            "org.gnome.mutter",
            "edge-tiling",
            "true",
            "Fenster rasten am Bildschirmrand ein (Hälften)",
            umgebung,
        )
    )
    schritte.append(
        _setze(
            EIGENES_SCHEMA,
            "eckensnap",
            "true",
            "Fenster rasten in den Ecken ein (Viertel)",
            umgebung,
        )
    )
    return Antwort(Stand.UMSETZBAR, tuple(schritte))


def dateimanager_doppelklick(umgebung: Umgebung) -> Antwort:
    # Geprueft: org.gnome.nautilus.preferences click-policy ist ein Enum
    # mit genau zwei Werten, 'single' und 'double'.
    schema = "org.gnome.nautilus.preferences"
    werte = umgebung.schema_werte(schema, "click-policy")
    if werte is None:
        return Antwort(
            Stand.FEHLT,
            hinweis="Nautilus ist nicht installiert. "
                    + nachinstallieren("nautilus"),
        )
    if "double" not in werte:
        return Antwort(
            Stand.UNGEPRUEFT,
            hinweis=(
                "Nautilus kennt den Wert 'double' nicht mehr. "
                f"Erlaubt sind: {', '.join(werte)}."
            ),
        )
    return Antwort(
        Stand.UMSETZBAR,
        (_setze(schema, "click-policy", "'double'", "Dateien öffnen mit Doppelklick", umgebung),),
    )


def dateimanager_liste(umgebung: Umgebung) -> Antwort:
    schema = "org.gnome.nautilus.preferences"
    if not _schema_bekannt(umgebung, schema):
        return Antwort(
            Stand.FEHLT,
            hinweis="Nautilus ist nicht installiert. "
                    + nachinstallieren("nautilus"),
        )
    return Antwort(
        Stand.UMSETZBAR,
        (
            _setze(
                schema,
                "default-folder-viewer",
                "'list-view'",
                "Listenansicht mit Spalten als Vorgabe",
            ),
        ),
    )


def schreibtisch_symbole(umgebung: Umgebung) -> Antwort:
    """Der Inhalt des Schreibtisch-Ordners, Papierkorb, eigener Ordner.

    SEIT DEM 25.11.2026 OHNE FREMDE ERWEITERUNG.

    Hier stand ding@rastersoft.com - 1.337 Zeilen, von denen
    FENSTERRahmen einen Bruchteil brauchte. Das steht jetzt in der
    eigenen Erweiterung, in schreibtisch.js.

    WAS DIE EIGENE FASSUNG NICHT KANN, und das gehoert in den
    Bericht statt in eine Ueberraschung: kein Ziehen, kein
    Umbenennen, kein Auswahlrahmen, kein Kontextmenue. Wer das
    braucht, oeffnet den Dateimanager - ein Doppelklick auf den
    persoenlichen Ordner genuegt.
    """
    if not eigene_leiste_da(umgebung):
        return Antwort(
            Stand.FEHLT,
            hinweis=(
                "Die eigene Erweiterung ist nicht installiert - ohne sie "
                "bleibt der Schreibtisch leer. "
                "Nachinstallieren mit: erweiterung/installieren.sh"
            ),
        )

    schritte = [_erweiterungen_zulassen()]

    # Liegt Desktop Icons NG noch da, wird es ausgeschaltet - sonst
    # staenden alle Symbole doppelt uebereinander. Dieselbe
    # Ueberlegung wie bei dash-to-panel und tiling-assistant.
    fremd = "ding@rastersoft.com"
    if _schema_bekannt(umgebung, PAKETE_SCHEMA[fremd]):
        schritte.append(
            _abschalten(fremd, "Fremde Schreibtischsymbole abschalten (die eigenen übernehmen)")
        )

    schritte.append(_aktiviere(EIGENE_LEISTE))
    schritte.append(
        _setze(
            EIGENES_SCHEMA,
            "schreibtischsymbole",
            "true",
            "Symbole und Papierkorb auf dem Schreibtisch",
            umgebung,
        )
    )
    return Antwort(Stand.UMSETZBAR, tuple(schritte))


def tastenkuerzel(umgebung: Umgebung) -> Antwort:
    schema = "org.gnome.settings-daemon.plugins.media-keys"
    schritte: list[Schritt] = []
    pfade: list[str] = []

    # SUPER+D ZEIGT DEN SCHREIBTISCH.
    #
    # Es gehoert nicht in KUERZEL: Das sind eigene Kuerzel auf
    # PROGRAMME, hier geht es um eine Fensterverwaltungs-Aktion, und
    # die hat ihren eigenen Schluessel.
    #
    # LANGE ALS UNGEPRUEFT IM TODO, weil unklar war, ob es ohne
    # zusaetzliche Erweiterung wirkt. Meine eigene Pruefung sagte
    # "nein" und lag falsch: Ich speise Tasten ueber QEMU ein, das
    # ist zu langsam, und GNOME oeffnet die Uebersicht, sobald Super
    # allein losgelassen wird. Stephan hat es am 20.11.2026 am
    # Geraet gedrueckt - der Schreibtisch kommt.
    #
    # Eine Pruefmethode, die langsamer ist als die geprueften
    # Ereignisse, misst sich selbst.
    schritte.append(
        _setze(
            "org.gnome.desktop.wm.keybindings",
            "show-desktop",
            "['<Super>d']",
            "Super+D zeigt den Schreibtisch",
            umgebung,
        )
    )

    for name, titel, programm, aufruf, taste in KUERZEL:
        if not umgebung.befehl_da(programm):
            # Ein Kuerzel auf ein Programm, das nicht da ist, waere eine
            # Taste, die nichts tut - schlimmer als keine Taste.
            continue
        pfad = _KUERZEL_PFAD.format(name=name)
        pfade.append(pfad)
        eigen = f"{schema}.custom-keybinding:{pfad}"
        schritte.append(_setze(eigen, "name", f"'{titel}'", f"Kürzel {taste}: Name"))
        schritte.append(
            _setze(eigen, "command", f"'{_mit_vollem_pfad(aufruf)}'",
                   f"Kürzel {taste}: Befehl")
        )
        schritte.append(_setze(eigen, "binding", f"'{taste}'", f"Kürzel {taste}: Taste"))

    # NICHT "if not schritte" - SUPER+D STEHT JA SCHON DRIN.
    #
    # Die Bedingung prueft, ob ein KUERZEL auf ein Programm zustande
    # kam, und das steht in pfade. Auf schritte zu pruefen war
    # richtig, solange beides dasselbe war; seit Super+D dazukam,
    # ist es nie mehr leer - und der Zweig lief nie wieder.
    if not pfade:
        return Antwort(
            # SUPER+D BLEIBT TROTZDEM.
            #
            # Vorher stand hier NICHT_MOEGLICH, und das war richtig,
            # solange dieses Merkmal nur aus Kuerzeln auf Programme
            # bestand. Super+D haengt an keinem Programm - es ist
            # eine Aktion der Fensterverwaltung und geht immer.
            #
            # "Nichts moeglich" zu melden, obwohl ein Schritt
            # ausfuehrbar ist, waere eine Auskunft, die stimmt und
            # in die Irre fuehrt.
            Stand.UMSETZBAR,
            tuple(schritte),
            hinweis=(
                "Keines der Zielprogramme ist installiert "
                f"({', '.join(k[2] for k in KUERZEL)}) – "
                "nur Super+D wird gesetzt."
            ),
        )

    # Die Liste der eigenen Kuerzel muss zuletzt geschrieben werden -
    # vorher zeigt sie auf Unterpfade, die noch leer sind.
    liste = "[" + ", ".join(f"'{p}'" for p in pfade) + "]"
    schritte.append(_setze(schema, "custom-keybindings", liste, "Eigene Kürzel eintragen", umgebung))
    return Antwort(Stand.UMSETZBAR, tuple(schritte))


# Die Zuordnung, die test_merkmale.py gegen den Katalog prueft.
HANDLER = {
    "taskleiste_unten": taskleiste_unten,
    "startmenue_mit_programmliste": startmenue_mit_programmliste,
    "fensterknoepfe_rechts": fensterknoepfe_rechts,
    "alt_tab_einzelne_fenster": alt_tab_einzelne_fenster,
    "fenster_an_den_rand": fenster_an_den_rand,
    "dateimanager_doppelklick": dateimanager_doppelklick,
    "dateimanager_liste": dateimanager_liste,
    "schreibtisch_symbole": schreibtisch_symbole,
    "tastenkuerzel": tastenkuerzel,
}
