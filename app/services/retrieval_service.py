"""
Retrieval service.

Stage 5 of the RAG pipeline: Retriever.

Queries the vector store for the most relevant chunks and converts them into
domain `Citation` objects, applying a minimum relevance threshold so
low-quality matches are not surfaced as sources.
"""
from __future__ import annotations

import time

from app.core.logging_config import get_logger
from app.domain.models import Citation, DocumentChunk
from app.services.vector_store_service import VectorStoreService

logger = get_logger(__name__)

_MIN_RELEVANCE_SCORE = 0.15


class RetrievalService:
    """Performs semantic search over the vector store."""

    def __init__(self, vector_store: VectorStoreService) -> None:
        self._vector_store = vector_store

    def retrieve(self, query: str, top_k: int) -> tuple[list[tuple[DocumentChunk, float]], float]:
        """Return relevant (chunk, score) pairs and the search duration in ms."""
        start = time.perf_counter()
        results = self._vector_store.similarity_search(query, top_k=top_k)
        duration_ms = (time.perf_counter() - start) * 1000

        filtered = [(chunk, score) for chunk, score in results if score >= _MIN_RELEVANCE_SCORE]
        logger.info(
            "Retrieved %d/%d chunks above relevance threshold for query (%.1fms)",
            len(filtered),
            len(results),
            duration_ms,
        )
        return filtered, duration_ms

    @staticmethod
    def to_citations(results: list[tuple[DocumentChunk, float]]) -> list[Citation]:
        citations: list[Citation] = []
        for chunk, score in results:
            snippet = chunk.text[:280] + ("..." if len(chunk.text) > 280 else "")
            citations.append(
                Citation(
                    document_id=chunk.document_id,
                    document_filename=chunk.document_filename,
                    chunk_index=chunk.chunk_index,
                    snippet=snippet,
                    relevance_score=round(score, 4),
                    page_number=chunk.page_number,
                )
            )
        return citations
