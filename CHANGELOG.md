[Deutsch](CHANGELOG.md) | [English](CHANGELOG.en.md) | [Zurück zur README](README.md)

# Änderungsprotokoll

Die Fassungsnummer steht ausschließlich in `fensterwechsel/__init__.py`.

## 0.1.0 – 19.11.2026

Erste Fassung. Das Plasma-Backend ist auf Plasma 6.7.5 erprobt, das
GNOME-Backend noch nicht auf einem laufenden GNOME – wer es benutzt,
sieht sich vorher den Trockenlauf an.

**Was es tut**

- Stellt neun Merkmale ein, die Windows-Umsteigern den Weg erleichtern:
  Taskleiste unten, Startmenü mit Kategorien und vollständiger
  Programmliste, Fensterknöpfe rechts, Alt+Tab für einzelne Fenster,
  Einrasten in Ecken, Doppelklick und Listenansicht im Dateimanager,
  Symbole auf dem Schreibtisch, gewohnte Tastenkürzel.
- Zwei Desktops aus einer Beschreibung: GNOME 48 und KDE Plasma 6.
- `bericht` zeigt für jedes Merkmal, ob es umsetzbar ist, schon so ist,
  ein Paket braucht oder hier nicht geht.
- `erklaeren` nennt zu jedem Merkmal die Begründung.

**Was nicht passiert**

- Kein Theme. Keine Icons, keine Schriften, kein Stylesheet. Nur
  Einstellungen – die überleben ein Desktop-Upgrade, ein ersetztes
  Stylesheet nicht.
- Nichts wird installiert. Fehlende Erweiterungen werden gemeldet, mit
  dem Befehl zum Nachinstallieren.
- Ohne `--wirklich` wird nichts geändert. Der Trockenlauf ist die
  Vorgabe und zeigt jeden Befehl, der laufen würde.
- Vor jedem Lauf wird gesichert, ohne Schalter, der das abstellt.

**Wie es gebaut ist**

- Ein neutraler Merkmalskatalog beschreibt das *Was*, zwei Backends
  beantworten es je Desktop – auch mit »geht hier nicht«.
- Ein Backend führt nichts aus, es gibt die nötigen Befehle zurück.
  Dadurch ist der Trockenlauf derselbe Code wie der Ernstfall, und die
  Tests laufen ohne Desktop.
- 75 Tests, CI gegen Python 3.11 und 3.13.

**Drei Fallen, die beim Nachsehen auffielen**

Alle drei hätten eine Einstellung erzeugt, die gesetzt *aussieht* und
nichts tut:

- **ArcMenu benennt seine Layouts um.** v65 (Debian 13) schreibt
  `Mint`, `Redmond`, `Eleven` groß, der aktuelle master schreibt sie
  klein. Ein ungültiger Wert wird nicht abgewiesen – das Menü fällt
  still auf `Default` zurück. Der Name wird deshalb zur Laufzeit aus
  dem Schema geholt.
- **`kwriteconfig6` braucht wiederholtes `--group`** für verschachtelte
  Gruppen, nicht `][` wie in der Datei selbst. Und `--type bool` für
  Wahrheitswerte, sonst landet dort die Zeichenkette »false«.
- **Alt+Tab braucht beide Schlüssel.** Nur `switch-windows` zu belegen
  genügt nicht: Die Tastenfolge wäre doppelt vergeben, und GNOME
  entscheidet zugunsten von `switch-applications`.

**Testumgebung**

- Unter `vm/` liegen Rezepte für zwei unbeaufsichtigt installierende
  virtuelle Maschinen: Debian 13 mit GNOME, Arch mit KDE Plasma.
