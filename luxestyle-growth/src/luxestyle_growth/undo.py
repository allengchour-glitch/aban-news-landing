"""Wiederaufnehmbares Journal für Entwurfsdateien und privaten SQLite-Zustand."""

import hashlib
import os
import re
import sqlite3
from collections.abc import Iterator, Mapping, Sequence
from contextlib import closing, contextmanager
from difflib import unified_diff
from pathlib import Path
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel


class JournalError(ValueError):
    """Der Lauf kann ohne Eingriff in fremde Änderungen nicht fortgesetzt werden."""


class _Change(BaseModel):
    kind: Literal["file", "state"]
    name: str
    before: str | None
    after: str | None
    # Historische Datensätze ohne Herkunftsnachweis bleiben in der Anzeige privat.
    before_public: bool = False
    after_public: bool = False

    def reverse(self) -> "_Change":
        return self.model_copy(update={"before": self.after, "after": self.before,
                                       "before_public": self.after_public,
                                       "after_public": self.before_public})


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


_EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}")
_CREDENTIAL = re.compile(
    r'(?i)(?:[?&](?:[^= &]+[-_])?(?:signature|credential|token|secret|key)=[^&#\s"<>]+'
    r'|\b(?:bearer\s+|(?:password|passwort|token|secret|api[_-]key)\s*[:=]\s*)[^\s<>"&]+'
    r"|\b(?:shp(?:at|ss|ca)_|gh[pousr]_|github_pat_)[a-zA-Z0-9_-]{8,})"
)


def _preview(text: str | None, public: bool) -> str:
    if text is None:
        return ""
    if not public:
        return f"[Privater Dateistand · {_digest(text)[:12]}]\n"
    masked = _EMAIL.sub(lambda m: m[0] if m[0].casefold() == "info@luxestyle.ch"
                        else "[E-Mail maskiert]", text)
    return _CREDENTIAL.sub("[Zugang maskiert]", masked)


def _describe(changes: Sequence[_Change]) -> list[str]:
    lines: list[str] = []
    private = 0
    for change in changes:
        if change.kind == "state":
            private += 1
            continue
        old = _preview(change.before, change.before_public)
        new = _preview(change.after, change.after_public)
        lines.append(change.name)
        lines.extend(
            line.rstrip("\n")
            for line in unified_diff(
                old.splitlines(keepends=True),
                new.splitlines(keepends=True),
                fromfile=change.name if change.before is not None else "/dev/null",
                tofile=change.name if change.after is not None else "/dev/null",
                lineterm="",
            )
        )
    if private:
        lines.append(f"Private Zustandsänderungen: {private}")
    return lines


def _regular(path: Path) -> None:
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise JournalError("Der Dateipfad ist kein reguläres Ziel.")


def _sync_directory(path: Path) -> None:
    if os.name != "nt":
        fd = os.open(path, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


class Journal:
    def __init__(self, root: Path) -> None:
        self.root = root.absolute()
        self.private = self.root / ".luxestyle-growth"
        self.db = self.private / "journal.sqlite3"

    def _path(self, name: str) -> Path:
        parts = name.split("/")
        if (
            "\\" in name
            or ":" in name
            or "\x00" in name
            or any(not part or part.startswith(".") for part in parts)
        ):
            raise JournalError("Ungültiger relativer Ausgabepfad.")
        path = self.root
        if path.is_symlink():
            raise JournalError("Symbolischer Link im Arbeitsordner.")
        for part in parts[:-1]:
            path /= part
            if path.is_symlink() or (path.exists() and not path.is_dir()):
                raise JournalError("Ungültiger Zielordner.")
        path /= parts[-1]
        _regular(path)
        return path

    def _open(self, write: bool) -> sqlite3.Connection | None:
        if self.root.is_symlink() or self.private.is_symlink():
            raise JournalError("Symbolischer Link im Journalpfad.")
        for suffix in ("", "-journal", "-wal", "-shm"):
            _regular(self.private / (self.db.name + suffix))
        if not write:
            if not self.db.exists():
                return None
            return sqlite3.connect(self.db.as_uri() + "?mode=ro", uri=True)
        self.private.mkdir(mode=0o700, parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db, timeout=30, isolation_level=None)
        try:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS runs (
                    id TEXT PRIMARY KEY, status TEXT NOT NULL, parent TEXT,
                    count INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS changes (
                    run TEXT NOT NULL, ordinal INTEGER NOT NULL, diff TEXT NOT NULL,
                    PRIMARY KEY (run, ordinal)
                );
                CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT);
                CREATE TABLE IF NOT EXISTS public_files (name TEXT PRIMARY KEY, digest TEXT);
            """)
        except BaseException:
            conn.close()
            raise
        return conn

    @contextmanager
    def _reader(self) -> Iterator[sqlite3.Connection | None]:
        conn = self._open(False)
        try:
            if conn is not None:
                conn.execute("BEGIN")
            yield conn
        finally:
            if conn is not None:
                conn.close()

    @staticmethod
    def _state(conn: sqlite3.Connection | None, key: str) -> str | None:
        if conn is None:
            return None
        row = conn.execute("SELECT value FROM state WHERE key=?", (key,)).fetchone()
        if not row or row[0] is None:
            return None
        return str(row[0])

    def get(self, key: str) -> str | None:
        with self._reader() as conn:
            return self._state(conn, key)

    def _file(self, name: str) -> str | None:
        path = self._path(name)
        if not path.exists():
            return None
        try:
            return path.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            raise JournalError("Bestehende Datei enthält keinen UTF-8-Text.") from None

    def _changes(
        self,
        conn: sqlite3.Connection | None,
        files: Mapping[str, str],
        state: Mapping[str, str],
    ) -> list[_Change]:
        result = []
        has_public_files = conn is not None and conn.execute(
            "SELECT 1 FROM sqlite_schema WHERE type='table' AND name='public_files'"
        ).fetchone() is not None
        for name, after in sorted(files.items()):
            before = self._file(name)
            if before != after:
                recorded = (conn.execute("SELECT digest FROM public_files WHERE name=?", (name,)).fetchone()
                            if has_public_files and conn is not None and before is not None else None)
                result.append(_Change(kind="file", name=name, before=before, after=after,
                                      before_public=bool(before is not None and recorded
                                                         and _digest(before) == recorded[0]),
                                      after_public=True))
        for key, after in sorted(state.items()):
            before = self._state(conn, key)
            if before != after:
                result.append(_Change(kind="state", name=key, before=before, after=after))
        return result

    def diff(
        self,
        files: Mapping[str, str],
        *,
        state: Mapping[str, str] | None = None,
    ) -> list[str]:
        with self._reader() as conn:
            return _describe(self._changes(conn, files, state or {}))

    def runs(self) -> list[str]:
        with self._reader() as conn:
            if conn is None:
                return []
            return [str(row[0]) for row in conn.execute("SELECT id FROM runs ORDER BY rowid DESC")]

    @staticmethod
    def _run(conn: sqlite3.Connection | None, run_id: str) -> tuple[str, int, list[_Change]]:
        if conn is None:
            raise JournalError("Unbekannte Lauf-ID.")
        row = conn.execute("SELECT status, count FROM runs WHERE id=?", (run_id,)).fetchone()
        if row is None:
            raise JournalError("Unbekannte Lauf-ID.")
        rows = conn.execute("SELECT diff FROM changes WHERE run=? ORDER BY ordinal", (run_id,))
        return str(row[0]), int(row[1]), [_Change.model_validate_json(r[0]) for r in rows]

    def show(self, run_id: str) -> list[str]:
        with self._reader() as conn:
            status, count, changes = self._run(conn, run_id)
            return [f"{run_id} · {status} · {count} Elemente", *_describe(changes)]

    def _check(
        self,
        conn: sqlite3.Connection,
        changes: Sequence[_Change],
        *,
        recovery: bool = False,
    ) -> None:
        for change in changes:
            current = (
                self._file(change.name) if change.kind == "file" else self._state(conn, change.name)
            )
            if current != change.before and not (recovery and current == change.after):
                raise JournalError("Zwischenzeitliche Änderung erkannt. Der Lauf bleibt erhalten.")

    def _publish(self, change: _Change, run_id: str, ordinal: int) -> None:
        path = self._path(change.name)
        current = self._file(change.name)
        if change.after is None:
            archive = self.private / "archiv"
            if archive.is_symlink():
                raise JournalError("Ungültiges Archivverzeichnis.")
            archive.mkdir(mode=0o700, exist_ok=True)
            target = archive / f"{run_id}-{ordinal}.txt"
            _regular(target)
            if (
                current is None
                and target.exists()
                and target.read_bytes() == (change.before or "").encode()
            ):
                return
            if current != change.before or target.exists():
                raise JournalError("Archivzustand weicht vom Undo-Beleg ab.")
            os.replace(path, target)
            _sync_directory(archive)
        else:
            if current == change.after:
                return
            if current != change.before:
                raise JournalError("Die Zieldatei wurde zwischenzeitlich geändert.")
            path.parent.mkdir(parents=True, exist_ok=True)
            stage = self.private / f"{run_id}-{ordinal}.tmp"
            _regular(stage)
            with stage.open("wb") as stream:
                stream.write(change.after.encode("utf-8"))
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(stage, path)
        _sync_directory(path.parent)

    def _recover(self, conn: sqlite3.Connection) -> None:
        """Aufrufer hält BEGIN IMMEDIATE bis nach den Dateiumbenennungen."""
        pending = conn.execute("SELECT id, parent FROM runs WHERE status='offen' ORDER BY rowid")
        for run_id, parent in pending.fetchall():
            _, _, changes = self._run(conn, run_id)
            self._check(conn, changes, recovery=True)
            for ordinal, change in enumerate(changes):
                if change.kind == "file":
                    self._publish(change, run_id, ordinal)
                    digest = (_digest(change.after)
                              if change.after is not None and change.after_public else None)
                    conn.execute("INSERT INTO public_files VALUES (?,?) ON CONFLICT(name) "
                                 "DO UPDATE SET digest=excluded.digest", (change.name, digest))
                else:
                    conn.execute(
                        "INSERT INTO state VALUES (?,?) ON CONFLICT(key) DO UPDATE "
                        "SET value=excluded.value",
                        (change.name, change.after),
                    )
            conn.execute("UPDATE runs SET status='gespeichert' WHERE id=?", (run_id,))
            parent_status = "zurückgestellt"
            while parent is not None:
                conn.execute("UPDATE runs SET status=? WHERE id=?", (parent_status, parent))
                parent = conn.execute("SELECT parent FROM runs WHERE id=?", (parent,)).fetchone()[0]
                parent_status = (
                    "gespeichert" if parent_status == "zurückgestellt" else "zurückgestellt"
                )

    def _save(
        self,
        conn: sqlite3.Connection,
        changes: Sequence[_Change],
        count: int,
        *,
        parent: str | None = None,
    ) -> str:
        run_id = uuid4().hex
        conn.execute("INSERT INTO runs VALUES (?, 'offen', ?, ?)", (run_id, parent, count))
        conn.executemany(
            "INSERT INTO changes VALUES (?,?,?)",
            ((run_id, index, change.model_dump_json()) for index, change in enumerate(changes)),
        )
        conn.commit()
        conn.execute("BEGIN IMMEDIATE")
        self._recover(conn)
        conn.commit()
        return run_id

    def apply(
        self,
        files: Mapping[str, str],
        *,
        state: Mapping[str, str] | None = None,
        count: int | None = None,
        expected_state: Mapping[str, str | None] | None = None,
        maximum: int = 250,
    ) -> str | None:
        state = state or {}
        written = len(files) + len(state)
        affected = written if count is None else max(written, count)
        if maximum < 1 or (count is not None and count < 0) or affected > maximum:
            raise JournalError("Die Anzahl Elemente überschreitet den erlaubten Laufumfang.")
        conn = self._open(True)
        assert conn is not None
        with closing(conn):
            conn.execute("BEGIN IMMEDIATE")
            self._recover(conn)
            for key, expected in (expected_state or {}).items():
                if self._state(conn, key) != expected:
                    raise JournalError("Der private Zustand hat sich seit der Planung geändert.")
            changes = self._changes(conn, files, state)
            if not changes:
                conn.commit()
                return None
            return self._save(conn, changes, max(1, affected))

    def revert(self, run_id: str, *, apply: bool = False, maximum: int = 250) -> list[str]:
        with self._reader() as reader:
            status, count, original = self._run(reader, run_id)
            if maximum < 1 or count > maximum:
                raise JournalError("Undo überschreitet den erlaubten Laufumfang.")
            if status == "zurückgestellt":
                return []
            changes = [change.reverse() for change in reversed(original)]
            if not apply:
                if status == "offen":
                    raise JournalError("Der Lauf wartet auf Wiederaufnahme.")
                assert reader is not None
                self._check(reader, changes)
                return _describe(changes)
        conn = self._open(True)
        assert conn is not None
        with closing(conn):
            conn.execute("BEGIN IMMEDIATE")
            self._recover(conn)
            status, _, _ = self._run(conn, run_id)
            if status == "zurückgestellt":
                conn.commit()
                return []
            self._check(conn, changes)
            self._save(conn, changes, count, parent=run_id)
            return _describe(changes)
