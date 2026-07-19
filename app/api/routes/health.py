"""Health and system status endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.dependencies import get_document_repository, get_vector_store_service
from app.core.config import Settings, get_settings
from app.domain.schemas import HealthResponse
from app.repositories.document_repository import DocumentRepository
from app.services.vector_store_service import VectorStoreService

router = APIRouter(tags=["System"])


@router.get("/health", response_model=HealthResponse, summary="Application health and readiness")
def health_check(
    settings: Settings = Depends(get_settings),
    repository: DocumentRepository = Depends(get_document_repository),
    vector_store: VectorStoreService = Depends(get_vector_store_service),
) -> HealthResponse:
    """Report application status, configuration readiness, and index state."""
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
        openai_configured=bool(settings.openai_api_key),
        documents_indexed=repository.count(),
        vector_store_ready=vector_store.is_ready,
    )
