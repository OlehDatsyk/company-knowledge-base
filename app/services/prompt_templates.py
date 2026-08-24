"""
Prompt engineering templates.

Centralizes all prompt construction so tone, grounding rules, and citation
formatting can be tuned in one place. Kept as plain functions rather than a
templating engine - the prompts are short and don't need Jinja-level power.
"""
from __future__ import annotations

from app.domain.models import ChatMessage, DocumentChunk

SYSTEM_PROMPT = """You are an internal enterprise knowledge assistant for company employees.

Rules you must follow:
1. Answer ONLY using the information provided in the "Context" section below.
2. If the context does not contain enough information to answer, say so plainly \
instead of guessing or using outside knowledge.
3. Be concise, professional, and factual. Prefer short paragraphs or bullet points.
4. When you use information from a source, reference it inline using the \
format [Source N], where N matches the numbered context block.
5. Never fabricate document names, policies, or facts that are not present in the context.
"""


def build_context_block(chunks: list[DocumentChunk]) -> str:
    """Render retrieved chunks into a numbered context block for the prompt."""
    if not chunks:
        return "No relevant context was found in the knowledge base."

    blocks = []
    for index, chunk in enumerate(chunks, start=1):
        page_info = f", page {chunk.page_number}" if chunk.page_number else ""
        blocks.append(
            f"[Source {index}] (from '{chunk.document_filename}'{page_info})\n{chunk.text}"
        )
    return "\n\n".join(blocks)


def build_history_block(history: list[ChatMessage]) -> str:
    """Render prior conversation turns into a compact transcript."""
    if not history:
        return ""
    lines = []
    for message in history:
        speaker = "Employee" if message.role.value == "user" else "Assistant"
        lines.append(f"{speaker}: {message.content}")
    return "\n".join(lines)


def build_rag_prompt(question: str, chunks: list[DocumentChunk], history: list[ChatMessage]) -> str:
    """Assemble the full user-turn prompt sent to the Responses API."""
    context_block = build_context_block(chunks)
    history_block = build_history_block(history)

    sections = []
    if history_block:
        sections.append(f"Conversation so far:\n{history_block}")
    sections.append(f"Context:\n{context_block}")
    sections.append(f"Question: {question}")
    sections.append("Answer the question using only the context above, citing sources as [Source N].")

    return "\n\n".join(sections)
