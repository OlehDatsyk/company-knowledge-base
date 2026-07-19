"""
RAG pipeline orchestrator.

Ties together retrieval and generation into the end-to-end flow:

    Query -> Retriever -> Context -> Prompt Template -> Generator -> Answer + Citations

This is the class routes call for both `/search` (retrieval only) and
`/chat` (retrieval + generation), keeping the pipeline logic in one place
per Clean Architecture (routes stay thin; orchestration lives in services).
"""
from __future__ import annotations

from collections.abc import Iterator

from app.core.logging_config import get_logger
from app.domain.models import ChatMessage, Citation, DocumentChunk
from app.services.generation_service import GenerationService
from app.services.prompt_templates import build_rag_prompt
from app.services.retrieval_service import RetrievalService

logger = get_logger(__name__)


class RagPipeline:
    """Coordinates retrieval and generation to answer natural-language questions."""

    def __init__(self, retrieval_service: RetrievalService, generation_service: GenerationService) -> None:
        self._retrieval = retrieval_service
        self._generation = generation_service

    def _retrieve_chunks(self, question: str, top_k: int) -> tuple[list[DocumentChunk], list[Citation]]:
        results, _duration_ms = self._retrieval.retrieve(question, top_k)
        chunks = [chunk for chunk, _score in results]
        citations = self._retrieval.to_citations(results)
        return chunks, citations

    def answer(
        self,
        question: str,
        top_k: int,
        history: list[ChatMessage] | None = None,
    ) -> tuple[str, list[Citation]]:
        """Answer a question synchronously, returning (answer_text, citations)."""
        chunks, citations = self._retrieve_chunks(question, top_k)
        prompt = build_rag_prompt(question, chunks, history or [])
        answer_text = self._generation.generate(prompt)
        return answer_text, citations

    def answer_stream(
        self,
        question: str,
        top_k: int,
        history: list[ChatMessage] | None = None,
    ) -> tuple[Iterator[str], list[Citation]]:
        """Answer a question with a streaming generator, returning (stream, citations).

        Citations are resolved up-front (retrieval is not itself streamed),
        so the caller can send them immediately alongside the first tokens.
        """
        chunks, citations = self._retrieve_chunks(question, top_k)
        prompt = build_rag_prompt(question, chunks, history or [])
        return self._generation.generate_stream(prompt), citations

    @property
    def model_name(self) -> str:
        return self._generation.model
