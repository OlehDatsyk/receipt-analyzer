"""Export service: converts receipt records into downloadable JSON/CSV."""

from __future__ import annotations

import csv
import io

from models import ReceiptRecord


class ExportService:
    """Formats a ``ReceiptRecord`` for export in various file formats."""

    @staticmethod
    def to_json(record: ReceiptRecord) -> str:
        """Return a pretty-printed JSON representation of the receipt."""

        return record.model_dump_json(indent=2)

    @staticmethod
    def to_csv(record: ReceiptRecord) -> str:
        """Return a CSV representation with a summary section and line items."""

        buffer = io.StringIO()
        writer = csv.writer(buffer)
        e = record.extraction

        writer.writerow(["Field", "Value"])
        writer.writerow(["Receipt ID", record.id])
        writer.writerow(["Filename", record.filename])
        writer.writerow(["Uploaded At (UTC)", record.created_at.isoformat()])
        writer.writerow(["Merchant Name", e.merchant_name or ""])
        writer.writerow(["Merchant Address", e.merchant_address or ""])
        writer.writerow(["Receipt Date", e.receipt_date or ""])
        writer.writerow(["Receipt Time", e.receipt_time or ""])
        writer.writerow(["Currency", e.currency or ""])
        writer.writerow(["Subtotal", _fmt(e.subtotal)])
        writer.writerow(["Tax Amount", _fmt(e.tax_amount)])
        writer.writerow(["Tax Rate (%)", _fmt(e.tax_rate_percent)])
        writer.writerow(["Tip Amount", _fmt(e.tip_amount)])
        writer.writerow(["Total Amount", _fmt(e.total_amount)])
        writer.writerow(["Payment Method", e.payment_method or ""])
        writer.writerow(["Category", e.category or ""])
        writer.writerow(["Confidence Notes", e.confidence_notes or ""])
        writer.writerow([])
        writer.writerow(["Line Items"])
        writer.writerow(["Description", "Quantity", "Unit Price", "Total Price"])
        for item in e.line_items:
            writer.writerow(
                [item.description, _fmt(item.quantity), _fmt(item.unit_price), _fmt(item.total_price)]
            )

        return buffer.getvalue()


def _fmt(value: float | None) -> str:
    return "" if value is None else str(value)
