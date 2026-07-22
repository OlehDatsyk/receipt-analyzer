"""Custom exception hierarchy for the Receipt Analyzer application.

Using explicit domain exceptions (instead of raising HTTPException deep in
the service layer) keeps business logic decoupled from the web framework,
in line with Clean Architecture principles. The API layer (``routes.py``)
is responsible for translating these into appropriate HTTP responses.
"""

from __future__ import annotations


class ReceiptAnalyzerError(Exception):
    """Base class for all application-specific errors."""


class InvalidFileError(ReceiptAnalyzerError):
    """Raised when an uploaded file is missing, empty, or an unsupported type."""


class OCRProcessingError(ReceiptAnalyzerError):
    """Raised when the AI vision model fails to process or return valid data."""


class ReceiptNotFoundError(ReceiptAnalyzerError):
    """Raised when a requested receipt does not exist in the database."""
