"""Writing Agent for generating complete academic research papers."""

from typing import Optional
from .base_agent import BaseAgent
from models.schemas import (
    ResearchPaper,
    ResearchOutput,
    PaperCollection,
    Citation,
)
from prompts import paper_prompts
from tools.citation_formatter import CitationFormatter, infer_entry_type
import config


class WritingAgent(BaseAgent):
    """Agent responsible for writing complete academic research papers."""

    def __init__(
        self,
        model: Optional[str] = None,
        temperature: float = 0.7,
    ):
        """Initialize the Writing Agent.

        Args:
            model: OpenAI model to use.
            temperature: Sampling temperature.
        """
        super().__init__(
            system_prompt=paper_prompts.SYSTEM_PROMPT,
            model=model,
            temperature=temperature,
        )
        self.citation_formatter = CitationFormatter()

    def generate_title(
        self,
        topic: str,
        novel_idea: str,
        methodology: str,
    ) -> tuple[str, list[str]]:
        """Generate a compelling paper title.

        Args:
            topic: Research topic.
            novel_idea: The novel contribution.
            methodology: The methodology overview.

        Returns:
            Tuple of (main title, alternative titles).
        """
        prompt = paper_prompts.TITLE_GENERATION_PROMPT.format(
            topic=topic,
            novel_idea=novel_idea,
            methodology=methodology,
        )

        response = self.chat_json(prompt)

        return (
            response.get("title", f"Novel Approaches to {topic}"),
            response.get("alternative_titles", []),
        )

    def generate_abstract(
        self,
        title: str,
        topic: str,
        research_gaps: list[str],
        novel_idea: str,
        methodology: str,
        experiments: list[str],
    ) -> tuple[str, list[str]]:
        """Generate the paper abstract.

        Args:
            title: Paper title.
            topic: Research topic.
            research_gaps: Identified research gaps.
            novel_idea: The novel contribution.
            methodology: The methodology.
            experiments: Proposed experiments.

        Returns:
            Tuple of (abstract, keywords).
        """
        prompt = paper_prompts.ABSTRACT_PROMPT.format(
            title=title,
            topic=topic,
            research_gaps="\n".join(f"- {gap}" for gap in research_gaps),
            novel_idea=novel_idea,
            methodology=methodology,
            experiments="\n".join(f"- {exp}" for exp in experiments),
        )

        response = self.chat_json(prompt)

        return (
            response.get("abstract", ""),
            response.get("keywords", []),
        )

    def generate_introduction(
        self,
        title: str,
        abstract: str,
        topic: str,
        research_gaps: list[str],
        novel_idea: str,
        papers: PaperCollection,
    ) -> tuple[str, list[str]]:
        """Generate the introduction section.

        Args:
            title: Paper title.
            abstract: Paper abstract.
            topic: Research topic.
            research_gaps: Identified gaps.
            novel_idea: The novel contribution.
            papers: Reference papers.

        Returns:
            Tuple of (introduction, contributions list).
        """
        prompt = paper_prompts.INTRODUCTION_PROMPT.format(
            title=title,
            abstract=abstract,
            topic=topic,
            research_gaps="\n".join(f"- {gap}" for gap in research_gaps),
            novel_idea=novel_idea,
            papers_context=papers.to_context_string() if papers else "No specific papers provided.",
        )

        response = self.chat_json(prompt)

        return (
            response.get("introduction", ""),
            response.get("contributions", []),
        )

    def generate_related_work(
        self,
        title: str,
        topic: str,
        novel_idea: str,
        literature_review: str,
        papers: PaperCollection,
    ) -> tuple[str, list[str]]:
        """Generate the related work section.

        Args:
            title: Paper title.
            topic: Research topic.
            novel_idea: The novel contribution.
            literature_review: Existing literature review.
            papers: Reference papers.

        Returns:
            Tuple of (related work section, themes).
        """
        prompt = paper_prompts.RELATED_WORK_PROMPT.format(
            title=title,
            topic=topic,
            novel_idea=novel_idea,
            literature_review=literature_review,
            papers_context=papers.to_context_string() if papers else "No specific papers provided.",
        )

        response = self.chat_json(prompt)

        return (
            response.get("related_work", ""),
            response.get("themes", []),
        )

    def generate_methodology(
        self,
        title: str,
        novel_idea: str,
        methodology_overview: str,
        topic: str,
    ) -> tuple[str, list[str], list[str]]:
        """Generate the methodology section.

        Args:
            title: Paper title.
            novel_idea: The novel contribution.
            methodology_overview: High-level methodology.
            topic: Research topic.

        Returns:
            Tuple of (methodology section, key equations, algorithms).
        """
        prompt = paper_prompts.METHODOLOGY_PROMPT.format(
            title=title,
            novel_idea=novel_idea,
            methodology_overview=methodology_overview,
            topic=topic,
        )

        response = self.chat_json(prompt)

        return (
            response.get("methodology", ""),
            response.get("equations", []),
            response.get("algorithms", []),
        )

    def generate_experimental_setup(
        self,
        title: str,
        methodology: str,
        experiments: list[str],
        topic: str,
    ) -> dict:
        """Generate the experimental setup section.

        Args:
            title: Paper title.
            methodology: The methodology section.
            experiments: Proposed experiments.
            topic: Research topic.

        Returns:
            Dictionary with setup details.
        """
        prompt = paper_prompts.EXPERIMENTAL_SETUP_PROMPT.format(
            title=title,
            methodology=methodology,
            experiments="\n".join(f"- {exp}" for exp in experiments),
            topic=topic,
        )

        response = self.chat_json(prompt)

        return {
            "experimental_setup": response.get("experimental_setup", ""),
            "research_questions": response.get("research_questions", []),
            "datasets": response.get("datasets", []),
            "baselines": response.get("baselines", []),
            "metrics": response.get("metrics", []),
        }

    def generate_results_placeholder(
        self,
        title: str,
        research_questions: list[str],
        datasets: list[str],
        baselines: list[str],
        metrics: list[str],
    ) -> dict:
        """Generate the results section placeholder.

        Args:
            title: Paper title.
            research_questions: Research questions.
            datasets: Datasets used.
            baselines: Baseline methods.
            metrics: Evaluation metrics.

        Returns:
            Dictionary with results placeholder.
        """
        prompt = paper_prompts.RESULTS_PLACEHOLDER_PROMPT.format(
            title=title,
            research_questions="\n".join(f"- {rq}" for rq in research_questions),
            datasets=", ".join(datasets),
            baselines=", ".join(baselines),
            metrics=", ".join(metrics),
        )

        response = self.chat_json(prompt)

        return {
            "results": response.get("results", "[PLACEHOLDER: Results to be added]"),
            "table_descriptions": response.get("table_descriptions", []),
            "figure_descriptions": response.get("figure_descriptions", []),
        }

    def generate_discussion(
        self,
        title: str,
        novel_idea: str,
        methodology: str,
        research_questions: list[str],
        expected_outcomes: str,
    ) -> tuple[str, list[str]]:
        """Generate the discussion section.

        Args:
            title: Paper title.
            novel_idea: The novel contribution.
            methodology: The methodology.
            research_questions: Research questions.
            expected_outcomes: Expected outcomes description.

        Returns:
            Tuple of (discussion section, limitations).
        """
        prompt = paper_prompts.DISCUSSION_PROMPT.format(
            title=title,
            novel_idea=novel_idea,
            methodology=methodology,
            research_questions="\n".join(f"- {rq}" for rq in research_questions),
            expected_outcomes=expected_outcomes,
        )

        response = self.chat_json(prompt)

        return (
            response.get("discussion", ""),
            response.get("limitations", []),
        )

    def generate_conclusion(
        self,
        title: str,
        contributions: list[str],
        novel_idea: str,
        limitations: list[str],
        topic: str,
    ) -> tuple[str, str, list[str]]:
        """Generate conclusion and future work sections.

        Args:
            title: Paper title.
            contributions: Main contributions.
            novel_idea: The novel contribution.
            limitations: Identified limitations.
            topic: Research topic.

        Returns:
            Tuple of (conclusion, future work, open questions).
        """
        prompt = paper_prompts.CONCLUSION_PROMPT.format(
            title=title,
            contributions="\n".join(f"- {c}" for c in contributions),
            novel_idea=novel_idea,
            limitations="\n".join(f"- {l}" for l in limitations),
            topic=topic,
        )

        response = self.chat_json(prompt)

        return (
            response.get("conclusion", ""),
            response.get("future_work", ""),
            response.get("open_questions", []),
        )

    def format_citations(
        self,
        papers: PaperCollection,
    ) -> tuple[list[Citation], str]:
        """Format all paper citations.

        Args:
            papers: Collection of papers.

        Returns:
            Tuple of (citations list, BibTeX file content).
        """
        citations = []
        bibtex_entries = []

        for paper in papers.papers:
            entry_type = infer_entry_type(paper)
            citation = self.citation_formatter.format_paper(paper, entry_type)
            citations.append(citation)
            bibtex_entries.append(citation.bibtex)

        bibtex_content = "\n\n".join(bibtex_entries)

        return citations, bibtex_content

    def generate_complete_paper(
        self,
        research_output: ResearchOutput,
        papers: PaperCollection,
        verbose: bool = True,
    ) -> ResearchPaper:
        """Generate a complete research paper.

        Args:
            research_output: The research proposal/output.
            papers: Reference papers.
            verbose: Whether to print progress.

        Returns:
            Complete ResearchPaper object.
        """
        if verbose:
            print("\n[WRITING] Generating complete research paper...")

        # Step 1: Generate title
        if verbose:
            print("  - Generating title...")
        title, alt_titles = self.generate_title(
            research_output.topic,
            research_output.novel_idea,
            research_output.methodology,
        )

        # Step 2: Generate abstract
        if verbose:
            print("  - Generating abstract...")
        abstract, keywords = self.generate_abstract(
            title=title,
            topic=research_output.topic,
            research_gaps=research_output.research_gaps,
            novel_idea=research_output.novel_idea,
            methodology=research_output.methodology,
            experiments=research_output.experiments,
        )

        # Step 3: Generate introduction
        if verbose:
            print("  - Generating introduction...")
        introduction, contributions = self.generate_introduction(
            title=title,
            abstract=abstract,
            topic=research_output.topic,
            research_gaps=research_output.research_gaps,
            novel_idea=research_output.novel_idea,
            papers=papers,
        )

        # Step 4: Generate related work
        if verbose:
            print("  - Generating related work...")
        related_work, themes = self.generate_related_work(
            title=title,
            topic=research_output.topic,
            novel_idea=research_output.novel_idea,
            literature_review=research_output.literature_review,
            papers=papers,
        )

        # Step 5: Generate methodology
        if verbose:
            print("  - Generating methodology...")
        methodology, equations, algorithms = self.generate_methodology(
            title=title,
            novel_idea=research_output.novel_idea,
            methodology_overview=research_output.methodology,
            topic=research_output.topic,
        )

        # Step 6: Generate experimental setup
        if verbose:
            print("  - Generating experimental setup...")
        exp_setup = self.generate_experimental_setup(
            title=title,
            methodology=methodology,
            experiments=research_output.experiments,
            topic=research_output.topic,
        )

        # Step 7: Generate results placeholder
        if verbose:
            print("  - Generating results placeholder...")
        results_data = self.generate_results_placeholder(
            title=title,
            research_questions=exp_setup["research_questions"],
            datasets=exp_setup["datasets"],
            baselines=exp_setup["baselines"],
            metrics=exp_setup["metrics"],
        )

        # Step 8: Generate discussion
        if verbose:
            print("  - Generating discussion...")
        discussion, limitations = self.generate_discussion(
            title=title,
            novel_idea=research_output.novel_idea,
            methodology=methodology,
            research_questions=exp_setup["research_questions"],
            expected_outcomes=results_data["results"],
        )

        # Step 9: Generate conclusion
        if verbose:
            print("  - Generating conclusion...")
        conclusion, future_work, open_questions = self.generate_conclusion(
            title=title,
            contributions=contributions,
            novel_idea=research_output.novel_idea,
            limitations=limitations,
            topic=research_output.topic,
        )

        # Step 10: Format citations
        if verbose:
            print("  - Formatting citations...")
        citations, bibtex = self.format_citations(papers)

        # Assemble the complete paper
        paper = ResearchPaper(
            title=title,
            authors=["[Author Name]"],  # Placeholder
            abstract=abstract,
            keywords=keywords,
            introduction=introduction,
            related_work=related_work,
            methodology=methodology,
            experimental_setup=exp_setup["experimental_setup"],
            results=results_data["results"],
            discussion=discussion,
            conclusion=conclusion,
            future_work=future_work,
            code_snippets=[],  # Will be filled by code agent
            figures=results_data.get("figure_descriptions", []),
            tables=results_data.get("table_descriptions", []),
            citations=citations,
            references_bibtex=bibtex,
            topic=research_output.topic,
            research_gaps=research_output.research_gaps,
            contributions=contributions,
            iteration=research_output.iteration,
        )

        if verbose:
            print("  - Paper generation complete!")

        return paper

    def refine_section(
        self,
        section_name: str,
        current_content: str,
        feedback: str,
        suggestions: list[str],
    ) -> str:
        """Refine a specific section based on feedback.

        Args:
            section_name: Name of the section.
            current_content: Current section content.
            feedback: Reviewer feedback.
            suggestions: Improvement suggestions.

        Returns:
            Revised section content.
        """
        prompt = paper_prompts.REFINEMENT_PROMPT.format(
            section_name=section_name,
            current_content=current_content,
            feedback=feedback,
            suggestions="\n".join(f"- {s}" for s in suggestions),
        )

        response = self.chat_json(prompt)

        return response.get("revised_content", current_content)
