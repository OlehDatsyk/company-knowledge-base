"""
Generation service.

Stage 6 of the RAG pipeline: Generator.

Wraps the OpenAI Python SDK's Responses API (`client.responses.create`) to
turn a grounded prompt (question + retrieved context) into a final answer.
Supports both a single-shot call and a streaming generator for
token-by-token delivery over Server-Sent Events.
"""
from __future__ import annotations

from collections.abc import Iterator

from openai import OpenAI

from app.core.exceptions import GenerationError
from app.core.logging_config import get_logger
from app.services.prompt_templates import SYSTEM_PROMPT

logger = get_logger(__name__)


class GenerationService:
    """Generates grounded answers using OpenAI's Responses API."""

    def __init__(self, api_key: str, model: str, timeout: int) -> None:
        self._client = OpenAI(api_key=api_key, timeout=timeout)
        self._model = model

    @property
    def model(self) -> str:
        return self._model

    def generate(self, prompt: str) -> str:
        """Generate a complete answer in a single, non-streaming call."""
        try:
            response = self._client.responses.create(
                model=self._model,
                instructions=SYSTEM_PROMPT,
                input=prompt,
            )
        except Exception as exc:  # noqa: BLE001
            logger.exception("OpenAI Responses API call failed")
            raise GenerationError(str(exc)) from exc

        return self._extract_text(response)

    def generate_stream(self, prompt: str) -> Iterator[str]:
        """Yield the answer incrementally as text deltas arrive."""
        try:
            with self._client.responses.stream(
                model=self._model,
                instructions=SYSTEM_PROMPT,
                input=prompt,
            ) as stream:
                for event in stream:
                    if event.type == "response.output_text.delta":
                        yield event.delta
                    elif event.type == "response.error":
                        raise GenerationError(str(event.error))
                stream.until_done()
        except GenerationError:
            raise
        except Exception as exc:  # noqa: BLE001
            logger.exception("OpenAI Responses API streaming call failed")
            raise GenerationError(str(exc)) from exc

    @staticmethod
    def _extract_text(response) -> str:  # noqa: ANN001
        """Extract plain text from a Responses API result object."""
        text = getattr(response, "output_text", None)
        if text:
            return text.strip()

        # Fallback: manually walk the output structure if `output_text` is unavailable.
        collected: list[str] = []
        for item in getattr(response, "output", []) or []:
            for content in getattr(item, "content", []) or []:
                value = getattr(content, "text", None)
                if value:
                    collected.append(value)
        return "".join(collected).strip()
