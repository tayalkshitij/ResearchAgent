"""Streamlit app for the Academic Research Paper Generation System."""

import streamlit as st
import asyncio
import json
from pathlib import Path
from datetime import datetime
import os

# Page configuration
st.set_page_config(
    page_title="Research Paper Generator",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for better paper display
st.markdown("""
<style>
    .paper-title {
        font-size: 2.5em;
        font-weight: bold;
        text-align: center;
        margin-bottom: 0.5em;
        color: #1a1a1a;
    }
    .paper-authors {
        font-size: 1.2em;
        text-align: center;
        color: #555;
        margin-bottom: 1em;
    }
    .paper-abstract {
        background-color: #f8f9fa;
        padding: 1.5em;
        border-left: 4px solid #007bff;
        margin: 1em 0;
        font-style: italic;
    }
    .section-header {
        font-size: 1.5em;
        font-weight: bold;
        color: #333;
        border-bottom: 2px solid #007bff;
        padding-bottom: 0.3em;
        margin-top: 1.5em;
    }
    .code-block {
        background-color: #f4f4f4;
        padding: 1em;
        border-radius: 5px;
        font-family: monospace;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1em;
        border-radius: 10px;
        text-align: center;
    }
    .stProgress > div > div > div > div {
        background-color: #007bff;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if "paper" not in st.session_state:
        st.session_state.paper = None
    if "evaluation" not in st.session_state:
        st.session_state.evaluation = None
    if "generating" not in st.session_state:
        st.session_state.generating = False
    if "progress" not in st.session_state:
        st.session_state.progress = 0
    if "status" not in st.session_state:
        st.session_state.status = ""


def load_existing_papers():
    """Load existing generated papers from outputs directory."""
    outputs_dir = Path("outputs")
    if not outputs_dir.exists():
        return []

    papers = []
    for file in sorted(outputs_dir.glob("*_paper.json"), reverse=True):
        try:
            with open(file) as f:
                data = json.load(f)
                papers.append({
                    "file": file,
                    "title": data.get("title", "Untitled"),
                    "topic": data.get("topic", "Unknown"),
                    "date": file.stem.split("_")[0],
                })
        except Exception:
            continue

    return papers[:10]  # Return last 10 papers


async def generate_paper_async(topic: str, author_name: str, settings: dict):
    """Generate a paper asynchronously."""
    from main import ResearchPaperOrchestrator

    orchestrator = ResearchPaperOrchestrator(
        max_iterations=settings.get("max_iterations", 2),
        generate_code=settings.get("generate_code", True),
        use_web_search=settings.get("use_web_search", True),
    )

    paper, evaluation = await orchestrator.run(
        topic=topic,
        author_name=author_name,
        verbose=False,
    )

    return paper, evaluation


def display_paper(paper, evaluation):
    """Display the generated paper in a formatted view."""
    # Title
    st.markdown(f'<div class="paper-title">{paper.title}</div>', unsafe_allow_html=True)

    # Authors
    st.markdown(
        f'<div class="paper-authors">{", ".join(paper.authors)}</div>',
        unsafe_allow_html=True
    )

    # Keywords
    st.markdown(f"**Keywords:** {', '.join(paper.keywords)}")

    st.divider()

    # Abstract
    st.markdown("## Abstract")
    st.markdown(f'<div class="paper-abstract">{paper.abstract}</div>', unsafe_allow_html=True)

    # Navigation tabs for sections
    tabs = st.tabs([
        "Introduction",
        "Related Work",
        "Methodology",
        "Experiments",
        "Results",
        "Discussion",
        "Conclusion",
        "Code",
        "References",
    ])

    with tabs[0]:  # Introduction
        st.markdown("## 1. Introduction")
        st.markdown(paper.introduction)

        if paper.contributions:
            st.markdown("### Main Contributions")
            for i, contrib in enumerate(paper.contributions, 1):
                st.markdown(f"**{i}.** {contrib}")

    with tabs[1]:  # Related Work
        st.markdown("## 2. Related Work")
        st.markdown(paper.related_work)

    with tabs[2]:  # Methodology
        st.markdown("## 3. Methodology")
        st.markdown(paper.methodology)

    with tabs[3]:  # Experiments
        st.markdown("## 4. Experimental Setup")
        st.markdown(paper.experimental_setup)

    with tabs[4]:  # Results
        st.markdown("## 5. Results")
        st.markdown(paper.results)

        if paper.tables:
            st.markdown("### Tables")
            for table in paper.tables:
                st.info(table)

        if paper.figures:
            st.markdown("### Figures")
            for fig in paper.figures:
                st.info(fig)

    with tabs[5]:  # Discussion
        st.markdown("## 6. Discussion")
        st.markdown(paper.discussion)

    with tabs[6]:  # Conclusion
        st.markdown("## 7. Conclusion")
        st.markdown(paper.conclusion)

        st.markdown("## 8. Future Work")
        st.markdown(paper.future_work)

    with tabs[7]:  # Code
        st.markdown("## Implementation Code")
        if paper.code_snippets:
            for i, snippet in enumerate(paper.code_snippets, 1):
                with st.expander(f"Code Snippet {i}", expanded=(i == 1)):
                    st.markdown(snippet)
        else:
            st.info("No code snippets generated. Enable code generation in settings.")

    with tabs[8]:  # References
        st.markdown("## References")
        if paper.citations:
            for i, citation in enumerate(paper.citations, 1):
                st.markdown(f"**[{i}]** {citation.apa}")
        else:
            st.info("No citations available.")

        if paper.references_bibtex:
            with st.expander("BibTeX"):
                st.code(paper.references_bibtex, language="bibtex")


def display_evaluation(evaluation):
    """Display evaluation metrics."""
    st.markdown("## Paper Evaluation")

    # Score metrics in columns
    cols = st.columns(6)

    metrics = [
        ("Novelty", evaluation.novelty_score),
        ("Feasibility", evaluation.feasibility_score),
        ("Clarity", evaluation.clarity_score),
        ("Rigor", evaluation.scientific_rigor_score),
        ("Technical", evaluation.technical_depth_score),
        ("Presentation", evaluation.presentation_score),
    ]

    for col, (name, score) in zip(cols, metrics):
        with col:
            color = "green" if score >= 7 else "orange" if score >= 5 else "red"
            st.metric(name, f"{score}/10")

    # Overall score
    st.markdown(f"### Overall Score: {evaluation.average_score:.1f}/10")

    # Recommendation badge
    rec = evaluation.recommendation
    if rec == "accept":
        st.success(f"Recommendation: {rec.upper()}")
    elif rec == "minor_revision":
        st.info(f"Recommendation: {rec.replace('_', ' ').upper()}")
    elif rec == "major_revision":
        st.warning(f"Recommendation: {rec.replace('_', ' ').upper()}")
    else:
        st.error(f"Recommendation: {rec.upper()}")

    # Strengths and Weaknesses
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Strengths")
        for strength in evaluation.strengths:
            st.markdown(f"- {strength}")

    with col2:
        st.markdown("### Areas for Improvement")
        for weakness in evaluation.weaknesses:
            st.markdown(f"- {weakness}")

    # Suggestions
    if evaluation.suggestions:
        st.markdown("### Suggestions")
        for suggestion in evaluation.suggestions:
            st.markdown(f"- {suggestion}")

    # Overall Assessment
    st.markdown("### Overall Assessment")
    st.markdown(evaluation.overall_assessment)


def sidebar():
    """Render the sidebar."""
    with st.sidebar:
        st.title("Research Paper Generator")
        st.markdown("---")

        # Generation settings
        st.markdown("### Settings")

        author_name = st.text_input(
            "Author Name",
            value="[Your Name]",
            help="Your name as it will appear on the paper"
        )

        max_iterations = st.slider(
            "Refinement Iterations",
            min_value=1,
            max_value=5,
            value=2,
            help="Number of refinement iterations"
        )

        generate_code = st.checkbox(
            "Generate Code",
            value=True,
            help="Generate sample implementation code"
        )

        use_web_search = st.checkbox(
            "Use Web Search",
            value=True,
            help="Search web for recent developments"
        )

        st.markdown("---")

        # Previously generated papers
        st.markdown("### Previous Papers")
        papers = load_existing_papers()

        if papers:
            for paper in papers:
                if st.button(
                    f"📄 {paper['title'][:30]}...",
                    key=paper['file'],
                    use_container_width=True
                ):
                    with open(paper['file']) as f:
                        data = json.load(f)
                    # Load paper into session state
                    from models.schemas import ResearchPaper
                    st.session_state.paper = ResearchPaper.model_validate(data)

                    # Try to load evaluation
                    eval_file = str(paper['file']).replace('_paper.json', '_evaluation.json')
                    if Path(eval_file).exists():
                        with open(eval_file) as f:
                            eval_data = json.load(f)
                        from models.schemas import EvaluationOutput
                        st.session_state.evaluation = EvaluationOutput.model_validate(eval_data)
        else:
            st.info("No papers generated yet")

        st.markdown("---")

        # API key status
        st.markdown("### API Status")
        if os.getenv("OPENAI_API_KEY"):
            st.success("OpenAI API: Configured")
        else:
            st.error("OpenAI API: Not configured")

        return {
            "author_name": author_name,
            "max_iterations": max_iterations,
            "generate_code": generate_code,
            "use_web_search": use_web_search,
        }


def main():
    """Main Streamlit app."""
    init_session_state()
    settings = sidebar()

    # Main content area
    st.title("Academic Research Paper Generator")
    st.markdown("Generate complete, publication-ready research papers using AI.")

    # Topic input
    topic = st.text_input(
        "Research Topic",
        placeholder="e.g., Attention mechanisms in transformer models",
        help="Enter a specific research topic or question"
    )

    # Generate button
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        generate_clicked = st.button(
            "Generate Research Paper",
            type="primary",
            use_container_width=True,
            disabled=not topic or st.session_state.generating
        )

    if generate_clicked and topic:
        st.session_state.generating = True
        st.session_state.paper = None
        st.session_state.evaluation = None

        # Progress display
        progress_bar = st.progress(0)
        status_text = st.empty()

        phases = [
            (0.1, "Searching academic databases..."),
            (0.2, "Analyzing literature..."),
            (0.3, "Generating research proposal..."),
            (0.5, "Evaluating and refining..."),
            (0.7, "Writing full paper..."),
            (0.85, "Generating code..."),
            (0.95, "Final evaluation..."),
            (1.0, "Complete!"),
        ]

        try:
            # Simulate progress while generating
            import threading
            import time

            result = [None, None]
            error = [None]

            def run_generation():
                try:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    paper, evaluation = loop.run_until_complete(
                        generate_paper_async(topic, settings["author_name"], settings)
                    )
                    result[0] = paper
                    result[1] = evaluation
                except Exception as e:
                    error[0] = e

            thread = threading.Thread(target=run_generation)
            thread.start()

            # Update progress
            phase_idx = 0
            while thread.is_alive():
                if phase_idx < len(phases) - 1:
                    progress, status = phases[phase_idx]
                    progress_bar.progress(progress)
                    status_text.text(status)
                    phase_idx += 1
                time.sleep(3)

            thread.join()

            if error[0]:
                raise error[0]

            progress_bar.progress(1.0)
            status_text.text("Complete!")

            st.session_state.paper = result[0]
            st.session_state.evaluation = result[1]
            st.session_state.generating = False

            st.rerun()

        except Exception as e:
            st.error(f"Error generating paper: {e}")
            st.session_state.generating = False

    # Display generated paper
    if st.session_state.paper:
        st.divider()

        # View toggle
        view_mode = st.radio(
            "View Mode",
            ["Paper View", "Evaluation", "Export"],
            horizontal=True
        )

        if view_mode == "Paper View":
            display_paper(st.session_state.paper, st.session_state.evaluation)

        elif view_mode == "Evaluation":
            if st.session_state.evaluation:
                display_evaluation(st.session_state.evaluation)
            else:
                st.info("No evaluation available")

        elif view_mode == "Export":
            st.markdown("## Export Options")

            paper = st.session_state.paper

            col1, col2, col3 = st.columns(3)

            with col1:
                # Export as Markdown
                md_content = generate_markdown_export(paper)
                st.download_button(
                    "Download Markdown",
                    md_content,
                    file_name=f"{paper.topic[:30]}_paper.md",
                    mime="text/markdown",
                    use_container_width=True,
                )

            with col2:
                # Export as JSON
                json_content = json.dumps(paper.model_dump(), indent=2, default=str)
                st.download_button(
                    "Download JSON",
                    json_content,
                    file_name=f"{paper.topic[:30]}_paper.json",
                    mime="application/json",
                    use_container_width=True,
                )

            with col3:
                # Export BibTeX
                st.download_button(
                    "Download BibTeX",
                    paper.references_bibtex or "% No references",
                    file_name=f"{paper.topic[:30]}_references.bib",
                    mime="text/plain",
                    use_container_width=True,
                )

            # LaTeX export
            st.markdown("### LaTeX Export")
            latex_content = generate_latex_export(paper)
            st.download_button(
                "Download LaTeX",
                latex_content,
                file_name=f"{paper.topic[:30]}_paper.tex",
                mime="text/plain",
                use_container_width=True,
            )


def generate_markdown_export(paper) -> str:
    """Generate Markdown export of the paper."""
    lines = [
        f"# {paper.title}",
        "",
        f"**Authors:** {', '.join(paper.authors)}",
        "",
        f"**Keywords:** {', '.join(paper.keywords)}",
        "",
        "---",
        "",
        "## Abstract",
        "",
        paper.abstract,
        "",
        "## 1. Introduction",
        "",
        paper.introduction,
        "",
        "## 2. Related Work",
        "",
        paper.related_work,
        "",
        "## 3. Methodology",
        "",
        paper.methodology,
        "",
        "## 4. Experimental Setup",
        "",
        paper.experimental_setup,
        "",
        "## 5. Results",
        "",
        paper.results,
        "",
        "## 6. Discussion",
        "",
        paper.discussion,
        "",
        "## 7. Conclusion",
        "",
        paper.conclusion,
        "",
        "## 8. Future Work",
        "",
        paper.future_work,
        "",
        "## References",
        "",
    ]

    for i, citation in enumerate(paper.citations, 1):
        lines.append(f"[{i}] {citation.apa}")

    return "\n".join(lines)


def generate_latex_export(paper) -> str:
    """Generate LaTeX export of the paper."""
    return r"""\documentclass[11pt,a4paper]{article}

\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{hyperref}
\usepackage{natbib}

\title{""" + paper.title + r"""}
\author{""" + ", ".join(paper.authors) + r"""}
\date{\today}

\begin{document}

\maketitle

\begin{abstract}
""" + paper.abstract + r"""
\end{abstract}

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


if __name__ == "__main__":
    main()
