"""Application entrypoint.

Run directly with:
    python main.py

Or with the uvicorn CLI (recommended for development, enables auto-reload):
    uvicorn main:app --reload
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from config import get_settings
from logger import configure_logging
from routes import router

configure_logging()
logger = logging.getLogger(__name__)

settings = get_settings()
BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Application startup/shutdown hook (modern replacement for on_event)."""

    logger.info(
        "Receipt Analyzer starting | env=%s | model=%s | host=%s | port=%d",
        settings.app_env,
        settings.openai_model,
        settings.host,
        settings.port,
    )
    if not settings.openai_api_key:
        logger.warning(
            "OPENAI_API_KEY is not set. Receipt uploads will fail until it is "
            "configured in your .env file."
        )
    yield
    logger.info("Receipt Analyzer shutting down.")


app = FastAPI(
    title="Receipt Analyzer",
    description=(
        "Enterprise-grade AI Receipt Analyzer. Uses the OpenAI Responses API "
        "vision model to perform OCR and structured data extraction on "
        "receipt images (merchant, date, currency, tax, line items, totals)."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
app.include_router(router)


@app.get("/", include_in_schema=False)
def serve_index() -> FileResponse:
    """Serve the single-page frontend."""

    return FileResponse(str(BASE_DIR / "templates" / "index.html"))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=(settings.app_env == "development"),
    )
