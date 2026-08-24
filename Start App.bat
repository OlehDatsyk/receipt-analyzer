@echo off
REM ============================================================
REM  Receipt Analyzer - Windows Startup Script
REM  Double-click this file to set up and launch the application.
REM ============================================================

setlocal enabledelayedexpansion
cd /d "%~dp0"

echo.
echo ============================================================
echo   Receipt Analyzer - Starting Up (Was made by Oleh Datsyk)
echo ============================================================
echo.

REM ---- 1. Verify Python is installed ----
echo [1/6] Checking for Python...
where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo [ERROR] Python was not found on your system.
    echo Please install Python 3.12 or newer from https://www.python.org/downloads/
    echo IMPORTANT: During installation, check the box "Add Python to PATH".
    echo.
    pause
    exit /b 1
)
python --version
echo Python found.
echo.

REM ---- 2. Create virtual environment if needed ----
echo [2/6] Checking for virtual environment...
if not exist "venv\" (
    echo Virtual environment not found. Creating one now...
    python -m venv venv
    if errorlevel 1 (
        echo.
        echo [ERROR] Failed to create the virtual environment.
        pause
        exit /b 1
    )
    echo Virtual environment created.
) else (
    echo Virtual environment already exists.
)
echo.

REM ---- 3. Activate virtual environment ----
echo [3/6] Activating virtual environment...
call "venv\Scripts\activate.bat"
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to activate the virtual environment.
    pause
    exit /b 1
)
echo Virtual environment activated.
echo.

REM ---- 4. Install dependencies ----
echo [4/6] Installing dependencies (this may take a minute on first run)...
python -m pip install --upgrade pip >nul
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to install dependencies. Check your internet connection.
    pause
    exit /b 1
)
echo Dependencies installed.
echo.

REM ---- 5. Verify .env file ----
echo [5/6] Checking for .env configuration file...
if not exist ".env" (
    echo .env file not found. Creating one from .env.example...
    copy ".env.example" ".env" >nul
    echo.
    echo [ACTION REQUIRED] A new .env file was created.
    echo Open .env in a text editor and set your OPENAI_API_KEY before continuing.
    echo See INSTRUCTION.md section 10 for how to obtain an API key.
    echo.
    pause
)
echo .env file found.
echo.

REM ---- 6. Launch the application ----
echo [6/6] Launching Receipt Analyzer...
echo.
echo The app will be available at: http://127.0.0.1:8000
echo Press CTRL+C in this window to stop the server.
echo.
python main.py

if errorlevel 1 (
    echo.
    echo [ERROR] The application exited with an error. See the messages above.
    echo.
    pause
    exit /b 1
)

pause
