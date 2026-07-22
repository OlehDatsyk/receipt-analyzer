"""AI vision service: OCR and structured receipt understanding.

This module wraps the OpenAI Responses API's structured-output image
understanding capability. Instead of a two-step "OCR then parse text"
pipeline, the vision model reads the receipt image directly and returns
data that already conforms to the ``ReceiptExtraction`` Pydantic schema,
which is both simpler and more accurate for messy real-world receipts.
"""

from __future__ import annotations

import base64
import logging

from openai import OpenAI, OpenAIError

from config import get_settings
from exceptions import OCRProcessingError
from models import ReceiptExtraction

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """You are an expert financial document analyst specializing in \
optical character recognition (OCR) and structured data extraction from retail, \
restaurant, and service receipts.

Carefully read every region of the receipt image, including small print, \
totals, and handwritten annotations. Extract the following, following these rules:

- Dates must be normalized to ISO 8601 (YYYY-MM-DD) when the year is present or \
inferable; otherwise leave the date null.
- Times must be normalized to 24-hour HH:MM format when present.
- All monetary amounts must be plain numbers (no currency symbols, no thousands \
separators).
- Detect the currency from symbols, currency codes, or store locale (e.g. "$" \
in a US context -> USD, "£" -> GBP, "€" -> EUR). If genuinely undeterminable, \
leave it null.
- Include every distinct purchased line item you can identify, with its \
quantity and prices where shown.
- If a field is not present on the receipt or cannot be confidently determined, \
return null for that field rather than guessing.
- Use the confidence_notes field to flag blurry text, cropped totals, or any \
other ambiguity that affected extraction quality.
- Classify the purchase into a concise business category such as Groceries, \
Restaurant, Cafe, Fuel, Retail, Pharmacy, Travel, Entertainment, or Other."""

_USER_PROMPT = "Extract all structured data from this receipt image."


class OCRService:
    """Performs AI-powered OCR and structured extraction on receipt images."""

    def __init__(self) -> None:
        settings = get_settings()
        self._model = settings.openai_model
        # The client is created lazily (see `_get_client`) so that importing
        # this module or starting the app does not require an API key to
        # already be configured. This lets the server boot and serve the
        # frontend even before `.env` is fully set up; a clear error is
        # only raised once the user actually tries to analyze a receipt.
        self._client: OpenAI | None = None

    def _get_client(self) -> OpenAI:
        if self._client is None:
            settings = get_settings()
            self._client = OpenAI(api_key=settings.openai_api_key or "not-configured")
        return self._client

    def analyze_receipt(self, image_bytes: bytes, mime_type: str) -> ReceiptExtraction:
        """Send a receipt image to the OpenAI Responses API and parse the result.

        Args:
            image_bytes: Raw bytes of the uploaded image.
            mime_type: The image's MIME type (e.g. "image/jpeg").

        Returns:
            A validated ``ReceiptExtraction`` instance.

        Raises:
            OCRProcessingError: If the API call fails or returns unparsable data.
        """

        settings = get_settings()
        if not settings.openai_api_key:
            raise OCRProcessingError(
                "OPENAI_API_KEY is not configured. Add it to your .env file."
            )

        data_url = self._to_data_url(image_bytes, mime_type)
        client = self._get_client()

        try:
            response = client.responses.parse(
                model=self._model,
                input=[
                    {
                        "role": "system",
                        "content": _SYSTEM_PROMPT,
                    },
                    {
                        "role": "user",
                        "content": [
                            {"type": "input_text", "text": _USER_PROMPT},
                            {"type": "input_image", "image_url": data_url},
                        ],
                    },
                ],
                text_format=ReceiptExtraction,
            )
        except OpenAIError as exc:
            logger.exception("OpenAI API error during receipt analysis")
            raise OCRProcessingError(f"AI vision analysis failed: {exc}") from exc
        except Exception as exc:  # noqa: BLE001 - surface unexpected SDK errors clearly
            logger.exception("Unexpected error during receipt analysis")
            raise OCRProcessingError(f"Unexpected error during analysis: {exc}") from exc

        parsed = response.output_parsed
        if parsed is None:
            raise OCRProcessingError(
                "The AI model did not return parsable structured data. "
                "Try a clearer or better-lit image."
            )
        return parsed

    @staticmethod
    def _to_data_url(image_bytes: bytes, mime_type: str) -> str:
        encoded = base64.b64encode(image_bytes).decode("utf-8")
        return f"data:{mime_type};base64,{encoded}"
