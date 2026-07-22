"""Domain and API models for the Receipt Analyzer application.

These Pydantic v2 models serve three purposes:
1. Define the strict JSON schema requested from the OpenAI Responses API
   (``ReceiptExtraction`` and ``LineItem``).
2. Represent persisted records returned from the database layer.
3. Serve as FastAPI request/response schemas for automatic OpenAPI docs.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class LineItem(BaseModel):
    """A single purchased item extracted from a receipt."""

    model_config = ConfigDict(extra="forbid")

    description: str = Field(description="Name or description of the purchased item.")
    quantity: Optional[float] = Field(
        default=None, description="Quantity purchased, if shown on the receipt."
    )
    unit_price: Optional[float] = Field(
        default=None, description="Price per single unit, if shown on the receipt."
    )
    total_price: Optional[float] = Field(
        default=None, description="Total price for this line item (quantity * unit_price)."
    )


class ReceiptExtraction(BaseModel):
    """Structured data extracted from a receipt image by the AI vision model.

    Every field except ``line_items`` is optional because not every receipt
    contains every piece of information (e.g. some receipts omit tax or tip).
    """

    model_config = ConfigDict(extra="forbid")

    merchant_name: Optional[str] = Field(
        default=None, description="Name of the store, restaurant, or business."
    )
    merchant_address: Optional[str] = Field(
        default=None, description="Street address of the merchant, if printed on the receipt."
    )
    receipt_date: Optional[str] = Field(
        default=None, description="Date of purchase in ISO 8601 format (YYYY-MM-DD)."
    )
    receipt_time: Optional[str] = Field(
        default=None, description="Time of purchase in 24-hour HH:MM format, if available."
    )
    currency: Optional[str] = Field(
        default=None, description="ISO 4217 currency code, e.g. USD, EUR, GBP."
    )
    subtotal: Optional[float] = Field(
        default=None, description="Sum of line items before tax and tip."
    )
    tax_amount: Optional[float] = Field(default=None, description="Total tax charged.")
    tax_rate_percent: Optional[float] = Field(
        default=None, description="Effective tax rate as a percentage, if determinable."
    )
    tip_amount: Optional[float] = Field(default=None, description="Gratuity/tip amount, if any.")
    total_amount: Optional[float] = Field(
        default=None, description="Final total amount charged, including tax and tip."
    )
    payment_method: Optional[str] = Field(
        default=None, description="Payment method used, e.g. Visa, Cash, Mastercard."
    )
    line_items: list[LineItem] = Field(
        default_factory=list, description="Individual purchased items."
    )
    category: Optional[str] = Field(
        default=None,
        description="Business category, e.g. Groceries, Restaurant, Fuel, Retail, Travel.",
    )
    confidence_notes: Optional[str] = Field(
        default=None,
        description="Notes on OCR ambiguity, low-quality regions, or uncertain fields.",
    )


class ReceiptRecord(BaseModel):
    """A fully persisted receipt, as stored in and returned from the database."""

    id: int
    filename: str
    created_at: datetime
    extraction: ReceiptExtraction


class ReceiptListItem(BaseModel):
    """A lightweight summary of a receipt, used for history listings."""

    id: int
    filename: str
    created_at: datetime
    merchant_name: Optional[str] = None
    total_amount: Optional[float] = None
    currency: Optional[str] = None
    receipt_date: Optional[str] = None


class UploadResponse(BaseModel):
    """Response returned after successfully analyzing an uploaded receipt."""

    id: int
    filename: str
    created_at: datetime
    extraction: ReceiptExtraction


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    version: str


class ErrorResponse(BaseModel):
    """Standard error response body."""

    detail: str
