[Deutsch](README.md) | [English](README.en.md) | [Änderungsprotokoll](CHANGELOG.md) | [TODO](TODO.md)

<p align="center"><img src="assets/icon-256.png" width="160" alt="FENSTERRahmen"></p>

# FENSTERRahmen

Eine vertraute Oberfläche für Umsteiger – auf **GNOME**.

**Für Debian 13 und Arch/Manjaro.** Beide Systeme sind von Anfang an
gemeint.

![Schreibtisch mit mittiger Leiste](docs/bilder/leiste-mittig.jpg)

Dieselbe Einrichtung mit linksbündiger Leiste – `--stil rand` statt
`--stil zentriert`:

![Schreibtisch mit linksbündiger Leiste](docs/bilder/leiste-links.jpg)

Zu sehen sind Leiste, Startknopf, Schreibtischsymbole und
Hintergrundbild aus FENSTERRahmen. Die angehefteten Programme sind
die des Systems – die Leiste liest GNOMEs eigene Favoritenliste und
schreibt keine eigene.

## Was es tut

FENSTERRahmen stellt den Schreibtisch so ein, dass Leute, die von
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
GNOME-Upgrade. Eine dconf-Einstellung schon. FENSTERRahmen fasst nur
Einstellungen an – deshalb bleibt alles stehen, was GNOME an
Verbesserungen nachliefert.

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
FENSTERRahmen ein.

## Installieren

```
git clone https://github.com/Stephan-Lefty/FENSTERRahmen.git
cd FENSTERRahmen
./installieren.sh
```

Das Skript bringt die drei Teile an ihre drei Orte – und keiner
davon ist zu erraten:

| Teil | wohin |
|---|---|
| das Programm | als `fensterrahmen` in den `PATH` |
| die Erweiterung | zu GNOMEs Erweiterungen, **mit übersetztem Schema** |
| die Hintergrundbilder | neben Debians eigene |

Jeder Teil funktioniert ohne die anderen – nur eben nicht sichtbar.
Wer die Erweiterung vergisst, bekommt die Einstellungen ohne Leiste;
wer die Bilder vergisst, eine Auswahl mit sechs leeren Kacheln.

Für alle Benutzer statt nur für den eigenen:

```
sudo ./installieren.sh --system
```

Dann liegen die Bilder unter `/usr/share/backgrounds/fensterrahmen`,
also direkt neben `/usr/share/backgrounds/gnome`.

Danach:

```
fensterrahmen bericht
fensterrahmen anwenden --wirklich
```

**Und einmal ab- und wieder anmelden.** GNOME lädt eine neue
Erweiterung nicht im laufenden Betrieb nach – auch
`gnome-extensions disable/enable` genügt nicht, die Shell behält den
Code im Speicher.

Fehlt `pip`, sagt das Skript, wie es auf *diesem* System
nachzuinstallieren ist. Fehlende Fremdpakete nennt
`fensterrahmen bericht` – nachgeladen wird nichts.

## Bedienung ohne Terminal

Nach dem ersten Lauf legt FENSTERRahmen Einträge unter
**Systemwerkzeuge** an. Welche, hängt davon ab, wo man gerade steht:

| Zustand | Einträge |
|---|---|
| ursprüngliche Oberfläche | Klassisch · Modern |
| umgestellt | Klassisch · Modern · zurück |

„Zurück" wäre ein Klick ins Leere, solange man schon dort ist –
deshalb erscheint der Eintrag erst, wenn er etwas bewirken kann.

**Alles Weitere steht am Rechtsklick auf die Leiste.** Dort liegen
Stil, Leistenplatz, Sichtbarkeit, die Arbeitsflächen und der Weg
zurück zu GNOME:

```
Klassisch
Modern
────────────────────────────
Leiste am Rand: Unten      ▸
────────────────────────────
Sichtbar 82 %   ▬▬▬▬▬▬▬●──
────────────────────────────
Arbeitsflächen anzeigen    ○
────────────────────────────
Weitere Einstellungen …
────────────────────────────
Zurück zu GNOME
```

Farbe und das Icon des Menübuttons stehen unter *Weitere
Einstellungen* – ein Menü der Shell kann keinen Farbwähler und keinen
Dateidialog zeigen, ein Fenster schon.

Das trennt zwei Dinge: Der **Umstieg** ist eine Entscheidung, die man
einmal trifft. Das **Einrichten** ist Feinarbeit an etwas, das man vor
sich sieht – und gehört an die Stelle, auf die man zeigt.

**Rechtsklick auf ein Programmsymbol** zeigt dagegen das Menü des
Programms: seine offenen Fenster, neues Fenster, anheften, beenden.
Das ist GNOMEs eigenes App-Menü, dasselbe wie in der Übersicht.

Auf der Kommandozeile geht es trotzdem, siehe `--leiste` weiter
unten – für alle, die lieber tippen.

**Ab- und anmelden ist nicht nötig.** Die Änderungen sind nach wenigen
Sekunden sichtbar. Nur wenn die Shell eine Erweiterung noch gar nicht
kennt – direkt nach deren Installation – sagt das Programm Bescheid.

Unter GNOME kommen die Einträge zusätzlich in eine eigene Gruppe der
Programmübersicht und werden im Startmenü angeheftet.

## Auf der Kommandozeile

Erst ansehen, was wäre:

```
fensterrahmen bericht
```

Dann, falls es passt:

```
fensterrahmen anwenden --wirklich
```

Ohne `--wirklich` passiert nichts. Der Trockenlauf ist die Vorgabe und
zeigt jeden Befehl, der laufen würde.

Stil und Leistenplatz sind unabhängig voneinander:

```
fensterrahmen anwenden --wirklich --stil zentriert --leiste links
```

| Angabe | Werte |
|---|---|
| `--stil` | `rand` (Vorgabe), `zentriert` |
| `--leiste` | `unten` (Vorgabe), `oben`, `links`, `rechts` |

Was man weglässt, bleibt wie es war. Wer nur die Leiste verschiebt,
behält seinen Stil – und umgekehrt.

Zurück geht es mit:

```
fensterrahmen zurueck
```

Gesichert wird vor dem **ersten** Lauf, und nur dann. Spätere Läufe
lassen die Sicherung in Ruhe, sonst wäre der „Vorher"-Stand nach dem
zweiten Umstellen selbst schon umgestellt.

Gibt es keine Sicherung, stellt `zurueck` die Werkseinstellung her,
statt sich zu weigern. Wer vor einer Oberfläche sitzt, mit der er nicht
zurechtkommt, ist mit „Keine Sicherung gefunden" nicht geholfen.

Warum jedes Merkmal drin ist, erklärt:

```
fensterrahmen erklaeren
```

## Die neun Merkmale

| | wie |
|---|---|
| Taskleiste am unteren Rand | **eigene Erweiterung** |
| Startmenü mit Programmliste | **eigene Erweiterung** |
| Fensterknöpfe rechts | Einstellung |
| Alt+Tab einzelne Fenster | Einstellung |
| Fenster rasten in Ecken ein | **eigene Erweiterung** |
| Doppelklick im Dateimanager | Einstellung |
| Liste mit Spalten | Einstellung |
| Symbole auf dem Schreibtisch | **eigene Erweiterung** |
| Gewohnte Tastenkürzel | Einstellung |

**Warum nur GNOME?** Es gab bis zum 24.11.2026 ein zweites Backend für
KDE Plasma. Plasma bringt sechs dieser neun Dinge ab Werk mit – und von
den drei übrigen kamen zwei gar nicht an, weil sie an laufenden
Diensten vorbei in Dateien geschrieben wurden. Ein halbes Backend ist
schlechter als keines. Wer FENSTERRahmen auf Plasma startet, bekommt
jetzt einen Satz, der das erklärt.

Unter GNOME kommt dazu: ein Hintergrundbild passend zum Stil, ein
eigenes Startsymbol und eine fast durchsichtige Leiste.

## Die eigene Erweiterung

Leiste und Startmenü kommen aus diesem Repository, unter
`erweiterung/`. Installiert werden sie mit:

```
erweiterung/installieren.sh
```

Das Skript kopiert nicht nur – es übersetzt auch das
Einstellungsschema. Das ist keine Kür: Sobald eine Erweiterung ein
`settings-schema` nennt, lädt sie **nur noch** mit übersetztem
Schema. Nicht „ohne Einstellungen", sondern gar nicht. Deshalb prüft
das Skript hinterher nach, ob die Shell das Schema wirklich findet.

Was die Erweiterung mitbringt:

- Leiste an allen vier Rändern, klassisch oder zentriert
- angeheftete Programme und offene Fenster, ein Symbol je Programm
- Startmenü mit Kategorien, Suche und Programmliste
- Uhr und Systemsymbole, aus GNOMEs oberer Leiste **umgehängt**
- Arbeitsflächen, abschaltbar, als Zahlen oder als Grundriss
- Symbole auf dem Schreibtisch: persönlicher Ordner, Papierkorb und
  alles aus `~/Schreibtisch`, spaltenweise wie unter Windows
- Fenster rasten in den Ecken ein – die Hälften macht GNOME selbst
- Symbolgröße für Leiste, Schreibtisch und Dateimanager an einer
  Stelle – Menüknopf und Arbeitsflächen wachsen mit
- Symbolsatz wählen, aus dem, was installiert ist
- die Super-Taste öffnet das Startmenü statt GNOMEs Übersicht
- Rechtsklick auf die Leiste: alle Einstellungen
- Rechtsklick auf ein Symbol: GNOMEs eigenes App-Menü

**Umgehängt, nicht nachgebaut** – das ist der Grundsatz dahinter. Eine
eigene Uhr wäre schnell geschrieben; ein eigener Kalender, eine eigene
Lautstärkeregelung, ein eigenes Netzwerkmenü und ein eigener
Abmeldedialog nicht. Alles das hängt an GNOMEs `dateMenu` und
`quickSettings`, und es funktioniert weiter, wenn man sie an einen
anderen Ort stellt. Dasselbe beim App-Menü: GNOMEs `AppMenu` kann
mehr als ein Nachbau, und es ist überall im System gleich.

## Keine fremde Erweiterung

Alle neun Merkmale kommen ohne eine einzige fremde
Shell-Erweiterung aus. Es waren vier, und sie sind der Reihe nach
entfallen:

| war | seit | ist jetzt |
|---|---|---|
| dash-to-panel | 20.11.2026 | `leiste.js` |
| ArcMenu | 20.11.2026 | `startmenue.js` |
| tiling-assistant | 24.11.2026 | `ecken.js` |
| Desktop Icons NG | 25.11.2026 | `schreibtisch.js` |

Der Grund ist Stephans Satz vom 24.11.2026: „Ich will so wenig wie
nötig Fremdprodukte drin haben!" Dahinter steht kein Stolz, sondern
eine Rechnung – von tiling-assistants 671 Zeilen brauchte
FENSTERRahmen genau **einen Gedanken**, von Desktop Icons NGs 1.337
Zeilen einen **Bruchteil**. Wer eine fremde Erweiterung mitschleppt,
erbt aber deren ganze Pflege: ihre Einstellungen, ihre Fehler und
ihren Ausfall an dem Tag, an dem GNOME eine Schnittstelle ändert.

Empfohlen bleiben zwei Pakete – beides keine Erweiterungen. Das
erste, weil GNOME 48 die Kategorie-Symbole aus Adwaita entfernt
hat:

```
sudo apt install adwaita-icon-theme-legacy
```

Für die Ordnerfarben im Kontextmenü des Dateimanagers:

```
sudo apt install python3-nautilus
```

FENSTERRahmen enthält keine Zeile fremden Codes. Es installiert
nichts und stellt nur ein, was vorhanden ist – was fehlt, steht als
Hinweis im Bericht, mit dem Befehl zum Nachinstallieren.

**Liegt die eigene Erweiterung vor, gewinnt sie.** Alle vier aus der
Tabelle werden dann ausgeschaltet, nicht übergangen: Wer
FENSTERRahmen schon einmal mit ihnen benutzt hat, hätte sonst zwei
Leisten übereinander – oder zwei Sätze Schreibtischsymbole, einer
davon von einer Erweiterung gezeichnet, die unseren nicht kennt.

## Wie es aufgebaut ist

Ein **Merkmalskatalog** beschreibt, *was* eine vertraute Oberfläche
ausmacht – ohne ein Wort darüber, wie man es einstellt. Ein **Backend**
beantwortet jedes Merkmal für seinen Desktop, auch mit „geht hier
nicht". Es gab bis zum 24.11.2026 ein zweites für KDE Plasma; die
Trennung bleibt trotzdem sinnvoll, denn sie ist der Grund, warum die
Tests ohne Desktop laufen.

Das Backend führt dabei **nichts aus**. Es gibt zurück, welche Befehle
nötig wären. Das hat drei Folgen:

- Der Trockenlauf ist nicht nachgebaut, sondern derselbe Code wie der
  Ernstfall, nur ohne den letzten Schritt.
- Die Tests laufen ohne GNOME – auch auf GitHubs Läufer,
  der keinen Desktop hat.
- Der Benutzer kann vorher lesen, was passieren wird.

## Ein wiederkehrender Fehlertyp

Fast alles, was bei der Entwicklung schiefging, hatte dieselbe Form:
**eine Einstellung, die gesetzt ist und nicht wirkt.** Keine davon
erzeugte eine Fehlermeldung – das Programm meldete jedes Mal Vollzug.

- ArcMenus Layoutnamen heißen je nach Fassung `Mint` oder `mint`; ein
  unbekannter Wert fällt still auf `Default` zurück.
- Debians ArcMenu-Paket legt sein Schema in den falschen Ordner, ein
  nacktes `gsettings set` findet es nicht.
- Eine installierte Erweiterung ist nicht eingeschaltet.
- `disable-user-extensions` legt alle Erweiterungen still, egal was
  sonst eingestellt ist.
- dash-to-panel speichert pro Bildschirm unter der Monitorkennung; ein
  Wert unter `"0"` wird beim nächsten Speichern verworfen.
- **Clutter wertet `x_align` nur aus, wenn `x_expand` gesetzt ist.**
  Sonst landet der Inhalt mittig – Programme und Uhr lagen deshalb
  übereinander.
- **In einem `FixedLayout` bekommt ein Kind die Größe, die es sich
  wünscht.** Ein leeres `St.Widget` wünscht sich nichts; `width` im
  Konstruktor blieb wirkungslos, die Rechtecke waren ein Pixel groß.
- **Handler, die mit `connect` angemeldet werden, laufen nach dem
  eingebauten.** Das Menü war schon offen, bevor unser `EVENT_STOP`
  gelesen wurde.
- **`skip_taskbar` ist ein X11-Hinweis.** Unter Wayland tut er
  nichts – das Fenster der Schreibtischsymbole stand als Knopf in der
  Leiste.
- `should_show()` gehört `Gio.AppInfo`, nicht `Shell.App`. Die Suche
  warf bei jedem Tastendruck eine Ausnahme und sah aus, als fände sie
  nichts.
- Gezeichnete Rechtecke ohne Stylesheet-Eintrag sind unsichtbar. Der
  Code war richtig, es fehlte eine Farbe.
- **`?.` und `?? []` melden nichts.** `_auffrischen()` las die
  Favoriten aus einem Objekt, das erst danach angelegt wurde –
  Ergebnis: eine leere Liste und eine Leiste ohne angeheftete
  Programme, nach jeder Anmeldung.
- **GObject wirft beim Lösen einer fremden Signalkennung keine
  Ausnahme**, sondern meldet eine Warnung. Ein `catch`-Zweig, der
  darauf baute, war toter Code – die Verbindungen blieben offen.
- **Eine Klassenregel gewinnt gegen die Größe, die ein Kind sich
  wünscht.** Die Flächenvorschau wuchs nur innen, der Knopf blieb,
  wie er war.
- **Ein Symbolsatz, in den hineingeschrieben wird, wächst.** Nach
  einem Wechsel lagen 5503 Dateien in 18 MB herum, benutzt wurden
  14. Jetzt wird daneben gebaut und getauscht.
- **Ein Knopf ohne die Methode dahinter sieht gesund aus.** `_rufe`
  fehlte wochenlang; die zwei Knöpfe greifen erst beim Klick darauf
  zu.

Deshalb stehen im Quelltext ausführliche Begründungen. Nicht weil der
Code kompliziert wäre, sondern weil der Grund für diese Zeilen
unsichtbar wird, sobald man ihn einmal vergisst.

**Und einer über das Prüfen selbst:** `gnome-extensions
disable/enable` lädt die JavaScript-Module nicht neu – die Shell
behält sie im Speicher. Wer so prüft, prüft den alten Stand. Nur eine
neue Anmeldung zeigt, was wirklich läuft.

## Testumgebung

Unter `vm/` liegen die Rezepte für zwei virtuelle Maschinen:

```
vm/vm-anlegen.sh debian      # Debian 13 mit GNOME 48
vm/vm-anlegen.sh arch-gnome  # Arch Linux mit aktuellem GNOME
```

**Warum zweimal GNOME:** Debian 13 liefert GNOME 48 und wird es bis
zum nächsten Stable liefern. Arch hat die aktuelle Fassung. Was dort
bricht, bricht in zwei Jahren auch auf Debian – nur findet man es
heute noch, solange man den Code im Kopf hat.

Alle installieren unbeaufsichtigt. Es sind Wegwerf-Maschinen mit
offenem Passwort – nichts davon gehört auf einen echten Rechner.

`vm/in-vm.sh` führt Befehle darin aus, `vm/datei-in-vm.sh` kopiert
Dateien hinein – beides über den qemu-guest-agent, ohne SSH.

## Stand

Geprüft auf echten Systemen: GNOME 48 unter Debian 13 und GNOME 51
unter Arch – beide scharf durchlaufen, nicht nur im Trockenlauf.
198 Tests, die ohne Desktop auskommen.

Die eigene Erweiterung trägt **GNOME 48 bis 51** – auf beiden Enden
nachgesehen: Debian 13 mit 48.7 und Arch mit 51.1.

Die eigene Erweiterung ist in der Debian-VM erprobt – Leiste,
Startmenü, Suche, beide Menüs der rechten Maustaste, Symbolgrößen,
Symbolsatzwechsel samt Ordnerfarbe, die Flächenvorschau und der Weg
zurück zu GNOME.

Offene Punkte stehen in der [TODO.md](TODO.md).

## Mitmachen

Dies ist ein privates Projekt. Fehlerberichte sind willkommen.

## Lizenz

MIT – siehe [LICENSE](LICENSE).
