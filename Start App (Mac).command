#!/usr/bin/env bash
# =============================================================================
#  Company Knowledge Base - macOS Startup Script
#  Double-click this file in Finder to set up (if needed) and launch the app.
#  (If macOS blocks it: right-click -> Open, then confirm "Open".)
# =============================================================================
set -uo pipefail

# Always run from the directory this script lives in.
cd "$(dirname "$0")"

GREEN='\033[0;32m'
YELLOW='\033[0;33m'
RED='\033[0;31m'
BOLD='\033[1m'
RESET='\033[0m'

echo "=============================================================================="
echo "  Company Knowledge Base - Enterprise RAG Platform (Was made by Oleh Datsyk)"
echo "=============================================================================="
echo

fail() {
  echo -e "${RED}ERROR:${RESET} $1"
  echo
  echo "Press Return to close this window."
  read -r
  exit 1
}

# ---------------------------------------------------------------------------
# 1. Check that Python is installed
# ---------------------------------------------------------------------------
echo "[1/7] Checking for Python..."
PYTHON_BIN=""
for candidate in python3.13 python3.12 python3; do
  if command -v "$candidate" >/dev/null 2>&1; then
    PYTHON_BIN="$candidate"
    break
  fi
done

if [ -z "$PYTHON_BIN" ]; then
  fail "Python was not found. Install Python 3.12+ from https://www.python.org/downloads/ (or 'brew install python@3.12') and run this script again."
fi
PY_VERSION="$($PYTHON_BIN --version 2>&1)"
echo -e "  ${GREEN}Found $PY_VERSION ($PYTHON_BIN)${RESET}"
echo

# ---------------------------------------------------------------------------
# 2. Create virtual environment if it does not exist
# ---------------------------------------------------------------------------
echo "[2/7] Checking virtual environment..."
if [ ! -d ".venv" ]; then
  echo "  No virtual environment found. Creating one now..."
  "$PYTHON_BIN" -m venv .venv || fail "Failed to create the virtual environment."
  echo -e "  ${GREEN}Virtual environment created at .venv/${RESET}"
else
  echo "  Virtual environment already exists."
fi
echo

# ---------------------------------------------------------------------------
# 3. Activate the virtual environment
# ---------------------------------------------------------------------------
echo "[3/7] Activating virtual environment..."
# shellcheck disable=SC1091
source ".venv/bin/activate" || fail "Failed to activate the virtual environment."
echo -e "  ${GREEN}Activated.${RESET}"
echo

# ---------------------------------------------------------------------------
# 4. Install dependencies if missing
# ---------------------------------------------------------------------------
echo "[4/7] Checking installed dependencies..."
if ! python -c "import fastapi, uvicorn, openai, langchain, faiss" >/dev/null 2>&1; then
  echo "  Some dependencies are missing. Installing from requirements.txt..."
  echo "  This may take a few minutes the first time."
  python -m pip install --upgrade pip >/dev/null
  python -m pip install -r requirements.txt || fail "Failed to install dependencies. Check your internet connection."
  echo -e "  ${GREEN}Dependencies installed successfully.${RESET}"
else
  echo "  All required dependencies are already installed."
fi
echo

# ---------------------------------------------------------------------------
# 5. Verify .env file exists
# ---------------------------------------------------------------------------
echo "[5/7] Checking configuration file..."
if [ ! -f ".env" ]; then
  echo "  No .env file found. Creating one from .env.example..."
  cp ".env.example" ".env"
  echo
  echo -e "  ${YELLOW}****************************************************************${RESET}"
  echo -e "  ${YELLOW}*  IMPORTANT: Open the new .env file and add your OpenAI API   *${RESET}"
  echo -e "  ${YELLOW}*  key (OPENAI_API_KEY=...) before uploading documents or      *${RESET}"
  echo -e "  ${YELLOW}*  asking questions. Get a key at:                             *${RESET}"
  echo -e "  ${YELLOW}*  https://platform.openai.com/api-keys                        *${RESET}"
  echo -e "  ${YELLOW}****************************************************************${RESET}"
  echo
elif grep -q "OPENAI_API_KEY=sk-your-api-key-here" ".env"; then
  echo
  echo -e "  ${YELLOW}WARNING: .env still contains the placeholder API key.${RESET}"
  echo -e "  ${YELLOW}Open .env and replace OPENAI_API_KEY with your real key.${RESET}"
  echo
else
  echo "  .env file found and configured."
fi
echo

# ---------------------------------------------------------------------------
# 6. Create required runtime folders
# ---------------------------------------------------------------------------
echo "[6/7] Ensuring required folders exist..."
mkdir -p "data/uploads" "data/vector_store" "logs"
echo "  Folders ready: data/uploads, data/vector_store, logs"
echo

# ---------------------------------------------------------------------------
# 7. Launch the application
# ---------------------------------------------------------------------------
echo "[7/7] Starting the application..."
echo
echo -e "  The dashboard will be available at:  ${BOLD}http://localhost:8000${RESET}"
echo -e "  API documentation (Swagger) at:      ${BOLD}http://localhost:8000/api/docs${RESET}"
echo
echo "  Press CTRL+C to stop the server."
echo "============================================================"
echo

python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
EXIT_CODE=$?

echo
echo "============================================================"
if [ $EXIT_CODE -ne 0 ]; then
  echo -e "  ${RED}The application stopped with an error (exit code $EXIT_CODE).${RESET}"
  echo "  Scroll up to review the error output above."
else
  echo "  The application has stopped."
fi
echo "============================================================"
echo
echo "Press Return to close this window."
read -r
