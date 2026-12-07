

def test_keine_sicherung_vom_umgestellten_zustand(tmp_path, monkeypatch, capsys):
    """Eine Sicherung, die den umgestellten Zustand festhält, ist keine.

    Sie sähe aus wie eine, trüge den richtigen Namen und das
    richtige Datum – und führte beim nächsten »zurueck« genau
    dorthin zurück, wo man gerade weg will.

    Der Fall tritt ein, wenn jemand die alte Sicherung löscht, weil
    sie veraltet ist: ein vernünftiger Gedanke zum falschen
    Zeitpunkt (Stephan, 20.11.2026).
    """
    from fensterrahmen import __main__ as m

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    # Der Stand sagt "umgestellt", eine Sicherung gibt es nicht.
    monkeypatch.setattr(m, "lies_stand", lambda *a, **k: ("rand", "unten"))

    code = m.main(["anwenden", "--wirklich", "--desktop", "gnome"])
    ausgabe = capsys.readouterr().err

    assert code == 1
    assert "bereits umgestellt" in ausgabe
    assert "fensterrahmen zurueck" in ausgabe
    # Und es darf nichts geschrieben worden sein.
    assert not (tmp_path / "fensterrahmen" / "sicherung").exists()


def test_erste_sicherung_wird_angelegt(tmp_path, monkeypatch, capsys):
    """Auf einem unveränderten Schreibtisch muss gesichert werden.

    Der Wächter darüber darf hier NICHT greifen. Er tat es, weil
    ``lies_stand() != ORIGINAL`` ein Paar mit einer Zeichenkette
    verglich – und ein Paar ist nie gleich einer Zeichenkette. Der
    Vergleich war immer wahr, und das Ergebnis passte jahrelang
    zufällig.
    """
    from fensterrahmen import __main__ as m

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setattr(m, "lies_stand", lambda *a, **k: ("original", "unten"))

    # Weiter als bis zum Sichern kommt es ohne Desktop nicht – das
    # genügt: Geprüft wird, dass der Wächter nicht vorher greift.
    try:
        m.main(["anwenden", "--wirklich", "--desktop", "gnome"])
    except (FileNotFoundError, OSError):
        pass
    fehler = capsys.readouterr().err

    assert "bereits umgestellt" not in fehler


# ------------------------------------------- Abmelden oder nicht


class _Lauf:
    """Eine Antwort von "gnome-extensions info"."""

    def __init__(self, stdout: str, returncode: int = 0) -> None:
        self.stdout = stdout
        self.returncode = returncode


def _mit_zustaenden(monkeypatch, zustaende: dict[str, str]):
    """Lässt "gnome-extensions info" die genannten Zustände melden.

    Was nicht in der Tabelle steht, gilt als nicht installiert –
    returncode 1, so wie es der echte Befehl hält.
    """
    from fensterrahmen import __main__ as m

    def gefragt(befehl, **_):
        uuid = befehl[-1]
        if uuid not in zustaende:
            return _Lauf("", returncode=1)
        return _Lauf(f"{uuid}\n  State: {zustaende[uuid]}\n")

    monkeypatch.setattr(m.subprocess, "run", gefragt)
    return m


def test_abgeschaltete_fremde_erweiterung_fordert_kein_abmelden(monkeypatch, capsys):
    """Was FENSTERRahmen selbst abschaltet, darf es nicht einfordern.

    Der Fehler ist mit den eigenen Erweiterungen entstanden und war
    vorher keiner: Liegt tiling-assistant oder Desktop Icons NG noch
    auf dem Rechner, schaltet FENSTERRahmen sie ab – die eigene
    Erweiterung macht beides. Danach melden sie "State: DISABLED".

    Die alte Prüfung fragte, ob der Zustand NICHT "ACTIVE" ist. Für
    eine abgeschaltete Erweiterung trifft das zu, und so stand unter
    einem völlig geglückten Lauf die Aufforderung, sich für zwei
    Erweiterungen neu anzumelden, die man gar nicht mehr braucht.

    Eine falsche Aufforderung ist schlimmer als keine: Der Umsteiger
    meldet sich ab, kommt zurück, und es steht wieder da.
    """
    from fensterrahmen.gnome import EIGENE_LEISTE

    m = _mit_zustaenden(
        monkeypatch,
        {
            EIGENE_LEISTE: "ACTIVE",
            "tiling-assistant@leleat-on-github": "DISABLED",
            "ding@rastersoft.com": "DISABLED",
        },
    )

    m._melde_ob_neustart_noetig()
    ausgabe = capsys.readouterr().out

    assert "sofort sichtbar" in ausgabe
    assert "abmelden" not in ausgabe


def test_frisch_installierte_erweiterung_fordert_abmelden(monkeypatch, capsys):
    """Und der Fall, für den die Meldung da ist, muss bleiben.

    "INITIALIZED" heißt: Die Shell hat die Erweiterung noch nie
    geladen. Das kommt direkt nach dem Installieren vor, und dann
    hilft tatsächlich nur eine neue Anmeldung – der Grund, warum es
    diese Meldung überhaupt gibt.
    """
    from fensterrahmen.gnome import EIGENE_LEISTE

    m = _mit_zustaenden(monkeypatch, {EIGENE_LEISTE: "INITIALIZED"})

    m._melde_ob_neustart_noetig()
    ausgabe = capsys.readouterr().out

    assert "abmelden" in ausgabe
    assert EIGENE_LEISTE in ausgabe


def test_die_eigene_erweiterung_wird_ueberhaupt_gefragt(monkeypatch, capsys):
    """Gefragt wurde bis zum 05.12.2026 nur nach den fremden vier.

    Das war von Anfang an die falsche Liste und fiel nur nicht auf,
    weil FENSTERRahmen damals auf ihnen aufbaute. Seit Leiste und
    Startmenü aus dem eigenen Haus kommen, ist die eigene
    Erweiterung die einzige, deren Fehlen den Schreibtisch leer
    lässt – und genau die stand nicht in der Liste.
    """
    from fensterrahmen.gnome import EIGENE_LEISTE

    gefragt: list[str] = []

    from fensterrahmen import __main__ as m

    def mitschnitt(befehl, **_):
        gefragt.append(befehl[-1])
        return _Lauf("", returncode=1)

    monkeypatch.setattr(m.subprocess, "run", mitschnitt)
    m._melde_ob_neustart_noetig()
    capsys.readouterr()

    assert EIGENE_LEISTE in gefragt


# ----------------------------------------- Umschalten per Tastenkürzel


def test_wechseln_geht_von_gnome_nach_fensterrahmen(monkeypatch, capsys):
    """Steht der Schreibtisch im Original, führt die Taste hinüber."""
    from fensterrahmen import __main__ as m

    monkeypatch.setattr(m, "lies_stand", lambda *a, **k: ("original", "unten"))
    gerufen = []
    monkeypatch.setattr(m, "_befehl_anwenden", lambda args: gerufen.append(args) or 0)

    class Args:
        desktop = "gnome"

    code = m._befehl_wechseln(Args())
    ausgabe = capsys.readouterr().out

    assert code == 0
    assert "GNOME → FENSTERRahmen" in ausgabe
    # OHNE TROCKENLAUF. Eine Taste, die nur einen Bericht druckt,
    # tut für den Benutzer nichts.
    assert gerufen[0].wirklich is True


def test_wechseln_geht_von_fensterrahmen_zurueck(monkeypatch, capsys):
    """Und aus der umgestellten Lage wieder heraus – dieselbe Taste."""
    from fensterrahmen import __main__ as m

    monkeypatch.setattr(m, "lies_stand", lambda *a, **k: ("rand", "unten"))
    gerufen = []
    monkeypatch.setattr(m, "_befehl_zurueck", lambda args: gerufen.append(args) or 0)

    class Args:
        desktop = "gnome"

    code = m._befehl_wechseln(Args())
    ausgabe = capsys.readouterr().out

    assert code == 0
    assert "FENSTERRahmen → GNOME" in ausgabe
    assert len(gerufen) == 1


def test_das_wechselkuerzel_steht_im_rezept():
    """Strg+Alt+W, und zwar genau einmal.

    Nicht Strg+Alt+D: Auf Cinnamon, MATE und Xfce heißt das seit
    Jahren „Desktop anzeigen", und unter Windows ist es Windows+D.
    Eine Taste, die etwas Bekanntes tut, nur viel größer, ist die
    unangenehmste Sorte Überraschung.
    """
    from fensterrahmen.gnome import KUERZEL

    treffer = [k for k in KUERZEL if k[0] == "wechseln"]
    assert len(treffer) == 1
    _, _titel, programm, aufruf, taste = treffer[0]
    assert taste == "<Primary><Alt>w"
    assert aufruf == "fensterrahmen wechseln"
    # Geprüft wird auf das PROGRAMM, nicht auf den ganzen Aufruf –
    # „fensterrahmen wechseln" ist kein Dateiname, und die Prüfung
    # auf Vorhandensein liefe ins Leere.
    assert programm == "fensterrahmen"
    assert not any(k[4] == "<Primary><Alt>d" for k in KUERZEL)


def test_kuerzelliste_ergaenzen():
    """Die drei Gestalten, die »gsettings get« wirklich liefert.

    Wer hier ein Komma verliert, schreibt eine Liste, die GNOME
    nicht lesen kann – und dann sind ALLE eigenen Kürzel weg, nicht
    nur das neue.
    """
    from fensterrahmen.__main__ import ergaenze_kuerzelliste

    neu = "/org/gnome/.../fensterrahmen-wechseln/"

    # Noch nie eines angelegt.
    assert ergaenze_kuerzelliste("@as []", neu) == f"['{neu}']"
    # Angelegt und wieder geleert.
    assert ergaenze_kuerzelliste("[]", neu) == f"['{neu}']"
    # Schon eines da.
    assert ergaenze_kuerzelliste("['/a/']", neu) == f"['/a/', '{neu}']"
    # Schon zwei.
    assert ergaenze_kuerzelliste("['/a/', '/b/']", neu) == f"['/a/', '/b/', '{neu}']"

    # ZWEIMAL ANHÄNGEN DARF NICHT ZWEI EINTRÄGE ERGEBEN. Sonst
    # wüchse die Liste bei jedem »zurueck« um eine Zeile.
    schon = f"['{neu}']"
    assert ergaenze_kuerzelliste(schon, neu) == schon

    # Unlesbares wird nicht fortgeschrieben, sondern ersetzt – eine
    # kaputte Liste anzureichern macht sie nicht lesbarer.
    assert ergaenze_kuerzelliste("kaputt", neu) == f"['{neu}']"
