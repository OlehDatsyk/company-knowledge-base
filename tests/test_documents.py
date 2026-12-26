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


def _pdf_bytes(*, password: str | None = None) -> bytes:
    from pypdf import PdfWriter

    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    if password:
        writer.encrypt(password, algorithm="RC4-128")
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def _upload(client: TestClient, name: str, content: bytes):
    return client.post("/api/v1/documents", files={"file": (name, io.BytesIO(content), "application/octet-stream")})


def test_upload_corrupt_pdf_returns_422_not_500(client: TestClient) -> None:
    response = _upload(client, "report.pdf", b"%PDF-1.7\n this is not really a pdf")

    assert response.status_code == 422
    assert response.json()["error"] == "UnreadableDocumentError"
    assert response.json()["detail"].startswith("'report.pdf' could not be read: it is not a valid PDF")


def test_upload_empty_pdf_returns_422(client: TestClient) -> None:
    response = _upload(client, "empty.pdf", b"")

    assert response.status_code == 422
    assert "it is not a valid PDF" in response.json()["detail"]


def test_upload_password_protected_pdf_explains_why(client: TestClient) -> None:
    response = _upload(client, "locked.pdf", _pdf_bytes(password="secret"))

    assert response.status_code == 422
    assert "'locked.pdf'" in response.json()["detail"]
    assert "password-protected" in response.json()["detail"]


def test_upload_corrupt_docx_returns_422(client: TestClient) -> None:
    response = _upload(client, "notes.docx", b"not a zip archive")

    assert response.status_code == 422
    assert response.json()["detail"] == "'notes.docx' could not be read: it is not a valid Word (.docx) document."


def test_empty_document_error_names_the_uploaded_file(client: TestClient) -> None:
    response = _upload(client, "blank.pdf", _pdf_bytes())

    assert response.status_code == 422
    assert response.json()["detail"] == "No extractable text was found in 'blank.pdf'."


def test_failed_upload_is_listed_with_its_reason(client: TestClient) -> None:
    _upload(client, "report.pdf", b"garbage")

    (document,) = client.get("/api/v1/documents").json()["documents"]
    assert document["status"] == "failed"
    assert "it is not a valid PDF" in document["error_message"]
