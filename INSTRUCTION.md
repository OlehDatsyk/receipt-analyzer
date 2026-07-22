# INSTRUCTION.md - Complete Beginner's Guide to Receipt Analyzer

Welcome! This guide assumes you have **never** used Python, Visual Studio
Code, Git, FastAPI, the OpenAI API, AI vision models, or OCR before. Every
step is spelled out. Follow them in order and do not skip any section.

Estimated total time: **30-45 minutes** for a first-time setup.

---

## Table of Contents

1. [Installing Python](#1-installing-python)
2. [Installing Visual Studio Code](#2-installing-visual-studio-code)
3. [Installing Git](#3-installing-git)
4. [Required VS Code Extensions](#4-required-vs-code-extensions)
5. [Opening the Project](#5-opening-the-project)
6. [Creating a Virtual Environment](#6-creating-a-virtual-environment)
7. [Activating the Virtual Environment](#7-activating-the-virtual-environment)
8. [Installing Dependencies](#8-installing-dependencies)
9. [Creating the .env File](#9-creating-the-env-file)
10. [Obtaining an OpenAI API Key](#10-obtaining-an-openai-api-key)
11. [Running the Application](#11-running-the-application)
12. [Uploading Your First Image](#12-uploading-your-first-image)
13. [Testing Every Feature](#13-testing-every-feature)
14. [Exporting Results](#14-exporting-results)
15. [Common Errors](#15-common-errors)
16. [Troubleshooting](#16-troubleshooting)
17. [FAQ](#17-faq)
18. [Security Recommendations](#18-security-recommendations)
19. [Project Architecture](#19-project-architecture)
20. [Next Learning Steps](#20-next-learning-steps)

---

## 1. Installing Python

Python is the programming language this application is written in. You need
version **3.12 or newer**.

### Windows

1. Go to <https://www.python.org/downloads/> in your web browser.
2. Click the yellow **Download Python 3.x.x** button.
3. Open the downloaded file (usually in your `Downloads` folder).
4. **Very important:** On the first installer screen, check the box that
   says **"Add python.exe to PATH"** at the bottom, before clicking Install.

   ```
   [x] Add python.exe to PATH
   [ Install Now ]
   ```

5. Click **Install Now** and wait for it to finish.
6. Click **Close**.

### macOS

1. Go to <https://www.python.org/downloads/> in your web browser.
2. Click **Download Python 3.x.x**.
3. Open the downloaded `.pkg` file and follow the installer prompts
   (Continue -> Continue -> Agree -> Install).
4. Enter your Mac password if asked.

Alternatively, if you have [Homebrew](https://brew.sh) installed, you can run:

```bash
brew install python@3.12
```

### Verify the Installation

Open a terminal:
- **Windows:** Press `Win`, type `cmd`, press Enter.
- **macOS:** Press `Cmd+Space`, type `Terminal`, press Enter.

Type this command and press Enter:

```bash
python --version
```

*(On macOS, if that doesn't work, try `python3 --version` instead.)*

**Expected output:**

```
Python 3.12.4
```

Any version `3.12` or higher is fine. If you see `command not found` or
`'python' is not recognized`, restart your computer and try again - the PATH
change from installation sometimes needs a restart to take effect.

---

## 2. Installing Visual Studio Code

Visual Studio Code (VS Code) is a free code editor made by Microsoft.

1. Go to <https://code.visualstudio.com/>.
2. Click the big **Download** button (it detects your operating system
   automatically).
3. Run the installer:
   - **Windows:** Open the `.exe` file, accept the agreement, keep all
     default options checked, click **Next** through the screens, then
     **Install**.
   - **macOS:** Open the `.zip` file, drag `Visual Studio Code.app` into
     your **Applications** folder.
4. Launch VS Code from your Start Menu (Windows) or Applications folder /
   Launchpad (macOS).

You should see a welcome screen like this:

```
┌──────────────────────────────────────────┐
│  Visual Studio Code                       │
│                                            │
│  [Welcome tab with "Start" options]       │
└──────────────────────────────────────────┘
```

*(Screenshot placeholder: VS Code welcome screen)*

---

## 3. Installing Git

Git is a tool for downloading and managing code projects. It is required to
download ("clone") this repository from GitHub.

### Windows

1. Go to <https://git-scm.com/download/win>.
2. The download should start automatically. If not, click the link for
   your system (64-bit is correct for almost all modern PCs).
3. Run the installer and click **Next** on every screen, keeping the
   default options. Click **Install** at the end.

### macOS

1. Open **Terminal**.
2. Type:
   ```bash
   git --version
   ```
3. If Git is not installed, macOS will prompt you to install the
   **Command Line Developer Tools**. Click **Install** and wait a few
   minutes.

### Verify

In a terminal, type:

```bash
git --version
```

**Expected output:**

```
git version 2.43.0
```

(Any version number is fine.)

---

## 4. Required VS Code Extensions

Extensions add features to VS Code. This project needs the official Python
extension.

1. Open VS Code.
2. Click the **Extensions** icon on the left sidebar (it looks like four
   squares, one detached).
3. In the search box, type: `Python`
4. Click **Install** on the extension named **Python** (published by
   **Microsoft**, usually the first result).

| Extension          | Publisher  | Why you need it                          |
| ------------------- | ---------- | ------------------------------------------ |
| Python              | Microsoft  | Syntax highlighting, running, debugging    |
| Pylance             | Microsoft  | Installed automatically with Python        |

*(This project also ships a `.vscode/extensions.json` file, so VS Code will
automatically suggest these extensions when you open the folder.)*

---

## 5. Opening the Project

### Option A - Download as ZIP (easiest for beginners)

1. On the project's GitHub page, click the green **Code** button.
2. Click **Download ZIP**.
3. Find the downloaded `.zip` file and extract it (right-click ->
   **Extract All** on Windows, or double-click on macOS).
4. You will now have a folder named `receipt-analyzer` (or similar).

### Option B - Clone with Git

Open a terminal, navigate to where you want the project saved, then run:

```bash
git clone https://github.com/your-username/receipt-analyzer.git
cd receipt-analyzer
```

### Open It in VS Code

1. Open VS Code.
2. Go to **File -> Open Folder...** (macOS: **File -> Open...**).
3. Select the `receipt-analyzer` folder.
4. Click **Select Folder** (Windows) or **Open** (macOS).

You should now see the file list on the left, including files like
`main.py`, `README.md`, and `requirements.txt`.

---

## 6. Creating a Virtual Environment

A **virtual environment** is an isolated folder that keeps this project's
Python packages separate from everything else on your computer. This
prevents version conflicts between different projects.

1. In VS Code, open a terminal: **Terminal -> New Terminal** (or press
   `` Ctrl+` ``).
2. Make sure the terminal's current folder is `receipt-analyzer` (it should
   be, by default).
3. Run:

   ```bash
   python -m venv venv
   ```

   *(On macOS, use `python3` instead of `python` if needed.)*

4. Wait a few seconds. This creates a new folder called `venv/` inside your
   project. You will **not** need to open or edit this folder - it is
   managed automatically.

> **Note:** `venv/` is already listed in `.gitignore`, so it will never be
> uploaded to GitHub. This keeps the repository small.

---

## 7. Activating the Virtual Environment

"Activating" tells your terminal to use the isolated Python environment
instead of your system-wide Python.

### Windows (Command Prompt)

```bash
venv\Scripts\activate
```

### Windows (PowerShell)

```powershell
venv\Scripts\Activate.ps1
```

*If PowerShell blocks the script with a "running scripts is disabled" error,
run this once, then try activating again:*

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### macOS / Linux

```bash
source venv/bin/activate
```

### How to Know It Worked

Your terminal prompt will now start with `(venv)`, like this:

```
(venv) C:\Users\you\receipt-analyzer>
```

```
(venv) you@MacBook receipt-analyzer %
```

You must activate the virtual environment **every time** you open a new
terminal to work on this project. (The startup scripts in Section 11 do
this automatically for you.)

---

## 8. Installing Dependencies

With the virtual environment activated, install all required packages:

```bash
pip install -r requirements.txt
```

This reads the `requirements.txt` file and downloads exact versions of
FastAPI, the OpenAI SDK, and other libraries. It may take 1-2 minutes.

**Expected output (abbreviated):**

```
Collecting fastapi==0.115.6
  Downloading fastapi-0.115.6-py3-none-any.whl
...
Successfully installed fastapi-0.115.6 openai-1.58.1 pydantic-2.10.3 ...
```

If you plan to run the automated tests, also install the development
dependencies:

```bash
pip install -r requirements-dev.txt
```

---

## 9. Creating the .env File

The `.env` file stores secret configuration (like your API key) outside of
the source code, so it never accidentally gets shared or uploaded to
GitHub.

1. In VS Code's file list, find `.env.example`.
2. Make a copy of it named exactly `.env`:
   - **Easiest method:** In the terminal, run:
     ```bash
     cp .env.example .env        # macOS/Linux
     copy .env.example .env      # Windows
     ```
3. Open the new `.env` file by clicking it in VS Code.
4. You will edit the `OPENAI_API_KEY` line in the next section.

Your `.env` file should look like this:

```ini
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_MODEL=gpt-4o-mini
APP_ENV=development
LOG_LEVEL=INFO
DATABASE_PATH=receipts.db
MAX_UPLOAD_SIZE_MB=10
HOST=127.0.0.1
PORT=8000
CORS_ORIGINS=*
```

> **Do not** put the `.env` file's contents in any chat, screenshot, or
> commit. Anyone with your `OPENAI_API_KEY` can spend money on your account.

---

## 10. Obtaining an OpenAI API Key

An **API key** is like a password that lets this application use OpenAI's
AI models on your behalf. OpenAI bills usage to the account that owns the
key (typically a fraction of a cent per receipt analyzed).

1. Go to <https://platform.openai.com/signup> and create an account (or log
   in if you already have one).
2. You may be asked to add a payment method under
   **Settings -> Billing** - the API is pay-as-you-go and is separate from
   any ChatGPT subscription.
3. Go to <https://platform.openai.com/api-keys>.
4. Click **Create new secret key**.
5. Give it a name, e.g. `receipt-analyzer`.
6. Click **Create secret key**.
7. **Copy the key immediately** - it looks like `sk-proj-abc123...` and
   OpenAI will only show it to you once.
8. Open your `.env` file in VS Code and replace the placeholder:

   ```ini
   OPENAI_API_KEY=sk-proj-abc123yourrealkeyhere
   ```

9. Save the file (`Ctrl+S` / `Cmd+S`).

---

## 11. Running the Application

You have two ways to start the app.

### Option A - One-Click Startup Scripts (recommended for beginners)

- **Windows:** Double-click `Start App.bat` in the project folder.
- **macOS:** Double-click `Start App (Mac).command`.
  - *First time only:* macOS may block it with a security warning. Right-click
    the file -> **Open** -> click **Open** again in the dialog that appears.

The script will automatically check for Python, create/activate the virtual
environment, install dependencies, verify your `.env` file, and launch the
app - showing progress messages the whole way.

### Option B - Manual Start (from VS Code terminal)

With the virtual environment activated (Section 7) and dependencies
installed (Section 8):

```bash
python main.py
```

**Expected output:**

```
2026-07-22 10:15:03 | INFO     | main | Receipt Analyzer starting | env=development | model=gpt-4o-mini | host=127.0.0.1 | port=8000
2026-07-22 10:15:03 | INFO     | database | Database ready at 'receipts.db'
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

Now open your web browser and go to:

```
http://127.0.0.1:8000
```

You should see the **Receipt Analyzer** interface with an upload area.

*(Screenshot placeholder: Receipt Analyzer home page)*

To stop the server, click back into the terminal and press `Ctrl+C`.

---

## 12. Uploading Your First Image

1. Find any receipt photo on your computer (a phone photo of a grocery or
   restaurant receipt works well), or take one now with your phone and
   transfer it to your computer.
2. In the browser, click the dashed upload box that says **"Click to select
   or drag a receipt image here"**.
3. Choose your image file (JPEG, PNG, WebP, or GIF).
4. A preview of the image appears, and the **Analyze Receipt** button
   becomes active.
5. Click **Analyze Receipt**.
6. Wait a few seconds - the status text will say *"Analyzing receipt with
   AI vision..."*.

**Expected result:** The right-hand panel fills in with the merchant name,
date, currency, tax, total, and a table of line items.

*(Screenshot placeholder: extraction result panel with sample data)*

---

## 13. Testing Every Feature

Use this checklist to confirm everything works:

| # | Feature            | How to Test                                                          | Expected Result                                    |
| - | ------------------- | ---------------------------------------------------------------------- | ---------------------------------------------------- |
| 1 | Upload              | Click the drop zone, select an image                                    | Preview image appears                                |
| 2 | Analyze (OCR/Vision)| Click "Analyze Receipt"                                                  | Result panel populates within a few seconds          |
| 3 | Merchant Detection  | Check the "Merchant" field in the result                                 | Store/restaurant name shown (or "-" if not printed)  |
| 4 | Date Detection      | Check the "Date" field                                                   | Date in `YYYY-MM-DD` format                          |
| 5 | Currency Detection  | Check the "Currency" field and amounts                                   | 3-letter currency code, e.g. `USD`                   |
| 6 | Tax Detection       | Check the "Tax" field                                                    | Numeric tax amount                                   |
| 7 | Line Items          | Scroll to the Line Items table                                           | Each purchased item listed with price                |
| 8 | Total Amount        | Check the highlighted "Total" summary card                               | Final total shown in bold                            |
| 9 | Export JSON         | Click "Export JSON"                                                      | A `.json` file downloads                             |
| 10| Export CSV          | Click "Export CSV"                                                       | A `.csv` file downloads, opens in Excel/Numbers      |
| 11| History             | Check the right-hand "History" panel                                     | Your uploaded receipt appears in the list            |
| 12| Reopen from History | Click a history item                                                     | Result panel reloads that receipt's data             |
| 13| Delete from History | Click the ✕ on a history item                                            | Item disappears from the list                        |
| 14| Dark Mode Toggle    | Click the sun/moon icon (top right)                                      | Theme switches between dark and light                |

---

## 14. Exporting Results

After analyzing a receipt:

- **JSON export**: Click **Export JSON**. The downloaded file contains the
  complete structured record - useful for feeding into other software or
  spreadsheets via a script.
- **CSV export**: Click **Export CSV**. The downloaded file opens directly
  in Excel, Google Sheets, or Numbers, with a summary section followed by
  a line-items table.

Both files download to your browser's default **Downloads** folder.

---

## 15. Common Errors

| Error Message                                                        | Cause                                              | Fix                                                                 |
| ----------------------------------------------------------------------- | ---------------------------------------------------- | ---------------------------------------------------------------------- |
| `'python' is not recognized as an internal or external command`        | Python not on PATH                                    | Reinstall Python and check "Add python.exe to PATH" (Section 1)         |
| `No module named 'fastapi'`                                            | Dependencies not installed, or venv not activated      | Run steps in Sections 7 and 8 again                                     |
| `OPENAI_API_KEY is not configured. Add it to your .env file.`          | `.env` missing or key not set                          | Follow Sections 9 and 10                                                |
| `AI vision analysis failed: ...`                                       | Invalid API key, no billing set up, or network issue    | Check your key at platform.openai.com/api-keys and billing settings     |
| `File exceeds the maximum upload size of 10 MB.`                       | Image too large                                        | Compress the image or raise `MAX_UPLOAD_SIZE_MB` in `.env`              |
| `Unsupported file type`                                                | Uploaded a non-image file (e.g. PDF)                    | Use JPEG, PNG, WebP, or GIF                                              |
| Port `8000` already in use                                             | Another program is using that port                     | Change `PORT` in `.env`, or close the other program                     |
| macOS: "cannot be opened because it is from an unidentified developer" | Gatekeeper blocking the `.command` script               | Right-click the file -> Open -> Open                                      |

---

## 16. Troubleshooting

**The page loads but uploading does nothing.**
Open your browser's developer console (F12) and check the Network tab for
errors. Confirm the server terminal is still running without errors.

**The app is very slow to analyze a receipt.**
This is normal for the first request after starting the server, and depends
on your internet connection and OpenAI's response time (usually 3-10
seconds).

**I edited `.env` but nothing changed.**
Restart the server (`Ctrl+C`, then run it again) - environment variables
are only read once, at startup.

**`pip install` fails with a permissions error.**
Make sure your virtual environment is activated (you should see `(venv)` in
your prompt). Never use `sudo pip install` for this project.

**I want to start over with a clean database.**
Stop the server, delete the `receipts.db` file in the project folder, then
start the server again - a fresh empty database will be created
automatically.

**Still stuck?**
Re-read Sections 6-11 carefully in order - most issues come from a skipped
or out-of-order step (usually the virtual environment not being activated).

---

## 17. FAQ

**Q: Is this free to use?**
A: The software itself is free and open-source (MIT license). OpenAI
charges a small, usage-based fee per API call for the vision analysis -
typically a fraction of a cent per receipt.

**Q: Does my receipt image get stored anywhere?**
A: The image is sent to OpenAI for analysis and is not saved to disk by
this application. Only the extracted structured data (text and numbers) is
saved in your local `receipts.db` file.

**Q: Can I use a different AI model?**
A: Yes - change `OPENAI_MODEL` in your `.env` file to any vision-capable
model available on your OpenAI account.

**Q: Does this work offline?**
A: The web interface and history browsing work offline, but analyzing a new
receipt requires an internet connection to reach the OpenAI API.

**Q: Can multiple people use this at once?**
A: Yes, if you deploy it on a shared server and set `HOST=0.0.0.0`. For
personal/local use, the default `127.0.0.1` (only your own computer) is
safer.

**Q: What image formats are supported?**
A: JPEG, PNG, WebP, and GIF.

**Q: Where is my OpenAI API key stored?**
A: Only in your local `.env` file, which is excluded from Git via
`.gitignore` and is never sent anywhere except to OpenAI's API (over HTTPS)
when analyzing a receipt.

---

## 18. Security Recommendations

- **Never** commit your `.env` file to Git or share it in screenshots.
- **Rotate** your API key immediately (create a new one, delete the old one
  at platform.openai.com/api-keys) if you ever suspect it was exposed.
- **Set spending limits** on your OpenAI account under
  **Settings -> Billing -> Limits** to avoid unexpected charges.
- Before deploying this app anywhere publicly reachable, set
  `CORS_ORIGINS` in `.env` to your specific domain instead of `*`, and put
  it behind HTTPS.
- Treat the local SQLite database (`receipts.db`) as sensitive if your
  receipts contain personal or financial information - back it up securely
  and do not commit it to Git (it is already excluded via `.gitignore`).

---

## 19. Project Architecture

Receipt Analyzer follows **Clean Architecture** - code is organized into
layers, with dependencies pointing inward toward plain Python objects that
know nothing about the web framework or database.

```
Browser (HTML/CSS/JS)
        │  HTTP requests (JSON / file upload)
        ▼
routes.py  ─────────────────────────  Presentation layer
        │  calls
        ▼
receipt_service.py / export_service.py  Application layer (use cases)
        │  calls
        ▼
models.py / exceptions.py  ────────  Domain layer (plain data & rules)
        ▲                    ▲
        │                    │
ocr_service.py          database.py    Infrastructure layer
(OpenAI Responses API)  (SQLite)
```

- A request enters through `routes.py`.
- `routes.py` calls into `receipt_service.py`, which contains the actual
  business rules (validate the file, call the AI model, save the result).
- `receipt_service.py` depends on `ocr_service.py` (talks to OpenAI) and
  `database.py` (talks to SQLite), but neither of those knows anything
  about FastAPI.
- `models.py` defines the shape of a "receipt" once, and it is reused as
  the AI model's output schema, the database's storage format, and the
  API's response format - a single source of truth.

See the [README's Architecture section](README.md#architecture) for a
full breakdown of every file's responsibility.

---

## 20. Next Learning Steps

Now that you have a working AI application, here are good next steps:

1. **Learn Python basics** - freeCodeCamp's
   [Python for Everybody](https://www.freecodecamp.org/) or the official
   [Python tutorial](https://docs.python.org/3/tutorial/).
2. **Learn FastAPI** - read the
   [official FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/), it
   is written for beginners and mirrors patterns used in this project.
3. **Learn about Pydantic** - [pydantic docs](https://docs.pydantic.dev/)
   explain data validation, used throughout `models.py`.
4. **Learn Git properly** - try
   [GitHub's Git Handbook](https://guides.github.com/introduction/git-handbook/)
   to learn how to save your own changes and share them.
5. **Experiment with the code** - try adding a new field to
   `ReceiptExtraction` in `models.py` (e.g. `loyalty_points`), update the
   AI prompt in `ocr_service.py` to look for it, and display it in
   `static/app.js`. This is the best way to understand how the layers
   connect.
6. **Read about Clean Architecture** - Robert C. Martin's original
   article, ["The Clean Architecture"](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html),
   explains the layering pattern used in this project.

Congratulations - you now have a fully working, production-structured AI
application running on your own computer. 🎉
