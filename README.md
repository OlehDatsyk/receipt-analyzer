# Receipt Analyzer

An enterprise-grade, AI-powered receipt analysis system. Upload a photo of a
receipt and get back structured, machine-readable data - merchant, date,
currency, tax, line items, and total - extracted directly from the image by
an AI vision model, no manual data entry required.

[![CI](https://github.com/OlehDatsyk/receipt-analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/OlehDatsyk/receipt-analyzer/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12%2B-blue)
![FastAPI](https://img.shields.io/badge/framework-FastAPI-009688)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

> New to Python, VS Code, or APIs? Read **[INSTRUCTION.md](INSTRUCTION.md)**
> instead - it is a complete, zero-assumptions setup guide.

---

## Table of Contents

- [What This Project Does](#what-this-project-does)
- [How It Works: OCR & Vision AI](#how-it-works-ocr--vision-ai)
- [Features](#features)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [API Reference](#api-reference)
- [Testing](#testing)
- [Security Notes](#security-notes)
- [License](#license)

---

## What This Project Does

Traditional receipt OCR pipelines are two stages: extract raw text, then use
brittle regular expressions or rules to guess which numbers are the total,
which line is the merchant name, and so on. That approach breaks constantly
because receipts from different stores, countries, and printers all look
different.

Receipt Analyzer instead sends the receipt image directly to an AI vision
model and asks it to return **structured data that already matches a defined
schema** (merchant, date, currency, tax, totals, and a list of line items).
The model reads the image the way a person would - understanding layout,
context, and typography - rather than pattern-matching on raw text.

## How It Works: OCR & Vision AI

**OCR (Optical Character Recognition)** is the general term for turning an
image of text into machine-readable text. **Vision AI**, as used here, goes
a step further: a multimodal large language model reads the image and
reasons about *what the text means*, not just what characters are present.

This project uses the **OpenAI Responses API** with image input:

1. The uploaded receipt image is base64-encoded and sent to the model as an
   `input_image` content block, alongside a system prompt describing exactly
   what a financial-document analyst should look for.
2. The model is asked to return output conforming to a strict Pydantic
   schema (`ReceiptExtraction`) via the Responses API's structured-output
   parsing (`client.responses.parse(..., text_format=ReceiptExtraction)`).
3. The API guarantees the response matches the schema's shape, so the
   application never has to write fragile parsing code for the model's
   output - it receives a validated Python object directly.

This single-pass "vision-to-structured-data" approach is what modern
**Receipt Understanding** systems use in production: it is more robust to
low-quality photos, handwritten totals, and unusual receipt layouts than
classic template-based OCR.

## Features

| Feature             | Description                                                          |
| -------------------- | --------------------------------------------------------------------|
| Receipt Upload       | Drag-and-drop or click-to-select image upload (JPEG, PNG, WebP, GIF)|
| OCR                  | Full text understanding of the receipt image via AI vision          |
| Merchant Detection   | Store/business name and address                                     |
| Date Detection       | Purchase date, normalized to ISO 8601                               |
| Currency Detection   | ISO 4217 currency code inferred from symbols/locale                 |
| Tax Detection        | Tax amount and effective tax rate                                   |
| Line Items           | Individual purchased items with quantity and price                  |
| Total Amount         | Subtotal, tax, tip, and final total                                 |
| Export JSON          | Download the full structured result as a `.json` file               |
| Export CSV           | Download a spreadsheet-friendly `.csv` file                         |
| History              | Browse, reopen, and delete previously analyzed receipts             |
| Dark Mode            | Toggleable dark/light theme, saved to your browser                  |

## Architecture

The backend follows **Clean Architecture**: dependencies point inward, and
business logic has no knowledge of FastAPI or SQLite.

```
┌──────────────────────────────────────────────────────────────┐
│  Presentation Layer            routes.py, static/, templates/│
│  (HTTP, JSON, HTML/CSS/JS)                                   │
├──────────────────────────────────────────────────────────────┤
│  Application Layer             receipt_service.py            │
│  (use cases / orchestration)   export_service.py             │
├──────────────────────────────────────────────────────────────┤
│  Domain Layer                  models.py                     │
│  (entities & schemas)          exceptions.py                 │
├──────────────────────────────────────────────────────────────┤
│  Infrastructure Layer          ocr_service.py (OpenAI API)   │
│  (external systems)            database.py   (SQLite)        │
└──────────────────────────────────────────────────────────────┘
```

- **`models.py`** - Pydantic v2 domain models. `ReceiptExtraction` doubles as
  both the JSON schema requested from the AI model and the API response
  schema, so there is exactly one source of truth for "what a receipt is."
- **`ocr_service.py`** - Talks to the OpenAI Responses API. Nothing else in
  the codebase imports the `openai` package directly.
- **`database.py`** - A repository class wrapping SQLite. No raw SQL exists
  outside this file.
- **`receipt_service.py`** - The use-case layer: validates uploads,
  delegates to `OCRService`, and persists results via `ReceiptRepository`.
  Contains zero FastAPI or SQL code.
- **`export_service.py`** - Pure functions that turn a `ReceiptRecord` into
  JSON or CSV text.
- **`routes.py`** - Thin FastAPI route handlers that translate HTTP
  requests into service calls and domain exceptions into HTTP responses.
- **`main.py`** - Application composition root: wires up middleware,
  static files, and routers.

This separation means the OCR provider or database could be swapped without
touching business logic, and business logic can be unit-tested without
spinning up a web server (see `tests/`).

## Project Structure

```
receipt-analyzer/
├── main.py # FastAPI app entrypoint
├── routes.py # API route handlers
├── receipt_service.py # Use-case orchestration
├── ocr_service.py # OpenAI Responses API vision integration
├── export_service.py # JSON/CSV export logic
├── database.py # SQLite repository
├── models.py # Pydantic v2 domain & API models
├── config.py # Environment-based settings
├── logger.py # Logging configuration
├── exceptions.py # Domain exception hierarchy
├── static/
│   ├── style.css # Dark/light theme styling
│   └── app.js # Frontend logic (vanilla JS)
├── templates/
│   └── index.html # Single-page frontend
├── tests/
│   ├── conftest.py
│   ├── test_models.py
│   ├── test_database.py
│   └── test_export_service.py
├── requirements.txt
├── requirements-dev.txt
├── .env.example
├── .gitignore
├── Start App.bat # Windows one-click launcher
├── Start App (Mac).command # macOS one-click launcher
├── INSTRUCTION.md # Beginner-friendly setup guide
├── README.md
└── LICENSE
```

## Installation

**Prerequisites:** Python 3.12+, an OpenAI API key.

```bash
# 1. Clone the repository
git clone https://github.com/your-username/receipt-analyzer.git
cd receipt-analyzer

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate # macOS/Linux
venv\Scripts\activate # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# then edit .env and set OPENAI_API_KEY

# 5. Run the app
python main.py
```

Then open **http://127.0.0.1:8000** in your browser.

Windows and macOS users can instead double-click `Start App.bat` or
`Start App (Mac).command`, which automate all of the steps above.

For a complete, beginner-friendly walkthrough (including installing Python
and VS Code from scratch), see **[INSTRUCTION.md](INSTRUCTION.md)**.

## Configuration

All configuration is via environment variables, loaded from `.env`:

| Variable              | Default         | Description                                      |
| ---------------------- | --------------- | ------------------------------------------------|
| `OPENAI_API_KEY`       | *(required)*    | Your OpenAI API key                             |
| `OPENAI_MODEL`         | `gpt-4o-mini`   | Vision-capable model used for extraction        |
| `APP_ENV`              | `development`   | `development` enables auto-reload               |
| `LOG_LEVEL`            | `INFO`          | `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL` |
| `DATABASE_PATH`        | `receipts.db`   | Path to the SQLite database file                |
| `MAX_UPLOAD_SIZE_MB`   | `10`            | Maximum accepted upload size                    |
| `HOST`                 | `127.0.0.1`     | Bind address                                    |
| `PORT`                 | `8000`          | Bind port                                       |
| `CORS_ORIGINS`         | `*`             | Comma-separated allowed origins                 |

## Running the Application

```bash
# Development (auto-reload on file changes)
uvicorn main:app --reload

# Production
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 2
```

Interactive API documentation is available at `/docs` (Swagger UI) and
`/redoc` once the server is running.

## API Reference

| Method | Endpoint                              | Description                            |
| ------ | -------------------------------------- | --------------------------------------|
| GET    | `/api/health`                          | Health check                          |
| POST   | `/api/receipts`                        | Upload and analyze a receipt image    |
| GET    | `/api/receipts`                        | List receipt history                  |
| GET    | `/api/receipts/{id}`                   | Get a single receipt's full result    |
| DELETE | `/api/receipts/{id}`                   | Delete a receipt                      |
| GET    | `/api/receipts/{id}/export/json`       | Download result as JSON               |
| GET    | `/api/receipts/{id}/export/csv`        | Download result as CSV                |

## Testing

```bash
pip install -r requirements-dev.txt
pytest -v
```

Tests cover the domain models, the SQLite repository, and the export
service - the layers that contain actual business logic. No test suite
calls the live OpenAI API, so tests run offline and free of charge.
GitHub Actions runs the same suite on every push and pull request to `main`
(see `.github/workflows/ci.yml`).

## Security Notes

- Never commit your `.env` file - it is excluded via `.gitignore`.
- The OpenAI API key is only read server-side; it is never sent to the
  browser.
- Uploaded images are sent to OpenAI for analysis and are not stored on
  disk by this application; only the extracted structured data is
  persisted in the local SQLite database.
- Set `CORS_ORIGINS` to a specific domain (not `*`) before deploying
  publicly.

## License

MIT - see [LICENSE](LICENSE).
