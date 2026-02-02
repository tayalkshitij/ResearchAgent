"""Tools module for academic paper search APIs and utilities."""

from .semantic_scholar import SemanticScholarClient
from .arxiv_client import ArxivClient
from .web_search import WebSearchClient, DuckDuckGoSearch
from .citation_formatter import CitationFormatter, infer_entry_type

__all__ = [
    "SemanticScholarClient",
    "ArxivClient",
    "WebSearchClient",
    "DuckDuckGoSearch",
    "CitationFormatter",
    "infer_entry_type",
]
