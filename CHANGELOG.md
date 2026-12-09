[Deutsch](CHANGELOG.md) | [English](CHANGELOG.en.md) | [Zurück zur README](README.md)

# Änderungsprotokoll

Die Fassungsnummer steht ausschließlich in `fensterrahmen/__init__.py`.

## Unveröffentlicht

### Angeheftete Programme lassen sich in der Leiste verschieben

Gemeldet von Stephan am 09.12.2026: „In der Leiste kann ich die
Icons nicht verschieben."

Die Reihenfolge kam schon immer aus GNOMEs eigener Liste
(`org.gnome.shell favorite-apps`) – das bleibt so, denn eine eigene
Liste wäre eine zweite Wahrheit. Es fehlte nur der Weg, sie **von
der Leiste aus** zu ändern; vorher ging das nur mit `gsettings`,
und das mutet man keinem Umsteiger zu.

**Nur die angehefteten.** Was dahinter steht, sind laufende
Programme in der Reihenfolge ihrer zuletzt benutzten Fenster – die
kommt von Mutter und wäre nicht zu speichern. Ein Symbol, das man
schieben kann und das beim nächsten Fensterwechsel zurückspringt,
wäre ärgerlicher als eines, das sich gar nicht schieben lässt.

**Zwei Fehler lagen dazwischen, beide am selben Punkt.** Erst stand
das Symbol nach dem Ablegen **doppelt** in der Leiste, dann waren
**beide weg**. Ursache war, dass der Knopf *selbst* gezogen wurde:
DND hängt ihn dafür aus der Leiste aus, und nach dem Ablegen
passieren zwei Dinge gleichzeitig – DND hängt ihn zurück, und die
Leiste baut sich wegen der geänderten Reihenfolge komplett neu auf.
Wer zuerst fertig ist, entscheidet über doppelt oder gar nicht.

GNOMEs eigenes Dash macht es andersherum, und jetzt wir auch:
**Gezogen wird eine Kopie**, das Original bleibt liegen.

Die Rechnung steht in `leistenrechnung.js` mit 20 Behauptungen. Der
Fall, der am Bildschirm kaum auffällt: Wer ein Symbol von Platz 1
auf Platz 3 zieht, zeigt auf eine Lücke, die es selbst noch
einnimmt – ohne Korrektur landet es immer eins zu früh, und zwar
nur beim Ziehen nach hinten. Man schiebt dann einfach noch einmal
und merkt erst beim dritten Mal, dass es System hat.

### Fünf Befunde am Gerät – vier davon aus Stephans Test

Das Kontextmenü vom 07.12.2026 war gebaut, aber nie angeklickt
worden. Am 09.12.2026 hat Stephan es durchprobiert, und dabei kam
heraus, wie viel davon gar nicht ging.

**Der Rechtsklick tat nichts.** Im Journal standen 14 Fehler – alle
aus `startmenue.js`, eine ältere Baustelle. Vom Schreibtisch kam
keine einzige Meldung, weil der Behandler nie gerufen wurde. Grund:
`St.Button` reagiert ab Werk nur auf die linke Maustaste. Den
**Druck** der rechten gibt es weiter, das **Loslassen** läuft dann
nicht mehr über den Knopf – und genau daran hing das Menü. Jetzt
hängt es am Drücken, also an dem Weg, der nachweislich ankommt:
Daran hängt der Doppelklick.

**Umbenennen ging nicht.** `St.BoxLayout` kennt `vertical` seit
GNOME 49 nicht mehr, es heißt `orientation`. Dieselbe Umbenennung
hatte uns am 24.11.2026 schon erwischt; im übrigen Code steht
überall `orientation`, nur im frisch geschriebenen Dialog nicht.
Der Fehler kommt erst beim Öffnen des Dialogs, nicht beim Laden –
deshalb fiel er beim Entwickeln nicht auf.

**Das Menü ließ sich nicht schließen**, außer durch Auswählen.
Einem `PopupMenu` allein fehlt der `PopupMenuManager`, der Escape
und den Klick daneben abfängt. `leistenmenue.js` hat ihn von
Anfang an. Ein Menü, das zu einer Handlung zwingt, die man nicht
wollte, ist schlimmer als eines, das gar nicht aufgeht.

**Die Symbole rückten bei verschobener Leiste nicht ein.** Der
Arbeitsbereich stimmte die ganze Zeit – die Leiste reserviert
ihren Platz ordentlich. Nur gefragt hat ihn niemand neu: Gelauscht
wurde auf `monitors-changed`, und das meldet einen zweiten
Bildschirm, keine verschobene Leiste. Im Kommentar stand sogar
„oder die eigene Leiste wechselt den Rand" – die Absicht war da,
die Wirkung fehlte. Jetzt hört der Schreibtisch auf
`workareas-changed`.

**Nach der Anmeldung stand GNOMEs Übersicht im Weg.** Sie zeigt
sich seit GNOME 40 bei jedem Start ohne offenes Fenster. Für einen
Umsteiger ist das verkehrt herum: Er meldet sich an und will einen
Schreibtisch sehen, nicht einen Vollbildschirm, den er erst
wegklicken muss – und er weiß nicht einmal, dass er klicken soll.
Sie wird jetzt bei `startup-complete` geschlossen.

### Neue Textdatei und Ordnerfarbe im Schreibtischmenü

**„Neue Textdatei"**, gleich unter „Neuer Ordner" – unter Windows
ist „Neu ▸ Textdokument" der häufigste Eintrag dort. Mit Zählung,
und die Zahl steht vor der Endung: „Neue Textdatei 2.txt".

**Die Ordnerfarbe** als Untermenü am Rechtsklick auf einen Ordner,
acht Farben mit Farbpunkt davor und „Standard" zum Zurücksetzen.
Es gab sie längst – im Dateimanager und auf der Befehlszeile –,
nur nicht dort, wo die Ordner liegen, die man auseinanderhalten
will.

Eingefärbt wird über `fensterrahmen ordnerfarbe`, also dasselbe
Werkzeug wie im Dateimanager. Das noch einmal in JavaScript zu
bauen hieße, dieselbe Sache an zwei Orten zu pflegen – und der
zweite wäre der schlechtere, weil die Erweiterung keine Tests hat.

Nur für **Ordner**: Das eingefärbte Symbol ist ein Ordnerbild; eine
Textdatei damit zu belegen ergäbe einen Ordner, der keiner ist.

Die Farbliste steht jetzt an zwei Orten – Python für den
Dateimanager, GJS für den Schreibtisch. Damit sie nicht
auseinanderlaufen, **vergleicht ein Test sie miteinander**.

### Die Fläche hinter der Beschriftung lässt sich einstellen

Stephan am 08.12.2026, unmittelbar nachdem sie eingebaut war:
„Kann man den Schatten unter dem Text noch mit einem Regler
anpassen?"

Neuer Schlüssel `schreibtischschild`, 0 bis 100 Prozent, Vorgabe
55. Der Regler steht im Einstellungsfenster bei den Symbolgrößen –
dort, wo man als Nächstes hinsieht, wenn einem die Symbole
auffallen.

**0 schaltet die Fläche ab.** Dann bleibt weiße Schrift mit
Schatten, also genau der Zustand von vorher. Das steht auch im
Untertitel des Reglers: Ein Regler, dessen unteres Ende etwas
anderes bedeutet als „wenig", lässt sonst raten.

**Es wirkt sofort.** Die Deckkraft steckt im Stil jedes einzelnen
Symbols, deshalb wird bei einer Änderung neu gezeichnet – ein
Regler, der erst nach der nächsten Anmeldung wirkt, ist kein
Regler. In der Arch-VM durchgespielt: 95 %, 0 % und zurück auf die
Vorgabe, jedes Mal ohne Neuanmeldung und ohne eine einzige
Fehlerzeile im Journal.

Warum einstellbar und nicht fest: Wie viel Fläche ein Schreibtisch
verträgt, bevor er nach Kästchenraster aussieht, hängt am
Hintergrundbild und am Geschmack.

### Die Beschriftung der Schreibtischsymbole ist jetzt lesbar

Hier stand bis zum 08.12.2026 die Behauptung, weiße Schrift mit
Schatten sei „lesbar auf jedem Hintergrundbild, hell oder dunkel".
**Das stimmte nicht** – und zwar ausgerechnet auf
`blaue-wellenlandschaft-light-mode`, also dem Bild, das
FENSTERRahmen selbst voreinstellt. Dessen obere linke Ecke ist fast
weiß, und genau dort stehen die Symbole. Ein schwarzer Schatten
trägt auf Weiß kaum.

Gefunden beim Hinsehen am Bildschirm der Arch-VM, nicht durch einen
Test: Ein Test hätte die Behauptung nur wiederholt.

Darunter liegt jetzt eine **dunkle, halbdurchsichtige Fläche**, so
wie bei Windows und DING. Sie trägt auf jedem Untergrund, weil sie
ihn dort verdeckt, wo es auf Kontrast ankommt. 55 % und nicht
deckend – der Schreibtisch soll ein Hintergrundbild behalten und
kein Raster aus Kästchen werden.

**Zwei Kleinigkeiten mussten dafür mit:**

Die Beschriftung bekommt eine **Höchstbreite statt einer festen
Breite**. Vorher war sie immer so breit wie die Zelle; mit einer
Fläche darunter wäre daraus ein Balken quer durch die Zelle
geworden statt eines Schildchens um den Namen.

Und sie bricht jetzt **auch mitten im Wort** um (`WORD_CHAR`).
Pangos Vorgabe bricht nur an Leerzeichen: „Persönlicher Ordner"
ging auf zwei Zeilen, „Urlaubsbilder" wurde zu „Urlaubsbil…",
obwohl darunter Platz war. Ordnernamen aus einem Wort sind aber der
Normalfall.

### Strg+Alt+W schaltet zwischen GNOME und FENSTERRahmen um

Gewünscht von Stephan am 07.12.2026: „Eine Tastenkombination als
Standard zum Umschalten von GNOME auf FENSTERRahmen und zurück."

Dahinter steckt kein neuer Mechanismus, sondern eine Weiche:
`fensterrahmen wechseln` fragt den gespeicherten Stand und ruft
„anwenden" oder „zurueck". **Ohne Trockenlauf** – eine Taste, die
einen Bericht druckt, tut für den Benutzer nichts; und gefährlich
ist es nicht, weil die Gegenrichtung auf derselben Taste liegt.

**Die Taste ist gemessen, nicht geraten.** In der Debian-VM wurden
alle gsettings-Schemas von GNOME 51 nach `<Control><Alt>`
durchsucht. Belegt sind dort ausschließlich Pfeiltasten (Arbeits-
flächen), F1–F12 (Konsolenwechsel), Entf (Abmeldedialog) und
`Super+Strg+Zahl`. **Strg+Alt+Buchstabe: null Treffer.**

**Nicht Strg+Alt+D**, obwohl das der erste Vorschlag war: Auf
Cinnamon, MATE und Xfce heißt das seit Jahren „Desktop anzeigen",
unter Windows ist es Windows+D, und FENSTERRahmen selbst legt
Super+D darauf. Eine Taste, die etwas Bekanntes tut, nur viel
größer, ist die unangenehmste Sorte Überraschung.

**Zwei Fallen lagen auf dem Weg, beide würden wortlos zuschlagen:**

*Die Einbahnstraße.* „zurueck" leert
`/org/gnome/settings-daemon/plugins/media-keys/` – genau den Ort
des Kürzels. Nach dem ersten Druck käme man nach GNOME und nicht
mehr zurück. Das Kürzel wird deshalb nach „zurueck" wieder
angelegt, aber **nur, wenn es fehlt**: Wer es selbst umgelegt oder
gelöscht hat, bekommt es nicht gegen seinen Willen zurück.

*Der falsche PATH.* Ein eigenes Tastenkürzel startet nicht die
Anmelde-Shell, sondern der Sitzungsdienst. Nach einer
Benutzerinstallation liegt `fensterrahmen` in `~/.local/bin` – in
der Login-Shell drin, im Umfeld des Dienstes nicht zwingend. Das
Kürzel bekommt deshalb den **vollen Pfad** statt des Namens.

Ändern oder abschalten lässt es sich ohne uns: Eigene Kürzel
stehen in GNOMEs Einstellungen unter „Tastatur – Eigene
Tastenkombinationen", mit Namen und allem.

### Der Schreibtisch hat ein Kontextmenü

Gefunden hat die Lücke Stephan am 07.12.2026, auf dem Umweg über
eine falsche Vermutung: „die kann ich nicht mehr löschen". Die
Rechte stimmten – es gab schlicht **keinen Weg**, auf dem
Schreibtisch etwas zu löschen, umzubenennen oder anzulegen. Wer
etwas wegräumen wollte, musste den Dateimanager öffnen.

Beim Ersetzen von Desktop Icons NG war das stillschweigend
verschwunden, weil geprüft wurde, ob *gezeichnet* wird. **Eine
ersetzte Fremderweiterung ist erst dann ersetzt, wenn man ihre
Bedienung durchgegangen ist, nicht ihr Aussehen.**

| Rechtsklick auf | Menü |
|---|---|
| Ordner, Datei | Öffnen · Umbenennen… · In den Papierkorb |
| Starter | Starten · Umbenennen… · In den Papierkorb |
| Papierkorb | Öffnen · Papierkorb leeren |
| Persönlicher Ordner | **nur** Öffnen |
| freier Schreibtisch | Neuer Ordner… · Hintergrund ändern… · Anzeigeeinstellungen… · Einstellungen |

**Der persönliche Ordner bekommt kein „In den Papierkorb".** Er ist
kein Eintrag auf dem Schreibtisch, sondern ein Zugang zu einem Ort;
Umbenennen hieße, das Heimatverzeichnis umzubenennen. Ein Klick
zwischen dem Benutzer und seinen Daten ist zu wenig Abstand – dafür
gibt es einen eigenen Test.

**Papierkorb statt Löschen**, überall. `Gio.File.trash()` legt die
Datei dorthin, wo man sie wiederfindet; endgültig wird es nur über
„Papierkorb leeren". Auf einem Schreibtisch liegt, was man gerade
braucht, und ein Fehlklick darf nicht endgültig sein.

**Der freie Schreibtisch führt zu GNOMEs Einstellungen.** Unter
Windows führt derselbe Rechtsklick zu „Anzeigeeinstellungen" und
„Anpassen"; beides sind in GNOME eigene Seiten, die sich über ihre
`.desktop`-Datei direkt öffnen lassen. Nicht über den Aufruf von
`gnome-control-center <seite>`: Der Seitenname ist eine interne
Zeichenkette, die sich zwischen zwei Fassungen ändern darf.

**Fehler werden sichtbar gemeldet**, nicht ins Journal geschrieben.
Genau daran lag es, dass der kaputte Doppelklick zwei Wochen
unbemerkt blieb.

Die Flächen-Ebene ist dafür `reactive` geworden – aber nur der
Rechtsklick wird verbraucht. Alles andere läuft weiter nach unten
durch, sonst verschluckte sie Klicks, die GNOME oder ein Fenster
darunter erwarten.

Die Zuordnung – welcher Eintrag welches Menü bekommt – steht in
`schreibtischrechnung.js` und ist mit 19 weiteren Behauptungen
geprüft.

### GNOMEs Systemeinstellungen stehen jetzt im Startmenü

Stephan am 07.12.2026, nachdem er im Menü nach „benutzer" gesucht
und **„Nichts gefunden"** bekommen hatte: „Wir müssen die
Einstellmöglichkeiten von GNOME natürlich auch unter FENSTERRahmen
zur Verfügung stellen. Sonst muss man ja immer zu GNOME wechseln."

Der Grund war eine Entscheidung, die lange richtig war.
FENSTERRahmen ließ `NoDisplay=true` alles aussperren – das ist der
Weg, mit dem ein Programm sagt „ich bin ein Helfer, kein Eintrag im
Menü". **GNOMEs 27 Einstellungsseiten tragen es ebenfalls**, weil
GNOME sie über einen eigenen Suchanbieter in der Übersicht zeigt –
und genau die blendet FENSTERRahmen aus. Damit war der Weg dorthin
zu, obwohl jede Seite eine eigene `.desktop`-Datei mit deutschem
Namen und deutschen Stichwörtern mitbringt:
`gnome-users-panel.desktop` heißt „Benutzer" und kennt „Anmeldung",
„Passwort", „Kindersicherung".

**Die Auflösung ist nicht, `NoDisplay` zu ignorieren**, sondern
genau eine Kategorie zuzulassen: `X-GNOME-Settings-Panel`. Die
tragen nur die Einstellungsseiten, und sie landen ausschließlich in
der Gruppe **Einstellungen** – dort, wo ein Umsteiger die
Systemsteuerung sucht, und nicht zwischen den Programmen.

Das gilt für die Liste **und** die Suche. Und es ist automatisch:
Was GNOME in einer künftigen Fassung an Seiten hinzufügt, steht am
nächsten Tag im Menü. Eine Liste von Hand wäre genau der
Pflegefall, der beim nächsten Upgrade unbemerkt veraltet.

Der Knopf unten im Menü bleibt, wie er ist – er öffnet die
Systemeinstellungen als Ganzes.

Die Regel steht in `menuerechnung.js`, also ohne `gi://`-Import und
mit 15 Behauptungen geprüft. Das ist hier besonders wichtig, weil
der Fehler am laufenden Menü **nicht auffällt**: Ein Eintrag, der
fehlt, sieht aus wie ein Programm, das nicht installiert ist.

### Behoben: Der Doppelklick auf dem Schreibtisch öffnete nichts

Gemeldet von Stephan am 07.12.2026: „Der Persönliche Ordner und
Papierkorb kann auch nicht geöffnet werden!"

```
TypeError: ereignis.get_click_count is not a function
```

**Derselbe Fehlertyp wie `get_maximized()` beim Ecken-Snap** – eine
Schnittstelle, die zwischen zwei GNOME-Fassungen verschwindet. Und
dieselbe Tücke: Die Ausnahme landet im Journal, also nirgends, wo
sie jemand sieht. Auf dem Bildschirm sieht es aus wie „tut nichts".

Nachgesehen statt geraten, in `Clutter-51.typelib`: Es gibt weder
`click_count` noch `ClutterClickAction`. Vom Ereignis bleiben
`get_button`, `get_coords_abs`, `get_source`, `get_state`,
`get_time` und `get_time_us`.

Der Doppelklick wird deshalb **selbst gezählt** – aus Zeit und
Zeigerposition. Die Rechnung steht in `schreibtischrechnung.js`,
also dort, wo sie ohne laufende Shell prüfbar ist, und hat neun
Behauptungen bekommen. Drei davon sind der eigentliche Grund:

- **Zwei schnelle Klicks auf zwei verschiedene Symbole** sind kein
  Doppelklick. Ohne die Ortsprüfung ginge der zweite Eintrag auf.
- **Die Frist kommt aus GNOME** (`org.gnome.desktop.peripherals.mouse
  double-click`, dort 400 ms), nicht aus unserem Code. Wer sie
  hochsetzt, weil ihm die Hand zittert, meint auch den Schreibtisch.
- **Die Uhr läuft über.** `get_time()` ist 32-bittig und springt nach
  rund 49 Tagen auf null. Ohne die Prüfung auf eine negative
  Differenz wäre danach ein Einfachklick ein Doppelklick.

**Warum kein Test das gefunden hat:** Geprüft war, dass gezeichnet
wird – und das stimmte. Geklickt hatte niemand. Genau dafür stand
„Doppelklick am Gerät prüfen" seit dem 25.11.2026 in der TODO.

### Die Hintergrundbilder sind jetzt wirklich 4K

Stephan am 05.12.2026: „Die Wallpaper sollen nicht weg, bzw. für 4k
optimiert sein."

Sie waren **3840 × 2161** – ein Pixel zu hoch. Das klingt nach
nichts und ist der Unterschied zwischen „passt" und „wird
umgerechnet": Ein Bild, das nicht aufgeht, skaliert GNOME auf die
Bildschirmgröße, und das kostet genau die Schärfe, für die man 4K
mitliefert. Die eine Zeile ist **abgeschnitten**, nicht
herausgerechnet – ein Resize hätte alle 2160 übrigen Zeilen neu
abgetastet und das ganze Bild weicher gemacht.

**Und aus PNG wurde JPEG: 66 MB werden 9,6 MB.** Gemessen statt
geschätzt – der Abstand zur Vorlage liegt bei **45,5 bis 49,7 dB
PSNR**, und jenseits von 40 dB sieht man keinen Unterschied mehr.
Zum Vergleich mitgemessen: eine PNG-Fassung mit 256 Farben wäre
*viermal so groß* und mit 41 dB *schlechter* gewesen. Wichtig war
dabei 4:4:4 – JPEGs Voreinstellung halbiert die Farbauflösung, und
bei diesen Motiven trägt gerade die Farbe das Bild.

Ein verlustfreies PNG wäre hier die teurere Ehrlichkeit gewesen: das
Fünffache an Platz für einen Unterschied, den der Bildschirm nicht
zeigt.

**Zwei neue Tests halten das fest** – dass jedes der zwölf Bilder
genau 3840 × 2160 misst und keines über 2 MB wächst. Der Grund ist
nicht das Heute, sondern das nächste Bild: Ein zu kleines fällt am
Bildschirm kaum auf, es ist nur etwas weicher. Genau deshalb braucht
es eine Stelle, die es ablehnt. Die Maße liest der Test aus dem
JPEG-Kopf, ohne Bibliothek – zwanzig Zeilen, die auf jedem Läufer
laufen.

**Zwei weitere Bilder sind ganz entfallen.** `hintergrund-gnome.png`
und `hintergrund-vertraut.png` lagen mit 1672 × 941 im Paket – ein
knappes Viertel von 4K. Hochrechnen hilft dort nicht, und Stephan
hat sie verworfen statt sie neu erzeugen zu lassen.

An ihre Stelle tritt **kein anderes Bild, sondern keines**, und das
trifft die Sache besser: „original" heißt „so wie GNOME es meint" –
dann ist GNOMEs eigenes Bild die richtige Antwort. Fehlen die
Motive, bleibt stehen, was der Benutzer hat. Und `zurueck` ohne
Sicherung setzt die beiden Schlüssel jetzt **zurück**, statt ein
eigenes Bild einzutragen.

**Der Fallstrick dabei hat einen eigenen Test bekommen:**
`hintergrund()` darf jetzt `None` liefern. Wer das nicht abfängt,
schreibt `file://None` in dconf – GNOME nimmt das klaglos an und
zeigt die Grundfarbe. Ein weißer Schreibtisch, ohne eine einzige
Fehlermeldung.

### Symbole auf dem Schreibtisch – die letzte fremde Erweiterung entfällt

Damit kommt FENSTERRahmen **ohne eine einzige fremde
Shell-Erweiterung** aus. Es waren vier: dash-to-panel und ArcMenu
(20.11.2026), tiling-assistant (24.11.2026) und jetzt Desktop Icons
NG.

Von dessen **1.337 Zeilen** brauchte FENSTERRahmen einen Bruchteil.
Entschieden hat das ein Blick auf einen echten Schreibtisch –
Stephans, am 25.11.2026: **7 Programmstarter und 5 Ordner.** Eine
Fassung mit „Papierkorb und persönlicher Ordner genügen" hätte diese
zwölf Einträge verschwinden lassen, und das wäre schlechter als gar
keine Schreibtischsymbole.

Was `schreibtisch.js` zeichnet:

- **Persönlicher Ordner und Papierkorb** zuerst, immer an derselben
  Stelle
- danach alles aus `~/Schreibtisch` – **Ordner vor Dateien**, beides
  alphabetisch
- **spaltenweise** gefüllt, erst nach unten, dann die nächste Spalte.
  So halten es Windows und DING, und es ist die richtige Wahl, weil
  der Platz nach unten knapp ist und nach rechts reichlich
- `.desktop`-Dateien zeigen ihren **`Name=`**, nicht den Dateinamen,
  und werden beim Doppelklick **gestartet** statt geöffnet
- die Beschriftung weiß mit Schatten – *das reichte nicht, siehe
  weiter oben; seit dem 08.12.2026 liegt eine dunkle Fläche darunter*

**Die Sortierung ist nicht kosmetisch.** Mit einem schlichten `<`
stünde „Ärger" hinter „Zettel", weil Ä einen höheren Codepunkt hat
als Z. Auf einem deutschen Schreibtisch fällt das sofort auf, in der
VM dagegen nicht: Ein falsch sortierter Schreibtisch sieht immer noch
wie ein Schreibtisch aus. Deshalb liegt die Rechnung in
`schreibtischrechnung.js` – ohne einen einzigen `gi://`-Import – und
`tests/schreibtisch.test.js` prüft sie mit 21 Behauptungen auf einem
Läufer ohne Desktop.

**Eine bewusste Entscheidung, die anders ausfiel als beim
Ecken-Snap:** Gezeichnet wird in `Main.layoutManager._backgroundGroup`
– eine private Schnittstelle. DING nimmt dafür einen eigenen Prozess
mit einem eigenen Fenster, und genau das war der Grund für zwei
Umwege in `fenster.js` und `faerbung.js`, damit sein Fenster nicht als
Knopf in der Leiste erscheint. Beim Ecken-Snap habe ich `_tilePreview`
nicht angefasst und dafür auf die Vorschau verzichtet; hier gibt es
keinen öffentlichen Weg, der dasselbe leistet, und die Alternative
wäre ein zweiter Prozess mit allen Folgen.

**Die Größe kommt aus derselben Einstellung wie die der Leiste.** Die
Zeile „Auf dem Schreibtisch" im Einstellungsfenster ist deshalb
weggefallen – sie stellte an Desktop Icons NGs Schema und hätte nach
dem Umbau nichts mehr bewirkt. Zwei Regler für dasselbe Gefühl wären
zwei Regler zu viel.

### Behoben: „einmal abmelden" für etwas, das FENSTERRahmen selbst abgeschaltet hat

Ein Fehler, der erst durch die eigenen Erweiterungen entstanden ist.
Nach einem geglückten Lauf stand die Aufforderung da, sich für
tiling-assistant und Desktop Icons NG neu anzumelden – also für genau
die Erweiterungen, die FENSTERRahmen eine Zeile vorher abgeschaltet
hatte, weil es ihre Aufgabe übernimmt.

Die Prüfung fragte, ob der Zustand **nicht** `ACTIVE` ist. Für eine
abgeschaltete Erweiterung trifft das zu. Gemeint war aber
`INITIALIZED` – „die Shell hat sie noch nie geladen", der einzige
Fall, in dem eine Neuanmeldung hilft. `DISABLED` ist eine
Entscheidung, `INITIALIZED` ein offener Schritt.

Dazu kommt: Gefragt wurde nur nach den vier **fremden**
Erweiterungen. Die eigene – die einzige, deren Fehlen den
Schreibtisch leer lässt – stand nicht in der Liste. Jetzt steht sie
an erster Stelle.

Eine falsche Aufforderung ist schlimmer als keine: Wer sich abmeldet,
zurückkommt und sie wieder liest, sucht den Fehler bei sich.

### Einrasten in den Ecken – ohne fremde Erweiterung

Stephan am 24.11.2026: „Ich will so wenig wie nötig Fremdprodukte
drin haben!"

Für das Einrasten in den Ecken stand bisher
`tiling-assistant@leleat-on-github` im Rezept – 671 Zeilen, von denen
FENSTERRahmen genau **einen Gedanken** brauchte: Zieht man ein
Fenster in eine Ecke, soll es ein Viertel bekommen. Das steht jetzt
in `ecken.js` und kostet dort rund 90 Zeilen.

**Die Hälften macht weiterhin GNOME.** Sie nachzubauen wären zwei
Mechaniken für dieselbe Sache, die sich gegenseitig ins Gehege
kommen. Angefasst wird nur, was Mutter liegen lässt.

Liegt tiling-assistant noch auf dem Rechner, wird es ausgeschaltet –
sonst reagieren beide auf dasselbe Ziehen, und welche zuletzt
schreibt, entscheidet der Zufall.

**Die Geste ist die aus Windows, in zwei Schritten:** erst an den
Rand (das macht GNOME, halbe Fläche), dann die Hälfte noch einmal
packen und nach oben oder unten ziehen – daraus wird das Viertel.
Wer sie frei in eine Bildschirmecke zieht, bekommt es auch so.

**Drei Fehler lagen dazwischen, alle erst am Gerät gefunden.** Die
erste Fassung funktionierte in keinem einzigen Versuch, und jeder
Grund war ein anderer:

1. **Ein Absturz.** `get_maximized()` gibt es unter GNOME 51 nicht
   mehr – `TypeError: fenster.get_maximized is not a function`. Die
   Ecke wurde erkannt, dann warf die Shell, und das Fenster blieb
   halb neben dem Bildschirm liegen. Für den Benutzer sieht das aus
   wie „tut nichts". Jetzt wird gefragt statt angenommen, damit eine
   Edition weiterhin 48 bis 51 trägt – dieselbe Lage wie bei
   `St.BoxLayout.vertical` zwischen 48 und 49.

2. **`edge-tiling` war aus.** Das Merkmal heißt „Fenster rasten am
   Rand **und** in den Ecken ein", kümmerte sich aber nie um die
   Ränder. In der Arch-VM stand der Schlüssel auf `false`, in der
   GuideOS-VM ebenso – die halbe Zusage war nie eingelöst. Nicht
   aufgefallen, weil tiling-assistant sein eigenes Einrasten
   mitbrachte und Mutters gar nicht brauchte.

3. **Am falschen Ort gemessen.** Die erste Fassung suchte den Zeiger
   in einem Quadrat von 48×48 Pixeln in der Bildschirmecke. Auf
   einem 4K-Schirm sind das 1,25 % der Breite – und der Benutzer
   zielt ohnehin mit dem **Fenster**, nicht mit dem Zeiger. Die
   Spur aus der VM zeigte es:

   ```
   zeiger=1921,31   fenster=0,0 1920x2116
   ```

   Mutter hatte längst links halbiert; der Zeiger stand in der Mitte
   der Titelleiste. Liegt das Fenster schon auf einer Hälfte,
   entscheidet jetzt nur noch die **Höhe** des Zeigers – die Seite
   steht ja fest.

**Am Gerät vollständig belegt:** links oben und unten rechts
rasten ein, und eine Hälfte, die man auf halber Höhe loslässt,
bleibt eine Hälfte. Der letzte Punkt ist der wichtigere – wäre die
Regel zu gierig, könnte man eine Hälfte nie mehr bloß verschieben.

**Ohne Vorschau, und das steht so in der TODO.** Mutter zeigt beim
Ziehen an den Rand einen halbdurchsichtigen Umriss; für die Ecken
gibt es ihn nicht. Der Umriss gehört Mutter
(`Main.wm._tilePreview`) – eine private Schnittstelle, die zwischen
zwei GNOME-Fassungen verschwinden kann. Man sieht also erst beim
Loslassen, dass es klappt.

Damit bleibt **eine** fremde Erweiterung übrig: Desktop Icons NG für
die Schreibtischsymbole.

### Die ersten Tests für die Erweiterung

Die Erweiterung war mit rund 3.800 Zeilen GJS **vollständig
ungeprüft**. Jeder Fehler darin fiel erst in einer VM auf – und
Mausgesten nicht einmal dort.

Die Arithmetik hinter dem Ecken-Snap steht deshalb in einer eigenen
Datei ohne `gi://`-Importe (`eckenrechnung.js`), und
`tests/ecken.test.js` prüft sie mit gjs: 19 Prüfungen, darunter der
wichtigste Fall – am linken Rand in halber Höhe ist **keine** Ecke,
sondern GNOMEs Hälfte.

Dazu prüft der CI-Lauf jetzt die Syntax aller zehn Module. Ein
Tippfehler lädt die Erweiterung sonst gar nicht erst, und GNOME
meldet das nur im Journal des Benutzers – also nirgends, wo es
jemand sieht.

### KDE Plasma ist entfernt

Entschieden von Stephan am 24.11.2026: **FENSTERRahmen ist eine
GNOME-Sache** – für Debian und für Arch.

Es gab seit dem Anfang ein zweites Backend für KDE Plasma. Der erste
scharfe Lauf am 23.11.2026 hat gezeigt, warum es besser weg ist:

- Plasma bringt **sechs von neun** Merkmalen ab Werk mit. Wer »FW:
  Klassisch« anklickt, sieht nichts geschehen – und das Programm sagt
  nicht, warum.
- Von den drei übrigen kamen **zwei gar nicht an**: Dolphins
  Detailansicht und Super+E. Beide wurden in Dateien geschrieben,
  während der zuständige Dienst sie im Speicher hält und selbst
  schreibt. `kglobalaccel` lief dabei nicht einmal.
- Gemeldet wurde trotzdem »4 von 4 erledigt«.

Ein halbes Backend, das Erledigtes meldet, ist schlechter als keines.

**Wer FENSTERRahmen jetzt auf KDE startet**, bekommt einen Satz aus
`BEKANNT_UNPASSEND` – wie bei Cinnamon, Xfce, MATE, LXQt und Budgie.
Mit Begründung: sechs der neun Dinge kann Plasma selbst.

Entfernt: `fensterrahmen/plasma.py`, `tests/test_plasma.py`,
`vm/arch-kde-setup.sh`, das VM-Ziel `arch`, die Plasma-Zweige in
`sicherung.py` und `__main__.py`. 198 Tests, grün – auch ohne
installiertes GNOME.

Was einmal da war, steht in der Historie:
`git log -- fensterrahmen/plasma.py`.

Zwei Funde aus dem ersten scharfen Lauf auf Debian 13 (GNOME 48) und
Arch (GNOME 51) am 23.11.2026. Beide betreffen Rechner, auf denen
vorher FENSTERWechsel lief.

### Die alte Kennung blieb für immer stehen

In `enabled-extensions` stand noch
`fensterleiste@fensterwechsel.stephanlefty.de`, den zugehörigen
Ordner gab es längst nicht mehr. GNOME suchte bei jeder Anmeldung
eine Erweiterung, die es nicht gibt, und meldete »existiert nicht«.

Das Aufräumen hing an der falschen Bedingung: Ausgetragen wurde nur,
**wenn der Ordner noch da war**. Wer ihn anders losgeworden ist – durch
eine Neuinstallation etwa –, behielt den Eintrag. Jetzt wird die Liste
unabhängig vom Ordner bereinigt.

`gnome-extensions disable` taugt dafür nicht: Der Befehl verlangt, dass
es die Erweiterung gibt, und antwortet sonst »existiert nicht«, ohne
etwas zu tun.

### »zurueck« holte sie wieder zurück

Die Sicherung stammt aus der Zeit vor dem ersten Lauf – und dort stand
die alte Kennung noch drin. Ein `fensterrahmen zurueck` trug sie also
getreulich wieder ein, unmittelbar nachdem `anwenden` sie gestrichen
hatte. Nach dem Einspielen wird jetzt erneut aufgeräumt.

Eine Sicherung soll den Zustand von damals herstellen – aber nicht
einen Eintrag, der schon damals ins Leere zeigte.

### Der CI-Lauf war seit dem 21.11.2026 rot

Aufgefallen beim Push vom 23.11.2026. Vier Tests scheiterten – **keiner
davon wegen eines Fehlers im Programm**, alle vier, weil sie
stillschweigend voraussetzten, dass auf dem Rechner `magick`,
`kwriteconfig6`, `gsettings` und `dconf` installiert sind. Auf dem
Entwicklungsrechner sind sie es, auf dem CI-Rechner nicht: lokal grün,
dort rot, zwei Tage lang unbemerkt.

Die Ursache hinter der Ursache ist eine Python-Falle:

```python
def hole_gnome_zurueck(ordner, ausfuehren=subprocess.run):
```

Der Vorgabewert wird **beim Import** festgezurrt. Ein `monkeypatch` auf
`subprocess.run` erreicht ihn danach nicht mehr – der Test patchte ins
Leere und prüfte in Wirklichkeit den Rechner. Vier Funktionen waren so
gebaut; sie binden jetzt spät.

Dazu: Der Symboltest überspringt sich, wenn ImageMagick fehlt, und der
CI-Lauf installiert es, damit er dort wirklich läuft.

### Außerdem

- `zurueck` sagt jetzt, dass das Hintergrundbild bleibt, wenn es eines
  von uns ist. Es wird nur dort gesetzt, wo vorher keines eingestellt
  war; zurückzuholen gäbe es dann nur *leer*. Warum
  `/org/gnome/desktop/background/` bewusst nicht in `GNOME_PFADE`
  steht, ist jetzt im Quelltext begründet.
- Drei Tests mehr (215).

## 0.3.0 – 20.11.2026

**FENSTERRahmen läuft jetzt auf GNOME 48 bis 51** – aus einer
einzigen Edition.

### Die Super-Taste öffnet das Startmenü

Der letzte Fremdkörper: Auf dem gewohnten System öffnet diese
Taste das Startmenü, unter GNOME die Übersicht – also genau das,
was FENSTERRahmen verbergen soll.

**Umgehängt, nicht nachgebaut**, derselbe Grundsatz wie bei Uhr
und Systemsymbolen. GNOME liest die Taste über
`org.gnome.mutter overlay-key` und ruft daraufhin
`Main.overview.toggle()`. Ersetzt wird genau diese eine Methode.
Ein eigenes Tastenkürzel ginge nicht – Mutter nimmt nur
Kombinationen mit mindestens einer normalen Taste.

**Der zweite Druck schließt wieder**, und dafür war ein zweiter
Eingriff nötig: GNOME erlaubt die Taste nur in bestimmten
Zuständen, und **POPUP fehlt** darin – genau darin ist die Shell,
solange ein Menü offen ist. Mutter verschluckt den Druck dann
vollständig. Stephans Beobachtung „nicht mal ein Zucken" war der
Hinweis; ein zugestellter, aber unbeachteter Tastendruck hätte
irgendwo eine Spur hinterlassen.

Abschaltbar, Vorgabe ein. Dazu: **Super+D zeigt den Schreibtisch.**

### GNOME 48 bis 51 aus einer Edition

Eine dritte Testumgebung – Arch mit GNOME Shell 51.1 – hat drei
Fehler gefunden, die auf Debian unsichtbar waren:

- **`St.BoxLayout.vertical` gibt es nicht mehr.** Die Erweiterung
  startete unter GNOME 51 gar nicht. `orientation` geht in beiden:
  GNOMEs eigener Code benutzt es schon unter 48 an 42 Stellen und
  `vertical` an keiner einzigen.
- **`metadata.json` nannte nur `48`.** GNOME 51 meldete deshalb
  *veraltet* und schaltete die Erweiterung nicht ein. Jetzt stehen
  48 bis 51 drin – aber erst, nachdem es dort wirklich lief. Eine
  Fassungsangabe ist ein Versprechen, kein Wunsch.
- **Die Prüfung auf die Nautilus-Anbindung** nagelte `4.0` fest.
  Arch liefert `4.1`, die Prüfung meldete also „fehlt", obwohl die
  Anbindung da war. Die Erweiterung selbst nagelt nichts fest.

Auf beiden Fassungen nachgesehen: Debian 13 mit 48.7 und Arch mit
51.1, beide ACTIVE, Leiste steht, keine Fehler.

### Eine Kopie, die alles überdeckte

`~/.local/share/gnome-shell/extensions` hat **Vorrang** vor
`/usr/share`. Lag dort eine ältere Fassung, lud die Shell diese –
und jede systemweite Installation sah aus, als hätte sie nichts
bewirkt. Das entwertete mehrere Prüfungen eines ganzen Tages, und
eine davon trug eine Entscheidung.

`installieren.sh --system` warnt jetzt davor und nennt den
Löschbefehl, `deinstallieren.sh` räumt beide Orte ab.

Die schlimmste Fehlersorte in diesem Projekt ist nicht die, bei
der eine Einstellung nichts tut – es ist die, bei der auch die
**Prüfung** nichts misst und trotzdem ein Ergebnis liefert.

### Drei Entscheidungen, die zu nichts führten

Auch das gehört ins Protokoll, damit niemand sie noch einmal
aufrollt:

- **Strg+Alt+Entf bleibt der Abmeldedialog.** Unter Windows führt
  die Folge nicht zum Task-Manager, sondern auf einen
  Zwischenschirm mit *Sperren, Abmelden, Task-Manager*. GNOMEs
  Dialog ist dem näher. Der Systemmonitor liegt auf
  Strg+Umschalt+Esc.
- **Die drei Schnelleinstellungs-Symbole bleiben.** Seit GNOME 43
  sind sie ein Knopf; sie zu einem zusammenzufassen hätte nur das
  Aussehen geändert, nicht die Bedienung.
- **Fenster in der Flächenvorschau zu ziehen ist verworfen.** Drei
  Fenster in einer 51 × 30 Pixel großen Kachel ergeben drei
  Griffe, die einander überdecken.

### Zahlen

209 Tests, CI gegen Python 3.11 und 3.13. Drei Testumgebungen:
Debian 13 mit GNOME 48, Arch mit GNOME 51, Arch mit Plasma 6.

## 0.2.0 – 20.11.2026

Das Programm hieß bis zu dieser Fassung **FENSTERWechsel**. Der neue
Name passt zum neuen Symbol und ist der gleichbleibende Teil: Ein
Rahmen ist das, was bleibt, wenn man das Fenster wechselt.

Wichtiger als der Name ist, was darunter geschah: **Die Taskleiste
und das Startmenü kommen jetzt aus diesem Repository.** Zwei der
vier fremden Erweiterungen sind damit überflüssig.

### Der eigene Unterbau

Entschieden, nachdem Stephan gefragt hatte, ob sich dash-to-panel
nicht selbst nachbauen ließe: „Ziel muss sein, dass FENSTERRahmen
keine zusätzlichen Tools von Dritten benötigt."

Die Erweiterung unter `erweiterung/` bringt mit:

- **Leiste an allen vier Rändern**, klassisch (Symbole am Rand) oder
  modern (in der Mitte). Stehend ist sie nicht nur gedreht: Die
  Programme tragen dort keine Titel, und die Uhr bricht um.
- **Ein Symbol je Programm**, nicht je Fenster. Ein angeheftetes
  Programm steht immer an derselben Stelle – ob es läuft oder nicht.
  Läuft es, bekommt es Beschriftung und einen Laufstrich.
- **Startmenü** mit Kategorien aus den `.desktop`-Dateien, Suche über
  GNOMEs eigene Suchfunktion (findet Firefox unter „Browser") und
  Programmliste.
- **Uhr und Systemsymbole** aus GNOMEs oberer Leiste – **umgehängt,
  nicht nachgebaut**. Kalender, Lautstärke, Netzwerk und Abmelden
  funktionieren unverändert weiter.
- **Arbeitsflächen**, abschaltbar, als Zahlen oder als Grundriss, in
  dem offene Fenster als Rechtecke stehen.
- **Rechtsklick auf die Leiste**: Stil, Rand, Sichtbarkeit,
  Arbeitsflächen und der Weg zurück zu GNOME.
- **Rechtsklick auf ein Programmsymbol**: GNOMEs eigenes `AppMenu` –
  Fenster, neues Fenster, anheften, App-Details, beenden.

### Farbe

- **Die Leiste** in jeder Farbe und von 0 bis 100 % Sichtbarkeit.
- **Die Schrift richtet sich nach der Leiste**, nicht nach dem
  Systemstil: Eine weiße Leiste braucht dunkle Schrift, auch im
  dunklen Modus. Gerechnet wird mit der relativen Leuchtdichte nach
  WCAG 2.1 – Grün hat den Mittelwert 57 und braucht trotzdem dunkle
  Schrift.
- **Programmsymbole** wahlweise im Original, in Graustufen oder
  einfarbig in einem Wunschton. Gilt in Leiste und Startmenü; was
  andere Fenster zeichnen, erreicht kein Effekt.
- **Ordnersymbole** systemweit in einer Farbe, einzelne Ordner
  abweichend. Gedreht wird der Farbton, nicht ersetzt die Farbe –
  jeder der fünf Adwaita-Töne behält seine Helligkeit, und die grauen
  Konturen bleiben grau, weil Grau keinen Farbton hat.

### Symbolsätze

Angeboten wird, **was installiert ist** – erkannt am Inhalt, nicht am
Namen: Ein Ordner ist ein Symbolsatz, wenn er eine `index.theme` hat
und irgendwo unter `places/` ein Ordnersymbol liegt. Was fehlt, wird
mit dem Befehl für die *vorhandene* Distribution genannt
(`papirus-icon-theme`, `numix`, `faenza` – alle drei in Debians `main`
und damit DFSG-frei). Installiert wird nichts.

**Die Ordnerfarbe zieht beim Satzwechsel mit um.** Das war der Knoten:
Unser eingefärbter Satz *ist* ein Symbolsatz, also derselbe Schalter.
Wer Papirus wählte, verlor die Farbe; wer die Farbe behielt, bekam
Adwaita zurück. Eines von beidem verschwand immer, und keines sagte,
warum.

Vom gewählten Satz zu erben genügt dafür nicht – dann trägt Papirus
unsere Adwaita-Ordner, zwei Bildsprachen in einem Satz. Es brauchte
drei Teile: Geerbt wird vom gewählten Satz, **die Ordner kommen aus
dem gewählten Satz**, und der Satz merkt sich Grundsatz und Farbe in
seiner eigenen `index.theme` – sonst ist beides vergessen, sobald er
eingeschaltet ist, denn `icon-theme` zeigt dann auf ihn selbst.

Dafür musste der Ordnerton **gelernt** werden statt eingetragen:
gelesen aus `folder.svg`, von dessen Farben die gesättigtste. Adwaita
`#62a0ea`, Papirus `#5294e2`, Breeze `#3daee9`. Als Konstantenliste
wäre er bei jedem neuen Satz nachzutragen – und bis dahin färbte
FENSTERRahmen nichts und sagte nicht, warum.

Zwei Entscheidungen, die man dem Ergebnis nicht ansieht: **Symbolische
Symbole werden nicht gefärbt**, sie folgen der Schriftfarbe –
festgenagelt wären sie in einem der beiden Stile schlecht zu sehen.
Und **Verweise bleiben Verweise**: Papirus legt jede Ordnerfarbe als
Symlink auf dieselbe Datei ab, ausgeschrieben wären das 1098-mal
derselbe Inhalt.

### Die Super-Taste öffnet das Startmenü

Der letzte Fremdkörper: Auf dem gewohnten System öffnet diese
Taste das Startmenü, unter GNOME die Übersicht – also genau das,
was FENSTERRahmen verbergen soll.

**Umgehängt, nicht nachgebaut**, derselbe Grundsatz wie bei Uhr
und Systemsymbolen. GNOME liest die Taste über
`org.gnome.mutter overlay-key` und ruft daraufhin
`Main.overview.toggle()`. Ersetzt wird genau diese eine Methode;
die Tastenbehandlung selbst bleibt GNOMEs Sache. Ein eigenes
Tastenkürzel ginge nicht – Mutter nimmt nur Kombinationen mit
mindestens einer normalen Taste.

Ist die Übersicht schon offen, gewinnt GNOME. Sonst wäre die
Taste eine Falle: Sie öffnete die Übersicht über einen anderen
Weg und könnte sie nicht mehr schließen.

**Der zweite Druck schließt das Menü wieder** – und dafür war ein
zweiter Eingriff nötig. GNOME erlaubt die Taste nur in bestimmten
Zuständen, und **POPUP fehlt** darin; genau darin ist die Shell,
solange ein Menü offen ist. Mutter verschluckt den Druck dann
vollständig: kein Signal, kein Tastenereignis, nichts zum
Abfangen. Stephans Beobachtung „nicht mal ein Zucken" war der
Hinweis – ein zugestellter, aber unbeachteter Tastendruck hätte
irgendwo eine Spur hinterlassen. Beim Abschalten wird GNOMEs
Vorgabe wiederhergestellt.

Abschaltbar, Vorgabe ein. Dazu: **Super+D zeigt den
Schreibtisch.**

### Größen an einer Stelle

Drei Zeilen untereinander: **in der Leiste** (in Pixeln, 16 bis
32), **auf dem Schreibtisch** (vier Stufen) und **im Dateimanager**
(fünf Stufen). Dieselbe Frage wird im System an drei Orten gestellt
und dreimal anders benannt.

**Die Einheiten werden nicht angeglichen.** Daraus einen Regler zu
machen, der alles zusammen stellt, wäre verlockend und falsch: Vier
und fünf Stufen gehen nicht aufeinander auf, und „Normal" bedeutet
an beiden Orten etwas anderes. Drei Zeilen untereinander sind
ehrlicher als eine, die schätzt.

**Menüknopf und Arbeitsflächen wachsen mit.** Der Menüknopf bleibt
vier Pixel größer als ein Programmsymbol – er ist kein Programm,
sondern der Zugang zu allen –, aber nie größer als 32: Er hat
keinen Laufstrich unter sich und darf höher sein, nur nicht höher
als die Leiste. Die Flächenvorschau bekommt die Höhe der Symbole
minus zwei und behält ihr Seitenverhältnis. Bei der Vorgabe 22
kommen dabei genau die bisherigen Werte heraus – eine Änderung, die
beim alten Wert nichts ändert, ist leichter zu prüfen als eine, die
überall etwas verschiebt.

Nachgemessen in der 44 Pixel hohen Leiste, damit es nicht beim
Augenmaß bleibt:

```
vorher                 nachher
Programme      3-40    Menüknopf       3-40
Arbeitsflächen 8-35    Programme       3-40
                       Arbeitsflächen  3-40
```

### Im Dateimanager

Eine eigene Erweiterung (braucht `python3-nautilus`) bringt zwei
Einträge ins Kontextmenü eines Ordners:

- **Ordnerfarbe** mit GNOMEs acht Palettenfarben und
  „Standardfarbe" zum Abwählen.
- **Auf dem Schreibtisch anzeigen** – eine Verknüpfung, die die
  Farbe des Ordners mitnimmt. Nautilus hatte das einmal und hat es
  ausgebaut.

### Kleinigkeiten mit Wirkung

- **Bildschirmfoto als Menüeintrag.** Seit GNOME 42 steckt es in der
  Shell und hat kein Programm mehr – wer es sucht, sucht es unter den
  Programmen. Aufgerufen über das Portal, weil die Shell fremde
  Aufrufer abweist.
- **Die mitgelieferten Hintergrundbilder** stehen in GNOMEs Auswahl
  neben Debians eigenen.
- **Die eigene Leiste hat Vorrang.** Ist sie installiert, werden
  dash-to-panel und ArcMenu *ausgeschaltet* – nicht übergangen. Wer
  sie vorher benutzt hatte, bekam sonst zwei Leisten übereinander.

### Installieren

Es gibt jetzt ein `installieren.sh` im Hauptverzeichnis. Vorher
gab es eines nur für die Erweiterung – und drei Teile, die an drei
Orte gehören, von denen keiner zu erraten ist: das Programm, die
Erweiterung samt übersetztem Schema und die Hintergrundbilder.

**Die Bilder liegen jetzt dort, wo Debian seine hat**, also unter
`/usr/share/backgrounds/fensterrahmen` neben
`/usr/share/backgrounds/gnome` – oder, ohne Rechte, unter
`~/.local/share/backgrounds/fensterrahmen`. Gesucht wird nach
*einer Datei*, nicht nach dem Ordner: Ein leerer Ordner an erster
Stelle, etwa der Rest einer entfernten Installation, hätte sonst
gewonnen, und die Auswahl zeigte sechs leere Kacheln.

Fehlt `pip`, nennt das Skript den Befehl für *diese* Distribution,
statt mit „Kommando nicht gefunden" abzubrechen – dieselbe Regel
wie überall sonst im Programm.

### Was beim Umbenennen nicht umgezogen ist

Das Einstellungsschema heißt weiterhin
`org.gnome.shell.extensions.fensterleiste` und liegt unter
`/org/gnome/shell/extensions/fensterleiste/` – beides ohne den
Produktnamen. Ein Schema umzubenennen kostet die Einstellungen aller
Benutzer; dafür muss es einen Grund geben, und „der Produktname steht
drin" ist keiner, wenn er gar nicht drinsteht.

Was umziehen musste – Symbolsatz, Erweiterung, Menüeinträge,
Hintergrund-Beschreibung –, räumt `umzug.py` beim ersten `anwenden`
weg. Die Reihenfolge ist dabei entscheidend: Erst wird `icon-theme`
zurückgestellt, dann der alte Satz gelöscht. Andersherum zeigte die
Einstellung einen Moment lang auf einen Satz, den es nicht mehr gibt
– und das heißt nicht „Standardsymbole", sondern **gar keine**.

### Sechzehn Fehler derselben Art

Die Liste in der README ist von fünf auf sechzehn gewachsen. Alle haben
dieselbe Form: **ein Wert, der dasteht und nichts tut**, ohne
Fehlermeldung. Sechs kamen beim Bau der eigenen Erweiterung dazu:

- `x_align` wirkt in Clutter nur zusammen mit `x_expand` – sonst
  landet der Inhalt mittig. Programme und Uhr lagen übereinander.
- In einem `FixedLayout` bekommt ein Kind die Größe, die es sich
  *wünscht*. Ein leeres `St.Widget` wünscht sich nichts; die
  Fensterrechtecke waren ein Pixel groß.
- Mit `connect` angemeldete Handler laufen **nach** dem eingebauten.
  Das Menü war offen, bevor unser `EVENT_STOP` gelesen wurde.
- `skip_taskbar` ist ein X11-Hinweis und unter Wayland wirkungslos.
  Das Fenster der Schreibtischsymbole stand als Knopf in der Leiste.
- `should_show()` gehört `Gio.AppInfo`, nicht `Shell.App`. Die Suche
  warf bei jedem Tastendruck eine Ausnahme und sah aus, als fände sie
  nichts.
- Gezeichnete Rechtecke ohne Stylesheet-Eintrag sind unsichtbar.

Vier weitere kamen beim Einbau der Größen dazu, und einer davon
hatte Folgen bei jeder Anmeldung:

- **Die angehefteten Programme fehlten nach jedem Start.**
  `_leisteAufbauen()` ruft am Ende `_auffrischen()`, aber
  `this._einstellungen` wurde erst *danach* angelegt. Gelesen wurde
  aus einem Objekt, das es noch nicht gab – und `?.` zusammen mit
  `?? []` meldet das nicht, sondern liefert eine leere Liste. Die
  Leiste füllte sich erst, wenn irgendetwas anderes einen Neuaufbau
  auslöste.
- **Der Flächenwähler griff auf abgeräumte Objekte zu.** Beim Lösen
  der Signale wurde geraten: erst am `workspace_manager` versuchen,
  im `catch` am `display`. GObject wirft dabei aber keine Ausnahme,
  sondern meldet eine Warnung und tut nichts – der `catch`-Zweig
  war toter Code.
- **Der Symbolsatz wuchs mit jedem Wechsel.** Geschrieben wurde in
  den bestehenden Satz hinein; nach Papirus → Adwaita lagen dort
  5503 SVGs in 18 MB, von denen die `index.theme` genau 14 nannte.
  Jetzt wird daneben gebaut und getauscht: 80 KB.
- **Die Vorschau wuchs nur innen.** Das Stylesheet nagelt
  `.vorschau` auf 38 × 24, und eine Klassenregel gewinnt gegen die
  Größe, die ein Kind sich wünscht. Nachgemessen: unverändert.

Dazu ein weiterer, der nur deshalb so lange unbemerkt blieb: Im
Einstellungsfenster fehlte `_rufe`, die Methode, die den Befehl
aufruft. Dasselbe Löschskript, das `_symbole` mitgenommen hatte, hatte
auch sie gelöscht. `_symbole` fiel sofort auf, weil sich das Fenster
nicht mehr öffnete – `_rufe` nicht, weil die zwei Knöpfe bei der
Ordnerfarbe erst beim *Klick* darauf zugreifen. Das ist die stillste
Form des immer gleichen Fehlers: kein falscher Wert, der Knopf war da,
das Verhalten nicht.

Dazu eine Lehre, die nicht im Code steht: Dreimal lag die Logik in
der Nautilus-Erweiterung statt im Befehl. Sie wird nur beim Start des
Dateimanagers geladen – also wirkte sie manchmal und manchmal nicht.
**Was eine Wirkung hat, gehört in den Befehl; was nur darauf zeigt,
ins Menü.**

### Zahlen

204 Tests, CI gegen Python 3.11 und 3.13. Die eigene Erweiterung ist
in der Debian-13-VM erprobt – Leiste an allen vier Rändern, beide
Stile, Startmenü, Suche, beide Kontextmenüs, Farben und der Weg
zurück zu GNOME. Der Satzwechsel ist dort mit nachinstalliertem
Papirus durchgespielt: 5489 Ordnersymbole in derselben Farbe,
`folder-red.svg` bleibt rot.

**Eine Lehre über das Prüfen selbst:** `gnome-extensions
disable/enable` lädt die JavaScript-Module **nicht** neu – die
Shell behält sie im Speicher. Drei Prüfungen liefen deshalb gegen
den alten Stand und sahen aus, als wirke die Änderung nicht. Nur
eine neue Anmeldung zeigt, was wirklich läuft.

## 0.1.0 – 19.11.2026

Erste Fassung, damals unter dem Namen FENSTERWechsel. Das
Plasma-Backend ist auf Plasma 6.7.5 erprobt, das GNOME-Backend noch
nicht auf einem laufenden GNOME – wer es benutzt, sieht sich vorher
den Trockenlauf an.

**Was es tut**

- Stellt neun Merkmale ein, die Umsteigern den Weg erleichtern:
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

- **ArcMenu benennt seine Layouts um.** v65 (Debian trixie) schreibt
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
