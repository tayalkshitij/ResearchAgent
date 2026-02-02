"""Pydantic models for data schemas."""

from typing import Optional
from pydantic import BaseModel, Field


class Paper(BaseModel):
    """Represents an academic paper from search results."""

    id: str = Field(description="Unique identifier for the paper")
    title: str = Field(description="Title of the paper")
    abstract: Optional[str] = Field(default=None, description="Paper abstract")
    authors: list[str] = Field(default_factory=list, description="List of author names")
    year: Optional[int] = Field(default=None, description="Publication year")
    citation_count: Optional[int] = Field(default=None, description="Number of citations")
    url: str = Field(default="", description="URL to the paper")
    source: str = Field(description="Source of the paper (semantic_scholar, arxiv, web)")
    categories: list[str] = Field(default_factory=list, description="Paper categories/tags")
    doi: Optional[str] = Field(default=None, description="DOI of the paper")
    venue: Optional[str] = Field(default=None, description="Publication venue")

    def to_context_string(self) -> str:
        """Convert paper to a string format suitable for LLM context."""
        parts = [f"Title: {self.title}"]

        if self.authors:
            parts.append(f"Authors: {', '.join(self.authors[:5])}")
            if len(self.authors) > 5:
                parts[-1] += " et al."

        if self.year:
            parts.append(f"Year: {self.year}")

        if self.venue:
            parts.append(f"Venue: {self.venue}")

        if self.citation_count is not None:
            parts.append(f"Citations: {self.citation_count}")

        if self.abstract:
            abstract = self.abstract[:500] + "..." if len(self.abstract) > 500 else self.abstract
            parts.append(f"Abstract: {abstract}")

        return "\n".join(parts)

    def to_bibtex_key(self) -> str:
        """Generate a BibTeX key for this paper."""
        first_author = self.authors[0].split()[-1].lower() if self.authors else "unknown"
        year = self.year or "0000"
        title_word = self.title.split()[0].lower() if self.title else "untitled"
        return f"{first_author}{year}{title_word}"


class Citation(BaseModel):
    """Represents a formatted citation."""

    key: str = Field(description="BibTeX key")
    bibtex: str = Field(description="Full BibTeX entry")
    apa: str = Field(description="APA formatted citation")
    inline: str = Field(description="Inline citation format")


class PaperSection(BaseModel):
    """Represents a section of the research paper."""

    title: str = Field(description="Section title")
    content: str = Field(description="Section content in LaTeX/Markdown")
    subsections: list["PaperSection"] = Field(default_factory=list, description="Subsections")


class ResearchPaper(BaseModel):
    """Complete research paper with all sections."""

    title: str = Field(description="Paper title")
    authors: list[str] = Field(default_factory=list, description="Paper authors")
    abstract: str = Field(description="Paper abstract")
    keywords: list[str] = Field(default_factory=list, description="Keywords")

    # Main sections
    introduction: str = Field(description="Introduction section")
    related_work: str = Field(description="Related work/literature review section")
    methodology: str = Field(description="Methodology/approach section")
    experimental_setup: str = Field(description="Experimental setup section")
    results: str = Field(default="[PLACEHOLDER: Results to be added after experiments]",
                         description="Results section")
    discussion: str = Field(description="Discussion section")
    conclusion: str = Field(description="Conclusion section")
    future_work: str = Field(description="Future work section")

    # Additional content
    code_snippets: list[str] = Field(default_factory=list, description="Code examples")
    figures: list[str] = Field(default_factory=list, description="Figure descriptions")
    tables: list[str] = Field(default_factory=list, description="Table descriptions")

    # References
    citations: list[Citation] = Field(default_factory=list, description="Formatted citations")
    references_bibtex: str = Field(default="", description="Complete BibTeX references")

    # Metadata
    topic: str = Field(description="Research topic")
    research_gaps: list[str] = Field(default_factory=list, description="Identified research gaps")
    contributions: list[str] = Field(default_factory=list, description="Main contributions")
    iteration: int = Field(default=1, description="Refinement iteration")


class ResearchOutput(BaseModel):
    """Output from the Research Agent (for backward compatibility)."""

    topic: str = Field(description="The research topic being investigated")
    literature_review: str = Field(description="Synthesized review of existing work")
    research_gaps: list[str] = Field(default_factory=list, description="Identified gaps")
    novel_idea: str = Field(description="Proposed novel research contribution")
    methodology: str = Field(description="Suggested approach/methodology")
    experiments: list[str] = Field(default_factory=list, description="Proposed experiments")
    abstract: str = Field(description="Draft abstract")
    key_references: list[str] = Field(default_factory=list, description="Key papers")
    iteration: int = Field(default=1, description="Current iteration number")


class EvaluationOutput(BaseModel):
    """Output from the Evaluation Agent."""

    novelty_score: int = Field(ge=1, le=10, description="Novelty score (1-10)")
    feasibility_score: int = Field(ge=1, le=10, description="Feasibility score (1-10)")
    clarity_score: int = Field(ge=1, le=10, description="Clarity score (1-10)")
    scientific_rigor_score: int = Field(ge=1, le=10, description="Scientific rigor score (1-10)")
    technical_depth_score: int = Field(ge=1, le=10, default=5, description="Technical depth score (1-10)")
    presentation_score: int = Field(ge=1, le=10, default=5, description="Presentation quality score (1-10)")

    strengths: list[str] = Field(default_factory=list, description="Identified strengths")
    weaknesses: list[str] = Field(default_factory=list, description="Identified weaknesses")
    suggestions: list[str] = Field(default_factory=list, description="Improvement suggestions")
    missing_references: list[str] = Field(default_factory=list, description="Missing important works")

    section_feedback: dict[str, str] = Field(default_factory=dict,
                                              description="Feedback per section")
    overall_assessment: str = Field(description="Overall assessment summary")
    recommendation: str = Field(description="Recommendation: accept/minor_revision/major_revision/reject")

    @property
    def average_score(self) -> float:
        """Calculate the average of all scores."""
        scores = [
            self.novelty_score,
            self.feasibility_score,
            self.clarity_score,
            self.scientific_rigor_score,
            self.technical_depth_score,
            self.presentation_score,
        ]
        return sum(scores) / len(scores)


class PaperCollection(BaseModel):
    """Collection of papers from search results."""

    papers: list[Paper] = Field(default_factory=list)
    query: str = Field(description="The search query used")
    total_found: int = Field(default=0, description="Total papers found")

    def to_context_string(self) -> str:
        """Convert all papers to a string format suitable for LLM context."""
        if not self.papers:
            return "No papers found."

        paper_strings = []
        for i, paper in enumerate(self.papers, 1):
            paper_strings.append(f"[{i}] {paper.to_context_string()}")

        return "\n\n---\n\n".join(paper_strings)

    def get_top_cited(self, n: int = 10) -> list[Paper]:
        """Get the top N most cited papers."""
        papers_with_citations = [p for p in self.papers if p.citation_count is not None]
        sorted_papers = sorted(
            papers_with_citations,
            key=lambda p: p.citation_count or 0,
            reverse=True
        )
        return sorted_papers[:n]

    def get_recent(self, n: int = 10) -> list[Paper]:
        """Get the N most recent papers."""
        papers_with_year = [p for p in self.papers if p.year is not None]
        sorted_papers = sorted(
            papers_with_year,
            key=lambda p: p.year or 0,
            reverse=True
        )
        return sorted_papers[:n]


class WebSearchResult(BaseModel):
    """Result from web search."""

    title: str = Field(description="Page title")
    url: str = Field(description="Page URL")
    snippet: str = Field(description="Text snippet")
    source: str = Field(default="web", description="Source identifier")
