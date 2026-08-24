#!/usr/bin/env bash
# ============================================================
#  Receipt Analyzer - macOS Startup Script
#  Double-click this file in Finder to set up and launch the app.
#  (First time only: right-click -> Open, then confirm "Open".)
# ============================================================

set -e
cd "$(dirname "$0")"

echo ""
echo "============================================================"
echo "  Receipt Analyzer - Starting Up (Was made by Oleh Datsyk)"
echo "============================================================"
echo ""

# ---- 1. Verify Python is installed ----
echo "[1/6] Checking for Python..."
if ! command -v python3 &> /dev/null; then
    echo ""
    echo "[ERROR] Python 3 was not found on your system."
    echo "Please install Python 3.12 or newer from https://www.python.org/downloads/"
    echo "or run: brew install python@3.12"
    echo ""
    read -p "Press Enter to close..."
    exit 1
fi
python3 --version
echo "Python found."
echo ""

# ---- 2. Create virtual environment if needed ----
echo "[2/6] Checking for virtual environment..."
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating one now..."
    python3 -m venv venv
    echo "Virtual environment created."
else
    echo "Virtual environment already exists."
fi
echo ""

# ---- 3. Activate virtual environment ----
echo "[3/6] Activating virtual environment..."
source venv/bin/activate
echo "Virtual environment activated."
echo ""

# ---- 4. Install dependencies ----
echo "[4/6] Installing dependencies (this may take a minute on first run)..."
python -m pip install --upgrade pip > /dev/null
pip install -r requirements.txt
echo "Dependencies installed."
echo ""

# ---- 5. Verify .env file ----
echo "[5/6] Checking for .env configuration file..."
if [ ! -f ".env" ]; then
    echo ".env file not found. Creating one from .env.example..."
    cp .env.example .env
    echo ""
    echo "[ACTION REQUIRED] A new .env file was created."
    echo "Open .env in a text editor and set your OPENAI_API_KEY before continuing."
    echo "See INSTRUCTION.md section 10 for how to obtain an API key."
    echo ""
    read -p "Press Enter once you have added your API key to continue..."
fi
echo ".env file found."
echo ""

# ---- 6. Launch the application ----
echo "[6/6] Launching Receipt Analyzer..."
echo ""
echo "The app will be available at: http://127.0.0.1:8000"
echo "Press CTRL+C in this window to stop the server."
echo ""

trap 'echo ""; echo "[ERROR] The application exited unexpectedly. See the messages above."; read -p "Press Enter to close..."' ERR

python main.py

read -p "Press Enter to close..."
