from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from luxestyle_growth.undo import Journal, JournalError


def test_dry_run_never_creates_root_or_sqlite(tmp_path: Path) -> None:
    root = tmp_path / "arbeit"
    journal = Journal(root)
    assert journal.runs() == []
    assert journal.get("einladung/1") is None
    diff = journal.diff({"reports/a.md": "Beispiel\n"}, state={"einladung/1": "privat"})
    assert "+Beispiel" in diff and all("privat" not in line for line in diff)
    assert not root.exists()
    with pytest.raises(JournalError, match="Unbekannte"):
        journal.show("fehlt")
    with pytest.raises(JournalError, match="Unbekannte"):
        journal.revert("fehlt", apply=True)
    assert not root.exists()


def test_undo_exact_bytes_and_private_state(tmp_path: Path) -> None:
    (tmp_path / "alt.txt").write_bytes("Zürich\r\n".encode())
    (tmp_path / "leer.md").touch()
    journal = Journal(tmp_path)
    seed = journal.apply({}, state={"interner schlüssel": "alter wert"})
    assert seed
    files = {"alt.txt": "Belp\n", "neu.txt": "neu", "leer.md": "beschrieben"}
    state = {"interner schlüssel": "neuer wert", "einladung": "eingetragen"}
    ticket = journal.apply(files, state=state)
    assert ticket and journal.runs()[:2] == [ticket, seed]
    assert journal.apply(files, state=state) is None
    before = journal.show(ticket)
    assert "+Belp" in before
    assert any("Private Zustandsänderungen: 2" in line for line in before)
    assert all("interner schlüssel" not in line and "neuer wert" not in line for line in before)
    assert journal.revert(ticket) and (tmp_path / "alt.txt").read_text() == "Belp\n"
    assert journal.revert(ticket, apply=True)
    assert (tmp_path / "alt.txt").read_bytes() == "Zürich\r\n".encode()
    assert (tmp_path / "leer.md").read_bytes() == b""
    assert not (tmp_path / "neu.txt").exists()
    archives = list((journal.private / "archiv").glob("*.txt"))
    assert [p.read_bytes() for p in archives] == [b"neu"]
    assert journal.get("interner schlüssel") == "alter wert"
    assert journal.get("einladung") is None
    assert not journal.revert(ticket, apply=True)
    assert "zurückgestellt" in journal.show(ticket)[0]


def test_revert_refuses_external_edits_without_partial_change(tmp_path: Path) -> None:
    journal = Journal(tmp_path)
    ticket = journal.apply({"a.md": "A", "b.md": "B"})
    assert ticket
    (tmp_path / "a.md").write_text("Vom Betreiber")
    for apply in (False, True):
        with pytest.raises(JournalError, match="Zwischenzeitliche"):
            journal.revert(ticket, apply=apply)
        assert (tmp_path / "b.md").read_text() == "B"
        assert (tmp_path / "a.md").read_text() == "Vom Betreiber"


def test_limit_before_changes_and_original_count_for_revert(tmp_path: Path) -> None:
    journal = Journal(tmp_path)
    with pytest.raises(JournalError, match="Laufumfang"):
        journal.apply({"gross.md": "Zusammenfassung"}, count=400)
    assert not journal.private.exists()
    ticket = journal.apply({"gross.md": "Zusammenfassung"}, count=400, maximum=400)
    assert ticket
    with pytest.raises(JournalError, match="Laufumfang"):
        journal.revert(ticket, apply=True)
    assert (tmp_path / "gross.md").exists()
    assert journal.revert(ticket, apply=True, maximum=400)


@pytest.mark.parametrize("name", ["../a.md", "/a.md", "x//y", ".git/config", "x/../y", "a\\b"])
def test_bad_output_path(tmp_path: Path, name: str) -> None:
    with pytest.raises(JournalError):
        Journal(tmp_path).diff({name: "x"})


def test_symlinks_bin_and_directory_are_rejected(tmp_path: Path) -> None:
    journal = Journal(tmp_path)
    actual = tmp_path / "real"
    actual.mkdir()
    (tmp_path / "dir").symlink_to(actual, target_is_directory=True)
    (tmp_path / "file").symlink_to(actual / "target")
    (tmp_path / "binary").write_bytes(b"\xff")
    for name in ("dir/out", "file", "real", "binary"):
        with pytest.raises(JournalError):
            journal.diff({name: "x"})
    journal.private.symlink_to(actual, target_is_directory=True)
    with pytest.raises(JournalError):
        journal.runs()
    assert not list(actual.iterdir())


def test_state_compare_and_set_serializes_two_plans(tmp_path: Path) -> None:
    journal = Journal(tmp_path)

    def work(value: str) -> str:
        try:
            ticket = Journal(tmp_path).apply(
                {"entwurf.md": value},
                state={"invite": value},
                expected_state={"invite": None},
            )
        except JournalError:
            return "konflikt"
        assert ticket is not None
        return value

    with ThreadPoolExecutor(max_workers=2) as workers:
        results = list(workers.map(work, ("eins", "zwei")))
    assert results.count("konflikt") == 1
    assert journal.get("invite") == (tmp_path / "entwurf.md").read_text()
    assert len(journal.runs()) == 1


def test_interrupted_publish_is_recovered_in_original_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import os

    from luxestyle_growth import undo

    journal = Journal(tmp_path)
    files = {"a.md": "Teil 1", "b.md": "Teil 2"}
    replace = os.replace

    def broken(src: Path, dst: Path) -> None:
        if dst.name == "b.md":
            raise OSError("Unterbruch")
        replace(src, dst)

    with monkeypatch.context() as patch:
        patch.setattr(undo.os, "replace", broken)
        with pytest.raises(OSError):
            journal.apply(files, state={"experiment": "angelegt"})
    assert (tmp_path / "a.md").exists() and not (tmp_path / "b.md").exists()
    assert journal.get("experiment") is None
    [ticket] = journal.runs()
    assert "offen" in journal.show(ticket)[0]
    with pytest.raises(JournalError, match="Wiederaufnahme"):
        journal.revert(ticket)
    assert Journal(tmp_path).apply(files, state={"experiment": "angelegt"}) is None
    assert (tmp_path / "b.md").read_text() == "Teil 2"
    assert journal.get("experiment") == "angelegt"
    assert journal.runs() == [ticket]
    assert "gespeichert" in journal.show(ticket)[0]


def test_revert_of_a_revert_keeps_original_revertible(tmp_path: Path) -> None:
    journal = Journal(tmp_path)
    original = journal.apply({"a.md": "erstellt"})
    assert original
    journal.revert(original, apply=True)
    undo_run = journal.runs()[0]
    journal.revert(undo_run, apply=True)
    assert (tmp_path / "a.md").read_text() == "erstellt"
    assert "gespeichert" in journal.show(original)[0]
    journal.revert(original, apply=True)
    assert not (tmp_path / "a.md").exists()


def test_smaller_logical_count_cannot_bypass_actual_write_limit(tmp_path: Path) -> None:
    j = Journal(tmp_path)
    for files, state in [
        ({f"f-{i}.txt": "datei" for i in range(251)}, {}),
        ({"bericht.md": "text"}, {str(i): "privat" for i in range(250)}),
    ]:
        with pytest.raises(JournalError, match="Laufumfang"):
            j.apply(files, state=state, count=1)
    assert not j.private.exists()
    with pytest.raises(JournalError):
        j.apply({"a.md": "x"}, count=-1)
