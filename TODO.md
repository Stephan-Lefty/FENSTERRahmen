[Deutsch](TODO.md) | [Zurück zur README](README.md)

# Offene Punkte

## ~~Belegen, nicht raten~~ – beide Punkte geklärt

Hier standen drei Stellen, an denen bewusst nichts gesetzt wurde, weil
der Weg nicht zu belegen war. Ein geratener Konfigurationsschlüssel,
der still nichts tut, ist schlimmer als eine offene Lücke – er sieht
aus wie Erledigtes.

Die dritte betraf Kickoff und ist mit dem Plasma-Backend entfallen
(24.11.2026). Die beiden übrigen sind geklärt:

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

## ~~Am Zielsystem gegenprüfen~~ – erledigt, 23.11.2026

Das GNOME-Backend war blind geschrieben: geprüft waren die
gsettings-Schlüssel gegen die Schemata, aber kein einziger Lauf auf
einem echten GNOME. Das ist nachgeholt – **auf beiden Systemen scharf
durchlaufen**, nicht nur im Trockenlauf:

- [x] `fensterrahmen bericht` auf GNOME 48 – 23.11.2026
- [x] `fensterrahmen anwenden --wirklich`, danach ab- und anmelden –
      23.11.2026, 31 von 31 erledigt, Erweiterung nach dem Neustart aktiv
- [x] ~~Prüfen, ob ArcMenu wirklich auf `Mint` steht~~ – gegenstandslos,
      das Startmenü kommt seit 0.3.0 aus der eigenen Erweiterung
- [x] Prüfen, ob Alt+Tab tatsächlich einzelne Fenster schaltet –
      `switch-windows ['<Alt>Tab']`, `switch-applications ['<Super>Tab']`
- [x] `fensterrahmen zurueck` – kommt der Ausgangszustand zurück? Ja;
      dabei zwei Fehler gefunden, siehe Änderungsprotokoll

- [x] `fensterrahmen anwenden --wirklich` auf der Arch-VM – 23.11.2026
      auf FW-Arch-GNOME (Shell 51.1): 17 von 17, Neustart, `zurueck`
      geprüft

### ~~Alles zu KDE Plasma~~ – entfernt am 24.11.2026

Hier standen fünf Abschnitte über das Plasma-Backend: dass es
„umzustellen" meldet, auch wenn es schon so ist; dass Dolphins
Detailansicht nicht ankommt; dass es an laufenden Diensten vorbei in
Dateien schreibt; dass man auf KDE fast nichts sieht; und dass eine
Debian-VM mit Plasma noch fehlt.

**Das Backend ist entfernt.** Stephans Entscheidung vom 24.11.2026:
FENSTERRahmen ist eine GNOME-Sache, für Debian und Arch.

Der Grund steht in den Befunden selbst. Plasma bringt sechs von neun
Merkmalen ab Werk mit; von den drei übrigen kamen zwei gar nicht an.
Ein halbes Backend, das „4 von 4 erledigt" meldet, während die Hälfte
nicht ankommt, ist schlechter als keines.

Wer FENSTERRahmen jetzt auf KDE startet, bekommt einen Satz aus
`BEKANNT_UNPASSEND` – so wie bei Cinnamon, Xfce, MATE, LXQt und
Budgie. Das ist eine ehrliche Antwort statt vier Knöpfen, von denen
zwei nichts tun.

Was einmal da war, steht in der Historie: `git log -- fensterrahmen/plasma.py`.

## Eigener Unterbau statt fremder Erweiterungen

Entschieden am 19.11.2026: FENSTERRahmen soll ohne Erweiterungen
Dritter auskommen – auf Debian/GNOME und Arch/GNOME.

Vier Erweiterungen wären zu ersetzen. Der vorhandene Umfang sagt
wenig darüber, was wir davon brauchen:

| Erweiterung | vorhanden | davon gebraucht |
|---|---|---|
| dash-to-panel | 16.024 Zeilen | Leiste, Fensterliste, Symbole |
| ArcMenu | 10.105 Zeilen | ein Menü mit Kategorien |
| ding | 1.337 Zeilen | Papierkorb, persönlicher Ordner |
| tiling-assistant | 671 Zeilen | nur Ecken-Snap |

**Alle vier sind ersetzt** (25.11.2026). Die Schätzung unten hat
ungefähr gestimmt: `erweiterung/` liegt bei 4.769 Zeilen GJS.
Die Spalte „davon gebraucht" hat sich dabei einmal als zu knapp
erwiesen – bei `ding` stand dort „Papierkorb, persönlicher Ordner",
und das wären zwei Symbole auf einem Schreibtisch mit zwölf
Einträgen gewesen. **Eine Schätzung des Bedarfs ist keine Messung
des Bedarfs**; nachgesehen wurde erst, als es ans Bauen ging.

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
- [x] Leistenplatz oben/links/rechts, Einstellungen aus gsettings –
      erledigt: Schlüssel `leistenplatz` im Schema der Erweiterung
      (`unten`/`oben`/`links`/`rechts`), bei links und rechts stehen
      die Programme untereinander. Auch über
      `fensterrahmen anwenden --leiste` erreichbar.
- [x] **Schreibtischsymbole** – erledigt am 25.11.2026 in
      `schreibtisch.js` samt `schreibtischrechnung.js`. Damit ist die
      **vierte und letzte** fremde Erweiterung ersetzt.

      Der Umfang stand nicht von Anfang an fest. „Papierkorb und
      persönlicher Ordner" steht hier seit dem 19.11.2026 und war zu
      wenig – auf Stephans echtem Schreibtisch liegen **7 Starter und
      5 Ordner**. Eine Fassung mit zwei festen Symbolen hätte diese
      zwölf Einträge verschwinden lassen.

      **In der Arch-VM am Bildschirm belegt** (GNOME 51.1,
      25.11.2026): feste Einträge zuerst, Ordner vor Dateien, „Ärger"
      vor „Urlaubsbilder" (also greift die Umlautsortierung), und die
      `.desktop`-Datei zeigt „Texteditor" statt `texteditor.desktop`.

      **Der Doppelklick war kaputt und ist es seit dem 07.12.2026
      nicht mehr.** `ereignis.get_click_count()` gibt es unter
      GNOME 51 nicht; jeder Doppelklick warf eine Ausnahme ins
      Journal, und auf dem Bildschirm geschah nichts. Gemeldet hat
      es Stephan – kein Test konnte es finden, weil geprüft war,
      dass *gezeichnet* wird. Jetzt wird selbst gezählt, aus Zeit
      und Zeigerposition, mit neun Behauptungen dazu.

      **Am Gerät noch nachzusehen:** ob der Doppelklick auf einen
      Starter das Programm startet und nicht einen Editor mit dem
      Starter-Text darin öffnet. Mit der Maus, nicht mit
      eingespeisten Ereignissen – eine Prüfmethode, die langsamer
      ist als die geprüften Ereignisse, misst sich selbst (siehe
      Super+D weiter oben).

- [x] **Der Schreibtisch hat ein Kontextmenü** – gebaut am
      07.12.2026. Gefunden hatte die Lücke Stephan, auf dem Umweg
      über eine falsche Vermutung: „die kann ich nicht mehr
      löschen". Die Rechte stimmten – es gab schlicht keinen Weg.

      Beim Ersetzen von Desktop Icons NG war es stillschweigend
      verschwunden, weil ich nur geprüft hatte, ob gezeichnet wird.
      **Die Lehre: Eine ersetzte Fremderweiterung ist erst dann
      ersetzt, wenn man ihre Bedienung durchgegangen ist, nicht ihr
      Aussehen.**

      Drin ist: Öffnen/Starten, Umbenennen, In den Papierkorb; am
      Papierkorb „Leeren"; auf der freien Fläche „Neuer Ordner" und
      die drei Wege zu GNOMEs Einstellungen. Der persönliche Ordner
      bekommt **nur** Öffnen.

      **Am 09.12.2026 von Stephan durchgeklickt** – und dabei fiel
      auf, dass vier Dinge gar nicht gingen: der Rechtsklick selbst
      (`St.Button` reicht nur den Druck der rechten Taste weiter),
      das Umbenennen (`St.BoxLayout.vertical` gibt es seit GNOME 49
      nicht mehr), das Schließen des Menüs ohne Auswahl (es fehlte
      der `PopupMenuManager`) und das Einrücken der Symbole bei
      verschobener Leiste (`monitors-changed` statt
      `workareas-changed`). Alle vier behoben, am Bildschirm
      belegt.

      Dazugekommen: „Neue Textdatei" und die Ordnerfarbe als
      Untermenü.

      Noch **nicht** drin: kein Auswahlrahmen, kein F2, keine
      Mehrfachauswahl. Wer das braucht, öffnet den Dateimanager.
      Das Ziehen steht als eigener Punkt weiter unten.

      **Gezeichnet wird in einer privaten Schnittstelle**
      (`Main.layoutManager._backgroundGroup`), und das ist bewusst
      anders entschieden als beim Ecken-Snap. Dort habe ich
      `_tilePreview` nicht angefasst und dafür auf die Vorschau
      verzichtet. Hier gibt es keinen öffentlichen Weg, der dasselbe
      leistet; DINGs Alternative ist ein eigener Prozess mit eigenem
      Fenster, und genau der ist der Grund für zwei Umwege in
      `fenster.js` und `faerbung.js`. **Wenn GNOME diese Gruppe
      umbaut, bleibt der Schreibtisch leer** – dann zuerst hier
      nachsehen.

- [x] ~~**Zwei Bilder fehlen in 4K**~~ – **entschieden am 05.12.2026:
      sie sind weg** (Stephan: „Die beiden kleinen Hintergrundbilder
      können weg!").

      `hintergrund-gnome.png` und `hintergrund-vertraut.png` lagen
      mit **1672 × 941** im Paket, also einem knappen Viertel von
      4K – auf einem 4K-Schirm um das 2,3-fache hochgerechnet und
      sichtbar weich. Hochrechnen half nicht: Fehlende Bildpunkte
      erfindet kein Algorithmus, und neue Vorlagen waren es nicht
      wert.

      **An ihre Stelle tritt kein anderes Bild, sondern keines** –
      und das trifft die Sache besser als der Rückfall vorher:

      | Fall | vorher | jetzt |
      |---|---|---|
      | Stil „original" | eigenes Bild | GNOMEs eigenes (nichts setzen) |
      | Motive nicht installiert | Rückfallbild | stehen lassen, was da ist |
      | `zurueck` ohne Sicherung | eigenes Bild setzen | `gsettings reset` |

      Der Fallstrick dabei hat einen eigenen Test bekommen: Wer das
      `None` nicht abfängt, schreibt **`file://None`** in dconf.
      GNOME nimmt das klaglos an und zeigt die Grundfarbe – ein
      weißer Schreibtisch ohne eine einzige Fehlermeldung.

      Gebraucht werden sie an zwei Stellen: als Rückfall, wenn die
      Paare nicht installiert sind, und als Bild zum Stil
      „original".

- [x] ~~**Die Beschriftung ist auf hellem Hintergrund zu schwach.**~~
      – behoben am 08.12.2026, in der Arch-VM am Bildschirm belegt.

      Gefunden beim Hinsehen, nicht durch einen Test: Im
      Änderungsprotokoll stand „lesbar auf jedem Hintergrundbild,
      hell oder dunkel", und das war auf
      `blaue-wellenlandschaft-light-mode` falsch – dem Bild, das
      FENSTERRahmen selbst voreinstellt.

      Jetzt liegt eine dunkle, halbdurchsichtige Fläche darunter
      (55 %), wie bei Windows und DING. Dazu zwei Kleinigkeiten:
      Höchstbreite statt fester Breite (sonst ein Balken quer durch
      die Zelle statt eines Schildchens) und Umbruch auch mitten im
      Wort – „Urlaubsbilder" wurde sonst zu „Urlaubsbil…", obwohl
      darunter Platz war.

- [ ] **Rechtsklick auf den Startknopf wirkt nicht** – dritter
      Anlauf läuft, mit Mitschrift. Gemeldet von Stephan am
      09.12.2026; die Einstellung steht auf „Programm starten ▸
      Terminal" und tut nichts.

      Zwei Fehlschläge davor, beide Vermutungen:

      1. `vfunc_event` – gibt es unter GNOME 51 an dieser Klasse
         nicht mehr. Ergebnis: 202 Ausnahmen im Journal
         („Class StWidget doesn't implement event"), eine pro
         Mausbewegung über dem Knopf.
      2. `vfunc_button_press_event` – die Ausnahmen verschwanden,
         die Wirkung kam trotzdem nicht. Die Methode wird
         offenbar **gar nicht gerufen**, und ohne Aufruf gibt es
         auch keinen Fehler. Genau deshalb sah es nach „behoben"
         aus.

      Jetzt ein gewöhnliches `connect('button-press-event')` – der
      Weg, der beim Schreibtisch nachweislich ankommt – **mit zwei
      `log()`-Zeilen**. Nach einem einzigen Rechtsklick steht im
      Journal, ob das Ereignis eintrifft:

      ```
      FENSTERRahmen: Startknopf, Taste 3
      FENSTERRahmen: Nebentaste eingestellt auf "programm"
      ```

      **Die beiden `log()`-Zeilen müssen wieder heraus**, sobald
      die Frage beantwortet ist.

      Zu prüfen ist dann auch die alte Begründung im Code: Ein
      `connect` laufe nach dem eingebauten Handler, und
      `PanelMenu.Button` öffne sein Menü dann schon. Das galt für
      GNOME 48; unter 51 ist der eingebaute Weg ein anderer.

- [ ] **Der Bericht soll eine fehlende Software-Verwaltung nennen.**
      Angefangen am 09.12.2026, nicht fertig geworden.

      Anlass: In der Arch-VM gab es **gar keine** – kein
      GNOME-Software, kein PackageKit, kein Flatpak. „Wie
      installiere ich Programme" ist für einen Umsteiger wichtiger
      als ein Symbolsatz, und der Bericht nennt heute schon
      fehlende Pakete samt Befehl.

      Der Vorschlag muss je System verschieden sein, und das ist
      der Grund, warum es kein Einzeiler ist:

      | System | Lage |
      |---|---|
      | Debian | `gnome-software` kann auch .deb über PackageKit |
      | Arch | `gnome-software` kann **nur Flatpak** – es gibt kein pacman-Backend |
      | Manjaro | `pamac` liegt ab Werk bei und kann beides |

      Erkennen lässt sich das Fehlen über `befehl_da()`:
      `gnome-software`, `plasma-discover`, `pamac-manager`.

- [ ] **Symbole auf dem Schreibtisch verschieben** – vertagt am
      09.12.2026 („Setz es auf die TODO, das machen wir ein
      andermal"). Dreimal von Stephan gemeldet: „Ich kann die Icons
      nicht bewegen, die sind fix!"

      Heute errechnet `platz()` jeden Ort aus der Reihenfolge:
      spaltenweise von links oben, Ordner vor Dateien,
      alphabetisch. Das ist der Grund, warum nichts zu schieben
      ist – es gibt gar keine gespeicherte Position.

      **Drei Schritte, in dieser Reihenfolge, und nach jedem wird
      am Gerät nachgesehen:**

      1. **Ziehen.** Der Knopf muss eine Zugbewegung erkennen und
         sich mitbewegen. Clutter kann das, aber es ist eigener
         Code, kein Schalter.

      2. **Behalten.** Jedes verschobene Symbol braucht eine
         eigene Position, die den Neustart übersteht. Der Ablageort
         gehört **neben** den Schreibtisch-Ordner, nicht hinein –
         sonst wandert die Datei beim Kopieren mit und wird beim
         Verschieben zur Karteileiche. Dieselbe Überlegung wie bei
         den eingefärbten Symbolen in `ordnerfarben.py`.

      3. **Zurückholen.** Der unangenehme Teil: Was passiert mit
         einem Symbol, dessen gespeicherte Position nicht mehr auf
         den Bildschirm passt? Leiste verschoben, Auflösung
         gewechselt, zweiter Monitor abgesteckt – dann liegt es
         außerhalb, und eine unsichtbare Datei sieht aus wie eine
         gelöschte. Genau hier hat Desktop Icons NG über Jahre
         nachgebessert.

      Die Rechnung dafür (welche Position gilt, wann wird
      zurückgeholt) gehört nach `schreibtischrechnung.js`, wo sie
      ohne laufende Shell prüfbar ist – wie beim Ecken-Snap.

- [ ] **`Gio.DesktopAppInfo` → `GioUnix.DesktopAppInfo`** – vier
      Stellen (`schreibtisch.js`, dreimal `startmenue.js`). GNOME 51
      warnt beim Zeichnen:

      ```
      Gio.DesktopAppInfo has been moved to a separate
      platform-specific library.
      ```

      Es funktioniert, es warnt nur.

      **Nachgemessen am 07.12.2026:** `GioUnix-2.0.typelib` liegt
      auf **beiden** Prüfsystemen – Arch und Debian Testing. Die
      Umstellung ist damit nicht mehr blockiert.

      **Der Auslöser ist jetzt genau bekannt:** Die Warnung kommt
      nur, wenn eine `.desktop`-Datei auf dem Schreibtisch liegt –
      dann ruft `schreibtisch.js` `new_from_filename()`. Auf einem
      leeren Schreibtisch erscheint sie nie. Genau einmal
      reproduziert, nachdem ein Starter dort abgelegt wurde.

      **Keine Prüfmaschine für GNOME 48 – entschieden am
      08.12.2026.** Beide VMs stehen auf GNOME 51; eine vierte mit
      Debian 13 wäre der Weg gewesen, Stephan: „Das ist nicht
      wichtig."

      Die Folge ist keine Lücke, sondern eine Arbeitsregel: Beim
      Umstieg wird **gefragt statt angenommen**, genau wie bei
      `get_maximized()` in `ecken.js`. Was nicht nachgeprüft werden
      kann, darf nicht vorausgesetzt werden – sonst tauscht man
      eine Warnung gegen einen Absturz auf einem System, das hier
      niemand startet.
- [x] Ecken-Snap – erledigt am 24.11.2026 in `ecken.js`, rund 90
      Zeilen statt der 671 von tiling-assistant. Zieht man ein
      Fenster in eine Ecke, bekommt es ein Viertel. Die Hälften
      macht weiterhin Mutter; sie nachzubauen wären zwei Mechaniken
      für dieselbe Sache.

      **Ohne Vorschau, und das ist eine Lücke.** Mutter zeigt beim
      Ziehen an den Rand einen halbdurchsichtigen Umriss. Für die
      Ecken gibt es den nicht – der Umriss gehört Mutter
      (`Main.wm._tilePreview`), und das ist eine private
      Schnittstelle, die zwischen zwei GNOME-Fassungen verschwinden
      kann. Man sieht also erst beim Loslassen, dass es klappt.

      **Am Gerät geprüft, 24.11.2026** – und erst der vierte Anlauf
      saß. Die Spur aus der VM:

      ```
      zeiger=2,262   → EINGERASTET 0,0 1920x1058
      zeiger=3,665   → kein Treffer (unterhalb des oberen Bands)
      zeiger=0,32    → EINGERASTET 0,0 1920x1058
      ```

      Drei Fehler lagen davor, und jeder sah für den Benutzer gleich
      aus („tut nichts"): ein Absturz auf `get_maximized()`, das es
      unter GNOME 51 nicht mehr gibt; `edge-tiling` stand auf
      `false`, also kamen nicht einmal die Hälften; und die erste
      Regel suchte den Zeiger in einem 48×48-Quadrat, während der
      Benutzer mit dem **Fenster** zielt. Alle drei stehen im
      Änderungsprotokoll.

      **Unten rechts ebenfalls bestätigt** (Stephan, 24.11.2026:
      „bleibt auch unten rechts so!"). Damit sind beide Achsen
      belegt – links/oben über die Spur, rechts/unten am Bildschirm.

      **Und die Gegenprobe sitzt auch** (Stephan, 24.11.2026):
      „Hälfte auf halber Höhe losgelassen, bleibt Hälfte." Das ist
      der Fall, der schiefginge, wenn die Regel zu gierig wäre –
      dann könnte man eine Hälfte nie mehr bloß verschieben.

      Damit ist der Ecken-Snap am Gerät vollständig belegt: beide
      Achsen, beide Richtungen und die Abgrenzung dazwischen.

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

