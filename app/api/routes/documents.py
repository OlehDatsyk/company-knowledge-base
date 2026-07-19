"""
Document library endpoints: upload, list, delete, reindex.

Implements the "Knowledge Library" feature set from the product spec.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, UploadFile, status

from app.api.dependencies import get_document_service
from app.domain.schemas import (
    DeleteResponse,
    DocumentListResponse,
    DocumentResponse,
    DocumentUploadResponse,
    ReindexResponse,
)
from app.services.document_service import DocumentService

router = APIRouter(prefix="/documents", tags=["Knowledge Library"])


def _to_response(document) -> DocumentResponse:  # noqa: ANN001
    return DocumentResponse(**document.model_dump())


@router.post(
    "",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload and index a document",
)
async def upload_document(
    file: UploadFile,
    service: DocumentService = Depends(get_document_service),
) -> DocumentUploadResponse:
    """Upload a PDF, Markdown, TXT, or DOCX file. The document is chunked and
    embedded into the vector store immediately after upload."""
    document = await service.upload(file)
    return DocumentUploadResponse(
        document=_to_response(document),
        message=f"'{document.original_filename}' uploaded and indexed successfully.",
    )


@router.get("", response_model=DocumentListResponse, summary="List all documents in the library")
def list_documents(service: DocumentService = Depends(get_document_service)) -> DocumentListResponse:
    documents = service.list_documents()
    return DocumentListResponse(
        documents=[_to_response(doc) for doc in documents],
        total=len(documents),
        total_chunks=sum(doc.chunk_count for doc in documents),
    )


@router.get("/{document_id}", response_model=DocumentResponse, summary="Get a single document's metadata")
def get_document(document_id: str, service: DocumentService = Depends(get_document_service)) -> DocumentResponse:
    return _to_response(service.get_document(document_id))


@router.delete("/{document_id}", response_model=DeleteResponse, summary="Delete a document from the library")
def delete_document(document_id: str, service: DocumentService = Depends(get_document_service)) -> DeleteResponse:
    service.delete(document_id)
    return DeleteResponse(document_id=document_id, message="Document deleted and removed from the index.")


@router.post("/reindex", response_model=ReindexResponse, summary="Rebuild the entire vector index")
def reindex_documents(service: DocumentService = Depends(get_document_service)) -> ReindexResponse:
    """Reprocess every stored document from scratch and rebuild the FAISS index.

    Useful after changing the embedding model, chunk size, or chunk overlap.
    """
    processed, chunks, failed, duration = service.reindex_all()
    return ReindexResponse(
        documents_processed=processed,
        chunks_indexed=chunks,
        failed_documents=failed,
        duration_seconds=round(duration, 3),
    )
