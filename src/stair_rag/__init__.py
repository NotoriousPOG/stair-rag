"""STAIR RAG: table-of-contents leaf retrieval, then an answer from that leaf."""

from stair_rag.models import Document, GoldQuery, GroundedAnswer, Hit, RetrievalResult, TocNode
from stair_rag.rag import answer_query
from stair_rag.retrievers import compare_query, retrieve
from stair_rag.toc import document_from_markdown, validate_document

__all__ = [
    "Document",
    "GoldQuery",
    "GroundedAnswer",
    "Hit",
    "RetrievalResult",
    "TocNode",
    "answer_query",
    "compare_query",
    "document_from_markdown",
    "retrieve",
    "validate_document",
]
