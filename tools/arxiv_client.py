"""arXiv API client for academic paper search."""

import httpx
import feedparser
from typing import Optional
from models.schemas import Paper
import config


class ArxivClient:
    """Client for interacting with the arXiv API."""

    def __init__(self):
        """Initialize the arXiv client."""
        self.base_url = config.ARXIV_BASE_URL

    async def search_papers(
        self,
        query: str,
        max_results: int = 20,
        sort_by: str = "relevance",
        sort_order: str = "descending",
        categories: Optional[list[str]] = None,
    ) -> list[Paper]:
        """Search for papers on arXiv.
        
        Args:
            query: Search query string.
            max_results: Maximum number of papers to return.
            sort_by: Sort criterion ('relevance', 'lastUpdatedDate', 'submittedDate').
            sort_order: Sort order ('ascending', 'descending').
            categories: Optional list of arXiv categories to filter by (e.g., ['cs.AI', 'cs.LG']).
            
        Returns:
            List of Paper objects.
        """
        # Build search query
        search_query = f"all:{query}"
        
        # Add category filter if specified
        if categories:
            cat_query = " OR ".join([f"cat:{cat}" for cat in categories])
            search_query = f"({search_query}) AND ({cat_query})"

        params = {
            "search_query": search_query,
            "max_results": max_results,
            "sortBy": sort_by,
            "sortOrder": sort_order,
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(
                self.base_url,
                params=params,
                timeout=30.0,
            )
            response.raise_for_status()

        # Parse the Atom feed response
        feed = feedparser.parse(response.text)
        
        papers = []
        for entry in feed.entries:
            # Extract arXiv ID from the entry id URL
            arxiv_id = entry.id.split("/abs/")[-1]
            
            # Extract authors
            authors = [author.name for author in entry.get("authors", [])]
            
            # Extract year from published date
            year = None
            if hasattr(entry, "published"):
                year = int(entry.published[:4])
            
            # Get the abstract (summary in arXiv feed)
            abstract = entry.get("summary", "").strip()
            # Clean up the abstract (remove newlines and extra spaces)
            abstract = " ".join(abstract.split())
            
            # Get primary category
            primary_category = ""
            if hasattr(entry, "arxiv_primary_category"):
                primary_category = entry.arxiv_primary_category.get("term", "")
            
            paper = Paper(
                id=arxiv_id,
                title=entry.title.strip(),
                abstract=abstract,
                authors=authors,
                year=year,
                citation_count=None,  # arXiv doesn't provide citation count
                url=entry.id,
                source="arxiv",
                categories=[primary_category] if primary_category else [],
            )
            papers.append(paper)

        return papers

    async def get_paper_by_id(self, arxiv_id: str) -> Optional[Paper]:
        """Get a specific paper by its arXiv ID.
        
        Args:
            arxiv_id: The arXiv paper ID (e.g., '2301.00001' or 'cs/0001001').
            
        Returns:
            Paper object or None if not found.
        """
        params = {
            "id_list": arxiv_id,
            "max_results": 1,
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(
                self.base_url,
                params=params,
                timeout=30.0,
            )
            response.raise_for_status()

        feed = feedparser.parse(response.text)
        
        if not feed.entries:
            return None
            
        entry = feed.entries[0]
        
        # Extract authors
        authors = [author.name for author in entry.get("authors", [])]
        
        # Extract year
        year = None
        if hasattr(entry, "published"):
            year = int(entry.published[:4])
        
        # Get the abstract
        abstract = entry.get("summary", "").strip()
        abstract = " ".join(abstract.split())
        
        # Get primary category
        primary_category = ""
        if hasattr(entry, "arxiv_primary_category"):
            primary_category = entry.arxiv_primary_category.get("term", "")

        return Paper(
            id=arxiv_id,
            title=entry.title.strip(),
            abstract=abstract,
            authors=authors,
            year=year,
            citation_count=None,
            url=entry.id,
            source="arxiv",
            categories=[primary_category] if primary_category else [],
        )

    async def search_cs_papers(
        self,
        query: str,
        max_results: int = 20,
    ) -> list[Paper]:
        """Search for Computer Science papers specifically.
        
        This is a convenience method that filters to CS categories.
        
        Args:
            query: Search query string.
            max_results: Maximum number of papers to return.
            
        Returns:
            List of Paper objects.
        """
        cs_categories = [
            "cs.AI",   # Artificial Intelligence
            "cs.LG",   # Machine Learning
            "cs.CL",   # Computation and Language (NLP)
            "cs.CV",   # Computer Vision
            "cs.NE",   # Neural and Evolutionary Computing
            "cs.IR",   # Information Retrieval
        ]
        
        return await self.search_papers(
            query=query,
            max_results=max_results,
            categories=cs_categories,
        )
