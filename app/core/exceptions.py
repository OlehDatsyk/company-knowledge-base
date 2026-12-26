"""
Application-specific exception hierarchy.

Using dedicated exception types (rather than raising bare `Exception` or
`HTTPException` deep inside services) keeps the service layer framework-
agnostic. The API layer is responsible for translating these into proper
HTTP responses (see `app/api/dependencies.py` / exception handlers in
`app/main.py`).
"""
from __future__ import annotations


class KnowledgeBaseError(Exception):
    """Base class for all application-specific errors."""

    def __init__(self, message: str, *, status_code: int = 500) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class DocumentNotFoundError(KnowledgeBaseError):
    """Raised when a requested document does not exist."""

    def __init__(self, document_id: str) -> None:
        super().__init__(f"Document '{document_id}' was not found.", status_code=404)


class UnsupportedFileTypeError(KnowledgeBaseError):
    """Raised when an uploaded file's extension is not supported."""

    def __init__(self, extension: str, allowed: set[str]) -> None:
        super().__init__(
            f"File type '{extension}' is not supported. Allowed types: {', '.join(sorted(allowed))}.",
            status_code=415,
        )


class FileTooLargeError(KnowledgeBaseError):
    """Raised when an uploaded file exceeds the configured size limit."""

    def __init__(self, size_mb: float, max_mb: int) -> None:
        super().__init__(
            f"File is {size_mb:.2f} MB, which exceeds the {max_mb} MB limit.",
            status_code=413,
        )


class EmptyDocumentError(KnowledgeBaseError):
    """Raised when a document contains no extractable text."""

    def __init__(self, filename: str) -> None:
        super().__init__(f"No extractable text was found in '{filename}'.", status_code=422)


class UnreadableDocumentError(KnowledgeBaseError):
    """Raised when an uploaded file is corrupt, truncated or password-protected."""

    def __init__(self, filename: str, reason: str) -> None:
        super().__init__(f"'{filename}' could not be read: {reason}", status_code=422)


class VectorStoreError(KnowledgeBaseError):
    """Raised when the vector store cannot be read, written, or queried."""

    def __init__(self, message: str) -> None:
        super().__init__(f"Vector store error: {message}", status_code=500)


class EmptyKnowledgeBaseError(KnowledgeBaseError):
    """Raised when a search/chat request is made but no documents are indexed."""

    def __init__(self) -> None:
        super().__init__(
            "The knowledge base is empty. Upload and index at least one document first.",
            status_code=409,
        )


class GenerationError(KnowledgeBaseError):
    """Raised when the OpenAI API call for answer generation fails."""

    def __init__(self, message: str) -> None:
        super().__init__(f"Answer generation failed: {message}", status_code=502)


class ConfigurationError(KnowledgeBaseError):
    """Raised when required configuration (e.g. API key) is missing."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=500)
