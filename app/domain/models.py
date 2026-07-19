"""
Domain entities.

These are the core business objects of the knowledge base, independent of
FastAPI, SQLAlchemy, or LangChain. Persistence and API layers convert to/from
these types at their boundaries.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import StrEnum

from pydantic import BaseModel, Field


class DocumentStatus(StrEnum):
    """Lifecycle state of an uploaded document."""

    UPLOADED = "uploaded"
    PROCESSING = "processing"
    INDEXED = "indexed"
    FAILED = "failed"


class DocumentType(StrEnum):
    """Supported source document formats."""

    PDF = "pdf"
    MARKDOWN = "markdown"
    TEXT = "text"
    DOCX = "docx"


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return str(uuid.uuid4())


class Document(BaseModel):
    """A source document that has been uploaded to the knowledge base."""

    id: str = Field(default_factory=_new_id)
    filename: str
    original_filename: str
    document_type: DocumentType
    status: DocumentStatus = DocumentStatus.UPLOADED
    size_bytes: int = 0
    chunk_count: int = 0
    uploaded_at: datetime = Field(default_factory=_now)
    indexed_at: datetime | None = None
    error_message: str | None = None
    checksum: str | None = None


class DocumentChunk(BaseModel):
    """A single chunk of a document, as stored alongside vectors."""

    chunk_id: str = Field(default_factory=_new_id)
    document_id: str
    document_filename: str
    chunk_index: int
    text: str
    page_number: int | None = None


class Citation(BaseModel):
    """A source citation attached to a generated answer."""

    document_id: str
    document_filename: str
    chunk_index: int
    snippet: str
    relevance_score: float | None = None
    page_number: int | None = None


class ChatRole(StrEnum):
    USER = "user"
    ASSISTANT = "assistant"


class ChatMessage(BaseModel):
    """A single turn in a conversation."""

    role: ChatRole
    content: str
    citations: list[Citation] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=_now)


class Conversation(BaseModel):
    """An in-memory conversation session, used for short-term memory."""

    session_id: str = Field(default_factory=_new_id)
    messages: list[ChatMessage] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(default_factory=_now)
