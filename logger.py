"""Centralized logging configuration for the application.

Call ``configure_logging()`` once at process startup (done in ``main.py``).
All modules should then use ``logging.getLogger(__name__)`` to emit logs.
"""

from __future__ import annotations

import logging
import sys

from config import get_settings


def configure_logging() -> None:
    """Configure root logging handlers, level, and format.

    The log level is controlled by the ``LOG_LEVEL`` environment variable
    (default ``INFO``). Noisy third-party loggers are quieted to ``WARNING``.
    """

    settings = get_settings()
    level = getattr(logging, settings.log_level.upper(), logging.INFO)

    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True,
    )

    # Quiet down noisy third-party libraries.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.INFO)
