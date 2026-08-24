"""
Dependency injection composition root.

Builds and caches every service/repository singleton used by the API layer.
FastAPI's `Depends` calls these factory functions, which in turn depend on
each other explicitly - a lightweight manual DI container appropriate for
an application of this size (avoids pulling in a full DI framework).
"""
from __future__ import annotations

from functools import lru_cache

from app.core.config import Settings, get_settings
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.database import create_db_engine, create_session_factory, init_db
from app.repositories.document_repository import DocumentRepository
from app.services.chunking_service import ChunkingService
from app.services.document_loader import DocumentLoader
from app.services.document_service import DocumentService
from app.services.embedding_service import EmbeddingService
from app.services.generation_service import GenerationService
from app.services.rag_pipeline import RagPipeline
from app.services.retrieval_service import RetrievalService
from app.services.vector_store_service import VectorStoreService


@lru_cache
def get_document_repository() -> DocumentRepository:
    settings = get_settings()
    engine = create_db_engine(settings)
    init_db(engine)
    session_factory = create_session_factory(engine)
    return DocumentRepository(session_factory)


@lru_cache
def get_conversation_repository() -> ConversationRepository:
    settings = get_settings()
    return ConversationRepository(max_turns=settings.max_conversation_turns)


@lru_cache
def get_document_loader() -> DocumentLoader:
    return DocumentLoader()


@lru_cache
def get_chunking_service() -> ChunkingService:
    settings = get_settings()
    return ChunkingService(chunk_size=settings.chunk_size, chunk_overlap=settings.chunk_overlap)


@lru_cache
def get_embedding_service() -> EmbeddingService:
    settings = get_settings()
    return EmbeddingService(api_key=settings.openai_api_key, model=settings.openai_embedding_model)


@lru_cache
def get_vector_store_service() -> VectorStoreService:
    settings = get_settings()
    return VectorStoreService(embedding_service=get_embedding_service(), persist_dir=settings.vector_store_dir)


@lru_cache
def get_generation_service() -> GenerationService:
    settings = get_settings()
    return GenerationService(
        api_key=settings.openai_api_key,
        model=settings.openai_chat_model,
        timeout=settings.openai_request_timeout,
    )


@lru_cache
def get_retrieval_service() -> RetrievalService:
    return RetrievalService(vector_store=get_vector_store_service())


@lru_cache
def get_rag_pipeline() -> RagPipeline:
    return RagPipeline(retrieval_service=get_retrieval_service(), generation_service=get_generation_service())


@lru_cache
def get_document_service() -> DocumentService:
    settings = get_settings()
    return DocumentService(
        settings=settings,
        repository=get_document_repository(),
        loader=get_document_loader(),
        chunker=get_chunking_service(),
        vector_store=get_vector_store_service(),
    )


def reset_cached_dependencies() -> None:
    """Clear all cached singletons (used by the test suite for isolation)."""
    for factory in (
        get_document_repository,
        get_conversation_repository,
        get_document_loader,
        get_chunking_service,
        get_embedding_service,
        get_vector_store_service,
        get_generation_service,
        get_retrieval_service,
        get_rag_pipeline,
        get_document_service,
    ):
        factory.cache_clear()  # type: ignore[attr-defined]
    get_settings.cache_clear()
