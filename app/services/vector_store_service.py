"""
Vector store service.

Stage 4 of the RAG pipeline: Indexer / Retriever.

Wraps a LangChain FAISS vector store persisted to disk. Provides:
  - `add_chunks`: embed and index new document chunks
  - `remove_document`: rebuild the index excluding a given document's chunks
  - `similarity_search`: semantic search returning ranked (chunk, score) pairs
  - `rebuild`: full reindex from a fresh set of chunks

FAISS is used because it is lightweight, has no external server dependency,
and persists to a small set of local files — a good fit for a self-contained,
<25 MB-footprint repository.
"""
from __future__ import annotations

import shutil
import threading
from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document as LCDocument

from app.core.exceptions import EmptyKnowledgeBaseError, VectorStoreError
from app.core.logging_config import get_logger
from app.domain.models import DocumentChunk
from app.services.embedding_service import EmbeddingService

logger = get_logger(__name__)

_INDEX_NAME = "knowledge_base"


class VectorStoreService:
    """Manages the FAISS vector index backing semantic search and RAG."""

    def __init__(self, embedding_service: EmbeddingService, persist_dir: Path) -> None:
        self._embedding_service = embedding_service
        self._persist_dir = persist_dir
        self._persist_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._store: FAISS | None = self._load_if_exists()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------
    def _index_path(self) -> Path:
        return self._persist_dir / f"{_INDEX_NAME}.faiss"

    def _load_if_exists(self) -> FAISS | None:
        if not self._index_path().exists():
            return None
        try:
            return FAISS.load_local(
                str(self._persist_dir),
                self._embedding_service.langchain_embeddings,
                index_name=_INDEX_NAME,
                allow_dangerous_deserialization=True,
            )
        except Exception as exc:  # noqa: BLE001
            logger.exception("Failed to load existing FAISS index: %s", exc)
            return None

    def _persist(self) -> None:
        if self._store is not None:
            self._store.save_local(str(self._persist_dir), index_name=_INDEX_NAME)

    @property
    def is_ready(self) -> bool:
        return self._store is not None

    # ------------------------------------------------------------------
    # Mutation
    # ------------------------------------------------------------------
    def add_chunks(self, chunks: list[DocumentChunk]) -> int:
        """Embed and add chunks to the index, creating it if necessary."""
        if not chunks:
            return 0

        documents = [self._chunk_to_lc_document(chunk) for chunk in chunks]

        with self._lock:
            try:
                if self._store is None:
                    self._store = FAISS.from_documents(documents, self._embedding_service.langchain_embeddings)
                else:
                    self._store.add_documents(documents)
                self._persist()
            except Exception as exc:  # noqa: BLE001
                logger.exception("Failed to add chunks to vector store")
                raise VectorStoreError(str(exc)) from exc

        logger.info("Added %d chunks to vector store", len(chunks))
        return len(chunks)

    def remove_document(self, document_id: str) -> None:
        """Remove all vectors belonging to a document by rebuilding the index."""
        with self._lock:
            if self._store is None:
                return
            try:
                ids_to_delete = [
                    doc_id
                    for doc_id, doc in self._store.docstore._dict.items()  # noqa: SLF001
                    if doc.metadata.get("document_id") == document_id
                ]
                if ids_to_delete:
                    self._store.delete(ids_to_delete)
                    self._persist()
                remaining = len(self._store.docstore._dict)  # noqa: SLF001
                if remaining == 0:
                    self.clear()
            except Exception as exc:  # noqa: BLE001
                logger.exception("Failed to remove document '%s' from vector store", document_id)
                raise VectorStoreError(str(exc)) from exc

        logger.info("Removed document '%s' from vector store", document_id)

    def clear(self) -> None:
        """Delete the on-disk index entirely (used before a full reindex)."""
        with self._lock:
            self._store = None
            if self._persist_dir.exists():
                for item in self._persist_dir.glob(f"{_INDEX_NAME}.*"):
                    item.unlink(missing_ok=True)
        logger.info("Vector store cleared")

    def rebuild(self, chunks: list[DocumentChunk]) -> int:
        """Rebuild the entire index from scratch given a full chunk set."""
        self.clear()
        return self.add_chunks(chunks)

    # ------------------------------------------------------------------
    # Query
    # ------------------------------------------------------------------
    def similarity_search(self, query: str, top_k: int) -> list[tuple[DocumentChunk, float]]:
        """Return the top-k most relevant chunks for a query, with scores."""
        if self._store is None:
            raise EmptyKnowledgeBaseError()

        try:
            results = self._store.similarity_search_with_relevance_scores(query, k=top_k)
        except Exception as exc:  # noqa: BLE001
            logger.exception("Similarity search failed")
            raise VectorStoreError(str(exc)) from exc

        output: list[tuple[DocumentChunk, float]] = []
        for lc_doc, score in results:
            chunk = self._lc_document_to_chunk(lc_doc)
            output.append((chunk, float(score)))
        return output

    # ------------------------------------------------------------------
    # Conversion helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _chunk_to_lc_document(chunk: DocumentChunk) -> LCDocument:
        return LCDocument(
            page_content=chunk.text,
            metadata={
                "chunk_id": chunk.chunk_id,
                "document_id": chunk.document_id,
                "document_filename": chunk.document_filename,
                "chunk_index": chunk.chunk_index,
                "page_number": chunk.page_number,
            },
        )

    @staticmethod
    def _lc_document_to_chunk(lc_doc: LCDocument) -> DocumentChunk:
        metadata = lc_doc.metadata
        return DocumentChunk(
            chunk_id=metadata.get("chunk_id", ""),
            document_id=metadata.get("document_id", ""),
            document_filename=metadata.get("document_filename", "unknown"),
            chunk_index=metadata.get("chunk_index", 0),
            text=lc_doc.page_content,
            page_number=metadata.get("page_number"),
        )

    def reset_for_rebuild(self) -> None:
        """Ensure a clean directory before a full reindex (used by ReindexService)."""
        if self._persist_dir.exists():
            shutil.rmtree(self._persist_dir, ignore_errors=True)
        self._persist_dir.mkdir(parents=True, exist_ok=True)
