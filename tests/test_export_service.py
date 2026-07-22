"""Unit tests for the export service."""

from __future__ import annotations

import json
from datetime import datetime, timezone

from export_service import ExportService
from models import LineItem, ReceiptExtraction, ReceiptRecord


def _sample_record() -> ReceiptRecord:
    extraction = ReceiptExtraction(
        merchant_name="Green Grocer",
        receipt_date="2026-01-15",
        currency="USD",
        subtotal=10.0,
        tax_amount=0.8,
        total_amount=10.8,
        line_items=[
            LineItem(description="Apples", quantity=2, unit_price=1.5, total_price=3.0),
            LineItem(description="Bread", quantity=1, unit_price=4.0, total_price=4.0),
        ],
    )
    return ReceiptRecord(
        id=42, filename="receipt.jpg", created_at=datetime.now(timezone.utc), extraction=extraction
    )


def test_to_json_contains_expected_fields() -> None:
    record = _sample_record()
    payload = ExportService.to_json(record)
    data = json.loads(payload)
    assert data["id"] == 42
    assert data["extraction"]["merchant_name"] == "Green Grocer"
    assert len(data["extraction"]["line_items"]) == 2


def test_to_csv_contains_header_and_items() -> None:
    record = _sample_record()
    csv_text = ExportService.to_csv(record)
    assert "Merchant Name,Green Grocer" in csv_text
    assert "Apples" in csv_text
    assert "Bread" in csv_text
    assert "Line Items" in csv_text
