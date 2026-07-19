"""
API-facing Pydantic schemas (request / response models).

Kept separate from `domain.models` so that the wire format (what clients see)
can evolve independently of internal domain entities.
"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.models import DocumentStatus, DocumentType


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------
class DocumentResponse(BaseModel):
    id: str
    filename: str
    original_filename: str
    document_type: DocumentType
    status: DocumentStatus
    size_bytes: int
    chunk_count: int
    uploaded_at: datetime
    indexed_at: datetime | None = None
    error_message: str | None = None


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]
    total: int
    total_chunks: int


class DocumentUploadResponse(BaseModel):
    document: DocumentResponse
    message: str


class ReindexResponse(BaseModel):
    documents_processed: int
    chunks_indexed: int
    failed_documents: list[str] = Field(default_factory=list)
    duration_seconds: float


class DeleteResponse(BaseModel):
    document_id: str
    message: str


# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------
class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    top_k: int | None = Field(default=None, ge=1, le=20)


class SearchResultItem(BaseModel):
    document_id: str
    document_filename: str
    chunk_index: int
    text: str
    relevance_score: float


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResultItem]
    total_results: int
    duration_ms: float


# ---------------------------------------------------------------------------
# Chat / RAG
# ---------------------------------------------------------------------------
class CitationResponse(BaseModel):
    document_id: str
    document_filename: str
    chunk_index: int
    snippet: str
    relevance_score: float | None = None


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    session_id: str | None = Field(
        default=None, description="Existing conversation session id. Omit to start a new one."
    )
    top_k: int | None = Field(default=None, ge=1, le=20)


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    citations: list[CitationResponse]
    model: str


class ChatMessageResponse(BaseModel):
    role: str
    content: str
    citations: list[CitationResponse] = Field(default_factory=list)
    created_at: datetime


class ConversationResponse(BaseModel):
    session_id: str
    messages: list[ChatMessageResponse]


# ---------------------------------------------------------------------------
# System
# ---------------------------------------------------------------------------
class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    environment: str
    openai_configured: bool
    documents_indexed: int
    vector_store_ready: bool


class ErrorResponse(BaseModel):
    error: str
    detail: str | None = None
