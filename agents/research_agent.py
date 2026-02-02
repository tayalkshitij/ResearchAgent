"""Research Agent for literature review and novel idea generation."""

import asyncio
from typing import Optional
from .base_agent import BaseAgent
from models.schemas import Paper, ResearchOutput, PaperCollection, EvaluationOutput
from tools.semantic_scholar import SemanticScholarClient
from tools.arxiv_client import ArxivClient
from prompts import research_prompts
import config


class ResearchAgent(BaseAgent):
    """Agent responsible for literature review and novel idea generation."""

    def __init__(
        self,
        model: Optional[str] = None,
        temperature: float = 1,
    ):
        """Initialize the Research Agent.
        
        Args:
            model: OpenAI model to use.
            temperature: Sampling temperature.
        """
        super().__init__(
            system_prompt=research_prompts.SYSTEM_PROMPT,
            model=model,
            temperature=temperature,
        )
        self.semantic_scholar = SemanticScholarClient()
        self.arxiv = ArxivClient()
        self._papers: list[Paper] = []
        self._literature_review: str = ""

    async def search_papers(
        self,
        topic: str,
        papers_per_source: int = None,
    ) -> PaperCollection:
        """Search for papers on the given topic from multiple sources.
        
        Args:
            topic: Research topic to search for.
            papers_per_source: Number of papers to fetch per source.
            
        Returns:
            PaperCollection with all found papers.
        """
        if papers_per_source is None:
            papers_per_source = config.DEFAULT_PAPER_LIMIT

        # Search both sources concurrently
        semantic_task = self.semantic_scholar.search_papers(
            query=topic,
            limit=papers_per_source,
        )
        arxiv_task = self.arxiv.search_cs_papers(
            query=topic,
            max_results=papers_per_source,
        )

        semantic_papers, arxiv_papers = await asyncio.gather(
            semantic_task,
            arxiv_task,
            return_exceptions=True,
        )

        # Handle potential errors
        all_papers = []
        
        if isinstance(semantic_papers, list):
            all_papers.extend(semantic_papers)
        else:
            print(f"Warning: Semantic Scholar search failed: {semantic_papers}")
            
        if isinstance(arxiv_papers, list):
            all_papers.extend(arxiv_papers)
        else:
            print(f"Warning: arXiv search failed: {arxiv_papers}")

        # Remove duplicates by title (case-insensitive)
        seen_titles = set()
        unique_papers = []
        for paper in all_papers:
            title_lower = paper.title.lower().strip()
            if title_lower not in seen_titles:
                seen_titles.add(title_lower)
                unique_papers.append(paper)

        self._papers = unique_papers
        
        return PaperCollection(
            papers=unique_papers,
            query=topic,
            total_found=len(unique_papers),
        )

    def generate_literature_review(
        self,
        topic: str,
        papers: PaperCollection,
    ) -> str:
        """Generate a literature review from the collected papers.
        
        Args:
            topic: Research topic.
            papers: Collection of papers to review.
            
        Returns:
            Literature review text.
        """
        papers_context = papers.to_context_string()
        
        prompt = research_prompts.LITERATURE_REVIEW_PROMPT.format(
            topic=topic,
            papers_context=papers_context,
        )
        
        self._literature_review = self.chat(prompt)
        return self._literature_review

    def generate_novel_idea(
        self,
        topic: str,
        literature_review: str,
        papers: PaperCollection,
    ) -> ResearchOutput:
        """Generate a novel research idea based on the literature review.
        
        Args:
            topic: Research topic.
            literature_review: The literature review text.
            papers: Collection of papers for context.
            
        Returns:
            ResearchOutput with the novel idea and details.
        """
        papers_context = papers.to_context_string()
        
        prompt = research_prompts.NOVEL_IDEA_PROMPT.format(
            topic=topic,
            literature_review=literature_review,
            papers_context=papers_context,
        )
        
        response = self.chat_json(prompt)
        
        def ensure_str(value, default=""):
                    if isinstance(value, list):
                        return "\n".join(str(v) for v in value)
                    return str(value) if value else default
                
        return ResearchOutput(
            topic=topic,
            literature_review=literature_review,
            research_gaps=response.get("research_gaps", []),
            novel_idea=ensure_str(response.get("novel_idea")),
            methodology=ensure_str(response.get("methodology")),
            experiments=response.get("experiments", []),
            abstract=ensure_str(response.get("abstract")),
            key_references=response.get("key_references", []),
            iteration=1,
        )

    def refine_proposal(
        self,
        research_output: ResearchOutput,
        evaluation: EvaluationOutput,
    ) -> ResearchOutput:
        """Refine the research proposal based on evaluation feedback.
        
        Args:
            research_output: The original research output.
            evaluation: The evaluation feedback.
            
        Returns:
            Refined ResearchOutput.
        """
        prompt = research_prompts.REFINEMENT_PROMPT.format(
            topic=research_output.topic,
            literature_review=research_output.literature_review,
            research_gaps="\n".join(f"- {gap}" for gap in research_output.research_gaps),
            novel_idea=research_output.novel_idea,
            methodology=research_output.methodology,
            experiments="\n".join(f"- {exp}" for exp in research_output.experiments),
            abstract=research_output.abstract,
            strengths="\n".join(f"- {s}" for s in evaluation.strengths),
            weaknesses="\n".join(f"- {w}" for w in evaluation.weaknesses),
            suggestions="\n".join(f"- {s}" for s in evaluation.suggestions),
            missing_references="\n".join(f"- {r}" for r in evaluation.missing_references) or "None mentioned",
            overall_assessment=evaluation.overall_assessment,
        )
        
        response = self.chat_json(prompt)
        
        # Update literature review if significant changes were made
        updated_review = research_output.literature_review
        if response.get("changes_made") and "literature" in response.get("changes_made", "").lower():
            # The review might need updating based on missing references
            updated_review = research_output.literature_review
        
        return ResearchOutput(
            topic=research_output.topic,
            literature_review=updated_review,
            research_gaps=response.get("research_gaps", research_output.research_gaps),
            novel_idea=response.get("novel_idea", research_output.novel_idea),
            methodology=response.get("methodology", research_output.methodology),
            experiments=response.get("experiments", research_output.experiments),
            abstract=response.get("abstract", research_output.abstract),
            key_references=response.get("key_references", research_output.key_references),
            iteration=research_output.iteration + 1,
        )

    async def generate(
        self,
        topic: str,
        papers_per_source: int = None,
    ) -> ResearchOutput:
        """Complete generation pipeline: search papers, review literature, propose idea.
        
        Args:
            topic: Research topic.
            papers_per_source: Number of papers to fetch per source.
            
        Returns:
            ResearchOutput with the complete proposal.
        """
        # Step 1: Search for papers
        print(f"Searching for papers on: {topic}")
        papers = await self.search_papers(topic, papers_per_source)
        print(f"Found {len(papers.papers)} unique papers")
        
        if not papers.papers:
            raise ValueError(f"No papers found for topic: {topic}")
        
        # Step 2: Generate literature review
        print("Generating literature review...")
        literature_review = self.generate_literature_review(topic, papers)
        
        # Step 3: Generate novel idea
        print("Generating novel research idea...")
        research_output = self.generate_novel_idea(topic, literature_review, papers)
        
        return research_output

    def get_papers(self) -> list[Paper]:
        """Get the papers from the last search."""
        return self._papers.copy()

    def get_literature_review(self) -> str:
        """Get the last generated literature review."""
        return self._literature_review
