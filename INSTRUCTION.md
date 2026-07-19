# INSTRUCTION.md - Complete Beginner's Guide

Welcome! This guide assumes you have **never used Python, Visual Studio Code, Git, FastAPI, the OpenAI API, LangChain, FAISS, vector databases, or RAG before.** Every step is spelled out. Follow them in order and you'll have your own AI-powered knowledge base running on your computer.

Estimated total time: **30-45 minutes**, most of which is waiting for downloads to finish.

---

## Table of Contents

1. [Installing Python](#1-installing-python)
2. [Installing Visual Studio Code](#2-installing-visual-studio-code)
3. [Installing Git](#3-installing-git)
4. [Installing Required VS Code Extensions](#4-installing-required-vs-code-extensions)
5. [Opening the Project](#5-opening-the-project)
6. [Creating a Virtual Environment](#6-creating-a-virtual-environment)
7. [Activating the Virtual Environment](#7-activating-the-virtual-environment)
8. [Installing Dependencies](#8-installing-dependencies)
9. [Creating the .env File](#9-creating-the-env-file)
10. [Obtaining an OpenAI API Key](#10-obtaining-an-openai-api-key)
11. [Running the Application](#11-running-the-application)
12. [Uploading Your First Document](#12-uploading-your-first-document)
13. [Building Embeddings](#13-building-embeddings)
14. [Creating the Vector Database](#14-creating-the-vector-database)
15. [Running Semantic Search](#15-running-semantic-search)
16. [Asking Questions](#16-asking-questions)
17. [Testing Every Feature](#17-testing-every-feature)
18. [Running Automated Tests](#18-running-automated-tests)
19. [Updating Dependencies](#19-updating-dependencies)
20. [Project Architecture](#20-project-architecture)
21. [Folder Structure](#21-folder-structure)
22. [Common Errors](#22-common-errors)
23. [Troubleshooting](#23-troubleshooting)
24. [FAQ](#24-faq)
25. [Security Best Practices](#25-security-best-practices)
26. [Recommended Learning Resources](#26-recommended-learning-resources)
27. [Next Learning Steps](#27-next-learning-steps)

---

## 1. Installing Python

Python is the programming language this entire project is written in. You need version **3.12 or newer**.

### Windows

1. Go to https://www.python.org/downloads/
2. Click the yellow **"Download Python 3.x.x"** button.
3. Run the downloaded installer.
4. **Critical step:** on the first installer screen, check the box at the bottom that says **"Add python.exe to PATH"**. If you skip this, nothing in this guide will work from the terminal.
5. Click **"Install Now"** and wait for it to finish.

### macOS

1. Go to https://www.python.org/downloads/
2. Download the macOS installer (`.pkg` file) and run it, following the prompts.
3. Alternatively, if you have [Homebrew](https://brew.sh) installed: `brew install python@3.12`

### Verify the installation

Open a terminal (see box below) and run:

```bash
python --version
```

On macOS, if that doesn't work, try:

```bash
python3 --version
```

**Expected output:**
```
Python 3.12.3
```
(Any version 3.12 or higher is fine.)

> **What's a terminal?**
> - **Windows:** Press the Start button, type `PowerShell` or `Command Prompt`, press Enter.
> - **macOS:** Press `Cmd + Space`, type `Terminal`, press Enter.
> You'll use this text-based window throughout this guide.

---

## 2. Installing Visual Studio Code

Visual Studio Code (VS Code) is a free code editor made by Microsoft. It's where you'll view, run, and edit the project.

1. Go to https://code.visualstudio.com/
2. Click **Download** - it detects your operating system automatically.
3. Run the installer with default options.
4. Launch VS Code once installation finishes to confirm it opens.

---

## 3. Installing Git

Git tracks changes to code and lets you download ("clone") this project from GitHub.

### Windows
Download and run the installer from https://git-scm.com/download/win - default options are fine throughout.

### macOS
Open Terminal and run:
```bash
git --version
```
If Git isn't installed, macOS will prompt you to install the "Command Line Developer Tools" - click **Install** and wait.

### Verify

```bash
git --version
```

**Expected output:**
```
git version 2.4x.x
```

---

## 4. Installing Required VS Code Extensions

Extensions add Python support and debugging tools to VS Code.

1. Open VS Code.
2. Click the **Extensions** icon in the left sidebar (four squares icon), or press `Ctrl+Shift+X` (`Cmd+Shift+X` on Mac).
3. Search for and install each of the following:

| Extension | Publisher | Purpose |
|---|---|---|
| **Python** | Microsoft | Core Python language support |
| **Pylance** | Microsoft | Fast type checking & autocomplete |
| **Python Debugger** | Microsoft | Lets you set breakpoints and step through code |
| **Black Formatter** | Microsoft | Auto-formats Python code consistently |
| **Ruff** | Astral Software | Fast linting (catches bugs/style issues) |

> **Tip:** once you open this project's folder in VS Code (next section), it will automatically prompt you to install these - you can just click **"Install All"** in that popup instead of searching individually.

---

## 5. Opening the Project

### Option A: Clone with Git (recommended)

1. Open a terminal.
2. Navigate to a folder where you want the project to live, e.g.:
   ```bash
   cd Documents
   ```
3. Clone the repository:
   ```bash
   git clone https://github.com/your-org/company-knowledge-base.git
   ```
4. Move into the project folder:
   ```bash
   cd company-knowledge-base
   ```
5. Open it in VS Code:
   ```bash
   code .
   ```
   (If `code` isn't recognized, open VS Code manually via `File -> Open Folder...` and select the `company-knowledge-base` folder.)

### Option B: Downloaded ZIP

1. Extract the `.zip` file you downloaded to a folder of your choice.
2. Open VS Code.
3. Go to `File -> Open Folder...` and select the extracted `company-knowledge-base` folder.

You should now see the folder structure (`app/`, `data/`, `tests/`, etc.) in the left-hand Explorer panel.

---

## 6. Creating a Virtual Environment

A **virtual environment** is an isolated Python installation just for this project, so its dependencies don't clash with other Python projects on your computer.

In VS Code, open a new terminal: `Terminal -> New Terminal` (or `` Ctrl+` ``). Make sure you're in the project's root folder, then run:

**Windows:**
```powershell
python -m venv .venv
```

**macOS:**
```bash
python3 -m venv .venv
```

This creates a new folder named `.venv` inside the project. It won't appear as a normal file in the Explorer sidebar by default - that's expected, and it's excluded from Git via `.gitignore`.

---

## 7. Activating the Virtual Environment

"Activating" tells your terminal to use the isolated Python inside `.venv` instead of your system-wide Python.

**Windows (PowerShell):**
```powershell
.venv\Scripts\activate
```

**Windows (Command Prompt):**
```cmd
.venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

**How to know it worked:** your terminal prompt will now start with `(.venv)`, like this:

```
(.venv) C:\Users\you\company-knowledge-base>
```

> **Windows PowerShell "running scripts is disabled" error?** Run this once, then retry activation:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
> ```

You'll need to activate the virtual environment every time you open a new terminal to work on this project (the `Start App` scripts do this automatically for you).

---

## 8. Installing Dependencies

With the virtual environment activated, install everything the project needs in one command:

```bash
pip install -r requirements.txt
```

This downloads and installs FastAPI, LangChain, the OpenAI SDK, FAISS, and everything else listed in `requirements.txt`. It may take **2-5 minutes** depending on your internet speed - this is normal, some of these packages (especially `faiss-cpu`) are large.

**Expected output (last line):**
```
Successfully installed fastapi-... uvicorn-... openai-... langchain-... faiss-cpu-... ...
```

---

## 9. Creating the .env File

The `.env` file holds configuration values - most importantly, your OpenAI API key - that should never be committed to Git (it's already excluded via `.gitignore`).

**Windows:**
```cmd
copy .env.example .env
```

**macOS / Linux:**
```bash
cp .env.example .env
```

Then open the new `.env` file in VS Code (click it in the Explorer sidebar) and you'll see settings like:

```env
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_CHAT_MODEL=gpt-4.1-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

Leave everything as-is for now except `OPENAI_API_KEY` - you'll fill that in next.

---

## 10. Obtaining an OpenAI API Key

1. Go to https://platform.openai.com/signup and create an account (or sign in if you already have one).
2. Once logged in, go to https://platform.openai.com/api-keys
3. Click **"Create new secret key"**.
4. Give it a name (e.g. "knowledge-base-local") and click **Create**.
5. **Copy the key immediately** - it starts with `sk-` and is only shown once. If you lose it, you'll need to create a new one.
6. You will also need to add a small amount of billing credit to your OpenAI account (https://platform.openai.com/settings/organization/billing) - this project's usage (a few document uploads and questions) typically costs a few cents.
7. Paste the key into your `.env` file:
   ```env
   OPENAI_API_KEY=sk-abc123...your-real-key...
   ```
8. Save the file (`Ctrl+S` / `Cmd+S`).

> **Never share this key or commit it to GitHub.** Anyone with your key can use your OpenAI billing. This is exactly why `.env` is excluded from version control.

---

## 11. Running the Application

With the virtual environment still activated, run:

```bash
uvicorn app.main:app --reload
```

**Expected output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
2026-... | INFO | app.main | Starting Company Knowledge Base v1.0.0 (env=development)
INFO:     Application startup complete.
```

Open your web browser and go to:

```
http://localhost:8000
```

You should see the **Company Knowledge Base dashboard**. Leave this terminal window open and running - closing it, or pressing `Ctrl+C`, stops the server.

> Prefer not to type commands? Double-click **`Start App.bat`** (Windows) or **`Start App (Mac).command`** (macOS) in the project folder instead - it does steps 6-11 for you automatically every time.

---

## 12. Uploading Your First Document

1. In the dashboard, click **"Knowledge Library"** in the left sidebar.
2. Click the **"Upload document"** box, or drag a file onto it.
3. Try one of the included sample files first: `data/sample_docs/remote_work_policy.md`
4. Wait a few seconds - the file is uploaded, its text extracted, chunked, embedded, and indexed automatically.
5. You'll see a green success message, and the document will appear in the table below with status **INDEXED**.

**Supported file types:** `.pdf`, `.md`, `.markdown`, `.txt`, `.docx` (max 25 MB by default).

---

## 13. Building Embeddings

You don't need to do anything extra here - **embeddings are built automatically** the moment you upload a document (step 12). Behind the scenes:

1. The document's text is split into ~1000-character chunks.
2. Each chunk is sent to OpenAI's `text-embedding-3-small` model, which returns a vector (a list of ~1500 numbers) representing that chunk's meaning.
3. Those vectors are stored in the FAISS index on disk under `data/vector_store/`.

You can watch this happen in your terminal - you'll see log lines like:
```
INFO | app.services.chunking_service | Chunked document 'remote_work_policy.md' into 4 chunks
INFO | app.services.vector_store_service | Added 4 chunks to vector store
```

---

## 14. Creating the Vector Database

Like embeddings, the vector database (FAISS index) is created automatically the first time you upload a document - there's no separate "create database" step. If you ever want to **rebuild it from scratch** (for example, after changing `CHUNK_SIZE` in `.env`), go to **Knowledge Library -> Reindex All Documents**. This deletes the existing index and rebuilds it from every document currently stored in `data/uploads/`.

---

## 15. Running Semantic Search

1. Click **"Semantic Search"** in the sidebar.
2. Type a question related to your uploaded document, e.g.: `how many days can I work from home`
3. Click **Search**.
4. You'll see a ranked list of the most relevant text chunks, each with a relevance percentage - **no AI-generated answer here**, just the raw retrieval results. This is useful for verifying the retrieval step is working correctly on its own.

---

## 16. Asking Questions

1. Click **"Ask Knowledge Base"** in the sidebar.
2. Type a natural-language question, e.g.: `What is our remote work policy?`
3. Press Enter or click the send button.
4. Watch the answer stream in token-by-token, followed by a list of **source citations** showing exactly which document and chunk the answer came from.
5. Ask a follow-up question (e.g. `what about equipment?`) - the assistant remembers the conversation so far.
6. Click **"Clear conversation"** at any time to start a fresh session.

---

## 17. Testing Every Feature

Use this checklist to confirm everything works end-to-end:

| # | Feature | How to test | Expected result |
|---|---|---|---|
| 1 | Dashboard loads | Visit `http://localhost:8000` | Sidebar + stat cards render |
| 2 | Dark mode | Click "Toggle theme" | Colors invert, persists on reload |
| 3 | Upload | Upload a sample `.md` file | Status becomes `INDEXED` |
| 4 | Upload validation | Upload a `.zip` file | Clear error: unsupported file type |
| 5 | Document list | Open Knowledge Library | Uploaded doc appears with chunk count |
| 6 | Delete | Click Delete on a document | Removed from table and vector index |
| 7 | Reindex | Click "Reindex All Documents" | Success alert with duration and chunk count |
| 8 | Semantic search | Search a relevant phrase | Ranked chunks with relevance scores |
| 9 | Chat (streaming) | Ask a question with "Stream response" checked | Answer appears token-by-token |
| 10 | Chat (non-streaming) | Uncheck "Stream response", ask again | Full answer appears at once |
| 11 | Citations | Any chat answer | Source chips shown below the answer |
| 12 | Conversation memory | Ask a follow-up question | Assistant uses prior context correctly |
| 13 | Swagger docs | Visit `/api/docs` | All endpoints listed and callable |
| 14 | Responsive layout | Resize browser window narrow | Sidebar collapses to a top bar |

---

## 18. Running Automated Tests

This project includes a `pytest` test suite that runs without needing a real OpenAI key (it tests chunking logic, validation, and health checks directly).

```bash
pytest -v
```

**Expected output (abbreviated):**
```
tests/test_chunking.py::test_chunk_document_splits_long_text PASSED
tests/test_health.py::test_health_check_returns_ok PASSED
tests/test_documents.py::test_upload_rejects_unsupported_file_type PASSED
...
12 passed in 1.4s
```

From VS Code, you can also click the **Testing** icon (flask-shaped) in the left sidebar to run and debug individual tests visually, or use the pre-configured **"Pytest: Run All Tests"** launch configuration (press `F5` and select it).

---

## 19. Updating Dependencies

To check for and apply newer package versions safely:

```bash
pip list --outdated
```

Update a specific package:
```bash
pip install --upgrade fastapi
```

After upgrading, always re-run the test suite (`pytest -v`) to confirm nothing broke, and update the pinned version in `requirements.txt` to match what you tested:

```bash
pip freeze | findstr fastapi # Windows
pip freeze | grep fastapi # macOS/Linux
```

---

## 20. Project Architecture

This project follows **Clean Architecture** - code is organized into layers, and dependencies only point "inward":

```
API layer (FastAPI routes)
      ↓ depends on
Service layer (RAG pipeline, business logic)
      ↓ depends on
Repository layer (database, in-memory stores)
      ↓ depends on
Domain layer (plain data models - no framework code)
```

The **RAG pipeline** itself is six independent stages (Loader -> Chunker -> Embeddings -> Indexer -> Retriever -> Generator), each in its own file under `app/services/`. See the main [README.md](README.md#knowledge-base-architecture) for the full diagram and a description of every stage.

---

## 21. Folder Structure

See the [Folder Structure section of README.md](README.md#folder-structure) for the complete, annotated directory tree.

---

## 22. Common Errors

| Error message | What it means | Fix |
|---|---|---|
| `'python' is not recognized as an internal or external command` | Python isn't on your PATH | Reinstall Python and check "Add python.exe to PATH" (Section 1) |
| `No module named uvicorn` | Dependencies weren't installed, or virtual environment isn't active | Run steps 7 and 8 again |
| `OPENAI_API_KEY is not set` | `.env` is missing or still has the placeholder key | Redo Section 9 and 10 |
| `Address already in use` | Port 8000 is taken by another program | Run `uvicorn app.main:app --reload --port 8001` and open that port instead |
| `UnsupportedFileTypeError` / `415` | You uploaded a file type that isn't PDF/MD/TXT/DOCX | Convert the file or check the extension |
| `EmptyKnowledgeBaseError` / `409` | You asked a question before uploading any documents | Upload at least one document first |
| PowerShell: `cannot be loaded because running scripts is disabled` | Windows execution policy blocks activation scripts | See the tip at the end of Section 7 |

---

## 23. Troubleshooting

If something isn't working, work through this checklist top to bottom:

1. **Is the virtual environment active?** Your terminal prompt should show `(.venv)`. If not, redo Section 7.
2. **Are dependencies installed?** Run `pip show fastapi` - if it says "not found", redo Section 8.
3. **Is `.env` configured?** Open it and confirm `OPENAI_API_KEY` starts with `sk-` and isn't the placeholder text.
4. **Is the server actually running?** Check the terminal for `Application startup complete.` If you see a traceback instead, read the last few lines - they usually name the exact problem.
5. **Restart clean:** stop the server (`Ctrl+C`), close the terminal, open a new one, reactivate the virtual environment, and run `uvicorn app.main:app --reload` again.
6. **Check the log file:** open `logs/app.log` for a more detailed history of what happened.
7. Still stuck? See the more detailed [Troubleshooting table in README.md](README.md#troubleshooting), which covers network/proxy issues, streaming/reverse-proxy problems, and database errors.

---

## 24. FAQ

**Do I need to know how to code to use this?**
No - running the app and using the dashboard requires no coding. Modifying the source code does require basic Python knowledge.

**Does this send my documents to OpenAI?**
Yes - document chunks are sent to OpenAI's API to generate embeddings, and relevant chunks are sent along with your questions to generate answers. Do not upload highly sensitive documents unless this is acceptable under your organization's data policy. See [Section 25](#25-security-best-practices).

**Can I use a different AI provider instead of OpenAI?**
Not out of the box - the generation and embedding services are built specifically around the OpenAI SDK. You could adapt `app/services/generation_service.py` and `app/services/embedding_service.py` to call a different provider, since they're isolated behind clean interfaces.

**Why SQLite instead of a "real" database?**
SQLite is a single file, requires no separate server, and is perfectly capable for this use case. If you need multi-user concurrent write access at scale, set `DATABASE_URL` to a PostgreSQL connection string - the code supports both without changes.

**How much does this cost to run?**
Costs come entirely from OpenAI API usage (embeddings + generation), typically fractions of a cent per question and per document page. Check current pricing at https://openai.com/api/pricing/

**Can multiple people use this at once?**
Yes, for reading/searching. The SQLite database and FAISS index are shared across all requests to a single running server instance. Conversation memory is currently per-session and stored in server memory (see the note in `conversation_repository.py`), so it resets if the server restarts.

---

## 25. Security Best Practices

- **Never commit `.env`** to Git - it's already excluded, but double-check with `git status` before pushing.
- **Rotate your API key** if you ever accidentally expose it (e.g., pasted in a chat, screenshot, or public repo).
- **Set spending limits** on your OpenAI account (Settings -> Limits) to avoid unexpected charges.
- **Don't upload confidential/regulated data** (PII, health records, financial secrets) unless your organization has approved sending such data to OpenAI's API under its data usage terms.
- **Run behind authentication in production.** This project ships without built-in user authentication - it's designed for trusted internal networks or as a foundation to add auth (API keys, OAuth2/JWT, SSO) before exposing it publicly.
- **Keep dependencies updated** (Section 19) to receive security patches.
- **Use HTTPS in production**, terminating TLS at a reverse proxy (Nginx, Caddy, or your cloud provider's load balancer).

---

## 26. Recommended Learning Resources

| Topic | Resource |
|---|---|
| Python basics | https://docs.python.org/3/tutorial/ |
| FastAPI | https://fastapi.tiangolo.com/tutorial/ |
| Pydantic v2 | https://docs.pydantic.dev/latest/ |
| LangChain | https://python.langchain.com/docs/introduction/ |
| RAG concepts | https://platform.openai.com/docs/guides/retrieval |
| FAISS | https://github.com/facebookresearch/faiss/wiki |
| Git basics | https://git-scm.com/book/en/v2 |
| VS Code Python tutorial | https://code.visualstudio.com/docs/python/python-tutorial |

---

## 27. Next Learning Steps

Once you're comfortable running the application, try these hands-on extensions to deepen your understanding:

1. **Change the chunk size** in `.env` (`CHUNK_SIZE`, `CHUNK_OVERLAP`), reindex, and observe how retrieval quality changes.
2. **Swap the embedding model** (e.g. to `text-embedding-3-large`) and compare search relevance scores.
3. **Add a new document loader** (e.g. `.csv` or `.html` support) in `app/services/document_loader.py`.
4. **Write a new prompt template** in `app/services/prompt_templates.py` that answers in a different tone or format (e.g. always as bullet points).
5. **Add authentication** to the API using FastAPI's dependency system - start with a simple API-key header check in `app/api/dependencies.py`.
6. **Add a new test** in `tests/` for a feature you just built, and confirm it passes with `pytest -v`.
7. **Read through `app/services/rag_pipeline.py`** end to end - it's the shortest file that ties every other concept in this guide together.

Congratulations - you now have a working, understood, enterprise-grade RAG application. 🎉
