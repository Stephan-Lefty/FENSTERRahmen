"""Ordnersymbole einfärben – alle oder einzelne.

Gewünscht von Stephan am 19.11.2026: "Entweder alle Ordner in eine
Farbe oder aber optional einzelne Ordner in einer anderen Farbe."

WARUM NICHT MIT EINEM EFFEKT WIE IN DER LEISTE

Die Programmsymbole in der Leiste faerben wir beim Zeichnen ein - das
geht, weil wir sie selbst zeichnen. Ordner zeichnet der Dateimanager,
und der gehoert uns nicht. Dorthin reicht kein Effekt.

Der Weg, den GNOME dafuer vorsieht, ist ein Symbolsatz. Das klingt
nach viel und ist wenig: Ein Satz, der nur die 26 Ordnerdateien
enthaelt und ansonsten von Adwaita erbt, ist ein Ordner mit SVGs und
einer index.theme. Alles andere bleibt, wie es war.

Und es ist dieselbe Bauart wie der Rest dieses Programms: Eingestellt
wird ueber org.gnome.desktop.interface icon-theme - eine Einstellung,
kein ersetztes Stylesheet. Sie ueberlebt ein Upgrade.

WIE DIE FARBE ERSETZT WIRD

Nicht Ton gegen Ton. Adwaitas Ordner besteht aus fuenf Blautoenen -
Hauptflaeche, Lasche, Kante, zwei Glanzlichter -, und wer alle durch
EINE Farbe ersetzt, bekommt einen flachen Klecks ohne Plastik.

Stattdessen wird der FARBTON gedreht und die Helligkeit gelassen:
Jeder Ton behaelt sein Hell und Dunkel und bekommt den Farbton der
Wunschfarbe. Der Verlauf bleibt, die Form bleibt, nur die Farbe
wandert.

Das erledigt auch die Konturen von selbst: Sie sind grau, haben also
keine Saettigung, und eine Drehung des Farbtons aendert an Grau
nichts. Ohne diese Eigenschaft muesste man eine Liste pflegen,
welcher Farbwert zur Ordnerflaeche gehoert und welcher zum Rand.
"""

from __future__ import annotations

import colorsys
import os
import re
import shutil
from pathlib import Path

#: Woher die Vorlagen kommen. Adwaita ist auf jedem GNOME vorhanden -
#: es ist der Satz, von dem alle anderen erben.
ADWAITA = Path("/usr/share/icons/Adwaita/scalable/places")

#: Wie der erzeugte Satz heisst. Mit Praefix, damit er sich in der
#: Liste der Symbolsaetze zuordnen laesst und beim Aufraeumen
#: auffindbar ist.
SATZNAME = "FENSTERRahmen-Ordner"

#: Ab welcher Saettigung ein Farbwert als "bunt" gilt und gedreht
#: wird. Unterhalb davon ist er grau - Kontur, Schatten, Glanz auf
#: Weiss - und bleibt, wie er ist.
#:
#: 0,15 ist nicht geraten: Adwaitas hellster Ordnerton (#c0d5ea) hat
#: 0,36 Saettigung, der graueste Rand (#9a9996) hat 0,02. Die Grenze
#: liegt weit von beiden entfernt.
SAETTIGUNGSGRENZE = 0.15

#: Woran ein Ordnersymbol zu erkennen ist: an Adwaitas Ordnerblau.
#:
#: NICHT am Dateinamen. Der erste Entwurf nahm "folder*.svg" - das
#: klang richtig und liess vier Symbole blau zurueck, darunter
#: ausgerechnet den Schreibtisch und den persoenlichen Ordner
#: (user-desktop.svg, user-home.svg). Beide sind Ordner und heissen
#: nicht so (gesehen am Bildschirm, 19.11.2026).
#:
#: Nach dem Inhalt zu gehen trifft genau die vierzehn, die das Blau
#: tragen - und erfasst von selbst, was eine spaetere
#: Adwaita-Fassung hinzufuegt. Was das Blau nicht traegt, ist kein
#: Ordner: Der Papierkorb ist gruen, der Netzwerkrechner grau.
LEITFARBE = "62a0ea"

_FARBE = re.compile(r"#([0-9a-fA-F]{6})\b")


def symbolordner() -> Path:
    """Wo eigene Symbolsaetze liegen - im Heimatverzeichnis.

    Nicht /usr/share/icons: Dorthin zu schreiben braucht Rechte, die
    FENSTERRahmen nicht hat und nicht haben soll. GNOME sucht in
    beiden.
    """
    basis = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return Path(basis) / "icons"


def satzpfad() -> Path:
    return symbolordner() / SATZNAME


def _drehe(hexwert: str, ziel_h: float, ziel_s: float) -> str:
    """Einen Farbwert auf den Zielfarbton drehen.

    Helligkeit bleibt, Farbton kommt vom Ziel. Die Saettigung wird
    gemischt statt uebernommen: Eine kraeftige Wunschfarbe soll die
    blassen Glanzlichter nicht ebenso kraeftig machen, sonst
    verschwindet der Verlauf.
    """
    r = int(hexwert[0:2], 16) / 255
    g = int(hexwert[2:4], 16) / 255
    b = int(hexwert[4:6], 16) / 255

    _, lichtheit, saettigung = colorsys.rgb_to_hls(r, g, b)

    if saettigung < SAETTIGUNGSGRENZE:
        return f"#{hexwert}"

    # Das Verhaeltnis der Saettigungen bleibt erhalten: War ein Ton
    # halb so gesaettigt wie der kraeftigste, bleibt er es.
    neu_s = min(1.0, saettigung * (ziel_s / 0.75)) if ziel_s else saettigung

    nr, ng, nb = colorsys.hls_to_rgb(ziel_h, lichtheit, neu_s)
    return "#%02x%02x%02x" % (
        round(nr * 255), round(ng * 255), round(nb * 255)
    )


def faerbe_svg(inhalt: str, farbe: str) -> str:
    """Alle bunten Farbwerte eines SVG auf den Zielfarbton drehen."""
    ziel_h, ziel_s = _zerlege(farbe)
    if ziel_h is None:
        return inhalt
    return _FARBE.sub(
        lambda treffer: _drehe(treffer.group(1), ziel_h, ziel_s), inhalt
    )


def _zerlege(farbe: str) -> tuple[float | None, float]:
    """Aus "#rrggbb" den Farbton und die Saettigung."""
    text = farbe.lstrip("#")
    if len(text) != 6:
        return None, 0.0
    try:
        r = int(text[0:2], 16) / 255
        g = int(text[2:4], 16) / 255
        b = int(text[4:6], 16) / 255
    except ValueError:
        return None, 0.0
    h, _, s = colorsys.rgb_to_hls(r, g, b)
    return h, s


def ordnerquellen(satzordner: Path) -> list[tuple[Path, str]]:
    """Alle Symbol-SVGs eines Satzes, mit ihrem Unterpfad.

    Zwei Ablagestrukturen, beide verbreitet, und keine ist falsch:

        Adwaita   scalable/places/folder.svg      Groesse zuerst
        Papirus   64x64/places/folder.svg         Groesse zuerst
        Breeze    places/64/folder.svg            Kontext zuerst

    Zurueck kommt der Pfad relativ zum Satzordner, denn genau so
    muss er im Zielsatz wieder stehen: Ein SVG an der falschen
    Stelle findet GTK nicht, und der Satz zeigt dann die Ordner des
    Grundsatzes - ohne Fehlermeldung.

    PNG wird uebergangen. Umfaerben liesse sich auch ein Pixelbild,
    aber nicht ohne Bildbibliothek, und ein halb umgefaerbter Satz
    waere schlimmer als ein unveraenderter.
    """
    gefunden: list[tuple[Path, str]] = []
    for platz in sorted(satzordner.rglob("places")):
        if not platz.is_dir():
            continue
        # SYMBOLISCHE SYMBOLE NICHT. Sie sind einfarbig und folgen
        # der Schriftfarbe - ein weisser Ordner auf dunklem Grund,
        # ein schwarzer auf hellem. Sie einzufaerben hiesse, genau
        # diese Anpassung festzunageln: In einem der beiden Stile
        # waere der Ordner dann schlecht zu sehen. Papirus hat
        # davon allein 1400 Stueck.
        if "symbolic" in platz.parts:
            continue
        for eintrag in sorted(platz.iterdir()):
            if eintrag.is_file() and eintrag.suffix == ".svg":
                gefunden.append((eintrag, str(platz.relative_to(satzordner))))
            elif eintrag.is_dir():
                # Breeze: places/64/folder.svg
                for datei in sorted(eintrag.glob("*.svg")):
                    gefunden.append(
                        (datei, str(eintrag.relative_to(satzordner)))
                    )
    return gefunden


def leitfarbe_von(satzordner: Path) -> str | None:
    """Welchen Farbton dieser Satz fuer Ordner benutzt.

    GELERNT, NICHT EINGETRAGEN. Vorher stand hier Adwaitas Blau als
    Konstante, und das war richtig, solange es nur Adwaita gab. Mit
    freier Satzwahl waere es eine Liste, die bei jedem neuen Satz
    nachzutragen ist - und bis dahin faerbt FENSTERRahmen nichts
    und sagt nicht, warum.

    Gelesen wird aus ``folder.svg``, dem einen Symbol, das jeder
    Satz hat und das nichts anderes sein kann als ein Ordner. Von
    seinen Farben zaehlt die gesaettigtste: Weiss, Grau und die
    Kontur sind in jedem Satz dabei, der Ordnerton ist das, was
    heraussticht.

        Adwaita   #62a0ea     Papirus   #5294e2
        Breeze    #3daee9

    None heisst: Dieser Satz hat kein faerbbares Ordnersymbol.
    """
    for datei, _ in ordnerquellen(satzordner):
        if datei.stem != "folder":
            continue
        kraeftigste, hoechste = None, 0.0
        for wert in _FARBE.findall(datei.read_text(encoding="utf-8")):
            r = int(wert[0:2], 16) / 255
            g = int(wert[2:4], 16) / 255
            b = int(wert[4:6], 16) / 255
            _, _, saettigung = colorsys.rgb_to_hls(r, g, b)
            if saettigung > hoechste:
                kraeftigste, hoechste = wert.lower(), saettigung
        if kraeftigste and hoechste >= SAETTIGUNGSGRENZE:
            return kraeftigste
    return None


#: Wie weit ein Farbton vom Leitton abweichen darf und noch als
#: derselbe gilt. 0,08 sind rund 29 Grad im Farbkreis.
#:
#: NICHT GERATEN: Adwaitas fuenf Ordnertoene liegen zwischen 0,575
#: und 0,593 - eine Spanne von 0,018. Der naechste Nachbar, der
#: kein Ordner ist, ist der gruene Papierkorb bei 0,37. Die Grenze
#: liegt zwischen beiden, mit Abstand nach beiden Seiten.
TONABSTAND = 0.08


def _ist_ordnerton(hexwert: str, leit_h: float) -> bool:
    """Ob dieser Farbwert zur Ordnerfamilie des Satzes gehoert."""
    r = int(hexwert[0:2], 16) / 255
    g = int(hexwert[2:4], 16) / 255
    b = int(hexwert[4:6], 16) / 255
    farbton, _, saettigung = colorsys.rgb_to_hls(r, g, b)
    if saettigung < SAETTIGUNGSGRENZE:
        return False
    abstand = abs(farbton - leit_h)
    return min(abstand, 1.0 - abstand) <= TONABSTAND


def index_theme(grundsatz: str, verzeichnisse: list[str],
                farbe: str = "") -> str:
    """Die Beschreibung des Satzes.

    ``Inherits`` ist der ganze Trick: Alles, was hier fehlt - also
    alles ausser den Ordnern -, holt sich GTK vom Grundsatz. Ohne
    die Zeile waere das System nach dem Umstellen symbollos.

    GEERBT WIRD VOM GEWAEHLTEN SATZ, nicht mehr fest von Adwaita.
    Vorher war das ein Widerspruch, den niemand gemeldet haette:
    Wer Papirus wollte und eine Ordnerfarbe, bekam Adwaita mit
    bunten Ordnern - oder Papirus ohne Farbe, je nachdem, was
    zuletzt gesetzt wurde.

    ``hicolor`` steht zusaetzlich dahinter, weil dort die Symbole
    einzelner Programme liegen. Faellt es weg, verschwinden genau
    die, die kein Satz mitbringt.

    Die Groessenangaben muessen drinstehen: Ein Satz ohne
    ``Directories`` wird von GTK uebergangen, auch wenn die Dateien
    da sind.
    """
    zeilen = [
        "[Icon Theme]",
        "Name=FENSTERRahmen Ordner",
        f"Comment={grundsatz} mit eingefärbten Ordnern",
        # DER SATZ MERKT SICH SEINE HERKUNFT. Beides steht nirgends
        # sonst: Sobald der Satz eingeschaltet ist, zeigt
        # ``icon-theme`` auf ihn selbst, und welcher Satz darunter
        # liegt und welche Farbe gewaehlt war, waere vergessen. Beim
        # naechsten Wechsel faellt der Benutzer auf Adwaita zurueck,
        # ohne dass es jemand gesagt haette.
        #
        # ``X-`` ist die vorgesehene Form fuer eigene Schluessel in
        # Desktop-Entry-Dateien; GTK uebergeht sie.
        f"X-FENSTERRahmen-Grundsatz={grundsatz}",
        f"X-FENSTERRahmen-Farbe={farbe}",
        f"Inherits={grundsatz},hicolor",
        "Directories=" + ",".join(verzeichnisse),
        "",
    ]
    for verzeichnis in verzeichnisse:
        groesse = _groesse_aus(verzeichnis)
        zeilen += [
            f"[{verzeichnis}]",
            f"Size={groesse}",
            "MinSize=8",
            "MaxSize=512",
            "Context=Places",
            # Skalierbar auch bei fester Groesse im Namen: Die Datei
            # IST ein SVG. "Fixed" hiesse, GTK darf sie nicht
            # skalieren - und auf einem HiDPI-Schirm waere der Ordner
            # dann der einzige unscharfe Punkt im Bild.
            "Type=Scalable",
            "",
        ]
    return "\n".join(zeilen)


_ZAHL = re.compile(r"(\d+)")


def _groesse_aus(verzeichnis: str) -> int:
    """Welche Groesse im Pfad steht. 128, wenn keine drinsteht.

    ``64x64/places`` und ``places/64`` nennen beide die 64, und
    ``scalable/places`` nennt keine - dort ist jede Groesse recht,
    und 128 ist gross genug, dass GTK sie nicht verkleinert
    ausliefert.
    """
    treffer = _ZAHL.search(verzeichnis)
    return int(treffer.group(1)) if treffer else 128


def grundsatzordner(name: str) -> Path | None:
    """Wo der Satz mit diesem Namen liegt. None, wenn es ihn nicht gibt."""
    for ordner in satzordner():
        pfad = ordner / name
        if (pfad / "index.theme").is_file():
            return pfad
    return None


def erzeuge_satz(farbe: str, quelle: Path | None = None,
                 grundsatz: str = "Adwaita") -> tuple[Path, int]:
    """Den Symbolsatz schreiben. Liefert (Pfad, Anzahl Dateien).

    Gibt es den Grundsatz nicht oder hat er keine faerbbaren
    Ordner, wird nichts erzeugt und 0 gemeldet - lieber keine Farbe
    als ein leerer Symbolsatz, der alle Ordner verschwinden laesst.

    ``quelle`` bleibt fuer die Tests: ein einzelner Ordner voller
    SVGs, ohne Satzstruktur ringsum.
    """
    if quelle is not None:
        herkunft, basis = quelle, quelle.parent.parent
    else:
        gefunden = grundsatzordner(grundsatz)
        if gefunden is None:
            return satzpfad(), 0
        herkunft, basis = None, gefunden

    if herkunft is not None:
        # Testweg: ein Ordner, flach, als scalable/places behandelt.
        dateien = [(d, "scalable/places") for d in sorted(herkunft.glob("*.svg"))]
        leitfarbe = LEITFARBE
    else:
        dateien = ordnerquellen(basis)
        leitfarbe = leitfarbe_von(basis)
        if leitfarbe is None:
            return satzpfad(), 0

    leit_h = colorsys.rgb_to_hls(
        int(leitfarbe[0:2], 16) / 255,
        int(leitfarbe[2:4], 16) / 255,
        int(leitfarbe[4:6], 16) / 255,
    )[0]

    # DANEBEN BAUEN, DANN TAUSCHEN.
    #
    # Vorher wurde in den bestehenden Satz hineingeschrieben, und
    # die Dateien des vorigen Grundsatzes blieben liegen. Nach
    # Papirus -> Adwaita lagen dort 5503 SVGs in 18 MB, von denen
    # die index.theme genau 14 nannte (gemessen in der Debian-VM,
    # 20.11.2026). Sichtbar war davon nichts - nur ein Satz, der
    # mit jedem Wechsel waechst.
    #
    # Nebenan zu bauen loest zugleich das zweite Problem: Geht
    # unterwegs etwas schief, steht der alte Satz noch unberuehrt
    # da. Den alten zuerst zu loeschen hiesse, bei einem Abbruch
    # ohne Ordnersymbole dazustehen - und das heisst nicht
    # "Standardsymbole", sondern gar keine.
    baustelle = satzpfad().with_name(satzpfad().name + ".neu")
    shutil.rmtree(baustelle, ignore_errors=True)

    anzahl = 0
    benutzt: list[str] = []
    for datei, unterpfad in dateien:
        inhalt = datei.read_text(encoding="utf-8")
        # Nach dem Inhalt, nicht nach dem Namen - siehe leitfarbe_von.
        if not any(_ist_ordnerton(w, leit_h) for w in _FARBE.findall(inhalt)):
            continue
        ziel = baustelle / unterpfad
        ziel.mkdir(parents=True, exist_ok=True)
        neu = ziel / datei.name

        # VERWEISE BLEIBEN VERWEISE. Papirus legt jede Ordnerfarbe
        # als Verweis auf dieselbe Datei ab - 148 Stueck je Groesse.
        # Sie auszuschreiben waere 148-mal derselbe Inhalt, und beim
        # naechsten Farbwechsel 148-mal dieselbe Arbeit.
        #
        # Nur Verweise INNERHALB desselben Ordners: Ein Verweis, der
        # aus dem Satz hinauszeigt, landete im Grundsatz und zeigte
        # dessen Farbe - wieder eine Einstellung, die nichts tut.
        if datei.is_symlink():
            zeigt_auf = Path(os.readlink(datei))
            if len(zeigt_auf.parts) == 1:
                neu.unlink(missing_ok=True)
                neu.symlink_to(zeigt_auf)
                if unterpfad not in benutzt:
                    benutzt.append(unterpfad)
                anzahl += 1
                continue

        neu.write_text(faerbe_svg(inhalt, farbe), encoding="utf-8")
        if unterpfad not in benutzt:
            benutzt.append(unterpfad)
        anzahl += 1

    if not anzahl:
        shutil.rmtree(baustelle, ignore_errors=True)
        return satzpfad(), 0

    (baustelle / "index.theme").write_text(
        index_theme(grundsatz, benutzt, farbe), encoding="utf-8"
    )

    shutil.rmtree(satzpfad(), ignore_errors=True)
    baustelle.rename(satzpfad())
    return satzpfad(), anzahl


def entferne_satz() -> bool:
    """Den Satz wieder loeschen. True, wenn es einen gab.

    Gehoert zu "zurueck": Wer GNOME zurueckholt, soll keinen
    Symbolsatz von uns mehr in seiner Liste finden.
    """
    pfad = satzpfad()
    if not pfad.is_dir():
        return False

    for datei in sorted(pfad.rglob("*"), reverse=True):
        if datei.is_file():
            datei.unlink()
        elif datei.is_dir():
            datei.rmdir()
    pfad.rmdir()
    return True


def faerbe_einzelnen_ordner(ordner: Path, farbe: str) -> Path | None:
    """Ein eigenes Symbol fuer EINEN Ordner. Liefert den Symbolpfad.

    Der zweite Teil von Stephans Wunsch: "optional einzelne Ordner in
    einer anderen Farbe".

    Das geht nicht ueber den Symbolsatz - der gilt fuer alle. Nautilus
    kennt dafuer metadata::custom-icon, eine Eigenschaft am Ordner
    selbst. Sie wird hier nur vorbereitet: Diese Funktion legt die
    eingefaerbte Datei an, das Setzen der Eigenschaft ist ein Befehl
    (siehe einzelsymbol_befehl).

    Die Datei kommt NICHT in den Ordner selbst. Sie waere dort
    sichtbar, wuerde mitkopiert und beim Verschieben zur Karteileiche.
    """
    vorlage = (ADWAITA / "folder.svg")
    if not vorlage.is_file():
        return None

    ziel_ordner = satzpfad() / "einzeln"
    ziel_ordner.mkdir(parents=True, exist_ok=True)

    # Der Dateiname aus Farbe und Ordnername: Zwei Ordner in
    # derselben Farbe teilen sich dann eine Datei, zwei Farben
    # kommen sich nicht in die Quere.
    sauber = re.sub(r"[^a-zA-Z0-9]+", "-", ordner.name).strip("-").lower()
    ziel = ziel_ordner / f"{sauber}-{farbe.lstrip('#')}.svg"

    ziel.write_text(
        faerbe_svg(vorlage.read_text(encoding="utf-8"), farbe),
        encoding="utf-8",
    )
    return ziel


def schreibtisch() -> Path | None:
    """Wo die Schreibtischsymbole liegen.

    Nicht "~/Desktop": Der Ordner heisst in jeder Sprache anders -
    auf diesem System "Schreibtisch", auf einem franzoesischen
    "Bureau". Der Name steht in ~/.config/user-dirs.dirs, und
    xdg-user-dir liest ihn.
    """
    import os
    import subprocess

    try:
        ergebnis = subprocess.run(
            ["xdg-user-dir", "DESKTOP"],
            capture_output=True, text=True, timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return None

    pfad = (ergebnis.stdout or "").strip()
    if not pfad or pfad == os.path.expanduser("~"):
        # Ohne eigenen Schreibtischordner zeigt xdg-user-dir auf das
        # Heimatverzeichnis. Dort alles mitzufaerben waere falsch.
        return None

    ort = Path(pfad)
    return ort if ort.is_dir() else None


def verknuepfungen_zu(ordner: Path) -> list[Path]:
    """Verknuepfungen auf dem Schreibtisch, die auf diesen Ordner zeigen.

    Gemeldet von Stephan am 19.11.2026: "Aber die Farbe wird nicht
    mitgenommen!" - und danach, nachdem die Nautilus-Erweiterung es
    konnte: "Bei mir ist der immer noch blau."

    Beides hatte denselben Grund an verschiedenen Stellen. Die
    Farbuebernahme stand in der Erweiterung fuer den Dateimanager,
    und die wird nur beim Start von Nautilus geladen. Wer sie
    aktualisiert und nicht neu startet, hat den alten Code - und wer
    einen Ordner ueber die Kommandozeile faerbt, hatte sie nie im
    Spiel.

    Deshalb steht es jetzt hier: Das Einfaerben ist der Ort, an dem
    die Farbe entsteht, also gehoert das Mitziehen auch dorthin.

    Geprueft wird, dass es WIRKLICH eine Verknuepfung auf genau
    diesen Ordner ist. Ein gleichnamiger echter Ordner auf dem
    Schreibtisch geht uns nichts an.
    """
    ort = schreibtisch()
    if ort is None:
        return []

    ziel = ordner.resolve()
    gefunden = []
    try:
        for eintrag in ort.iterdir():
            if eintrag.is_symlink() and eintrag.resolve() == ziel:
                gefunden.append(eintrag)
    except OSError:
        return []
    return gefunden


def symbol_von(ordner: Path, ausfuehren=None) -> str | None:
    """Welches eigene Symbol dieser Ordner traegt, falls eines.

    Ueber gio und nicht ueber Gio.File: Die Metadaten liegen beim
    Dateimanager-Dienst und nicht im Dateisystem - und das Werkzeug
    ist der Weg, der auch in der Kommandozeile funktioniert.
    """
    import subprocess

    lauf = ausfuehren or subprocess.run
    try:
        ergebnis = lauf(
            ["gio", "info", "-a", "metadata::custom-icon", str(ordner)],
            capture_output=True, text=True, timeout=10,
        )
    except (OSError, Exception):
        return None

    for zeile in (ergebnis.stdout or "").splitlines():
        if "metadata::custom-icon:" in zeile:
            wert = zeile.split(":", 1)[1].strip()
            # "metadata::custom-icon: file:///..." - der Doppelpunkt
            # in "file://" darf nicht mitgeteilt werden, deshalb
            # wird am ersten getrennt und der Rest gesucht.
            stelle = wert.find("file://")
            return wert[stelle:] if stelle >= 0 else None
    return None


def verknuepfe_mit_schreibtisch(ordner: Path) -> tuple[Path | None, bool]:
    """Eine Verknuepfung anlegen. Liefert (Pfad, Farbe mitgenommen).

    Gemeldet von Stephan am 19.11.2026: "Auf rot geändert, dann
    geschlossen, neu geöffnet, dann ist der Ordner rot. Dann
    Verknüpfung auf Schreibtisch - die ist aber wieder blau."

    Eine Verknuepfung ist eine eigene Datei mit eigenen
    Eigenschaften und erbt nichts von ihrem Ziel. Sie bekommt die
    Farbe also nur, wenn jemand sie ihr gibt - und das passiert
    hier, nicht in der Erweiterung fuer den Dateimanager. Die wird
    nur beim Start von Nautilus geladen und hat deshalb schon
    einmal den alten Code ausgefuehrt.

    EIN SYMBOLISCHER LINK UND KEINE KOPIE. Eine Kopie waere ein
    zweiter Ordner, der sofort auseinanderlaeuft - und wer ihn auf
    dem Schreibtisch loescht, haette seine Dateien geloescht.
    """
    import os
    import subprocess

    ort = schreibtisch()
    if ort is None or not ordner.is_dir():
        return None, False

    ziel = ort / ordner.name
    if ziel.exists() or ziel.is_symlink():
        # Da liegt schon etwas. Lieber nichts tun als fremde Daten
        # ueberschreiben.
        return None, False

    try:
        os.symlink(ordner.resolve(), ziel)
    except OSError:
        return None, False

    symbol = symbol_von(ordner)
    if not symbol:
        return ziel, False

    try:
        subprocess.run(
            ["gio", "set", str(ziel), "metadata::custom-icon", symbol],
            capture_output=True, text=True, timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return ziel, False
    return ziel, True


def einzelsymbol_befehl(ordner: Path, symbol: Path) -> list[str]:
    """Der Befehl, der einem Ordner sein Symbol gibt.

    gio und nicht gsettings: Das ist keine Einstellung, sondern eine
    Eigenschaft dieses einen Ordners. Sie wandert mit ihm und bleibt,
    wenn FENSTERRahmen verschwindet.
    """
    return [
        "gio", "set", str(ordner),
        "metadata::custom-icon", symbol.as_uri(),
    ]


# =====================================================================
# SYMBOLSÄTZE
# =====================================================================
#
# Gewünscht von Stephan am 19.11.2026: "Baue noch die Iconsets als
# Optionen ein, aber nur soweit es lizenztechnisch sauber ist."
#
# Lizenzgeprüft am selben Tag: papirus-icon-theme, numix-icon-theme
# und faenza-icon-theme liegen in Debians `main`, sind also
# DFSG-frei. Sätze, die Windows-Symbole nachzeichnen oder aus
# Windows entnehmen, kommen nicht in Frage - sie stehen auch in
# keiner Debian-Quelle.
#
# ANGEBOTEN WIRD NUR, WAS DA IST. Installiert wird nichts, wie
# überall in diesem Programm; was fehlt, wird mit dem passenden
# Befehl gemeldet.

#: Wo Symbolsätze liegen. Der Heimatordner zuerst - dort landet
#: unser eigener, und ein gleichnamiger dort gewinnt.
#: NICHT "~/.local/share/icons" fest eintragen. Der erste Ordner
#: muss derselbe sein, in den symbolordner() schreibt - sonst legt
#: FENSTERRahmen seinen Satz an einer Stelle ab und sucht ihn an
#: einer anderen. Auf einem normalen System faellt das nie auf,
#: weil beide Wege dasselbe Verzeichnis ergeben; mit gesetztem
#: XDG_DATA_HOME laufen sie auseinander.
SATZORDNER = (
    "~/.icons",
    "/usr/share/icons",
)


def satzordner() -> list[Path]:
    """Wo nach Symbolsaetzen gesucht wird, in dieser Reihenfolge.

    Der Heimatordner steht vorn: Ein eigener Satz gewinnt gegen
    einen gleichnamigen aus dem System. So sieht es GTK auch.
    """
    return [symbolordner()] + [
        Path(os.path.expanduser(o)) for o in SATZORDNER
    ]

#: Sätze, die kein Benutzer auswählen will.
#:
#: hicolor ist der Notnagel, in dem Programme ihre eigenen Symbole
#: ablegen; default zeigt nur woanders hin; die Cursor-Sätze
#: enthalten Mauszeiger. Sie stehen in der Liste der Ordner und
#: wären in einer Auswahl nur Verwirrung.
VERSTECKT = ("default", "hicolor", "locolor")


def symbolsaetze() -> list[tuple[str, str]]:
    """Die installierten Symbolsätze als (Ordnername, Anzeigename).

    Erkannt an der index.theme - ein Ordner unter icons/ ohne sie
    ist kein Satz, sondern ein Rest. Der Anzeigename steht dort
    unter "Name="; fehlt er, nehmen wir den Ordnernamen, denn ein
    Satz ohne Namen ist immer noch besser als keiner in der Liste.

    REINE CURSOR-SÄTZE werden übergangen - sie tragen eine
    index.theme wie jeder andere und enthalten nur Mauszeiger.

    Erkannt werden sie daran, dass sie NICHTS ANDERES enthalten.
    Der erste Versuch prüfte, ob ein Ordner "cursors" vorhanden ist
    - und sortierte damit ausgerechnet Adwaita aus, GNOMEs
    Hauptsatz, der seine Mauszeiger gleich mitbringt.
    """
    gefunden: dict[str, str] = {}

    for basis in satzordner():
        if not basis.is_dir():
            continue
        try:
            eintraege = sorted(basis.iterdir())
        except OSError:
            continue

        for ordner in eintraege:
            if not ordner.is_dir() or ordner.name in VERSTECKT:
                continue
            if not hat_ordnersymbole(ordner):
                continue
            beschreibung = ordner / "index.theme"
            if not beschreibung.is_file():
                continue
            # Der zuerst gefundene gewinnt: Heimatordner vor System.
            if ordner.name in gefunden:
                continue
            gefunden[ordner.name] = _satzname(beschreibung) or ordner.name

    return sorted(gefunden.items(), key=lambda p: p[1].lower())


def hat_ordnersymbole(ordner: Path) -> bool:
    """Enthält dieser Satz überhaupt Ordnersymbole?

    Das ist das Kriterium, nach dem die Auswahl entscheidet - und
    zwar ein inhaltliches statt eines geratenen.

    Zwei Versuche vorher gingen daneben: "hat einen cursors-Ordner"
    sortierte Adwaita aus, GNOMEs Hauptsatz, der seine Mauszeiger
    mitbringt. Und am Namen zu erkennen ("endet auf _cursors") wäre
    Raten - der nächste Satz heißt anders.

    Wer "folder" mitbringt, ist ein Symbolsatz im Sinne dieser
    Auswahl. Der Name steht in der XDG Icon Naming Specification;
    jeder Satz hält sich daran, sonst zeigte kein Dateimanager
    seine Ordner.

    Gesucht wird im places-Ordner UND eine Ebene darunter. Die
    Sätze legen dieselbe Sache verschieden ab:

        Adwaita   scalable/places/folder.svg
        Papirus   16x16/places/folder.svg
        Breeze    places/32/folder.svg

    Nur in places zu schauen fand Breeze nicht - KDEs eigenen Satz,
    ausgerechnet. Dort stehen in places die Größenordner.

    Nicht per rglob über alles: Ein Satz hat zwanzigtausend
    Dateien, und das Symbol liegt immer in einem places-Ordner.
    """
    try:
        for platz in ordner.rglob("places"):
            for eintrag in platz.iterdir():
                if eintrag.is_file() and eintrag.stem.startswith("folder"):
                    return True
                if eintrag.is_dir():
                    for datei in eintrag.iterdir():
                        if datei.stem.startswith("folder"):
                            return True
    except OSError:
        pass
    return False


def _satzname(beschreibung: Path) -> str | None:
    """Der "Name="-Eintrag aus einer index.theme.

    Von Hand gelesen statt mit configparser: Manche index.theme
    enthalten Zeilen, an denen der stolpert (doppelte Schlüssel in
    verschiedenen Gruppen). Uns interessiert nur die erste
    Name-Zeile vor der ersten Verzeichnisgruppe.
    """
    try:
        for zeile in beschreibung.read_text(
            encoding="utf-8", errors="replace"
        ).splitlines():
            if zeile.startswith("Name=") :
                return zeile.split("=", 1)[1].strip() or None
            if zeile.startswith("[") and not zeile.startswith("[Icon Theme]"):
                break
    except OSError:
        pass
    return None


def satz_zustand() -> tuple[str, str] | None:
    """Worauf unser Ordnersatz aufbaut und in welcher Farbe.

    Gelesen aus seiner eigenen Beschreibung, nicht aus einer
    zweiten Datei: Zwei Orte fuer dieselbe Auskunft sind zwei Orte,
    die auseinanderlaufen koennen - und der Satz selbst ist der,
    der im Zweifel gilt.

    None heisst: Es gibt keinen eingefaerbten Satz.
    """
    beschreibung = satzpfad() / "index.theme"
    if not beschreibung.is_file():
        return None

    grundsatz, farbe = "", ""
    for zeile in beschreibung.read_text(encoding="utf-8").splitlines():
        if zeile.startswith("X-FENSTERRahmen-Grundsatz="):
            grundsatz = zeile.split("=", 1)[1].strip()
        elif zeile.startswith("X-FENSTERRahmen-Farbe="):
            farbe = zeile.split("=", 1)[1].strip()
        elif zeile.startswith("Inherits=") and not grundsatz:
            # Ein Satz aus einer aelteren Fassung kennt die
            # X-Zeilen noch nicht. Inherits nennt denselben Namen -
            # das zu lesen ist besser, als den Benutzer
            # stillschweigend auf Adwaita zurueckzusetzen.
            grundsatz = zeile.split("=", 1)[1].split(",")[0].strip()

    if not grundsatz:
        return None
    return grundsatz, farbe
