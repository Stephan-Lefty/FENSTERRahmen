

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
