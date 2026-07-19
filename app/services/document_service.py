"""
Document management service.

Coordinates upload storage, metadata persistence, loading, chunking, and
indexing. This is the orchestrator for the "Knowledge Library" features:
upload, delete, list, and reindex.
"""
from __future__ import annotations

import hashlib
import time
from pathlib import Path

from fastapi import UploadFile

from app.core.config import Settings
from app.core.exceptions import DocumentNotFoundError, FileTooLargeError, UnsupportedFileTypeError
from app.core.logging_config import get_logger
from app.domain.models import Document, DocumentStatus
from app.repositories.document_repository import DocumentRepository
from app.services.chunking_service import ChunkingService
from app.services.document_loader import DocumentLoader, resolve_document_type
from app.services.vector_store_service import VectorStoreService

logger = get_logger(__name__)


class DocumentService:
    """Application service for managing the document knowledge library."""

    def __init__(
        self,
        settings: Settings,
        repository: DocumentRepository,
        loader: DocumentLoader,
        chunker: ChunkingService,
        vector_store: VectorStoreService,
    ) -> None:
        self._settings = settings
        self._repository = repository
        self._loader = loader
        self._chunker = chunker
        self._vector_store = vector_store

    # ------------------------------------------------------------------
    async def upload(self, file: UploadFile) -> Document:
        """Save an uploaded file, persist metadata, then index it."""
        original_filename = file.filename or "untitled"
        document_type = resolve_document_type(original_filename)

        contents = await file.read()
        size_mb = len(contents) / (1024 * 1024)
        if size_mb > self._settings.max_upload_size_mb:
            raise FileTooLargeError(size_mb, self._settings.max_upload_size_mb)

        checksum = hashlib.sha256(contents).hexdigest()
        document = Document(
            filename=f"{checksum[:12]}_{original_filename}",
            original_filename=original_filename,
            document_type=document_type,
            status=DocumentStatus.UPLOADED,
            size_bytes=len(contents),
            checksum=checksum,
        )

        destination = self._settings.upload_dir / document.filename
        destination.write_bytes(contents)
        logger.info("Saved upload '%s' -> %s (%.2f MB)", original_filename, destination, size_mb)

        document = self._repository.add(document)

        try:
            self._index_document(document, destination)
        except Exception as exc:  # noqa: BLE001
            logger.exception("Indexing failed for document '%s'", document.id)
            document.status = DocumentStatus.FAILED
            document.error_message = str(exc)
            self._repository.update(document)
            raise

        return self._repository.get(document.id)

    def _index_document(self, document: Document, file_path: Path) -> None:
        document.status = DocumentStatus.PROCESSING
        self._repository.update(document)

        pages = self._loader.load(file_path, document.document_type)
        chunks = self._chunker.chunk_document(document, pages)
        self._vector_store.add_chunks(chunks)

        document.status = DocumentStatus.INDEXED
        document.chunk_count = len(chunks)
        from datetime import datetime, timezone

        document.indexed_at = datetime.now(timezone.utc)
        self._repository.update(document)
        logger.info("Indexed document '%s' with %d chunks", document.original_filename, len(chunks))

    # ------------------------------------------------------------------
    def list_documents(self) -> list[Document]:
        return self._repository.list_all()

    def get_document(self, document_id: str) -> Document:
        return self._repository.get(document_id)

    def delete(self, document_id: str) -> None:
        document = self._repository.get(document_id)
        self._vector_store.remove_document(document_id)

        file_path = self._settings.upload_dir / document.filename
        file_path.unlink(missing_ok=True)

        self._repository.delete(document_id)
        logger.info("Deleted document '%s' (%s)", document.original_filename, document_id)

    # ------------------------------------------------------------------
    def reindex_all(self) -> tuple[int, int, list[str], float]:
        """Rebuild the entire vector index from all stored documents."""
        start = time.perf_counter()
        documents = self._repository.list_all()
        self._vector_store.reset_for_rebuild()

        total_chunks = 0
        failed: list[str] = []
        all_chunks = []

        for document in documents:
            file_path = self._settings.upload_dir / document.filename
            if not file_path.exists():
                failed.append(document.original_filename)
                document.status = DocumentStatus.FAILED
                document.error_message = "Source file missing from disk."
                self._repository.update(document)
                continue

            try:
                pages = self._loader.load(file_path, document.document_type)
                chunks = self._chunker.chunk_document(document, pages)
                all_chunks.extend(chunks)
                document.chunk_count = len(chunks)
                document.status = DocumentStatus.INDEXED
                document.error_message = None
                from datetime import datetime, timezone

                document.indexed_at = datetime.now(timezone.utc)
                self._repository.update(document)
                total_chunks += len(chunks)
            except Exception as exc:  # noqa: BLE001
                logger.exception("Reindex failed for '%s'", document.original_filename)
                failed.append(document.original_filename)
                document.status = DocumentStatus.FAILED
                document.error_message = str(exc)
                self._repository.update(document)

        if all_chunks:
            self._vector_store.add_chunks(all_chunks)

        duration = time.perf_counter() - start
        logger.info(
            "Reindex complete: %d documents, %d chunks, %d failures (%.2fs)",
            len(documents),
            total_chunks,
            len(failed),
            duration,
        )
        return len(documents), total_chunks, failed, duration
