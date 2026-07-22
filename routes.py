"""FastAPI route definitions (presentation / interface adapter layer).

Routes are intentionally thin: they parse HTTP input, delegate to the
``ReceiptService`` / ``ExportService`` application layer, and translate
domain exceptions into HTTP responses.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from fastapi.responses import Response

from config import get_settings
from exceptions import InvalidFileError, OCRProcessingError, ReceiptNotFoundError
from export_service import ExportService
from models import HealthResponse, ReceiptListItem, ReceiptRecord, UploadResponse
from receipt_service import ReceiptService

logger = logging.getLogger(__name__)
router = APIRouter()

# Simple module-level singletons. For a larger app these would be provided
# via FastAPI's dependency-injection system (Depends), but a single-process
# receipt analyzer does not need that additional complexity.
_service = ReceiptService()
_exporter = ExportService()


@router.get("/api/health", response_model=HealthResponse, tags=["System"])
def health_check() -> HealthResponse:
    """Simple liveness/readiness probe."""

    return HealthResponse(status="ok", version="1.0.0")


@router.post(
    "/api/receipts",
    response_model=UploadResponse,
    status_code=201,
    tags=["Receipts"],
    summary="Upload and analyze a receipt image",
)
async def upload_receipt(file: UploadFile = File(...)) -> UploadResponse:
    """Upload a receipt image; the AI vision model extracts structured data."""

    settings = get_settings()
    content = await file.read()

    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds the maximum upload size of {settings.max_upload_size_mb} MB.",
        )

    try:
        record = _service.process_upload(
            filename=file.filename or "upload",
            content=content,
            mime_type=file.content_type or "",
        )
    except InvalidFileError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except OCRProcessingError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return UploadResponse(
        id=record.id,
        filename=record.filename,
        created_at=record.created_at,
        extraction=record.extraction,
    )


@router.get("/api/receipts", response_model=list[ReceiptListItem], tags=["Receipts"])
def list_receipts(
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[ReceiptListItem]:
    """Return a paginated history of previously analyzed receipts."""

    return _service.list_receipts(limit=limit, offset=offset)


@router.get("/api/receipts/{receipt_id}", response_model=ReceiptRecord, tags=["Receipts"])
def get_receipt(receipt_id: int) -> ReceiptRecord:
    """Fetch a single receipt's full extraction result by id."""

    try:
        return _service.get_receipt(receipt_id)
    except ReceiptNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete("/api/receipts/{receipt_id}", status_code=204, tags=["Receipts"])
def delete_receipt(receipt_id: int) -> Response:
    """Delete a receipt from history."""

    try:
        _service.delete_receipt(receipt_id)
    except ReceiptNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return Response(status_code=204)


@router.get("/api/receipts/{receipt_id}/export/json", tags=["Export"])
def export_json(receipt_id: int) -> Response:
    """Download a receipt's extraction result as a JSON file."""

    try:
        record = _service.get_receipt(receipt_id)
    except ReceiptNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    payload = _exporter.to_json(record)
    return Response(
        content=payload,
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="receipt_{receipt_id}.json"'},
    )


@router.get("/api/receipts/{receipt_id}/export/csv", tags=["Export"])
def export_csv(receipt_id: int) -> Response:
    """Download a receipt's extraction result as a CSV file."""

    try:
        record = _service.get_receipt(receipt_id)
    except ReceiptNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    payload = _exporter.to_csv(record)
    return Response(
        content=payload,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="receipt_{receipt_id}.csv"'},
    )
