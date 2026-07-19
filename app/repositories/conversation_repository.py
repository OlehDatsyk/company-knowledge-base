"""
Conversation memory repository.

Stores recent chat turns per session in-process. This is intentionally an
in-memory store (a `dict` guarded by a lock) rather than a database table:
conversation memory is short-lived, high-churn, and not part of the durable
knowledge base — a good fit for process memory in a single-instance
deployment. For multi-instance deployments, swap this for a Redis-backed
implementation behind the same interface.
"""
from __future__ import annotations

import threading

from app.domain.models import ChatMessage, Conversation


class ConversationRepository:
    """Thread-safe in-memory store of conversation sessions."""

    def __init__(self, max_turns: int) -> None:
        self._conversations: dict[str, Conversation] = {}
        self._lock = threading.Lock()
        self._max_turns = max_turns

    def get_or_create(self, session_id: str | None) -> Conversation:
        with self._lock:
            if session_id and session_id in self._conversations:
                return self._conversations[session_id]
            conversation = Conversation(session_id=session_id) if session_id else Conversation()
            self._conversations[conversation.session_id] = conversation
            return conversation

    def get(self, session_id: str) -> Conversation | None:
        with self._lock:
            return self._conversations.get(session_id)

    def append_message(self, session_id: str, message: ChatMessage) -> Conversation:
        with self._lock:
            conversation = self._conversations.setdefault(session_id, Conversation(session_id=session_id))
            conversation.messages.append(message)
            # Keep only the most recent N turns to bound memory & prompt size.
            max_messages = self._max_turns * 2  # user + assistant per turn
            if len(conversation.messages) > max_messages:
                conversation.messages = conversation.messages[-max_messages:]
            return conversation

    def clear(self, session_id: str) -> None:
        with self._lock:
            self._conversations.pop(session_id, None)
