"""
Semantic search endpoint.

Retrieval-only endpoint (no generation) — useful for demonstrating pure
vector search / embedding relevance independent of the LLM, and for
power-users who want raw source snippets.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.dependencies import get_retrieval_service
from app.core.config import Settings, get_settings
from app.domain.schemas import SearchRequest, SearchResponse, SearchResultItem
from app.services.retrieval_service import RetrievalService

router = APIRouter(prefix="/search", tags=["Search"])


@router.post("", response_model=SearchResponse, summary="Semantic search over the knowledge base")
def semantic_search(
    request: SearchRequest,
    retrieval_service: RetrievalService = Depends(get_retrieval_service),
    settings: Settings = Depends(get_settings),
) -> SearchResponse:
    """Return the most semantically relevant chunks for a query, without
    invoking the language model — pure embedding-based retrieval."""
    top_k = request.top_k or settings.top_k_results
    results, duration_ms = retrieval_service.retrieve(request.query, top_k)

    items = [
        SearchResultItem(
            document_id=chunk.document_id,
            document_filename=chunk.document_filename,
            chunk_index=chunk.chunk_index,
            text=chunk.text,
            relevance_score=round(score, 4),
        )
        for chunk, score in results
    ]

    return SearchResponse(
        query=request.query,
        results=items,
        total_results=len(items),
        duration_ms=round(duration_ms, 2),
    )
