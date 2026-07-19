"""
Chunking service.

Stage 2 of the RAG pipeline: Chunker.

Splits loaded document text into overlapping, semantically coherent chunks
using LangChain's `RecursiveCharacterTextSplitter`. Overlap preserves context
across chunk boundaries so answers near a split point don't lose meaning.
"""
from __future__ import annotations

import uuid

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.logging_config import get_logger
from app.domain.models import Document, DocumentChunk

logger = get_logger(__name__)


class ChunkingService:
    """Splits document text into overlapping chunks suitable for embedding."""

    def __init__(self, chunk_size: int, chunk_overlap: int) -> None:
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap
        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    def chunk_document(
        self,
        document: Document,
        pages: list[tuple[str, int | None]],
    ) -> list[DocumentChunk]:
        """Convert loaded (text, page_number) pairs into `DocumentChunk`s."""
        chunks: list[DocumentChunk] = []
        chunk_index = 0

        for text, page_number in pages:
            for piece in self._splitter.split_text(text):
                cleaned = piece.strip()
                if not cleaned:
                    continue
                chunks.append(
                    DocumentChunk(
                        chunk_id=str(uuid.uuid4()),
                        document_id=document.id,
                        document_filename=document.original_filename,
                        chunk_index=chunk_index,
                        text=cleaned,
                        page_number=page_number,
                    )
                )
                chunk_index += 1

        logger.info(
            "Chunked document '%s' into %d chunks (size=%d, overlap=%d)",
            document.original_filename,
            len(chunks),
            self._chunk_size,
            self._chunk_overlap,
        )
        return chunks
