"""Main orchestrator for the Academic Research Paper Generation System.

This module provides the main entry point and orchestration logic for the
multi-agent research system, coordinating the Research Agent, Writing Agent,
Code Generation Agent, and Evaluation Agent to produce complete research papers.
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from agents.research_agent import ResearchAgent
from agents.evaluation_agent import EvaluationAgent
from agents.writing_agent import WritingAgent
from agents.code_agent import CodeGenerationAgent
from models.schemas import (
    ResearchOutput,
    ResearchPaper,
    EvaluationOutput,
    PaperCollection,
)
from tools.web_search import WebSearchClient, DuckDuckGoSearch
import config


class ResearchPaperOrchestrator:
    """Orchestrates the complete research paper generation pipeline."""

    def __init__(
        self,
        max_iterations: int = None,
        output_dir: str = "outputs",
        generate_code: bool = True,
        use_web_search: bool = True,
    ):
        """Initialize the orchestrator.

        Args:
            max_iterations: Maximum refinement iterations.
            output_dir: Directory to save outputs.
            generate_code: Whether to generate implementation code.
            use_web_search: Whether to include web search for context.
        """
        self.max_iterations = max_iterations or config.MAX_REFINEMENT_ITERATIONS
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.generate_code = generate_code
        self.use_web_search = use_web_search

        # Initialize agents
        self.research_agent = ResearchAgent()
        self.evaluation_agent = EvaluationAgent()
        self.writing_agent = WritingAgent()
        self.code_agent = CodeGenerationAgent()

        # Initialize tools
        self.web_search = WebSearchClient()
        self.ddg_search = DuckDuckGoSearch()

        # Track history
        self.research_history: list[ResearchOutput] = []
        self.evaluation_history: list[EvaluationOutput] = []
        self.papers_collection: Optional[PaperCollection] = None

    async def run(
        self,
        topic: str,
        papers_per_source: int = None,
        author_name: str = "[Author Name]",
        verbose: bool = True,
    ) -> tuple[ResearchPaper, EvaluationOutput]:
        """Run the complete paper generation pipeline.

        Args:
            topic: Research topic to investigate.
            papers_per_source: Number of papers to fetch per source.
            author_name: Author name for the paper.
            verbose: Whether to print progress updates.

        Returns:
            Tuple of (final ResearchPaper, final EvaluationOutput).
        """
        if verbose:
            self._print_header(topic)

        # Phase 1: Literature Search & Research Proposal
        if verbose:
            print("\n" + "=" * 60)
            print("PHASE 1: LITERATURE SEARCH & RESEARCH PROPOSAL")
            print("=" * 60)

        research_output, papers = await self._phase_research(
            topic, papers_per_source, verbose
        )

        # Phase 2: Iterative Refinement
        if verbose:
            print("\n" + "=" * 60)
            print("PHASE 2: PROPOSAL EVALUATION & REFINEMENT")
            print("=" * 60)

        research_output = await self._phase_refinement(research_output, verbose)

        # Phase 3: Full Paper Generation
        if verbose:
            print("\n" + "=" * 60)
            print("PHASE 3: FULL PAPER GENERATION")
            print("=" * 60)

        paper = self._phase_writing(research_output, papers, author_name, verbose)

        # Phase 4: Code Generation (optional)
        if self.generate_code:
            if verbose:
                print("\n" + "=" * 60)
                print("PHASE 4: CODE GENERATION")
                print("=" * 60)
            paper = self._phase_code_generation(paper, research_output, verbose)

        # Phase 5: Final Evaluation
        if verbose:
            print("\n" + "=" * 60)
            print("PHASE 5: FINAL EVALUATION")
            print("=" * 60)

        final_evaluation = self._phase_final_evaluation(paper, verbose)

        # Save all outputs
        self._save_outputs(topic, paper, final_evaluation, verbose)

        if verbose:
            self._print_summary(paper, final_evaluation)

        return paper, final_evaluation

    async def _phase_research(
        self,
        topic: str,
        papers_per_source: int,
        verbose: bool,
    ) -> tuple[ResearchOutput, PaperCollection]:
        """Phase 1: Literature search and research proposal generation."""
        # Search for papers
        if verbose:
            print("\n[STEP 1.1] Searching academic databases...")

        papers = await self.research_agent.search_papers(topic, papers_per_source)
        self.papers_collection = papers

        if verbose:
            print(f"  Found {len(papers.papers)} papers from Semantic Scholar and arXiv")

        # Optional: Web search for recent developments
        if self.use_web_search:
            if verbose:
                print("\n[STEP 1.2] Searching web for recent developments...")
            try:
                web_results = await self.ddg_search.search(f"{topic} latest research 2024")
                if verbose:
                    print(f"  Found {len(web_results)} web results")
            except Exception as e:
                if verbose:
                    print(f"  Web search failed: {e}")

        # Generate literature review
        if verbose:
            print("\n[STEP 1.3] Generating literature review...")
        literature_review = self.research_agent.generate_literature_review(topic, papers)

        # Generate novel research idea
        if verbose:
            print("\n[STEP 1.4] Generating novel research proposal...")
        research_output = self.research_agent.generate_novel_idea(
            topic, literature_review, papers
        )
        self.research_history.append(research_output)

        if verbose:
            print(f"\n  Initial proposal generated:")
            print(f"    - Research gaps: {len(research_output.research_gaps)}")
            print(f"    - Experiments: {len(research_output.experiments)}")

        return research_output, papers

    async def _phase_refinement(
        self,
        research_output: ResearchOutput,
        verbose: bool,
    ) -> ResearchOutput:
        """Phase 2: Iterative refinement based on evaluation feedback."""
        for iteration in range(self.max_iterations):
            if verbose:
                print(f"\n[ITERATION {iteration + 1}/{self.max_iterations}]")
                print("-" * 40)

            # Evaluate proposal
            if verbose:
                print("\n[EVALUATION] Critiquing the proposal...")
            evaluation = self.evaluation_agent.evaluate(research_output)
            self.evaluation_history.append(evaluation)

            if verbose:
                self._print_evaluation_summary(evaluation)

            # Check if acceptable
            if self.evaluation_agent.is_acceptable(evaluation):
                if verbose:
                    print("\n[SUCCESS] Proposal meets acceptance criteria!")
                break

            # Refine based on feedback
            if verbose:
                print("\n[REFINEMENT] Improving proposal based on feedback...")
            research_output = self.research_agent.refine_proposal(
                research_output, evaluation
            )
            self.research_history.append(research_output)

        return research_output

    def _phase_writing(
        self,
        research_output: ResearchOutput,
        papers: PaperCollection,
        author_name: str,
        verbose: bool,
    ) -> ResearchPaper:
        """Phase 3: Generate the complete research paper."""
        paper = self.writing_agent.generate_complete_paper(
            research_output=research_output,
            papers=papers,
            verbose=verbose,
        )

        # Update author
        paper.authors = [author_name]

        return paper

    def _phase_code_generation(
        self,
        paper: ResearchPaper,
        research_output: ResearchOutput,
        verbose: bool,
    ) -> ResearchPaper:
        """Phase 4: Generate implementation code."""
        code_result = self.code_agent.generate_complete_codebase(
            title=paper.title,
            methodology=paper.methodology,
            experiments=research_output.experiments,
            verbose=verbose,
        )

        # Add code snippets to paper
        if code_result.get("main_implementation"):
            paper.code_snippets = self.code_agent.format_code_for_paper(
                code_result["main_implementation"]
            )

        return paper

    def _phase_final_evaluation(
        self,
        paper: ResearchPaper,
        verbose: bool,
    ) -> EvaluationOutput:
        """Phase 5: Final evaluation of the complete paper."""
        # Convert paper to research output format for evaluation
        research_output = ResearchOutput(
            topic=paper.topic,
            literature_review=paper.related_work,
            research_gaps=paper.research_gaps,
            novel_idea=paper.introduction,
            methodology=paper.methodology,
            experiments=[],
            abstract=paper.abstract,
            key_references=[c.key for c in paper.citations],
            iteration=paper.iteration,
        )

        if verbose:
            print("\n[EVALUATION] Final paper evaluation...")

        evaluation = self.evaluation_agent.evaluate(research_output)
        self.evaluation_history.append(evaluation)

        if verbose:
            self._print_evaluation_summary(evaluation)

        return evaluation

    def _save_outputs(
        self,
        topic: str,
        paper: ResearchPaper,
        evaluation: EvaluationOutput,
        verbose: bool,
    ):
        """Save all generated outputs."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_topic = "".join(c if c.isalnum() else "_" for c in topic[:30])
        base_name = f"{timestamp}_{safe_topic}"

        # Save complete paper as JSON
        paper_path = self.output_dir / f"{base_name}_paper.json"
        with open(paper_path, "w") as f:
            json.dump(paper.model_dump(), f, indent=2, default=str)

        # Save evaluation as JSON
        eval_path = self.output_dir / f"{base_name}_evaluation.json"
        with open(eval_path, "w") as f:
            json.dump(evaluation.model_dump(), f, indent=2)

        # Save paper as Markdown
        md_path = self.output_dir / f"{base_name}_paper.md"
        with open(md_path, "w") as f:
            f.write(self._generate_markdown(paper, evaluation))

        # Save paper as LaTeX
        tex_path = self.output_dir / f"{base_name}_paper.tex"
        with open(tex_path, "w") as f:
            f.write(self._generate_latex(paper))

        # Save BibTeX references
        bib_path = self.output_dir / f"{base_name}_references.bib"
        with open(bib_path, "w") as f:
            f.write(paper.references_bibtex)

        # Save code if generated
        if paper.code_snippets:
            code_path = self.output_dir / f"{base_name}_code.py"
            with open(code_path, "w") as f:
                f.write("# Generated Implementation Code\n\n")
                f.write("\n\n".join(paper.code_snippets))

        if verbose:
            print(f"\nOutputs saved to {self.output_dir}/")
            print(f"  - {paper_path.name} (JSON)")
            print(f"  - {md_path.name} (Markdown)")
            print(f"  - {tex_path.name} (LaTeX)")
            print(f"  - {bib_path.name} (BibTeX)")
            print(f"  - {eval_path.name} (Evaluation)")
            if paper.code_snippets:
                print(f"  - {code_path.name} (Code)")

    def _generate_markdown(
        self,
        paper: ResearchPaper,
        evaluation: EvaluationOutput,
    ) -> str:
        """Generate Markdown version of the paper."""
        lines = []

        # Title and metadata
        lines.append(f"# {paper.title}")
        lines.append("")
        lines.append(f"**Authors:** {', '.join(paper.authors)}")
        lines.append("")
        lines.append(f"**Keywords:** {', '.join(paper.keywords)}")
        lines.append("")
        lines.append(f"*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        lines.append("")

        # Abstract
        lines.append("---")
        lines.append("")
        lines.append("## Abstract")
        lines.append("")
        lines.append(paper.abstract)
        lines.append("")

        # Introduction
        lines.append("## 1. Introduction")
        lines.append("")
        lines.append(paper.introduction)
        lines.append("")

        # Related Work
        lines.append("## 2. Related Work")
        lines.append("")
        lines.append(paper.related_work)
        lines.append("")

        # Methodology
        lines.append("## 3. Methodology")
        lines.append("")
        lines.append(paper.methodology)
        lines.append("")

        # Experimental Setup
        lines.append("## 4. Experimental Setup")
        lines.append("")
        lines.append(paper.experimental_setup)
        lines.append("")

        # Results
        lines.append("## 5. Results")
        lines.append("")
        lines.append(paper.results)
        lines.append("")

        # Discussion
        lines.append("## 6. Discussion")
        lines.append("")
        lines.append(paper.discussion)
        lines.append("")

        # Conclusion
        lines.append("## 7. Conclusion")
        lines.append("")
        lines.append(paper.conclusion)
        lines.append("")

        # Future Work
        lines.append("## 8. Future Work")
        lines.append("")
        lines.append(paper.future_work)
        lines.append("")

        # Code (if any)
        if paper.code_snippets:
            lines.append("## Appendix A: Implementation Code")
            lines.append("")
            for snippet in paper.code_snippets:
                lines.append(snippet)
                lines.append("")

        # References
        lines.append("## References")
        lines.append("")
        for i, citation in enumerate(paper.citations, 1):
            lines.append(f"[{i}] {citation.apa}")
            lines.append("")

        # Evaluation Summary
        lines.append("---")
        lines.append("")
        lines.append("## Paper Evaluation Summary")
        lines.append("")
        lines.append(f"- **Novelty Score:** {evaluation.novelty_score}/10")
        lines.append(f"- **Feasibility Score:** {evaluation.feasibility_score}/10")
        lines.append(f"- **Clarity Score:** {evaluation.clarity_score}/10")
        lines.append(f"- **Scientific Rigor:** {evaluation.scientific_rigor_score}/10")
        lines.append(f"- **Average Score:** {evaluation.average_score:.1f}/10")
        lines.append(f"- **Recommendation:** {evaluation.recommendation}")
        lines.append("")

        return "\n".join(lines)

    def _generate_latex(self, paper: ResearchPaper) -> str:
        """Generate LaTeX version of the paper."""
        # Escape special characters
        def escape_latex(text: str) -> str:
            replacements = {
                '&': r'\&',
                '%': r'\%',
                '$': r'\$',
                '#': r'\#',
                '_': r'\_',
                '{': r'\{',
                '}': r'\}',
                '~': r'\textasciitilde{}',
                '^': r'\textasciicircum{}',
            }
            for old, new in replacements.items():
                text = text.replace(old, new)
            return text

        latex = r"""\documentclass[11pt,a4paper]{article}

\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{amsmath,amssymb,amsthm}
\usepackage{graphicx}
\usepackage{hyperref}
\usepackage{natbib}
\usepackage{algorithm}
\usepackage{algorithmic}
\usepackage{listings}
\usepackage{xcolor}

\lstset{
    language=Python,
    basicstyle=\ttfamily\small,
    keywordstyle=\color{blue},
    stringstyle=\color{green!60!black},
    commentstyle=\color{gray},
    numbers=left,
    numberstyle=\tiny\color{gray},
    breaklines=true,
    frame=single,
}

\title{""" + escape_latex(paper.title) + r"""}
\author{""" + escape_latex(", ".join(paper.authors)) + r"""}
\date{\today}

\begin{document}

\maketitle

\begin{abstract}
""" + paper.abstract + r"""
\end{abstract}

\textbf{Keywords:} """ + ", ".join(paper.keywords) + r"""

\section{Introduction}
""" + paper.introduction + r"""

\section{Related Work}
""" + paper.related_work + r"""

\section{Methodology}
""" + paper.methodology + r"""

\section{Experimental Setup}
""" + paper.experimental_setup + r"""

\section{Results}
""" + paper.results + r"""

\section{Discussion}
""" + paper.discussion + r"""

\section{Conclusion}
""" + paper.conclusion + r"""

\section{Future Work}
""" + paper.future_work + r"""

\bibliographystyle{plainnat}
\bibliography{references}

\end{document}
"""
        return latex

    def _print_header(self, topic: str):
        """Print the startup header."""
        print("\n" + "=" * 60)
        print("ACADEMIC RESEARCH PAPER GENERATION SYSTEM")
        print("=" * 60)
        print(f"\nTopic: {topic}")
        print(f"Max iterations: {self.max_iterations}")
        print(f"Code generation: {'Enabled' if self.generate_code else 'Disabled'}")
        print(f"Web search: {'Enabled' if self.use_web_search else 'Disabled'}")

    def _print_evaluation_summary(self, evaluation: EvaluationOutput):
        """Print evaluation summary."""
        print(f"\n  Evaluation Results:")
        print(f"    - Novelty: {evaluation.novelty_score}/10")
        print(f"    - Feasibility: {evaluation.feasibility_score}/10")
        print(f"    - Clarity: {evaluation.clarity_score}/10")
        print(f"    - Scientific Rigor: {evaluation.scientific_rigor_score}/10")
        print(f"    - Average: {evaluation.average_score:.1f}/10")
        print(f"    - Recommendation: {evaluation.recommendation}")

    def _print_summary(
        self,
        paper: ResearchPaper,
        evaluation: EvaluationOutput,
    ):
        """Print final summary."""
        print("\n" + "=" * 60)
        print("GENERATION COMPLETE")
        print("=" * 60)
        print(f"\nPaper Title: {paper.title}")
        print(f"Sections: {8 + len(paper.code_snippets)} total")
        print(f"References: {len(paper.citations)} citations")
        print(f"Code Snippets: {len(paper.code_snippets)}")
        print(f"\nFinal Evaluation: {evaluation.average_score:.1f}/10")
        print(f"Recommendation: {evaluation.recommendation}")

    def get_history(self) -> dict:
        """Get the complete history."""
        return {
            "research_history": [r.model_dump() for r in self.research_history],
            "evaluation_history": [e.model_dump() for e in self.evaluation_history],
        }


# Backward compatibility alias
ResearchOrchestrator = ResearchPaperOrchestrator


async def main():
    """Main entry point for the research paper generation system."""
    import sys

    # Get topic from command line or prompt
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        topic = input("Enter your research topic: ").strip()
        if not topic:
            print("Error: Please provide a research topic.")
            sys.exit(1)

    # Create orchestrator and run
    orchestrator = ResearchPaperOrchestrator(
        max_iterations=2,
        generate_code=True,
        use_web_search=True,
    )

    try:
        paper, evaluation = await orchestrator.run(
            topic=topic,
            author_name="[Your Name]",
            verbose=True,
        )

        print("\n" + "=" * 60)
        print("ABSTRACT")
        print("=" * 60)
        print(f"\n{paper.abstract}")

    except Exception as e:
        print(f"\nError: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
