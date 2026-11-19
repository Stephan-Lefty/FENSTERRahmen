[Deutsch](README.md) | [English](README.en.md) | [Änderungsprotokoll](CHANGELOG.md) | [TODO](TODO.md)

<p align="center"><img src="assets/icon-256.png" width="160" alt="FENSTERWechsel"></p>

# FENSTERWechsel

Eine vertraute Oberfläche für Umsteiger – auf GNOME **und** KDE Plasma.

**Für Debian 13 und Arch/Manjaro.** Beide Systeme sind von Anfang an
gemeint.

## Was es tut

FENSTERWechsel stellt den Schreibtisch so ein, dass Leute, die von
Windows umsteigen, sich zurechtfinden: Taskleiste unten, Startmenü mit
Kategorien und vollständiger Programmliste, Fensterknöpfe rechts,
Alt+Tab schaltet einzelne Fenster, Doppelklick im Dateimanager.

Was es **nicht** tut: Windows nachbauen.

Die beiden Stile heißen im Programm **klassisch** (Symbole am linken
Rand) und **modern** (Symbole in der Leistenmitte). Fremde
Markennamen stehen bewusst nicht in der Oberfläche – hier im Text
sind sie eine Tatsachenbeschreibung, in einem Menüeintrag wären sie
eine Produktbezeichnung, und das ist der Unterschied, auf den es
rechtlich ankommt.

## Warum kein Theme

Das ist die wichtigste Entscheidung in diesem Programm, deshalb steht
sie oben.

Es gibt fertige Themes, die GNOME wie ein anderes System aussehen
lassen. Sie
haben drei Probleme, und jedes allein wäre ein Ausschlussgrund:

**Sie halten nicht.** Ein ersetztes Stylesheet überlebt kein
GNOME-Upgrade. Eine dconf-Einstellung schon. FENSTERWechsel fasst nur
Einstellungen an – deshalb bleibt alles stehen, was GNOME und Plasma an
Verbesserungen nachliefern.

**Sie gehen nur halb.** Moderne GNOME-Programme (Dateien, Einstellungen)
nutzen libadwaita und ignorieren GTK-Themes grundsätzlich. Der einzige
Hebel wäre, die CSS-Variablen von libadwaita zu überschreiben – das
bricht den Dunkelmodus und einzelne Programme. Das Ergebnis wäre ein
optischer Bruch mitten im System, bei Leuten, die auf Wiedererkennbarkeit
angewiesen sind.

**Sie sind rechtlich heikel.** Nachgezeichnete fremde Symbole und
geschützte Schriften gehören nicht in ein Repository.

Vertrautheit kommt ohnehin nicht von der Farbe eines Knopfes, sondern
davon, dass er dort liegt, wo man ihn sucht. Genau das stellt
FENSTERWechsel ein.

## Benutzung

Erst ansehen, was wäre:

```
fensterwechsel bericht
```

Dann, falls es passt:

```
fensterwechsel anwenden --wirklich
```

Ohne `--wirklich` passiert nichts. Der Trockenlauf ist die Vorgabe und
zeigt jeden Befehl, der laufen würde.

Zurück geht es mit:

```
fensterwechsel zurueck
```

Vor jedem Lauf wird der bisherige Zustand gesichert – ohne Schalter, der
das abstellt. Bei einem Programm, das die Oberfläche umbaut, über die man
es bedient, ist das keine Höflichkeit: Wer die Taskleiste verliert,
findet das Terminal nicht mehr, mit dem er sie zurückholen könnte.

Warum jedes Merkmal drin ist, erklärt:

```
fensterwechsel erklaeren
```

## Die neun Merkmale

| | GNOME | Plasma |
|---|---|---|
| Taskleiste am unteren Rand | Dash-to-Panel | ab Werk |
| Startmenü mit Programmliste | ArcMenu | ab Werk |
| Fensterknöpfe rechts | Einstellung | ab Werk |
| Alt+Tab einzelne Fenster | Einstellung | ab Werk |
| Fenster rasten in Ecken ein | Tiling Assistant | ab Werk |
| Doppelklick im Dateimanager | Einstellung | Einstellung |
| Liste mit Spalten | Einstellung | Einstellung |
| Symbole auf dem Schreibtisch | Desktop Icons NG | ab Werk |
| Gewohnte Tastenkürzel | Einstellung | Einstellung |

Plasma kann sechs der neun Dinge schon von sich aus. Das ist kein Mangel
des Programms, sondern das Ergebnis – und es steht so im Bericht, damit
niemand nach einem Fehler sucht, den es nicht gibt.

## Unter GNOME: vier Erweiterungen

Sie kommen aus Debians Paketquellen, nicht aus diesem Repository:

```
sudo apt install gnome-shell-extension-dash-to-panel \
                 gnome-shell-extension-arc-menu \
                 gnome-shell-extension-tiling-assistant \
                 gnome-shell-extension-desktop-icons-ng
```

FENSTERWechsel enthält keine Zeile fremden Codes. Es installiert nichts
und stellt nur ein, was vorhanden ist – was fehlt, steht als Hinweis im
Bericht, mit dem Befehl zum Nachinstallieren.

## Wie es aufgebaut ist

Ein **Merkmalskatalog** beschreibt, *was* eine vertraute Oberfläche
ausmacht – ohne ein Wort darüber, wie man es einstellt. Zwei
**Backends** beantworten jedes Merkmal für ihren Desktop, auch mit „geht
hier nicht".

Ein Backend führt dabei **nichts aus**. Es gibt zurück, welche Befehle
nötig wären. Das hat drei Folgen:

- Der Trockenlauf ist nicht nachgebaut, sondern derselbe Code wie der
  Ernstfall, nur ohne den letzten Schritt.
- Die Tests laufen ohne GNOME und ohne Plasma – auch auf GitHubs Läufer,
  der keinen Desktop hat.
- Der Benutzer kann vorher lesen, was passieren wird.

## Testumgebung

Unter `vm/` liegen die Rezepte für zwei virtuelle Maschinen, auf denen
sich beide Backends gegenprüfen lassen:

```
vm/vm-anlegen.sh debian    # Debian 13 mit GNOME
vm/vm-anlegen.sh arch      # Arch Linux mit KDE Plasma
```

Beide installieren unbeaufsichtigt. Es sind Wegwerf-Maschinen mit
offenem Passwort – nichts davon gehört auf einen echten Rechner.

## Mitmachen

Dies ist ein privates Projekt. Fehlerberichte sind willkommen.

## Lizenz

MIT – siehe [LICENSE](LICENSE).
