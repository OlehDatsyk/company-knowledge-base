"""Unit tests for the chunking service (no external network calls)."""
from __future__ import annotations

from app.domain.models import Document, DocumentStatus, DocumentType
from app.services.chunking_service import ChunkingService


def _make_document() -> Document:
    return Document(
        filename="policy.md",
        original_filename="policy.md",
        document_type=DocumentType.MARKDOWN,
        status=DocumentStatus.UPLOADED,
    )


def test_chunk_document_splits_long_text() -> None:
    service = ChunkingService(chunk_size=50, chunk_overlap=10)
    long_text = "This is a sentence. " * 20  # ~400 characters
    document = _make_document()

    chunks = service.chunk_document(document, [(long_text, None)])

    assert len(chunks) > 1
    assert all(chunk.document_id == document.id for chunk in chunks)
    assert all(len(chunk.text) <= 60 for chunk in chunks)  # allows for overlap/boundary slack


def test_chunk_document_preserves_page_numbers() -> None:
    service = ChunkingService(chunk_size=1000, chunk_overlap=100)
    document = _make_document()

    chunks = service.chunk_document(document, [("Page one text.", 1), ("Page two text.", 2)])

    pages = {chunk.page_number for chunk in chunks}
    assert pages == {1, 2}


def test_chunk_document_skips_empty_pages() -> None:
    service = ChunkingService(chunk_size=1000, chunk_overlap=100)
    document = _make_document()

    chunks = service.chunk_document(document, [("   ", None), ("Real content here.", None)])

    assert len(chunks) == 1
    assert "Real content" in chunks[0].text


def test_chunk_indices_are_sequential() -> None:
    service = ChunkingService(chunk_size=20, chunk_overlap=0)
    document = _make_document()

    chunks = service.chunk_document(document, [("A" * 100, None)])

    indices = [chunk.chunk_index for chunk in chunks]
    assert indices == list(range(len(chunks)))
