"""SQLite storage outside the Git working tree."""
import os
import sqlite3
from pathlib import Path

from .models import Repository, validate_branch, validate_interval


def default_data_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA")
    return Path(base) / "GitAutoSync" if base else Path.home() / ".git-auto-sync"


class RepositoryStore:
    def __init__(self, database_path: Path | None = None):
        self.path = Path(database_path) if database_path else default_data_dir() / "git-auto-sync.db"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS repositories (
                    id INTEGER PRIMARY KEY,
                    path TEXT NOT NULL UNIQUE,
                    branch TEXT NOT NULL,
                    enabled INTEGER NOT NULL DEFAULT 1,
                    interval_seconds INTEGER NOT NULL DEFAULT 30
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS activity (
                    id INTEGER PRIMARY KEY,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    repository_id INTEGER,
                    message TEXT NOT NULL
                )
            """)

    def _connect(self):
        return sqlite3.connect(self.path)

    def list(self) -> list[Repository]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id,path,branch,enabled,interval_seconds FROM repositories ORDER BY id"
            ).fetchall()
        return [Repository(row[0], row[1], row[2], bool(row[3]), row[4]) for row in rows]

    def add(self, path: str, branch: str = "main", interval_seconds: int = 30) -> int:
        branch = validate_branch(branch)
        interval_seconds = validate_interval(interval_seconds)
        normalized = str(Path(path).expanduser().resolve())
        if not Path(normalized).is_dir():
            raise ValueError("A pasta selecionada não existe.")
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO repositories(path,branch,interval_seconds) VALUES (?,?,?)",
                (normalized, branch, interval_seconds),
            )
            return int(cursor.lastrowid)

    def remove(self, repository_id: int) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM repositories WHERE id=?", (repository_id,))

    def log(self, message: str, repository_id: int | None = None) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO activity(repository_id,message) VALUES (?,?)",
                (repository_id, message),
            )

    def configure(self, repository_id: int, enabled: bool, interval_seconds: int) -> None:
        with self._connect() as conn:
            conn.execute("UPDATE repositories SET enabled=?, interval_seconds=? WHERE id=?",
                         (int(enabled), validate_interval(interval_seconds), repository_id))

    def history(self) -> "list[tuple]":
        with self._connect() as conn:
            return conn.execute("SELECT created_at,message FROM activity ORDER BY id DESC LIMIT 100").fetchall()
