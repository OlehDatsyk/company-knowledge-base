"""
Shared pytest fixtures.

Redirects all filesystem/database paths to a temporary directory and clears
cached dependency singletons before each test, so the test suite never
touches the developer's real `data/` directory and each test starts from a
clean slate.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def temp_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point all storage paths at a temp directory and clear settings cache."""
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("VECTOR_STORE_DIR", str(tmp_path / "vector_store"))
    monkeypatch.setenv("LOG_DIR", str(tmp_path / "logs"))
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setenv("LOG_TO_FILE", "false")
    monkeypatch.setenv("OPENAI_API_KEY", os.environ.get("OPENAI_API_KEY", ""))

    from app.api.dependencies import reset_cached_dependencies

    reset_cached_dependencies()
    yield tmp_path
    reset_cached_dependencies()


@pytest.fixture
def client(temp_env: Path) -> TestClient:
    """A FastAPI TestClient wired to the temp-directory environment."""
    from app.main import app

    return TestClient(app)
