"""STAIR-lite: table-of-contents retrieval for teaching Kumar et al. (2026)."""

from stair_rag.models import Document, GoldQuery, Hit, RetrievalResult, TocNode
from stair_rag.retrievers import compare_query, retrieve
from stair_rag.toc import document_from_markdown, validate_document

__all__ = [
    "Document",
    "GoldQuery",
    "Hit",
    "RetrievalResult",
    "TocNode",
    "compare_query",
    "document_from_markdown",
    "retrieve",
    "validate_document",
]
