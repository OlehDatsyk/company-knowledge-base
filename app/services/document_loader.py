"""
Document loading service.

Stage 1 of the RAG pipeline: Loader.

Responsible for extracting raw text from supported file formats (PDF,
Markdown, plain text, Word). Each loader returns a list of (text, page_number)
tuples so downstream chunking can preserve page-level provenance where
available.
"""
from __future__ import annotations

from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader

from app.core.exceptions import EmptyDocumentError, UnsupportedFileTypeError
from app.core.logging_config import get_logger
from app.domain.models import DocumentType

logger = get_logger(__name__)

_EXTENSION_TO_TYPE: dict[str, DocumentType] = {
    ".pdf": DocumentType.PDF,
    ".md": DocumentType.MARKDOWN,
    ".markdown": DocumentType.MARKDOWN,
    ".txt": DocumentType.TEXT,
    ".docx": DocumentType.DOCX,
}


def resolve_document_type(filename: str) -> DocumentType:
    """Map a file extension to a `DocumentType`, raising if unsupported."""
    extension = Path(filename).suffix.lower()
    if extension not in _EXTENSION_TO_TYPE:
        raise UnsupportedFileTypeError(extension, set(_EXTENSION_TO_TYPE.keys()))
    return _EXTENSION_TO_TYPE[extension]


class DocumentLoader:
    """Extracts raw text (with page numbers, where applicable) from a file."""

    def load(self, file_path: Path, document_type: DocumentType) -> list[tuple[str, int | None]]:
        """Return a list of (text, page_number) pairs for the given file."""
        logger.info("Loading document: %s (type=%s)", file_path.name, document_type.value)

        if document_type == DocumentType.PDF:
            pages = self._load_pdf(file_path)
        elif document_type == DocumentType.DOCX:
            pages = self._load_docx(file_path)
        else:
            pages = self._load_plain_text(file_path)

        combined_text = "\n".join(text for text, _ in pages).strip()
        if not combined_text:
            raise EmptyDocumentError(file_path.name)

        return pages

    @staticmethod
    def _load_pdf(file_path: Path) -> list[tuple[str, int | None]]:
        reader = PdfReader(str(file_path))
        pages: list[tuple[str, int | None]] = []
        for index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append((text, index))
        return pages

    @staticmethod
    def _load_docx(file_path: Path) -> list[tuple[str, int | None]]:
        docx_file = DocxDocument(str(file_path))
        paragraphs = [p.text for p in docx_file.paragraphs if p.text.strip()]
        text = "\n".join(paragraphs)
        return [(text, None)] if text.strip() else []

    @staticmethod
    def _load_plain_text(file_path: Path) -> list[tuple[str, int | None]]:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        return [(text, None)] if text.strip() else []
