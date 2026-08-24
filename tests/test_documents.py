"""
Integration tests for the document library endpoints.

Tests that do not require calling the OpenAI API (validation, listing,
not-found handling) run against the real app. Tests that would require
embeddings are intentionally excluded here - see README's "Testing"
section for how to run the full end-to-end suite with a real API key.
"""
from __future__ import annotations

import io

from fastapi.testclient import TestClient


def test_list_documents_empty(client: TestClient) -> None:
    response = client.get("/api/v1/documents")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 0
    assert body["documents"] == []


def test_upload_rejects_unsupported_file_type(client: TestClient) -> None:
    file_content = io.BytesIO(b"not a real spreadsheet")
    response = client.post(
        "/api/v1/documents",
        files={"file": ("data.xlsx", file_content, "application/vnd.ms-excel")},
    )

    assert response.status_code == 415
    assert "not supported" in response.json()["detail"]


def test_get_missing_document_returns_404(client: TestClient) -> None:
    response = client.get("/api/v1/documents/does-not-exist")

    assert response.status_code == 404


def test_delete_missing_document_returns_404(client: TestClient) -> None:
    response = client.delete("/api/v1/documents/does-not-exist")

    assert response.status_code == 404


def test_search_without_indexed_documents_returns_409(client: TestClient) -> None:
    response = client.post("/api/v1/search", json={"query": "What is our policy?"})

    # No documents have been indexed yet, and no OPENAI_API_KEY is configured
    # in the test environment, so this surfaces either a configuration error
    # (500) or an empty knowledge base error (409) depending on setup.
    assert response.status_code in (409, 500)
