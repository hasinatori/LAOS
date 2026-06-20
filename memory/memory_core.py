import os
import sqlite3
from pathlib import Path

from memory.models import MemoryEntry
from utils.logger import log


class Memory:
    def __init__(self, db_path: str = "memory/db.sqlite"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.init_db()

    def init_db(self) -> None:
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS memory (
                id INTEGER PRIMARY KEY,
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT ''
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS session_log (
                id INTEGER PRIMARY KEY,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        self.conn.commit()

    def store(self, key: str, value: str) -> None:
        entry = MemoryEntry.now(key, value)
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO memory (key, value, created_at) VALUES (?, ?, ?)",
            (entry.key, entry.value, entry.created_at),
        )
        self.conn.commit()
        log(f"Memory stored: {key}", "DEBUG")

    def get_context(self) -> list[tuple[str, str]]:
        cur = self.conn.cursor()
        cur.execute(
            "SELECT key, value FROM memory ORDER BY id DESC LIMIT 20"
        )
        return cur.fetchall()

    def log_message(self, role: str, content: str) -> None:
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO session_log (role, content, created_at) VALUES (?, ?, datetime('now'))",
            (role, content),
        )
        self.conn.commit()

    def recall(self, key: str) -> str | None:
        cur = self.conn.cursor()
        cur.execute(
            "SELECT value FROM memory WHERE key = ? ORDER BY id DESC LIMIT 1",
            (key,),
        )
        row = cur.fetchone()
        return row[0] if row else None

    def search_keys(self, fragment: str) -> list[tuple[str, str]]:
        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT key, value FROM memory
            WHERE key LIKE ?
            ORDER BY id DESC LIMIT 10
            """,
            (f"%{fragment}%",),
        )
        seen: set[str] = set()
        results: list[tuple[str, str]] = []
        for key, value in cur.fetchall():
            if key in seen:
                continue
            seen.add(key)
            results.append((key, value))
        return results

    def get_recent_messages(self, limit: int = 10) -> list[tuple[str, str]]:
        cur = self.conn.cursor()
        cur.execute(
            "SELECT role, content FROM session_log ORDER BY id DESC LIMIT ?",
            (limit,),
        )
        rows = cur.fetchall()
        return list(reversed(rows))

    def close(self) -> None:
        self.conn.close()
