[Deutsch](TODO.md) | [Zurück zur README](README.md)

# Offene Punkte

## Belegen, nicht raten

Drei Stellen, an denen ich bewusst nichts gesetzt habe, weil ich den
Weg nicht belegen konnte. Ein geratener Konfigurationsschlüssel, der
still nichts tut, ist schlimmer als eine offene Lücke – er sieht aus
wie Erledigtes.

- **Kickoff: „Alle Anwendungen" statt Favoriten beim Öffnen.**
  Plasma 6 packt Kickoffs Vorgaben in eine Binärdatei; im Dateisystem
  liegt keine `main.xml` mit den Schlüsselnamen. Zu klären: Welcher
  Schlüssel in `plasma-org.kde.plasma.desktop-appletsrc` unter
  `[Containments][N][Applets][M][Configuration][General]` das steuert.
  Steht in `plasma.py` als `SCHON_SO` mit Hinweis.

- ~~**Strg+Alt+Entf auf die Systemüberwachung (GNOME).**~~ –
  **entschieden am 20.11.2026: bleibt bei GNOMEs Abmeldedialog.**

  Stephan: „STRG+ALT+Entf lassen wir wie es ist, ABMELDEN."

  Und das ist die stimmigere Wahl, nicht nur die bequemere: Unter
  Windows führt die Folge nicht direkt zum Task-Manager, sondern
  auf einen Zwischenschirm mit *Sperren, Benutzer wechseln,
  Abmelden, Task-Manager*. GNOMEs Abmeldedialog ist diesem
  Zwischenschirm näher als ein aufspringender Systemmonitor.

  Im Code war nichts zu tun – die Folge war nie belegt. Der
  Systemmonitor liegt auf `<Primary><Shift>Escape`, was Windows
  ebenfalls kennt.

- ~~**Super+D (Schreibtisch zeigen) unter GNOME.**~~ – fertig,
  20.11.2026. Es wirkt ohne zusätzliche Erweiterung.

  **Meine eigene Prüfung sagte „nein" und lag falsch.** Ich speise
  Tasten über QEMU in die VM ein; das ist zu langsam, und GNOME
  öffnet die Übersicht, sobald Super *allein* losgelassen wird. Es
  sah also aus, als griffe die Einstellung nicht. Stephan hat es am
  Gerät gedrückt – der Schreibtisch kommt.

  Eine Prüfmethode, die langsamer ist als die geprüften Ereignisse,
  misst sich selbst. Das gilt für jedes Tastenkürzel in dieser VM:
  **nur am Gerät prüfen, nicht per `send-key`.**

## ~~Gegenprobe auf GNOME 48~~ – erledigt, 20.11.2026

Acht Stellen von `vertical` auf `orientation` umgestellt, damit
die Erweiterung unter GNOME 51 lädt. **Auf beiden Fassungen
geprüft:**

| | GNOME | Ergebnis |
|---|---|---|
| Debian 13 | 48.7 | ACTIVE, Leiste steht, keine Fehler |
| Arch | 51.1 | ACTIVE, Leiste steht, keine Fehler |

**Eine Edition trägt 48 bis 51.** Zwei getrennte Editionen wären
dauerhaft teurer und brächten nichts: Es gab genau einen
Unterschied, und er ließ sich überbrücken. Erst wenn eine Änderung
kommt, die sich *nicht* überbrücken lässt, wird geteilt – und dann
aus einem belegten Grund.

## Am Zielsystem gegenprüfen

Das GNOME-Backend ist blind geschrieben – geprüft wurden die
gsettings-Schlüssel gegen die Schemata, aber kein einziger Lauf auf
einem echten GNOME. Sobald die Debian-13-VM steht:

- [x] `fensterrahmen bericht` auf GNOME 48 – 23.11.2026
- [x] `fensterrahmen anwenden --wirklich`, danach ab- und anmelden –
      23.11.2026, 31 von 31 erledigt, Erweiterung nach dem Neustart aktiv
- [x] ~~Prüfen, ob ArcMenu wirklich auf `Mint` steht~~ – gegenstandslos,
      das Startmenü kommt seit 0.3.0 aus der eigenen Erweiterung
- [x] Prüfen, ob Alt+Tab tatsächlich einzelne Fenster schaltet –
      `switch-windows ['<Alt>Tab']`, `switch-applications ['<Super>Tab']`
- [x] `fensterrahmen zurueck` – kommt der Ausgangszustand zurück? Ja;
      dabei zwei Fehler gefunden, siehe Änderungsprotokoll

Das Plasma-Backend ist auf Plasma 6.7.5 (Manjaro) im Trockenlauf
geprüft, aber noch nicht scharf gelaufen.

- [x] `fensterrahmen anwenden --wirklich` auf der Arch-VM – 23.11.2026
      auf FW-Arch-GNOME (Shell 51.1): 17 von 17, Neustart, `zurueck`
      geprüft. **Das betrifft GNOME, nicht Plasma.**
- [x] Dasselbe auf FW-Arch-KDE – 23.11.2026, Plasma 6.8.3 unter
      Wayland: `bericht` 6 schon so / 3 umzustellen / 0 fehlendes Paket,
      `anwenden --wirklich` 4 von 4, alle vier Werte in den Dateien
      nachgewiesen (`SingleClick=false`, `ViewMode=2`,
      `ShowFullPath=true`, `Meta+E → Dolphin`)
- [x] Zurückholen aus der Dateikopie prüfen – 4 Dateien zurückgespielt,
      0 entfernt; `Meta+E` ist wieder weg, `dolphinrc` wieder 3 Zeilen

### Plasma meldet „umzustellen", auch wenn es schon so ist

Gefunden am 23.11.2026, unmittelbar nach dem ersten scharfen Lauf.

`dateimanager_liste()`, `doppelklick()` und die Tastenkürzel in
`plasma.py` liefern **unbedingt** `Stand.UMSETZBAR` – sie lesen den
jetzigen Wert gar nicht. Das GNOME-Backend tut es (über gsettings) und
meldet dann `✓`.

Die Folge: Nach `anwenden` sagt `bericht` weiterhin „3 umzustellen",
obwohl `ViewMode=2` und `ShowFullPath=true` in `dolphinrc` stehen. Und
`anwenden` meldet jedes Mal „4 von 4 erledigt", auch wenn es nichts
geändert hat.

Kaputt ist nichts – das Schreiben ist unschädlich, wenn der Wert schon
stimmt. Aber der Benutzer bekommt nie zu sehen, dass sein System
bereits so ist, wie er es haben will. Und wer prüfen will, ob ein Lauf
etwas bewirkt hat, kann sich auf die Zahl nicht stützen.

- [ ] `kreadconfig6` zum Lesen benutzen und `SCHON_SO` melden, wenn der
      Wert bereits stimmt – wie es das GNOME-Backend hält

### Noch offen für KDE

- [ ] Eine Debian-VM mit Plasma – es gibt bisher nur `FW-Arch-KDE`.
      Alles oben ist auf Arch belegt, auf Debian noch gar nicht.
- [x] Nach `anwenden` ab- und anmelden und am Bildschirm nachsehen –
      23.11.2026. Alle vier Werte haben den Neustart überlebt, Plasma
      kommt sauber hoch. **Dabei ein Befund, siehe unten.**

### Das Plasma-Backend schreibt an laufenden Diensten vorbei

**Das ist der Kern, die beiden Punkte darunter sind nur die Symptome.**
Gefunden am 23.11.2026, als Stephan in der Arch-KDE-VM saß und sagte:
»nix geht«.

Das Backend schreibt Konfigurationsdateien, als wäre niemand zu Hause.
Bei zwei von vier Merkmalen stimmt das nicht:

| Merkmal | Datei stimmt | wirkt |
|---|---|---|
| Doppelklick | `SingleClick=false` | ja |
| Voller Pfad | `ShowFullPath=true` | ja |
| Dolphin-Detailansicht | `ViewMode=2` | **nein** |
| Super+E | `Meta+E,none,Dolphin` | **nein** |

Beim Kürzel ist die Ursache belegt: **`kglobalaccel` läuft gar nicht.**
Plasma startet den Dienst erst bei Bedarf über D-Bus; er hält die
Kürzel im Speicher und schreibt die Datei selbst. Wer die Datei
beschreibt, redet mit niemandem.

Trotzdem meldet `anwenden` »4 von 4 erledigt«.

- [ ] Kürzel über die D-Bus-Schnittstelle von `kglobalaccel` setzen,
      nicht über die Datei
- [ ] Den Zustand lesen statt annehmen – `SCHON_SO` melden, wenn es
      schon so ist (siehe Abschnitt darüber)
- [ ] Nur melden, was wirklich angekommen ist

### Auf KDE sieht man fast nichts – und das Programm sagt es nicht

Von neun Merkmalen bringt Plasma **sechs ab Werk** mit. FENSTERRahmen
ändert dort nur vier Kleinigkeiten. Wer »FW: Klassisch« anklickt und
die Verwandlung erwartet, die GNOME erfährt, sieht **nichts
geschehen** – nicht weil es kaputt ist, sondern weil Plasma schon so
aussieht.

Das steht in dieser Datei, aber nirgends im Programm. Der Benutzer
sitzt vor dem Bildschirm, nicht vor der Datei.

- [ ] Vor dem Anwenden sagen, wie wenig sich auf Plasma ändert – und
      warum das eine gute Nachricht ist

### Die Detailansicht in Dolphin kommt nicht an

Gefunden am 23.11.2026 am Bildschirm, Plasma 6.8.3 / Dolphin aus
Arch-aktuell.

`anwenden` schreibt `ViewMode=2` nach `~/.config/dolphinrc`, meldet
„erledigt" – und Dolphin öffnet trotzdem in der **Symbolansicht**. Die
anderen drei Merkmale greifen: `ShowFullPath=true` zeigt den vollen
Pfad in der Adressleiste, `SingleClick=false` und `Meta+E → Dolphin`
stimmen.

Zwei Vermutungen geprüft, beide falsch:

1. `GlobalViewProps=true` in `dolphinrc` setzen – keine Wirkung.
2. `~/.local/share/dolphin/view_properties/global/.directory` mit
   `[Settings] ViewMode=2` schreiben – Dolphin **entfernt die Datei**
   beim Start.

Wo die heutige Dolphin-Fassung die Vorgabe-Ansicht führt, ist damit
offen. Vermutlich hat sich der Ort geändert; der Schlüssel in
`dolphinrc` stammt aus einer älteren Fassung.

**Das betrifft nur die Anzeige, nichts geht kaputt** – aber das
Programm meldet „erledigt" für etwas, das nicht geschieht, und das
ist schlimmer als eine ehrliche Lücke.

- [ ] Herausfinden, wo Dolphin 25.x die Vorgabe-Ansicht speichert, und
      dorthin schreiben – oder das Merkmal als `BRAUCHT_PAKET`-artigen
      Hinweis führen, solange es nicht geht
- [ ] Gegenprobe auf Debian: dort ist Dolphin älter, möglicherweise
      greift `dolphinrc` noch

## Eigener Unterbau statt fremder Erweiterungen

Entschieden am 19.11.2026: FENSTERRahmen soll ohne Erweiterungen
Dritter auskommen und sauber auf Debian/GNOME und Arch/KDE laufen.

**Für Plasma ist das Ziel bereits erreicht** – dort kommen sechs der
neun Merkmale ab Werk, ohne eine einzige Erweiterung. Die Arbeit
betrifft nur GNOME.

Vier Erweiterungen wären zu ersetzen. Der vorhandene Umfang sagt
wenig darüber, was wir davon brauchen:

| Erweiterung | vorhanden | davon gebraucht |
|---|---|---|
| dash-to-panel | 16.024 Zeilen | Leiste, Fensterliste, Symbole |
| ArcMenu | 10.105 Zeilen | ein Menü mit Kategorien |
| ding | 1.337 Zeilen | Papierkorb, persönlicher Ordner |
| tiling-assistant | 671 Zeilen | nur Ecken-Snap |

Schätzung für einen eigenen Ersatz: 3.500 bis 4.000 Zeilen GJS.
Nicht 28.000 – der Löwenanteil der Originale sind Einstellungsdialoge
(allein 3.784 Zeilen bei dash-to-panel) und Funktionen, die
FENSTERRahmen nie angeboten hat.

### Stand

- [x] **Fensterleiste** – Prototyp unter `erweiterung/`, **in der
      Debian-VM erprobt (19.11.2026)**: Leiste am unteren Rand,
      offene Fenster mit Symbol und Titel, Klick holt nach vorn oder
      minimiert, das vordere Fenster ist hervorgehoben.
      Dreimal aus- und eingeschaltet: genau eine Leiste, keine Reste,
      keine Fehler im Journal.

- [x] **Uhr und Systemsymbole** in der Leiste (19.11.2026, in der VM
      erprobt): GNOMEs `dateMenu` und `quickSettings` werden
      umgehängt, nicht nachgebaut – Kalender, Lautstärke, Netzwerk
      und Abmelden funktionieren weiter. Die obere Leiste wird
      ausgeblendet und beim Abschalten vollständig wiederhergestellt,
      inklusive Reihenfolge.

- [x] **Angeheftete Programme** (19.11.2026, in der VM erprobt): ein
      Symbol je Programm statt je Fenster, an fester Stelle, ob es
      läuft oder nicht. Laufende bekommen Beschriftung und einen
      Laufstrich; drei Programme wurden per Klick aus der Leiste
      gestartet. Die Liste kommt aus GNOMEs eigenem `favorite-apps`.

- [x] **Startmenü** (19.11.2026, in der VM erprobt): Knopf mit
      eigenem Symbol ganz links, Menü in der Ecke statt
      bildschirmfüllender Übersicht. Links Kategorien aus den
      .desktop-Dateien, rechts die Programme. FENSTERRahmen steht
      als erste Gruppe darin.

- [x] **Suchfeld im Menü** (19.11.2026) – mit
      `Gio.DesktopAppInfo.search()`, also GNOMEs eigener Suche samt
      Schlüsselwörtern. **Am Gerät noch ungeprüft:** synthetische
      Mausklicks erreichen den Startknopf nicht mehr, auch nicht mit
      der Fassung, in der das Menü nachweislich aufging. Von Hand
      nachsehen.

      Noch offen am Menü:
      - Tastenkürzel (Super) zum Öffnen
      - angeheftete Programme als Raster oben

      Noch offen an der Leiste selbst:
      - Rechtsklick-Menü je Fenster (schließen, maximieren)
      - Leistenplatz oben/links/rechts
      - Mehrschirm-Betrieb
- [ ] Leistenplatz oben/links/rechts, Einstellungen aus gsettings
- [ ] Schreibtischsymbole (Papierkorb, persönlicher Ordner)
- [ ] Ecken-Snap – GNOME kann die Hälften selbst, nur die Viertel
      fehlen

### Die Zielgestalt der Leiste

Festgelegt von Stephan am 19.11.2026. Der Kern ist die **Aufteilung**,
nicht die Liste der Knöpfe:

> Über das Menü immer nur von GNOME auf „Win" und zurück umschalten.
> Alle anderen Einstellungen unter „Win" dann mit einem Rechtsklick
> auf die Leiste.

Das trennt zwei Dinge, die bisher vermischt waren: Der **Umstieg** ist
eine Entscheidung, die man einmal trifft – die gehört ins Menü. Das
**Einrichten** der vertrauten Oberfläche ist Feinarbeit an etwas, das
man vor sich sieht – das gehört an die Stelle, auf die man zeigt.

Was per Rechtsklick auf die Leiste einstellbar sein soll:

1. ~~Leiste klassisch oder modern~~ – fertig, 19.11.2026
2. ~~Leistenplatz unten, links, oben, rechts~~ – fertig, 19.11.2026
3. Durchsichtigkeit per Schieberegler, 100 bis 0 %
4. Farbe der Leiste
5. Das Bild auf dem Menüknopf

### ~~Symbolsätze zur Auswahl~~ – fertig, 20.11.2026

Gewünscht von Stephan am 19.11.2026: „Baue noch die Iconsets als
Optionen ein, aber nur soweit es lizenztechnisch sauber ist."

**Die Lizenzprüfung war durch:** In Debian 13 liegen drei brauchbare
Sätze, alle in `main`, also DFSG-frei – `papirus-icon-theme`,
`numix-icon-theme`, `faenza-icon-theme`. Sätze, die Windows-Symbole
nachzeichnen oder aus Windows entnehmen, kamen nicht in Frage; sie
stehen auch in keiner Debian-Quelle.

Gebaut ist: eine Auswahl im Einstellungsfenster mit den
*installierten* Sätzen, dazu `fensterrahmen symbolsatz` mit einem
Hinweis auf die verfügbaren samt Installationsbefehl **für die
vorhandene Distribution**. Installiert wird nichts.

**Der Konflikt mit der Ordnerfarbe ist gelöst** – und zwar anders als
hier geplant. Der Plan war, den Satz vom *gewählten* Satz erben zu
lassen. Das war die halbe Antwort: Dann hätte Papirus unsere
Adwaita-Ordner getragen, zwei Bildsprachen in einem Satz.

Es brauchte drei Teile:

1. **Geerbt wird vom gewählten Satz** (`Inherits=Papirus,hicolor`).
2. **Die Ordner kommen aus dem gewählten Satz**, nicht aus Adwaita.
   Dafür musste der Leitton *gelernt* werden statt eingetragen:
   gelesen aus `folder.svg`, von dessen Farben die gesättigtste.
   Adwaita `#62a0ea`, Papirus `#5294e2`, Breeze `#3daee9` – als
   Konstantenliste wäre das bei jedem neuen Satz nachzutragen, und
   bis dahin färbte FENSTERRahmen nichts und sagte nicht, warum.
3. **Der Satz merkt sich Grundsatz und Farbe** in seiner eigenen
   `index.theme` (`X-FENSTERRahmen-Grundsatz`, `-Farbe`). Sonst wäre
   beides vergessen, sobald der Satz eingeschaltet ist: `icon-theme`
   zeigt dann auf ihn selbst.

Damit zieht die Ordnerfarbe beim Satzwechsel mit um, statt zu
verschwinden. Ein Hinweis hätte dem Benutzer die Arbeit überlassen,
die das Programm selbst tun kann.

Erprobt in der Debian-13-VM: Adwaita orange gefärbt, dann auf Papirus
gewechselt – 5489 Ordnersymbole in derselben Farbe, `folder-red.svg`
bleibt rot (sie wird nicht kopiert und fällt auf Papirus durch), Weiß
und Grau unangetastet.

**Zwei Entscheidungen dabei, die nicht offensichtlich sind:**

- **Symbolische Symbole werden nicht gefärbt.** Sie folgen der
  Schriftfarbe; sie einzufärben hieße, diese Anpassung festzunageln –
  in einem der beiden Stile wäre der Ordner dann schlecht zu sehen.
- **Verweise bleiben Verweise.** Papirus legt jede Ordnerfarbe als
  Symlink auf dieselbe Datei ab. Ausgeschrieben wären das 1098-mal
  derselbe Inhalt. So sind es 5,9 MB statt mehr.

### Wieder offen: Fenster in der Vorschau verschieben

**Der technische Teil der Begründung unten ist hinfällig.** Am
20.11.2026 stellte sich heraus: Im Heimatverzeichnis lag eine
Kopie der Erweiterung von 09:07, und GNOME bevorzugt die vor der
systemweiten. Alles, was danach nach `/usr/share` ging, hat die
Shell nie geladen – auch die Messpunkte nicht. Dass „kein
einziger ankam", war kein Befund über den Code, sondern über die
Installation.

Ob Drag & Drop funktioniert hätte, ist damit **ungeklärt**, nicht
widerlegt.

**Der zweite Grund steht trotzdem** – und er allein genügt: Drei
Fenster in einer 51 × 30 Pixel großen Kachel ergeben drei Griffe,
die einander überdecken. Daran ändert keine Fehlersuche etwas.
Wenn das Verschieben einmal kommen soll, dann über ein größeres
Ziel – etwa das Programmsymbol in der Leiste.

### Verworfen: Fenster in der Vorschau verschieben

Gewünscht von Stephan am 20.11.2026: „Könnte man auch wie unter
KDE in den zwei Anzeigen die rechteckigen Flächen zur nächsten
Arbeitsfläche verschieben?"

Gebaut und wieder ausgebaut. Zwei Gründe, und der zweite wiegt
schwerer als der erste.

**Technisch nicht zum Laufen gebracht.** Umgesetzt über GNOMEs
eigenen Unterbau (`dnd.js`), zweimal umgebaut – zuletzt mit
`St.Widget` + `Clutter.ClickAction` statt `St.Button`, weil
GNOMEs Übersicht es genau so macht und `St.Button` den Zeiger beim
Druck selbst greift. Danach Messpunkte eingebaut: Es kam **kein
einziger** an, nicht einmal der auf der Kachel selbst. Der
Mausdruck erreichte unsere Behandlung also überhaupt nicht. Warum,
ist offen – vier Anläufe, jeder mit einer neuen Anmeldung, haben
es nicht geklärt.

**Und selbst wenn:** Stephans Frage hat es entschieden – „Was ist,
wenn 3 Fenster offen sind?"

```
Kachel bei Symbolgröße 32:   51 x 30 px
ein Fensterrechteck:          6 x 10 px  (gemessen)
als Griff brauchbar:         14 x 14 px
```

Die Rechtecke stehen dort, wo die Fenster auf dem Schirm stehen –
also meist **übereinander**. Drei Fenster in einer 51 x 30 großen
Kachel ergeben drei Griffe von je 14 Pixeln, die einander
überdecken. Man träfe nicht das gemeinte Fenster, sondern
irgendeines.

KDE kann das, weil seine Vorschau ein Vielfaches größer ist. In
einer 44 Pixel hohen Leiste ist dafür kein Platz, und die Leiste
höher zu machen verschöbe jedes Fenster darüber.

**Der Ersatz steht schon bereit:** Rechtsklick auf die Titelleiste
eines Fensters → *Auf andere Arbeitsfläche verschieben*. Das ist
GNOMEs eigener Weg, er ist größer zu treffen und er funktioniert.

### Entschieden: Systemordner behalten ihre Farbe

Gefragt von Stephan am 21.11.2026: „Können wir den Papierkorb auch
die Farbe verpassen, die ich für alle anderen Ordner auswähle?
Oder warum haben wir das außen vor gelassen?"

**Außen vor gelassen, weil die Farbe dort etwas sagt.** Wir
erkennen Ordner an ihrer Farbe, nicht am Namen – Adwaitas Ordner
sind blau (`#62a0ea`), der Papierkorb ist grün (`#2ec27e`), der
Netzwerkrechner grau. Das Grün unterscheidet den Papierkorb auf
einen Blick von allen Ordnern; unter Windows ist er ebenfalls
nicht in der Ordnerfarbe.

**Dazu ein technischer Haken**, der die Sache entschieden hat:

```
scalable/places/user-trash.svg        ← leerer Papierkorb
scalable/status/user-trash-full.svg   ← voller, ANDERER Ordner
```

Unsere Suche durchkämmt nur `places`. Ein einfaches Mitdrehen der
Grünfamilie hätte den leeren Papierkorb eingefärbt und den vollen
grün gelassen – er hätte beim Füllen die Farbe gewechselt. Das
wäre schlechter als beide reinen Varianten.

Stephans Entscheidung: „Dann lassen wir die Systemordner so, wie
sie vom Icon-Set angeboten werden."

### Dazugekommen am 19.11.2026

- **Die rechte Maustaste auf dem Menüknopf frei wählen.** Heute tut
  sie dasselbe wie die linke, also nichts Eigenes. Stephans Beispiele:
  Terminal, Software.

  **Erledigt und am Gerät bestätigt** (Stephan, 20.11.2026: „Maus
  Umstellung läuft sauber!"). libinput tauscht die Tasten auf
  Treiberebene, sobald `left-handed` gesetzt ist – die Abfrage über
  `BUTTON_SECONDARY` wandert damit von selbst mit.

  Die ursprüngliche Sorge war berechtigt und hat sich nicht
  bewahrheitet:
  Vermutlich tauscht libinput die Tasten schon auf Treiberebene,
  sobald `org.gnome.desktop.peripherals.mouse left-handed` gesetzt
  ist – dann genügt es, `BUTTON_PRIMARY`/`BUTTON_SECONDARY`
  abzufragen statt der Zahlen 1 und 3. Das ist die Falle an dieser
  Stelle. Erst am Gerät nachsehen, dann bauen.

- ~~**Nur ein Symbol für die Schnelleinstellungen statt drei.**~~ –
  **entschieden am 20.11.2026: bleibt bei dreien.** Stephan: „Das
  mit dem Dreier-Symbol lassen wir."

  Es ist GNOMEs Verhalten, es funktioniert, und es ist überall im
  System gleich. Ein Eingriff hätte nur das Aussehen geändert, nicht
  die Bedienung – und jede Abweichung von GNOMEs eigenem Verhalten
  ist später eine Stelle, die bei einer neuen Fassung nachgezogen
  werden muss.

  Der ursprüngliche Gedanke, zum Nachlesen:
  Gefragt von Stephan: „Die drei Icons unter der Uhrzeit verlinken
  zum selben Menü. Ist das richtig?" – Ja, seit GNOME 43 sind
  Netzwerk, Lautstärke und Ein/Aus *ein* Knopf; die Symbole darin
  sind Anzeigen, keine Schaltflächen.

  Für Umsteiger sieht das nach drei Knöpfen aus, die alle dasselbe
  tun. Ein einzelnes Symbol wäre ehrlicher. Eigene Menüs für
  Lautstärke und Netzwerk zu bauen wäre der große Weg und
  widerspricht dem Grundsatz, GNOMEs Elemente umzuhängen statt
  nachzubauen – ein eigenes Netzwerkmenü mit WLAN-Liste und
  Passwortabfrage ist ein Projekt für sich.

Dazu, ebenfalls von Stephan:

> Unser Menü muss natürlich optisch 1 zu 1 zu GNOME passen. So dass
> man das Gefühl hat, dass es sauber integriert ist.

Umgesetzt für die Zeilen, das Suchfeld und die Auswahlfarbe – sie
tragen jetzt GNOMEs eigene Klassen statt eigener Farbwerte.

**Was dafür noch fehlt:** ein eigenes gsettings-Schema. Bisher hat die
Erweiterung bewusst keines – ohne mitgeliefertes und übersetztes
Schema lädt sie sonst gar nicht. Schieberegler, Farbe und Knopfbild
brauchen aber einen Ort, an dem ihre Werte stehen. Farbe und Bildwahl
gehören außerdem nicht in ein Leistenmenü, sondern in ein
Einstellungsfenster (`prefs.js` mit libadwaita) – das sieht von sich
aus nach GNOME aus und kann einen Farbwähler und einen Dateidialog,
was ein Menü in der Shell beides nicht kann.

### Warum kein Fork

Dash to Panel zu forken wäre lizenzrechtlich erlaubt (GPL-2.0) und
trotzdem der schlechtere Weg: 16.000 Zeilen fremder Code, dessen
Geschichte man nicht kennt, und zweimal im Jahr ein GNOME-Bruch, den
man darin suchen muss. Selbst geschriebene 1.200 Zeilen repariert man
in Stunden statt Wochen.

## Noch nicht gebaut

- **Jedes `anwenden` überschreibt die Sicherung.** Wer zweimal
  hintereinander anwendet, hat als »Vorher«-Stand den bereits
  geänderten Zustand – `zurueck` führt dann nur zum ersten Lauf
  zurück, nicht zum Ausgangszustand. Aufgefallen am 19.11.2026 beim
  Prüfen in der Debian-VM.
  Lösung: Nicht überschreiben, solange eine Sicherung existiert, die
  noch nicht zurückgeholt wurde – oder Sicherungen mit Zeitstempel
  ablegen und `zurueck` auf die älteste zeigen lassen. Ersteres ist
  einfacher zu erklären.

- **Mehrere Bildschirme.** Dash-to-Panel wird nur für den
  Hauptbildschirm (`"0"`) eingestellt. Ein zweiter Monitor behält die
  Standardanordnung. Bewusst so, statt für eine Kosmetik die
  Monitorerkennung nachzubauen – aber es gehört dokumentiert.

## Fallen beim Aufsetzen der Test-VMs

Vier Anläufe, bis Debian lief – alle vier mit demselben Muster: eine
Einstellung, die gesetzt *aussieht* und still verworfen wird. Steht
ausführlich in `vm/vm-anlegen.sh` und `vm/preseed-debian13.cfg`, hier
nur als Merkzettel:

- Die Preseed-Datei **muss** `preseed.cfg` heißen (Debian-Handbuch
  B.2.1). Jeder andere Name wird beim initrd-Preseeding nicht gefunden.
- Auf einer **seriellen Konsole** bietet der Installer nur `C` und
  `English` an. `de_DE.UTF-8` läuft dann ins Leere und die
  Installation hängt ohne Zeitlimit. Deshalb kein `console=ttyS0` in
  den Boot-Parametern, und Sprache über die Einzelwerte
  (`language`/`country`/`locale`) statt der Kurzform.
- `virsh undefine --remove-all-storage` löscht **auch die
  Installations-ISO**, obwohl sie nur lesend eingebunden ist. Hat
  1,3 GB Arch-ISO gekostet.
- `virsh undefine` an einer **laufenden** VM macht sie nur transient –
  sie läuft weiter und verschwindet erst beim Ausschalten.
- Im Arch-Skript: `systemctl is-system-running --wait` ist über
  cloud-init ein **Deadlock**, weil das Skript selbst in
  `cloud-final.service` und damit im Boot läuft.

## Im Auge behalten

- **ArcMenu benennt seine Layouts um.** v65 (Debian 13) schreibt
  `Mint`, `Redmond`, `Eleven` groß; der aktuelle master schreibt
  `mint`, `redmond`, `11` klein. Ein ungültiger Wert wird nicht
  abgewiesen – das Menü fällt still auf `Default` zurück. Deshalb wird
  der Name zur Laufzeit aus dem Schema geholt. Wenn Debian eine neue
  Fassung ausliefert, prüfen, ob die Vorliebenliste `LAYOUT_WUNSCH`
  noch passt.

- **Debians Schema-Tippfehler.** Das Paket
  `gnome-shell-extension-arc-menu` (65-2) legt sein Schema nach
  `/usr/share/glib-2/schemas/` statt `/usr/share/glib-2.0/schemas/`.
  Dadurch landet es nie im systemweiten Zwischenspeicher. Falls das in
  einer späteren Fassung behoben wird, kann die Suche über die
  Erweiterungsordner in `erkennung.py` entfallen.

- **Plasma stellt Vorgaben um.** `SingleClick` steht inzwischen ab Werk
  auf `false`. Der Test `test_plasma_kann_das_meiste_schon` schlägt
  fehl, wenn sich daran etwas ändert. Dann gehört das geprüft, nicht
  die Zahl angepasst.
