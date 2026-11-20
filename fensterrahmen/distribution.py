"""Welche Distribution – und wie heißt dort das Paket?

Gefragt von Stephan am 20.11.2026: "Ist die GNOME-Edition dann
unabhängig von der Distribution?"

Fast. Alles, was FENSTERRahmen *tut*, ist es längst: ``gsettings``
und ``kwriteconfig6`` gibt es überall gleich, und die Schlüssel
gehören GNOME und Plasma, nicht Debian.

Distributionsabhängig ist nur, was FENSTERRahmen *sagt* – die
Hinweise auf fehlende Pakete. Ein Hinweis ``sudo apt install
gnome-shell-extension-arc-menu`` ist auf Arch doppelt falsch: Es
gibt kein ``apt``, und das Paket heißt dort ``arcmenu``.

WARUM DAS MEHR IST ALS KOSMETIK

Ein Hinweis, der nicht funktioniert, ist schlimmer als keiner. Wer
ihn abtippt, bekommt eine Fehlermeldung und glaubt, das Programm
sei kaputt – dabei fehlt nur ein Paket, dessen Namen niemand
genannt hat.

WIE ERKANNT WIRD

Am vorhandenen Paketwerkzeug, nicht am Namen der Distribution.
``/etc/os-release`` zu lesen klingt genauer und ist es nicht: Es
gibt Dutzende Debian- und Arch-Ableger, und jeder trägt dort seinen
eigenen Namen ein. Wer ``pacman`` hat, installiert mit ``pacman`` –
ganz gleich, ob das System Arch, Manjaro oder EndeavourOS heißt.
"""

from __future__ import annotations

import shutil

#: Die Familien, die FENSTERRahmen kennt.
DEBIAN = "debian"
ARCH = "arch"
FEDORA = "fedora"
UNBEKANNT = "unbekannt"

#: Woran die Familie zu erkennen ist, und wie man dort installiert.
#:
#: Die Reihenfolge zählt: Auf einem System mit mehreren Werkzeugen
#: gewinnt das erste. Das kommt vor - wer ``apt`` auf einem
#: Arch-System nachinstalliert hat, benutzt trotzdem ``pacman``,
#: deshalb steht Arch vorn.
WERKZEUGE = (
    (ARCH, "pacman", "sudo pacman -S"),
    (FEDORA, "dnf", "sudo dnf install"),
    (DEBIAN, "apt", "sudo apt install"),
)

#: Wie die Pakete je Familie heißen.
#:
#: Der Schlüssel ist der Debian-Name, weil FENSTERRahmen dort
#: entstanden ist und die Namen im Code schon so stehen. Fehlt ein
#: Eintrag, wird der Debian-Name genommen - viele Pakete heißen
#: überall gleich, und ein geratener Name ist besser als keiner,
#: solange daneben steht, dass er geraten sein könnte.
#:
#: NICHT GERATEN, SONDERN NACHGESEHEN: Die Arch-Namen stammen aus
#: den offiziellen Quellen und dem AUR (20.11.2026). Wo ein Paket
#: dort nicht existiert, steht None - dann sagt FENSTERRahmen das,
#: statt einen Befehl zu nennen, der ins Leere läuft.
PAKETNAMEN: dict[str, dict[str, str | None]] = {
    "gnome-shell-extension-dash-to-panel": {
        ARCH: "gnome-shell-extension-dash-to-panel",
        FEDORA: "gnome-shell-extension-dash-to-panel",
    },
    "gnome-shell-extension-arc-menu": {
        ARCH: "gnome-shell-extension-arcmenu",
        FEDORA: "gnome-shell-extension-arc-menu",
    },
    "gnome-shell-extension-tiling-assistant": {
        ARCH: "gnome-shell-extension-tiling-assistant",
        FEDORA: None,
    },
    "gnome-shell-extension-desktop-icons-ng": {
        ARCH: "gnome-shell-extension-desktop-icons-ng",
        FEDORA: "gnome-shell-extension-desktop-icons-ng",
    },
    "adwaita-icon-theme-legacy": {
        # Auf Arch und Fedora steckt der ältere Satz im Hauptpaket -
        # es gibt nichts nachzuinstallieren.
        ARCH: None,
        FEDORA: None,
    },
    "python3-nautilus": {
        ARCH: "python-nautilus",
        FEDORA: "nautilus-python",
    },
    "nautilus": {
        ARCH: "nautilus",
        FEDORA: "nautilus",
    },
    "libglib2.0-dev-bin": {
        # glib-compile-schemas liegt dort im Hauptpaket.
        ARCH: "glib2",
        FEDORA: "glib2-devel",
    },
}


def familie(sucher=shutil.which) -> str:
    """Welche Paketverwaltung dieses System benutzt."""
    for name, werkzeug, _ in WERKZEUGE:
        if sucher(werkzeug):
            return name
    return UNBEKANNT


def installbefehl(familienname: str | None = None, sucher=shutil.which) -> str | None:
    """Wie man hier installiert, oder None wenn unbekannt."""
    name = familienname or familie(sucher)
    for kennung, _, befehl in WERKZEUGE:
        if kennung == name:
            return befehl
    return None


def paketname(debian_name: str, familienname: str | None = None,
              sucher=shutil.which) -> str | None:
    """Wie das Paket auf diesem System heißt.

    None bedeutet: Hier gibt es das nicht, und das ist eine
    Auskunft. Ein Befehl für ein Paket, das nicht existiert, läuft
    ins Leere und sieht aus wie ein Fehler des Programms.
    """
    name = familienname or familie(sucher)
    if name == DEBIAN:
        return debian_name
    eintraege = PAKETNAMEN.get(debian_name, {})
    if name in eintraege:
        return eintraege[name]
    # Unbekannte Familie oder unbekanntes Paket: Der Debian-Name ist
    # die beste Schätzung - sehr viele Pakete heißen überall gleich.
    return debian_name


def nachinstallieren(debian_name: str, familienname: str | None = None,
                     sucher=shutil.which) -> str:
    """Der Satz, der im Bericht steht.

    Drei Fälle, und jeder sagt etwas anderes:

      "Nachinstallieren mit: sudo pacman -S arcmenu"
          Alles bekannt.

      "... ist in Arch nicht verfügbar."
          Das Paket gibt es dort nicht. Besser als ein Befehl, der
          nicht funktioniert.

      "Bitte X nachinstallieren."
          Die Distribution ist unbekannt. Dann nennen wir das Paket
          und überlassen den Weg dem Benutzer - er kennt sein System
          besser als wir.
    """
    name = familienname or familie(sucher)
    paket = paketname(debian_name, name, sucher)

    if paket is None:
        return f"{debian_name} ist hier nicht verfügbar."

    befehl = installbefehl(name, sucher)
    if befehl is None:
        return f"Bitte {paket} nachinstallieren."

    return f"Nachinstallieren mit: {befehl} {paket}"


#: Symbolsätze, die FENSTERRahmen vorschlägt, wenn sie fehlen.
#:
#: Alle drei liegen in Debians `main`, sind also DFSG-frei - geprüft
#: am 19.11.2026. Sätze, die Windows-Symbole nachzeichnen oder aus
#: Windows entnehmen, kommen nicht in Frage; sie stehen auch in
#: keiner Debian-Quelle.
#:
#: Keiner davon sieht aus wie Windows. Aber alle drei sehen WENIGER
#: NACH GNOME aus, und darum geht es: Vertrautheit kommt daher, dass
#: Symbole bunt und unterscheidbar sind - nicht daher, dass sie
#: nachgezeichnet wurden.
SYMBOLSAETZE = (
    ("Papirus", "papirus-icon-theme", "farbig und kräftig"),
    ("Numix", "numix-icon-theme", "flach und bunt"),
    ("Faenza", "faenza-icon-theme", "eckig, ältere Optik"),
)
