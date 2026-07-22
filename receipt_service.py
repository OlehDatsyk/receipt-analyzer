"""Application service layer: orchestrates receipt upload use cases.

This module contains no framework code (no FastAPI, no SQL) — it simply
coordinates the OCR service and the repository, which is the essence of
Clean Architecture's "use case" layer.
"""

from __future__ import annotations

import logging

from database import ReceiptRepository
from exceptions import InvalidFileError, ReceiptNotFoundError
from models import ReceiptListItem, ReceiptRecord
from ocr_service import OCRService

logger = logging.getLogger(__name__)

ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}


class ReceiptService:
    """Coordinates receipt analysis, persistence, and retrieval."""

    def __init__(
        self,
        repository: ReceiptRepository | None = None,
        ocr_service: OCRService | None = None,
    ) -> None:
        self._repository = repository or ReceiptRepository()
        self._ocr_service = ocr_service or OCRService()

    def process_upload(self, filename: str, content: bytes, mime_type: str) -> ReceiptRecord:
        """Validate, analyze, and persist an uploaded receipt image."""

        if mime_type not in ALLOWED_MIME_TYPES:
            raise InvalidFileError(
                f"Unsupported file type '{mime_type}'. "
                f"Allowed types: {', '.join(sorted(ALLOWED_MIME_TYPES))}."
            )
        if not content:
            raise InvalidFileError("Uploaded file is empty.")

        logger.info("Processing receipt upload: '%s' (%d bytes)", filename, len(content))
        extraction = self._ocr_service.analyze_receipt(content, mime_type)
        record = self._repository.save(filename, extraction)
        logger.info("Receipt saved with id=%d", record.id)
        return record

    def get_receipt(self, receipt_id: int) -> ReceiptRecord:
        record = self._repository.get(receipt_id)
        if record is None:
            raise ReceiptNotFoundError(f"Receipt {receipt_id} not found.")
        return record

    def list_receipts(self, limit: int = 100, offset: int = 0) -> list[ReceiptListItem]:
        return self._repository.list_all(limit=limit, offset=offset)

    def delete_receipt(self, receipt_id: int) -> None:
        deleted = self._repository.delete(receipt_id)
        if not deleted:
            raise ReceiptNotFoundError(f"Receipt {receipt_id} not found.")
