"""
Embedding service.

Stage 3 of the RAG pipeline: Embeddings.

Thin wrapper around LangChain's `OpenAIEmbeddings`, which itself calls
OpenAI's embeddings endpoint. Isolated behind this class so the rest of the
codebase depends on a stable interface rather than the LangChain API
directly (Clean Architecture: infrastructure detail behind a seam).
"""
from __future__ import annotations

from langchain_openai import OpenAIEmbeddings

from app.core.exceptions import ConfigurationError
from app.core.logging_config import get_logger

logger = get_logger(__name__)


class EmbeddingService:
    """Produces vector embeddings for text using OpenAI's embedding models.

    The underlying LangChain `OpenAIEmbeddings` client is constructed lazily,
    on first actual use, rather than at `__init__` time. This lets the rest
    of the application (health checks, listing documents, serving the
    dashboard) start up and respond normally even before an API key has been
    configured - the `ConfigurationError` is only raised when an operation
    that truly needs embeddings (indexing or search) is attempted.
    """

    def __init__(self, api_key: str, model: str) -> None:
        self._api_key = api_key
        self._model_name = model
        self._embeddings: OpenAIEmbeddings | None = None
        logger.info("EmbeddingService configured with model '%s' (lazy init)", model)

    @property
    def langchain_embeddings(self) -> OpenAIEmbeddings:
        """Return the LangChain embeddings client, constructing it on first use."""
        if self._embeddings is None:
            if not self._api_key:
                raise ConfigurationError(
                    "OPENAI_API_KEY is not set. Add it to your .env file before indexing "
                    "or searching documents."
                )
            self._embeddings = OpenAIEmbeddings(model=self._model_name, api_key=self._api_key)
        return self._embeddings

    @property
    def model_name(self) -> str:
        return self._model_name
