"""Web search tool for finding recent research and developments."""

import httpx
from typing import Optional
from models.schemas import WebSearchResult, Paper
import config
import os


class WebSearchClient:
    """Client for web search to find recent research developments."""

    def __init__(self, api_key: Optional[str] = None):
        """Initialize the web search client.

        Args:
            api_key: Optional API key for search service.
        """
        self.api_key = api_key or os.getenv("SERPER_API_KEY")
        self.google_api_key = os.getenv("GOOGLE_API_KEY")
        self.google_cx = os.getenv("GOOGLE_SEARCH_CX")

    async def search_google(
        self,
        query: str,
        num_results: int = 10,
        site_restrict: Optional[str] = None,
    ) -> list[WebSearchResult]:
        """Search using Google Custom Search API.

        Args:
            query: Search query.
            num_results: Number of results to return.
            site_restrict: Optional site restriction (e.g., "arxiv.org").

        Returns:
            List of search results.
        """
        if not self.google_api_key or not self.google_cx:
            print("Warning: Google API credentials not configured, skipping web search")
            return []

        search_query = query
        if site_restrict:
            search_query = f"site:{site_restrict} {query}"

        params = {
            "key": self.google_api_key,
            "cx": self.google_cx,
            "q": search_query,
            "num": min(num_results, 10),
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    "https://www.googleapis.com/customsearch/v1",
                    params=params,
                    timeout=30.0,
                )
                response.raise_for_status()
                data = response.json()

            results = []
            for item in data.get("items", []):
                result = WebSearchResult(
                    title=item.get("title", ""),
                    url=item.get("link", ""),
                    snippet=item.get("snippet", ""),
                    source="google",
                )
                results.append(result)

            return results

        except Exception as e:
            print(f"Google search failed: {e}")
            return []

    async def search_serper(
        self,
        query: str,
        num_results: int = 10,
        search_type: str = "search",
    ) -> list[WebSearchResult]:
        """Search using Serper API (Google Search API wrapper).

        Args:
            query: Search query.
            num_results: Number of results.
            search_type: Type of search (search, news, scholar).

        Returns:
            List of search results.
        """
        if not self.api_key:
            print("Warning: Serper API key not configured, skipping web search")
            return []

        headers = {
            "X-API-KEY": self.api_key,
            "Content-Type": "application/json",
        }

        payload = {
            "q": query,
            "num": num_results,
        }

        endpoint = f"https://google.serper.dev/{search_type}"

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    endpoint,
                    json=payload,
                    headers=headers,
                    timeout=30.0,
                )
                response.raise_for_status()
                data = response.json()

            results = []
            for item in data.get("organic", []):
                result = WebSearchResult(
                    title=item.get("title", ""),
                    url=item.get("link", ""),
                    snippet=item.get("snippet", ""),
                    source="serper",
                )
                results.append(result)

            return results

        except Exception as e:
            print(f"Serper search failed: {e}")
            return []

    async def search_academic(
        self,
        query: str,
        num_results: int = 10,
    ) -> list[Paper]:
        """Search for academic content on the web.

        Searches across academic sites like arXiv, Google Scholar, etc.

        Args:
            query: Search query.
            num_results: Number of results.

        Returns:
            List of Paper objects extracted from web results.
        """
        academic_query = f"{query} research paper"

        # Try Serper first, then Google
        results = await self.search_serper(academic_query, num_results)
        if not results:
            results = await self.search_google(academic_query, num_results)

        papers = []
        for result in results:
            # Convert web results to Paper format
            paper = Paper(
                id=result.url,
                title=result.title,
                abstract=result.snippet,
                authors=[],
                year=None,
                citation_count=None,
                url=result.url,
                source="web",
            )
            papers.append(paper)

        return papers

    async def search_news(
        self,
        query: str,
        num_results: int = 5,
    ) -> list[WebSearchResult]:
        """Search for recent news about a topic.

        Args:
            query: Search query.
            num_results: Number of results.

        Returns:
            List of news results.
        """
        return await self.search_serper(
            f"{query} latest developments",
            num_results,
            search_type="news",
        )

    async def search_all(
        self,
        query: str,
        num_results: int = 10,
    ) -> tuple[list[WebSearchResult], list[Paper]]:
        """Perform comprehensive search across all sources.

        Args:
            query: Search query.
            num_results: Number of results per source.

        Returns:
            Tuple of (web_results, academic_papers).
        """
        import asyncio

        web_task = self.search_serper(query, num_results)
        academic_task = self.search_academic(query, num_results)

        web_results, academic_papers = await asyncio.gather(
            web_task,
            academic_task,
            return_exceptions=True,
        )

        if isinstance(web_results, Exception):
            print(f"Web search failed: {web_results}")
            web_results = []

        if isinstance(academic_papers, Exception):
            print(f"Academic search failed: {academic_papers}")
            academic_papers = []

        return web_results, academic_papers


class DuckDuckGoSearch:
    """Fallback search using DuckDuckGo (no API key required)."""

    async def search(
        self,
        query: str,
        num_results: int = 10,
    ) -> list[WebSearchResult]:
        """Search using DuckDuckGo.

        Args:
            query: Search query.
            num_results: Number of results.

        Returns:
            List of search results.
        """
        # DuckDuckGo instant answer API
        params = {
            "q": query,
            "format": "json",
            "no_redirect": 1,
            "no_html": 1,
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    "https://api.duckduckgo.com/",
                    params=params,
                    timeout=30.0,
                )
                response.raise_for_status()
                data = response.json()

            results = []

            # Get abstract if available
            if data.get("Abstract"):
                results.append(WebSearchResult(
                    title=data.get("Heading", query),
                    url=data.get("AbstractURL", ""),
                    snippet=data.get("Abstract", ""),
                    source="duckduckgo",
                ))

            # Get related topics
            for topic in data.get("RelatedTopics", [])[:num_results]:
                if isinstance(topic, dict) and topic.get("Text"):
                    results.append(WebSearchResult(
                        title=topic.get("Text", "")[:100],
                        url=topic.get("FirstURL", ""),
                        snippet=topic.get("Text", ""),
                        source="duckduckgo",
                    ))

            return results

        except Exception as e:
            print(f"DuckDuckGo search failed: {e}")
            return []
