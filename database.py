"""SQLite connection and transaction management."""
import sqlite3
from contextlib import contextmanager, closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "db.sqlite"


@contextmanager
def transaction(write=False):
    with closing(sqlite3.connect(DB, timeout=10)) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        with conn:
            conn.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield conn
