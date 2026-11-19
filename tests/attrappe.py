"""Eine Umgebung, die nichts vom echten System weiss.

Damit laufen alle Tests ohne GNOME, ohne Plasma und ohne Desktop -
auch auf GitHubs Ubuntu-Laeufer, der keinen hat. Genau dafuer geben die
Backends Befehle zurueck, statt sie auszufuehren.
"""

from __future__ import annotations


class Attrappe:
    """Stellt ein System nach, ohne eines zu sein.

    befehle:  Namen, die als vorhanden gelten
    schemata: (schema, schluessel) -> Werte, oder schema -> {} fuer
              "Schema da, Schluessel unbekannt"
    """

    def __init__(
        self,
        befehle: set[str] | None = None,
        schemata: dict[str, dict[str, tuple[str, ...]]] | None = None,
        schemadirs: dict[str, str] | None = None,
        dateien: set[str] | None = None,
        stil: str = "rand",
        leiste: str = "unten",
        werte: dict[str, str] | None = None,
    ) -> None:
        self.befehle = befehle if befehle is not None else set()
        self.schemata = schemata if schemata is not None else {}
        # Schema -> Ordner, fuer Schemata, die NICHT im systemweiten
        # Zwischenspeicher liegen. Debians ArcMenu-Paket ist der Fall,
        # fuer den das gebaut ist.
        self.schemadirs = schemadirs if schemadirs is not None else {}
        self.dateien = dateien if dateien is not None else set()
        self.stil = stil
        self.leiste = leiste
        # Schema.Schluessel -> jetziger Wert als Text.
        self.werte = werte if werte is not None else {}

    def befehl_da(self, name: str) -> bool:
        return name in self.befehle

    def schema_werte(self, schema: str, schluessel: str) -> tuple[str, ...] | None:
        if schema not in self.schemata:
            return None
        return self.schemata[schema].get(schluessel, ())

    def schemadir_fuer(self, schema: str) -> str | None:
        return self.schemadirs.get(schema)

    def datei_da(self, pfad: str) -> bool:
        return pfad in self.dateien

    def schema_wert(self, schema: str, schluessel: str) -> str | None:
        return self.werte.get(f"{schema}.{schluessel}")


#: Wo Debians ArcMenu-Paket sein Schema tatsaechlich findet. Kein
#: erfundener Pfad - so sah es am 19.11.2026 in der Debian-13-VM aus.
ARCMENU_ORDNER = "/usr/share/gnome-shell/extensions/arcmenu@arcmenu.com/schemas"


def gnome_vollstaendig() -> Attrappe:
    """Ein GNOME, auf dem alle vier Erweiterungen liegen.

    Mit dem Debian-Eigenheit: ArcMenus Schema liegt NICHT im
    systemweiten Zwischenspeicher, sondern nur im Erweiterungsordner.
    """
    return Attrappe(
        befehle={"gsettings", "nautilus", "gnome-system-monitor", "gnome-extensions"},
        schemata={
            "org.gnome.shell.extensions.dash-to-panel": {},
            "org.gnome.shell.extensions.arcmenu": {
                "menu-layout": ("Default", "Mint", "Redmond", "Eleven")
            },
            "org.gnome.shell.extensions.tiling-assistant": {},
            "org.gnome.shell.extensions.ding": {},
            "org.gnome.nautilus.preferences": {"click-policy": ("single", "double")},
        },
        schemadirs={"org.gnome.shell.extensions.arcmenu": ARCMENU_ORDNER},
        dateien={"/usr/share/icons/AdwaitaLegacy/index.theme"},
    )


def gnome_mit_eigener_leiste(**kwargs) -> Attrappe:
    """Ein GNOME, auf dem auch die eigene Erweiterung liegt.

    Sie wird an ihrer metadata.json erkannt und nicht an einem Schema
    - sie hat keines. Der Pfad kommt aus dem Modul selbst, damit der
    Test nicht eine zweite Wahrheit darüber aufmacht, wo gesucht wird.
    """
    from fensterwechsel import gnome

    umgebung = gnome_vollstaendig()
    umgebung.dateien = umgebung.dateien | {gnome.eigene_leiste_pfade()[0]}
    for name, wert in kwargs.items():
        setattr(umgebung, name, wert)
    return umgebung


def gnome_nackt() -> Attrappe:
    """Ein GNOME ohne jede Erweiterung - der haeufigere Ausgangsfall."""
    return Attrappe(befehle={"gsettings", "nautilus"}, schemata={})


def plasma_vollstaendig() -> Attrappe:
    return Attrappe(befehle={"kwriteconfig6", "kreadconfig6", "qdbus6"})


def plasma_ohne_werkzeug() -> Attrappe:
    return Attrappe(befehle=set())
