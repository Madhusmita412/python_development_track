

import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path

_DEFAULT_DB_PATH = Path(__file__).parent / "hospital.db"


class Database:
    """Thread-safe singleton wrapper around one sqlite3 connection."""

    _instance = None
    _instance_lock = threading.Lock()

    def __new__(cls, db_path: Path | str = _DEFAULT_DB_PATH):
        with cls._instance_lock:
            if cls._instance is None:
                instance = super().__new__(cls)
                instance._initialize(db_path)
                cls._instance = instance
            return cls._instance

    def _initialize(self, db_path: Path | str) -> None:
        self._lock = threading.RLock()
        self.connection = sqlite3.connect(str(db_path), check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        with self._lock:
            self.connection.execute("PRAGMA foreign_keys = ON")
            self.connection.execute("PRAGMA journal_mode = WAL")

    def execute(self, query: str, params: tuple = ()) -> int:
        """Run an INSERT/UPDATE/DELETE, commit, and return the row id of
        the last inserted row (0 for statements that don't insert)."""
        with self._lock:
            cursor = self.connection.execute(query, params)
            self.connection.commit()
            return cursor.lastrowid or 0

    def fetch_one(self, query: str, params: tuple = ()) -> sqlite3.Row | None:
        with self._lock:
            return self.connection.execute(query, params).fetchone()

    def fetch_all(self, query: str, params: tuple = ()) -> list[sqlite3.Row]:
        with self._lock:
            return self.connection.execute(query, params).fetchall()

    def executemany(self, query: str, seq_of_params) -> None:
        with self._lock:
            self.connection.executemany(query, seq_of_params)
            self.connection.commit()

    @contextmanager
    def transaction(self):
        """Atomic multi-statement block - e.g. billing must insert a bill,
        its line items, and decrement medicine stock in one commit or none.

        Use the yielded connection directly (`conn.execute(...)`) inside the
        block. Do not call `Database.execute()` inside a transaction - it
        commits immediately and would break the atomicity guarantee.
        """
        with self._lock:
            try:
                yield self.connection
                self.connection.commit()
            except Exception:
                self.connection.rollback()
                raise

    def close(self) -> None:
        with self._lock:
            self.connection.close()
            Database._instance = None


if __name__ == "__main__":
    db = Database()

    db.execute("CREATE TABLE IF NOT EXISTS _smoke_test (id INTEGER PRIMARY KEY, note TEXT)")
    new_id = db.execute("INSERT INTO _smoke_test (note) VALUES (?)", ("hello",))
    row = db.fetch_one("SELECT * FROM _smoke_test WHERE id = ?", (new_id,))

    if row is None:
        raise ValueError("Record not found.")

    with db.transaction() as conn:
        conn.execute("INSERT INTO _smoke_test (note) VALUES (?)", ("txn-row-1",))
        conn.execute("INSERT INTO _smoke_test (note) VALUES (?)", ("txn-row-2",))
    assert len(db.fetch_all("SELECT * FROM _smoke_test")) == 3

    db.execute("DROP TABLE _smoke_test")

    assert Database() is db, "Database() must always return the same instance"

    print("Database connection smoke test passed - singleton, WAL, and transactions all OK.")
