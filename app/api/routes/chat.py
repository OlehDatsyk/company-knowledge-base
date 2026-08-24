"""
Conversational RAG endpoints.

Provides:
  - POST /chat            - full (non-streaming) grounded answer
  - POST /chat/stream      - Server-Sent Events streaming answer
  - GET  /chat/{session_id} - retrieve conversation history
  - DELETE /chat/{session_id} - clear a conversation session

Conversation memory is threaded through so multi-turn follow-up questions
("what about last quarter?") resolve correctly against prior context.
"""
from __future__ import annotations

import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.api.dependencies import get_conversation_repository, get_rag_pipeline
from app.core.config import Settings, get_settings
from app.core.exceptions import KnowledgeBaseError
from app.core.logging_config import get_logger
from app.domain.models import ChatMessage, ChatRole
from app.domain.schemas import (
    ChatMessageResponse,
    ChatRequest,
    ChatResponse,
    CitationResponse,
    ConversationResponse,
)
from app.repositories.conversation_repository import ConversationRepository
from app.services.rag_pipeline import RagPipeline

logger = get_logger(__name__)
router = APIRouter(prefix="/chat", tags=["Chat"])


def _citation_responses(citations) -> list[CitationResponse]:  # noqa: ANN001
    return [CitationResponse(**c.model_dump()) for c in citations]


@router.post("", response_model=ChatResponse, summary="Ask a question (non-streaming)")
def chat(
    request: ChatRequest,
    pipeline: RagPipeline = Depends(get_rag_pipeline),
    conversations: ConversationRepository = Depends(get_conversation_repository),
    settings: Settings = Depends(get_settings),
) -> ChatResponse:
    """Ask a natural-language question and receive a grounded answer with citations."""
    conversation = conversations.get_or_create(request.session_id)
    top_k = request.top_k or settings.top_k_results

    answer, citations = pipeline.answer(request.message, top_k, conversation.messages)

    conversations.append_message(conversation.session_id, ChatMessage(role=ChatRole.USER, content=request.message))
    conversations.append_message(
        conversation.session_id,
        ChatMessage(role=ChatRole.ASSISTANT, content=answer, citations=citations),
    )

    return ChatResponse(
        session_id=conversation.session_id,
        answer=answer,
        citations=_citation_responses(citations),
        model=pipeline.model_name,
    )


@router.post("/stream", summary="Ask a question (Server-Sent Events streaming)")
def chat_stream(
    request: ChatRequest,
    pipeline: RagPipeline = Depends(get_rag_pipeline),
    conversations: ConversationRepository = Depends(get_conversation_repository),
    settings: Settings = Depends(get_settings),
) -> StreamingResponse:
    """Stream the answer token-by-token as Server-Sent Events.

    Event types sent to the client:
      - `citations`: emitted once, immediately, with the resolved sources
      - `token`:     emitted repeatedly with incremental answer text
      - `done`:      emitted once at the end with the session id
      - `error`:     emitted if generation fails partway through
    """
    conversation = conversations.get_or_create(request.session_id)
    top_k = request.top_k or settings.top_k_results
    session_id = conversation.session_id
    history = list(conversation.messages)

    conversations.append_message(session_id, ChatMessage(role=ChatRole.USER, content=request.message))

    def event_stream():
        collected: list[str] = []
        try:
            token_stream, citations = pipeline.answer_stream(request.message, top_k, history)

            citation_payload = json.dumps({"citations": [c.model_dump() for c in citations]})
            yield f"event: citations\ndata: {citation_payload}\n\n"

            for token in token_stream:
                collected.append(token)
                data = json.dumps({"text": token})
                yield f"event: token\ndata: {data}\n\n"

            final_answer = "".join(collected)
            conversations.append_message(
                session_id,
                ChatMessage(role=ChatRole.ASSISTANT, content=final_answer, citations=citations),
            )
            yield f"event: done\ndata: {json.dumps({'session_id': session_id})}\n\n"

        except KnowledgeBaseError as exc:
            logger.warning("Streaming chat error: %s", exc.message)
            yield f"event: error\ndata: {json.dumps({'error': exc.message})}\n\n"
        except Exception as exc:  # noqa: BLE001
            logger.exception("Unexpected streaming chat error")
            yield f"event: error\ndata: {json.dumps({'error': str(exc)})}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/{session_id}", response_model=ConversationResponse, summary="Get conversation history")
def get_conversation(
    session_id: str, conversations: ConversationRepository = Depends(get_conversation_repository)
) -> ConversationResponse:
    conversation = conversations.get(session_id)
    messages = conversation.messages if conversation else []
    return ConversationResponse(
        session_id=session_id,
        messages=[
            ChatMessageResponse(
                role=m.role.value,
                content=m.content,
                citations=_citation_responses(m.citations),
                created_at=m.created_at,
            )
            for m in messages
        ],
    )


@router.delete("/{session_id}", summary="Clear a conversation session")
def clear_conversation(
    session_id: str, conversations: ConversationRepository = Depends(get_conversation_repository)
) -> dict[str, str]:
    conversations.clear(session_id)
    return {"message": f"Conversation '{session_id}' cleared."}
