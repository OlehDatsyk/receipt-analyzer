"""SQLite persistence layer (repository pattern).

This module isolates all raw SQL and database access behind the
``ReceiptRepository`` class. The rest of the application never touches
``sqlite3`` directly, which makes it trivial to swap the storage backend
later (e.g. PostgreSQL) without touching business logic.
"""

from __future__ import annotations

import logging
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Iterator, Optional

from config import get_settings
from models import ReceiptExtraction, ReceiptListItem, ReceiptRecord

logger = logging.getLogger(__name__)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS receipts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    created_at TEXT NOT NULL,
    extraction_json TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_receipts_created_at ON receipts (created_at DESC);
"""


class ReceiptRepository:
    """Data access layer for the ``receipts`` table."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        settings = get_settings()
        self._db_path = db_path or settings.database_path
        self._init_db()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(_SCHEMA)
        logger.info("Database ready at '%s'", self._db_path)

    def save(self, filename: str, extraction: ReceiptExtraction) -> ReceiptRecord:
        """Persist a new receipt extraction and return the full record."""

        created_at = datetime.now(timezone.utc)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO receipts (filename, created_at, extraction_json) "
                "VALUES (?, ?, ?)",
                (filename, created_at.isoformat(), extraction.model_dump_json()),
            )
            new_id = cursor.lastrowid
        return ReceiptRecord(
            id=new_id, filename=filename, created_at=created_at, extraction=extraction
        )

    def get(self, receipt_id: int) -> Optional[ReceiptRecord]:
        """Fetch a single receipt by id, or ``None`` if it does not exist."""

        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM receipts WHERE id = ?", (receipt_id,)
            ).fetchone()
        if row is None:
            return None
        return self._row_to_record(row)

    def list_all(self, limit: int = 100, offset: int = 0) -> list[ReceiptListItem]:
        """Return summarized receipts, most recent first."""

        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM receipts ORDER BY id DESC LIMIT ? OFFSET ?",
                (limit, offset),
            ).fetchall()

        items: list[ReceiptListItem] = []
        for row in rows:
            extraction = ReceiptExtraction.model_validate_json(row["extraction_json"])
            items.append(
                ReceiptListItem(
                    id=row["id"],
                    filename=row["filename"],
                    created_at=datetime.fromisoformat(row["created_at"]),
                    merchant_name=extraction.merchant_name,
                    total_amount=extraction.total_amount,
                    currency=extraction.currency,
                    receipt_date=extraction.receipt_date,
                )
            )
        return items

    def delete(self, receipt_id: int) -> bool:
        """Delete a receipt by id. Returns ``True`` if a row was removed."""

        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM receipts WHERE id = ?", (receipt_id,))
        return cursor.rowcount > 0

    def count(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS c FROM receipts").fetchone()
        return int(row["c"])

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> ReceiptRecord:
        extraction = ReceiptExtraction.model_validate_json(row["extraction_json"])
        return ReceiptRecord(
            id=row["id"],
            filename=row["filename"],
            created_at=datetime.fromisoformat(row["created_at"]),
            extraction=extraction,
        )
