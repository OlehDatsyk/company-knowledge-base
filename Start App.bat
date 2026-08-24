@echo off
REM ============================================================================
REM  Company Knowledge Base - Windows Startup Script
REM  Double-click this file to set up (if needed) and launch the application.
REM ============================================================================
setlocal enabledelayedexpansion
title Company Knowledge Base

echo ==============================================================================
echo   Company Knowledge Base - Enterprise RAG Platform (Was made by Oleh Datsyk)
echo ==============================================================================
echo.

REM ---------------------------------------------------------------------
REM 1. Check that Python is installed
REM ---------------------------------------------------------------------
echo [1/7] Checking for Python...
where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo   ERROR: Python was not found on your system.
    echo   Please install Python 3.12 or newer from https://www.python.org/downloads/
    echo   IMPORTANT: During installation, check the box "Add python.exe to PATH".
    echo.
    pause
    exit /b 1
)
for /f "tokens=2" %%v in ('python --version 2^>^&1') do set PYVER=%%v
echo   Found Python %PYVER%
echo.

REM ---------------------------------------------------------------------
REM 2. Create virtual environment if it does not exist
REM ---------------------------------------------------------------------
echo [2/7] Checking virtual environment...
if not exist ".venv\" (
    echo   No virtual environment found. Creating one now...
    python -m venv .venv
    if errorlevel 1 (
        echo   ERROR: Failed to create the virtual environment.
        pause
        exit /b 1
    )
    echo   Virtual environment created at .venv\
) else (
    echo   Virtual environment already exists.
)
echo.

REM ---------------------------------------------------------------------
REM 3. Activate the virtual environment
REM ---------------------------------------------------------------------
echo [3/7] Activating virtual environment...
call ".venv\Scripts\activate.bat"
if errorlevel 1 (
    echo   ERROR: Failed to activate the virtual environment.
    pause
    exit /b 1
)
echo   Activated.
echo.

REM ---------------------------------------------------------------------
REM 4. Install dependencies if missing
REM ---------------------------------------------------------------------
echo [4/7] Checking installed dependencies...
python -c "import fastapi, uvicorn, openai, langchain, faiss" >nul 2>nul
if errorlevel 1 (
    echo   Some dependencies are missing. Installing from requirements.txt...
    echo   This may take a few minutes the first time.
    python -m pip install --upgrade pip >nul
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo   ERROR: Failed to install dependencies. Check your internet connection.
        pause
        exit /b 1
    )
    echo   Dependencies installed successfully.
) else (
    echo   All required dependencies are already installed.
)
echo.

REM ---------------------------------------------------------------------
REM 5. Verify .env file exists
REM ---------------------------------------------------------------------
echo [5/7] Checking configuration file...
if not exist ".env" (
    echo   No .env file found. Creating one from .env.example...
    copy ".env.example" ".env" >nul
    echo.
    echo   ****************************************************************
    echo   *  IMPORTANT: Open the new .env file and add your OpenAI API   *
    echo   *  key (OPENAI_API_KEY=...) before uploading documents or      *
    echo   *  asking questions. Get a key at:                             *
    echo   *  https://platform.openai.com/api-keys                        *
    echo   ****************************************************************
    echo.
) else (
    findstr /C:"OPENAI_API_KEY=sk-your-api-key-here" ".env" >nul 2>nul
    if not errorlevel 1 (
        echo.
        echo   WARNING: .env still contains the placeholder API key.
        echo   Open .env and replace OPENAI_API_KEY with your real key.
        echo.
    ) else (
        echo   .env file found and configured.
    )
)
echo.

REM ---------------------------------------------------------------------
REM 6. Create required runtime folders
REM ---------------------------------------------------------------------
echo [6/7] Ensuring required folders exist...
if not exist "data\uploads" mkdir "data\uploads"
if not exist "data\vector_store" mkdir "data\vector_store"
if not exist "logs" mkdir "logs"
echo   Folders ready: data\uploads, data\vector_store, logs
echo.

REM ---------------------------------------------------------------------
REM 7. Launch the application
REM ---------------------------------------------------------------------
echo [7/7] Starting the application...
echo.
echo   The dashboard will be available at:  http://localhost:8000
echo   API documentation (Swagger) at:      http://localhost:8000/api/docs
echo.
echo   Press CTRL+C to stop the server.
echo ============================================================
echo.

python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

REM If uvicorn exits (crash or manual stop), keep the window open so the
REM user can read any error output before the window closes.
echo.
echo ============================================================
echo   The application has stopped.
echo   If this was unexpected, scroll up to review the error above.
echo ============================================================
pause
