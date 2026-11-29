"""Dauerhafte Absicht vor dem Versand. Eine Instanz je Journal."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path
import sqlite3
from typing import Any


class Journal:
    def __init__(self, path: Path, scope: str) -> None:
        self.path = path
        self.scope = scope
        self._lease: sqlite3.Connection | None = None
        self._db: sqlite3.Connection | None = None

    def _open(self) -> None:
        if not self.path.parent.is_dir():
            raise ValueError("Journalverzeichnis fehlt.")
        lock = self.path.with_name(self.path.name + ".lease")
        self._lease = sqlite3.connect(lock, timeout=0, check_same_thread=False)
        try:
            self._lease.execute("BEGIN EXCLUSIVE")
        except sqlite3.OperationalError:
            raise RuntimeError("Dieses Journal wird bereits verwendet.") from None
        self._db = sqlite3.connect(self.path, timeout=2, check_same_thread=False)
        self._db.execute("PRAGMA journal_mode=WAL")
        self._db.execute("PRAGMA synchronous=FULL")
        with self._db:
            self._db.execute("CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY, scope TEXT, body TEXT)")
            self._db.execute("CREATE TABLE IF NOT EXISTS transitions (id INTEGER PRIMARY KEY, stamp INTEGER, event TEXT, body TEXT)")
            self._db.execute("INSERT OR IGNORE INTO state VALUES (1, ?, '{}')", (self.scope,))
        stored = self._db.execute("SELECT scope FROM state WHERE id=1").fetchone()[0]
        if stored != self.scope:
            raise ValueError("Journal gehört zu einem anderen Modus, Konto oder Markt.")

    def _close(self) -> None:
        if self._db is not None:
            self._db.close()
            self._db = None
        if self._lease is not None:
            self._lease.close()
            self._lease = None

    async def __aenter__(self) -> Journal:
        # Auch bei Abbruch erst den laufenden SQLite-Aufruf abschließen.
        try:
            await self._io(self._open)
        except BaseException:
            await self._io(self._close)
            raise
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self._io(self._close)

    @staticmethod
    async def _io(function, *args):
        task = asyncio.create_task(asyncio.to_thread(function, *args))
        try:
            return await asyncio.shield(task)
        except asyncio.CancelledError:
            await task
            raise

    def _read(self) -> dict[str, Any]:
        assert self._db is not None
        return json.loads(self._db.execute("SELECT body FROM state WHERE id=1").fetchone()[0])

    async def read(self) -> dict[str, Any]:
        return await self._io(self._read)

    def _write(self, state: dict[str, Any], stamp: int, event: str | None) -> None:
        assert self._db is not None
        raw = json.dumps(state, separators=(",", ":"), allow_nan=False)
        with self._db:
            self._db.execute("UPDATE state SET body=? WHERE id=1", (raw,))
            if event is not None:
                self._db.execute("INSERT INTO transitions(stamp,event,body) VALUES (?,?,?)", (stamp, event, raw))

    async def write(self, state: dict[str, Any], stamp: int, event: str | None = None) -> None:
        await self._io(self._write, state, stamp, event)
