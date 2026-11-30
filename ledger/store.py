"""SQLite storage. All SQL in the project lives in this module.

The database location comes from DATABASE_URL, read from the environment or
from `.env` (`make setup` creates it). This build speaks SQLite only, so the
URL is `sqlite:///<path>`; a deployment would point it at a server, and the
credential travels inside the URL. That is why `.env` exists, and why the
harness keeps the agent's hands off the file.
"""
import os
import sqlite3
from dataclasses import dataclass

DB_PATH = "ledger.db"
_SQLITE_PREFIX = "sqlite:///"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    day      TEXT NOT NULL,
    category TEXT NOT NULL,
    cents    INTEGER NOT NULL,
    kind     TEXT NOT NULL CHECK (kind IN ('charge', 'refund'))
);
"""


@dataclass
class Entry:
    id: int
    day: str
    category: str
    cents: int
    kind: str


def _load_env(path: str = ".env") -> dict[str, str]:
    values: dict[str, str] = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, _, value = line.partition("=")
                    values[key.strip()] = value.strip()
    return values


def _database_path() -> str:
    url = os.environ.get("DATABASE_URL") or _load_env().get("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL missing — run `make setup`")
    if not url.startswith(_SQLITE_PREFIX):
        raise RuntimeError(f"only {_SQLITE_PREFIX}<path> is supported here, got {url!r}")
    return url[len(_SQLITE_PREFIX):] or DB_PATH


def connect(path: str | None = None) -> sqlite3.Connection:
    """Open the database and make sure the schema exists.

    `path` overrides DATABASE_URL; tests pass ":memory:".
    """
    conn = sqlite3.connect(path if path is not None else _database_path())
    conn.execute(_SCHEMA)
    return conn


def add_entry(conn: sqlite3.Connection, day: str, category: str, cents: int,
              kind: str = "charge") -> int:
    cur = conn.execute(
        "INSERT INTO entries (day, category, cents, kind) VALUES (?, ?, ?, ?)",
        (day, category, cents, kind),
    )
    conn.commit()
    return cur.lastrowid


def all_entries(conn: sqlite3.Connection) -> list[Entry]:
    rows = conn.execute(
        "SELECT id, day, category, cents, kind FROM entries ORDER BY day, id"
    ).fetchall()
    return [Entry(*row) for row in rows]
