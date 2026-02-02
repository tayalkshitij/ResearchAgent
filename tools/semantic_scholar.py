"""Semantic Scholar API client for academic paper search."""

import httpx
from typing import Optional
from models.schemas import Paper
import config


class SemanticScholarClient:
    """Client for interacting with the Semantic Scholar API."""

    def __init__(self, api_key: Optional[str] = None):
        """Initialize the Semantic Scholar client.
        
        Args:
            api_key: Optional API key for higher rate limits.
        """
        self.base_url = config.SEMANTIC_SCHOLAR_BASE_URL
        self.api_key = api_key or config.SEMANTIC_SCHOLAR_API_KEY
        self.headers = {}
        if self.api_key:
            self.headers["x-api-key"] = self.api_key

    async def search_papers(
        self,
        query: str,
        limit: int = 20,
        fields: Optional[list[str]] = None,
    ) -> list[Paper]:
        """Search for papers on Semantic Scholar.
        
        Args:
            query: Search query string.
            limit: Maximum number of papers to return.
            fields: Fields to include in response.
            
        Returns:
            List of Paper objects.
        """
        if fields is None:
            fields = [
                "paperId",
                "title",
                "abstract",
                "year",
                "citationCount",
                "authors",
                "url",
            ]

        params = {
            "query": query,
            "limit": limit,
            "fields": ",".join(fields),
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/paper/search",
                params=params,
                headers=self.headers,
                timeout=30.0,
            )
            response.raise_for_status()
            data = response.json()

        papers = []
        for item in data.get("data", []):
            # Extract author names
            authors = [
                author.get("name", "Unknown")
                for author in item.get("authors", [])
            ]
            
            paper = Paper(
                id=item.get("paperId", ""),
                title=item.get("title", "Untitled"),
                abstract=item.get("abstract", ""),
                authors=authors,
                year=item.get("year"),
                citation_count=item.get("citationCount", 0),
                url=item.get("url", ""),
                source="semantic_scholar",
            )
            papers.append(paper)

        return papers

    async def get_paper_details(self, paper_id: str) -> Optional[Paper]:
        """Get detailed information about a specific paper.
        
        Args:
            paper_id: Semantic Scholar paper ID.
            
        Returns:
            Paper object or None if not found.
        """
        fields = [
            "paperId",
            "title",
            "abstract",
            "year",
            "citationCount",
            "authors",
            "url",
            "references",
            "citations",
        ]

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/paper/{paper_id}",
                params={"fields": ",".join(fields)},
                headers=self.headers,
                timeout=30.0,
            )
            
            if response.status_code == 404:
                return None
                
            response.raise_for_status()
            item = response.json()

        authors = [
            author.get("name", "Unknown")
            for author in item.get("authors", [])
        ]

        return Paper(
            id=item.get("paperId", ""),
            title=item.get("title", "Untitled"),
            abstract=item.get("abstract", ""),
            authors=authors,
            year=item.get("year"),
            citation_count=item.get("citationCount", 0),
            url=item.get("url", ""),
            source="semantic_scholar",
        )

    async def get_paper_references(
        self,
        paper_id: str,
        limit: int = 10,
    ) -> list[Paper]:
        """Get papers that this paper references.
        
        Args:
            paper_id: Semantic Scholar paper ID.
            limit: Maximum number of references to return.
            
        Returns:
            List of Paper objects.
        """
        fields = "paperId,title,abstract,year,citationCount,authors"

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/paper/{paper_id}/references",
                params={"fields": fields, "limit": limit},
                headers=self.headers,
                timeout=30.0,
            )
            response.raise_for_status()
            data = response.json()

        papers = []
        for item in data.get("data", []):
            cited_paper = item.get("citedPaper", {})
            if not cited_paper:
                continue
                
            authors = [
                author.get("name", "Unknown")
                for author in cited_paper.get("authors", [])
            ]
            
            paper = Paper(
                id=cited_paper.get("paperId", ""),
                title=cited_paper.get("title", "Untitled"),
                abstract=cited_paper.get("abstract", ""),
                authors=authors,
                year=cited_paper.get("year"),
                citation_count=cited_paper.get("citationCount", 0),
                url="",
                source="semantic_scholar",
            )
            papers.append(paper)

        return papers
