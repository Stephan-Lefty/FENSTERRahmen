"""Der Merkmalskatalog - die Mitte des Programms.

Hier steht, WAS eine vertraute Oberflaeche ausmacht, und zwar ohne ein
Wort darueber, wie man es einstellt. Das Wie steht in den Backends
(gnome.py, plasma.py).

Warum diese Trennung: Ein einziges Skript mit "if desktop == gnome"
haette an jeder Stelle zwei Zweige, und der zweite bleibt bei jeder
Aenderung liegen. So muss stattdessen jedes Backend jedes Merkmal
beantworten - auch mit "geht hier nicht". Der Test
test_merkmale.py::test_jedes_merkmal_in_beiden_backends macht eine Luecke
sofort sichtbar, statt sie stillschweigend zu lassen.

Was hier NICHT hingehoert: Optik. Kein Theme, keine Icons, keine Schrift.
FENSTERWechsel baut die Anordnung und das Verhalten um, nicht das
Aussehen - siehe README, Abschnitt "Warum kein Theme".
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Merkmal:
    """Eine einzelne Eigenschaft, die Umsteigern den Weg erleichtert.

    begruendung ist keine Zierde. Sie steht in der Ausgabe von
    "fensterwechsel erklaeren" und beantwortet die Frage, die bei einem
    Programm, das den Desktop umbaut, zuerst kommt: warum eigentlich?
    """

    schluessel: str
    titel: str
    begruendung: str


# Die Reihenfolge ist die Reihenfolge der Ausfuehrung. Erst die Dinge, die
# man sieht (Leiste, Menue), dann die, die man merkt (Tastatur, Fenster).
# Wer nach dem dritten Schritt abbricht, hat trotzdem etwas Brauchbares.
KATALOG: tuple[Merkmal, ...] = (
    Merkmal(
        "taskleiste_unten",
        "Taskleiste am unteren Rand",
        "Offene Fenster liegen als Schaltflächen unten, Uhr und "
        "Benachrichtigungen rechts. GNOME versteckt die Fensterliste "
        "hinter der Aktivitäten-Übersicht – wer sie nicht kennt, "
        "findet ein minimiertes Fenster nicht wieder.",
    ),
    Merkmal(
        "startmenue_mit_programmliste",
        "Startmenü mit Kategorien und vollständiger Programmliste",
        "Die Programmliste muss ohne weiteren Klick sichtbar sein. "
        "Menüs, die nur Angepinntes zeigen, setzen voraus, dass man "
        "den Namen des Programms kennt und tippt.",
    ),
    Merkmal(
        "fensterknoepfe_rechts",
        "Minimieren, Maximieren und Schließen rechts oben",
        "GNOME zeigt ab Werk nur das Kreuz. Ein Fenster, das sich nicht "
        "minimieren lässt, wird stattdessen geschlossen – und die "
        "Arbeit darin ist weg.",
    ),
    Merkmal(
        "alt_tab_einzelne_fenster",
        "Alt+Tab schaltet einzelne Fenster",
        "GNOME gruppiert ab Werk nach Programm: drei offene Briefe sind "
        "ein Eintrag, und man landet im falschen. Der häufigste "
        "Stolperstein überhaupt, weil er nicht aussieht wie ein "
        "Unterschied, sondern wie ein Fehler.",
    ),
    Merkmal(
        "fenster_an_den_rand",
        "Fenster rasten am Rand und in den Ecken ein",
        "Fenster an den linken Rand ziehen gibt die halbe Fläche, in "
        "eine Ecke ein Viertel. GNOME kann die Hälften von Haus aus, "
        "die Viertel nicht.",
    ),
    Merkmal(
        "dateimanager_doppelklick",
        "Dateien öffnen mit Doppelklick",
        "Beim Einfachklick öffnet sich eine Datei, während man sie "
        "eigentlich nur markieren wollte. Wer das nicht erwartet, "
        "öffnet beim Sortieren versehentlich zwanzig Dateien.",
    ),
    Merkmal(
        "dateimanager_liste",
        "Dateimanager zeigt eine Liste mit Spalten",
        "Größe und Änderungsdatum stehen in Spalten und lassen sich "
        "durch Klick auf die Spalte sortieren. Die Kachelansicht zeigt "
        "beides gar nicht.",
    ),
    Merkmal(
        "schreibtisch_symbole",
        "Symbole und Papierkorb auf dem Schreibtisch",
        "Auf dem gewohnten System ist der Schreibtisch ein Ablageort. "
        "Ohne Symbole ist er eine leere Fläche, und der Papierkorb ist "
        "nirgends.",
    ),
    Merkmal(
        "tastenkuerzel",
        "Gewohnte Tastenkürzel",
        "Super+E öffnet den Dateimanager, Super+D zeigt den "
        "Schreibtisch, Strg+Alt+Entf die Systemüberwachung. Kürzel "
        "sitzen in den Fingern, nicht im Kopf – sie fallen am "
        "deutlichsten auf, wenn sie fehlen.",
    ),
)

SCHLUESSEL: tuple[str, ...] = tuple(m.schluessel for m in KATALOG)


def finde(schluessel: str) -> Merkmal:
    """Liefert das Merkmal zum Schluessel oder wirft KeyError.

    Absichtlich ein harter Fehler statt None: Ein Tippfehler im
    Backend soll beim Test auffallen, nicht erst beim Benutzer.
    """
    for merkmal in KATALOG:
        if merkmal.schluessel == schluessel:
            return merkmal
    raise KeyError(f"Kein Merkmal mit dem Schluessel {schluessel!r}")
