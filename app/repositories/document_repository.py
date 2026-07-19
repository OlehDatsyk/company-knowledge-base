"""
Document metadata repository.

Encapsulates all SQL access for `Document` entities so services never touch
SQLAlchemy directly. Follows the repository pattern from Clean Architecture:
the service layer depends only on this interface's method signatures.
"""
from __future__ import annotations

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, sessionmaker

from app.core.exceptions import DocumentNotFoundError
from app.domain.models import Document, DocumentStatus, DocumentType
from app.repositories.database import DocumentRecord


def _to_domain(record: DocumentRecord) -> Document:
    return Document(
        id=record.id,
        filename=record.filename,
        original_filename=record.original_filename,
        document_type=DocumentType(record.document_type),
        status=DocumentStatus(record.status),
        size_bytes=record.size_bytes,
        chunk_count=record.chunk_count,
        uploaded_at=record.uploaded_at,
        indexed_at=record.indexed_at,
        error_message=record.error_message,
        checksum=record.checksum,
    )


def _to_record(document: Document) -> DocumentRecord:
    return DocumentRecord(
        id=document.id,
        filename=document.filename,
        original_filename=document.original_filename,
        document_type=document.document_type.value,
        status=document.status.value,
        size_bytes=document.size_bytes,
        chunk_count=document.chunk_count,
        uploaded_at=document.uploaded_at,
        indexed_at=document.indexed_at,
        error_message=document.error_message,
        checksum=document.checksum,
    )


class DocumentRepository:
    """CRUD operations for document metadata, backed by SQLAlchemy."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def add(self, document: Document) -> Document:
        with self._session_factory() as session:
            record = _to_record(document)
            session.add(record)
            session.commit()
            session.refresh(record)
            return _to_domain(record)

    def get(self, document_id: str) -> Document:
        with self._session_factory() as session:
            record = session.get(DocumentRecord, document_id)
            if record is None:
                raise DocumentNotFoundError(document_id)
            return _to_domain(record)

    def get_optional(self, document_id: str) -> Document | None:
        with self._session_factory() as session:
            record = session.get(DocumentRecord, document_id)
            return _to_domain(record) if record else None

    def list_all(self) -> list[Document]:
        with self._session_factory() as session:
            stmt = select(DocumentRecord).order_by(DocumentRecord.uploaded_at.desc())
            records = session.execute(stmt).scalars().all()
            return [_to_domain(r) for r in records]

    def update(self, document: Document) -> Document:
        with self._session_factory() as session:
            record = session.get(DocumentRecord, document.id)
            if record is None:
                raise DocumentNotFoundError(document.id)
            record.status = document.status.value
            record.chunk_count = document.chunk_count
            record.indexed_at = document.indexed_at
            record.error_message = document.error_message
            record.checksum = document.checksum
            session.commit()
            session.refresh(record)
            return _to_domain(record)

    def delete(self, document_id: str) -> None:
        with self._session_factory() as session:
            record = session.get(DocumentRecord, document_id)
            if record is None:
                raise DocumentNotFoundError(document_id)
            session.execute(delete(DocumentRecord).where(DocumentRecord.id == document_id))
            session.commit()

    def count(self) -> int:
        with self._session_factory() as session:
            return len(session.execute(select(DocumentRecord.id)).all())
