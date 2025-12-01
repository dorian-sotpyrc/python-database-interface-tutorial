from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, List, Optional


@dataclass
class Record:
    """Simple container for a row in the `records` table."""
    id: int
    name: str
    value: float
    created_at: str

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "Record":
        return cls(
            id=row["id"],
            name=row["name"],
            value=row["value"],
            created_at=row["created_at"],
        )


class DatabaseInterface:
    """
    Thin wrapper around SQLite3 with a simple `records` table and
    convenience methods for CRUD operations.

    This is deliberately small and readable so it works as a teaching example.
    """

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        # Ensure parent directory exists (useful if pointing into a subfolder)
        if self.db_path.parent != Path("."):
            self.db_path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def get_connection(self) -> Iterable[sqlite3.Connection]:
        """
        Context-managed connection that automatically commits on success
        and rolls back on error.
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def create_table_if_not_exists(self) -> None:
        """
        Create the `records` table if it does not exist yet.

        We allow explicit IDs because we sometimes load from a CSV with an `id` column.
        """
        sql = """
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            value REAL NOT NULL,
            created_at TEXT NOT NULL
        )
        """
        with self.get_connection() as conn:
            conn.execute(sql)

    # ------------------------------------------------------------------
    # Low-level helpers
    # ------------------------------------------------------------------
    def execute(self, sql: str, params: Optional[Iterable[Any]] = None) -> int:
        """
        Execute a write statement (INSERT/UPDATE/DELETE) and return lastrowid.
        """
        with self.get_connection() as conn:
            cur = conn.execute(sql, params or [])
            return cur.lastrowid or 0

    def fetch_one(
        self,
        sql: str,
        params: Optional[Iterable[Any]] = None,
    ) -> Optional[sqlite3.Row]:
        with self.get_connection() as conn:
            cur = conn.execute(sql, params or [])
            row = cur.fetchone()
            return row

    def fetch_all(
        self,
        sql: str,
        params: Optional[Iterable[Any]] = None,
    ) -> List[sqlite3.Row]:
        with self.get_connection() as conn:
            cur = conn.execute(sql, params or [])
            rows = cur.fetchall()
            return list(rows)

    # ------------------------------------------------------------------
    # CRUD for `records`
    # ------------------------------------------------------------------
    def create_record(
        self,
        name: str,
        value: float,
        created_at: Optional[str] = None,
        *,
        id_override: Optional[int] = None,
    ) -> int:
        """
        Insert a new record.

        If `id_override` is provided, it will explicitly set the `id`
        (useful when seeding from CSV). Otherwise, SQLite assigns one.
        """
        if created_at is None:
            created_at = datetime.utcnow().date().isoformat()

        if id_override is None:
            sql = """
            INSERT INTO records (name, value, created_at)
            VALUES (?, ?, ?)
            """
            params = (name, value, created_at)
        else:
            sql = """
            INSERT INTO records (id, name, value, created_at)
            VALUES (?, ?, ?, ?)
            """
            params = (id_override, name, value, created_at)

        return self.execute(sql, params)

    def get_record(self, record_id: int) -> Optional[Record]:
        sql = "SELECT id, name, value, created_at FROM records WHERE id = ?"
        row = self.fetch_one(sql, (record_id,))
        return Record.from_row(row) if row else None

    def get_all_records(self, limit: Optional[int] = None) -> List[Record]:
        base_sql = "SELECT id, name, value, created_at FROM records ORDER BY id ASC"
        params: Iterable[Any] = []
        if limit is not None:
            base_sql += " LIMIT ?"
            params = (limit,)
        rows = self.fetch_all(base_sql, params)
        return [Record.from_row(r) for r in rows]

    def update_record(
        self,
        record_id: int,
        *,
        name: Optional[str] = None,
        value: Optional[float] = None,
    ) -> int:
        """
        Update `name` and/or `value` for a record.

        Returns the number of rows affected.
        """
        fields = []
        params: list[Any] = []
        if name is not None:
            fields.append("name = ?")
            params.append(name)
        if value is not None:
            fields.append("value = ?")
            params.append(value)

        if not fields:
            # Nothing to update
            return 0

        params.append(record_id)
        sql = f"UPDATE records SET {', '.join(fields)} WHERE id = ?"

        with self.get_connection() as conn:
            cur = conn.execute(sql, params)
            return cur.rowcount or 0

    def delete_record(self, record_id: int) -> int:
        """
        Delete a record by ID. Returns number of rows deleted.
        """
        with self.get_connection() as conn:
            cur = conn.execute("DELETE FROM records WHERE id = ?", (record_id,))
            return cur.rowcount or 0

    def delete_all_records(self) -> int:
        """
        Utility helper to clear the table (used by setup_db).
        """
        with self.get_connection() as conn:
            cur = conn.execute("DELETE FROM records")
            return cur.rowcount or 0
