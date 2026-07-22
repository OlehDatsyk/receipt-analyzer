"""Unit tests for domain models."""

from __future__ import annotations

from datetime import datetime, timezone

from models import LineItem, ReceiptExtraction, ReceiptRecord


def test_line_item_optional_fields_default_none() -> None:
    item = LineItem(description="Coffee")
    assert item.quantity is None
    assert item.unit_price is None
    assert item.total_price is None


def test_receipt_extraction_defaults() -> None:
    extraction = ReceiptExtraction()
    assert extraction.merchant_name is None
    assert extraction.line_items == []


def test_receipt_extraction_with_line_items() -> None:
    extraction = ReceiptExtraction(
        merchant_name="Coffee Shop",
        currency="USD",
        total_amount=12.5,
        line_items=[LineItem(description="Latte", quantity=1, unit_price=4.5, total_price=4.5)],
    )
    assert extraction.merchant_name == "Coffee Shop"
    assert len(extraction.line_items) == 1
    assert extraction.line_items[0].description == "Latte"


def test_receipt_record_round_trip_json() -> None:
    extraction = ReceiptExtraction(merchant_name="Test Store", total_amount=9.99)
    record = ReceiptRecord(
        id=1, filename="test.jpg", created_at=datetime.now(timezone.utc), extraction=extraction
    )
    payload = record.model_dump_json()
    restored = ReceiptRecord.model_validate_json(payload)
    assert restored.extraction.merchant_name == "Test Store"
    assert restored.id == 1
