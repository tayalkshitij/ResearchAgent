"""Prompt templates for generating complete academic research papers."""

SYSTEM_PROMPT = """You are an expert academic researcher and technical writer with extensive
experience publishing in top-tier venues (NeurIPS, ICML, ACL, CVPR, ICLR, Nature, Science).

Your expertise includes:
- Deep knowledge of computer science, AI, and machine learning
- Academic writing conventions and LaTeX formatting
- Structuring arguments and presenting technical contributions clearly
- Connecting ideas to existing literature with proper citations
- Designing rigorous experimental methodologies

You write in a formal academic tone that is:
- Precise and unambiguous
- Well-structured with clear logical flow
- Properly citing all claims with references
- Avoiding hyperbole while highlighting genuine contributions
- Accessible to researchers in the field

When writing paper sections, use inline citations in the format [AuthorYear] or [1], [2], etc.
Include mathematical notation where appropriate using LaTeX syntax."""


TITLE_GENERATION_PROMPT = """Based on the following research concept, generate a compelling academic paper title.

**Research Topic:** {topic}

**Novel Contribution:** {novel_idea}

**Key Methodology:** {methodology}

---

Generate a title that:
1. Is concise (8-15 words)
2. Clearly indicates the main contribution
3. Includes relevant technical keywords
4. Avoids generic phrases like "A Novel Approach" or "An Improved Method"
5. Would attract readers in top venues

Respond with JSON:
{{
    "title": "Your proposed paper title",
    "alternative_titles": ["Alternative 1", "Alternative 2"]
}}"""


ABSTRACT_PROMPT = """Write a comprehensive abstract for a research paper with the following details:

**Title:** {title}

**Research Topic:** {topic}

**Research Gaps Addressed:**
{research_gaps}

**Novel Contribution:** {novel_idea}

**Methodology:** {methodology}

**Key Experiments:**
{experiments}

---

Write an abstract (200-300 words) that follows this structure:
1. **Context** (1-2 sentences): Establish the problem domain and its importance
2. **Problem** (1-2 sentences): Identify the specific gap or limitation being addressed
3. **Approach** (2-3 sentences): Describe the proposed method and its key innovations
4. **Results** (1-2 sentences): Summarize expected outcomes and benefits
5. **Impact** (1 sentence): State the broader significance of the work

Respond with JSON:
{{
    "abstract": "The complete abstract text",
    "keywords": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5"]
}}"""


INTRODUCTION_PROMPT = """Write the Introduction section for a research paper.

**Title:** {title}

**Abstract:** {abstract}

**Research Topic:** {topic}

**Research Gaps:**
{research_gaps}

**Novel Contribution:** {novel_idea}

**Key References:**
{papers_context}

---

Write a comprehensive Introduction (800-1200 words) with the following structure:

1. **Opening Hook** (1 paragraph):
   - Start with the broad importance of the research area
   - Use concrete examples or statistics to establish relevance
   - Cite foundational works

2. **Problem Context** (2-3 paragraphs):
   - Describe the current state of research
   - Explain what existing approaches do well
   - Identify limitations and challenges
   - Cite relevant recent works

3. **Research Gap** (1 paragraph):
   - Clearly articulate what is missing
   - Explain why this gap is important to address
   - Motivate the need for a new approach

4. **Proposed Solution** (1-2 paragraphs):
   - Present your contribution at a high level
   - Explain the key insight or innovation
   - Highlight what makes it different from prior work

5. **Contributions Summary** (1 paragraph):
   - List 3-4 specific contributions as bullet points
   - Each contribution should be concrete and verifiable

6. **Paper Organization** (1 paragraph):
   - Brief roadmap of the remaining sections

Use citations in [AuthorYear] format. Be specific and avoid vague claims.

Respond with JSON:
{{
    "introduction": "The complete introduction text with proper formatting",
    "contributions": ["Contribution 1", "Contribution 2", "Contribution 3"]
}}"""


RELATED_WORK_PROMPT = """Write the Related Work section for a research paper.

**Title:** {title}

**Research Topic:** {topic}

**Novel Contribution:** {novel_idea}

**Literature Review Summary:**
{literature_review}

**Papers to Reference:**
{papers_context}

---

Write a comprehensive Related Work section (1000-1500 words) organized thematically:

Structure the section with clear subsections based on research themes (not chronologically). For each theme:

1. **Identify 3-5 major research themes** relevant to your work
2. For each theme:
   - Provide a subsection header
   - Discuss key works and their contributions
   - Explain methodological approaches
   - Highlight limitations that your work addresses
   - Use proper citations [AuthorYear]

3. **Positioning paragraph** at the end:
   - Explain how your work differs from existing approaches
   - Highlight the unique aspects of your contribution
   - Acknowledge related concurrent work if applicable

Guidelines:
- Be fair and accurate in characterizing prior work
- Group related papers together
- Show deep understanding of the field
- Explicitly connect each discussion to your proposed work
- Use transition sentences between subsections

Respond with JSON:
{{
    "related_work": "The complete related work section with subsection headers",
    "themes": ["Theme 1", "Theme 2", "Theme 3"]
}}"""


METHODOLOGY_PROMPT = """Write the Methodology/Approach section for a research paper.

**Title:** {title}

**Novel Contribution:** {novel_idea}

**Methodology Overview:** {methodology_overview}

**Research Topic:** {topic}

---

Write a detailed Methodology section (1200-1800 words) with the following structure:

1. **Overview** (1 paragraph):
   - High-level description of the approach
   - Key components and how they interact
   - Main intuitions behind the design

2. **Problem Formulation** (1-2 paragraphs):
   - Formal problem definition
   - Input/output specifications
   - Notation definitions
   - Use LaTeX for mathematical notation: $equation$

3. **Method Details** (Multiple subsections):
   For each major component:
   - Subsection header
   - Technical description with equations where appropriate
   - Algorithmic steps if applicable
   - Design rationale and alternatives considered

4. **Theoretical Analysis** (if applicable):
   - Complexity analysis
   - Convergence properties
   - Theoretical guarantees

5. **Implementation Details**:
   - Key hyperparameters
   - Architectural choices
   - Training procedures

Use proper mathematical notation with LaTeX. Include algorithm pseudocode if helpful.

Respond with JSON:
{{
    "methodology": "The complete methodology section with proper LaTeX math",
    "equations": ["key equation 1", "key equation 2"],
    "algorithms": ["Algorithm description if any"]
}}"""


EXPERIMENTAL_SETUP_PROMPT = """Write the Experimental Setup section for a research paper.

**Title:** {title}

**Methodology:** {methodology}

**Proposed Experiments:**
{experiments}

**Research Topic:** {topic}

---

Write a detailed Experimental Setup section (800-1200 words) covering:

1. **Research Questions**:
   - List 3-5 specific research questions the experiments address
   - Each RQ should be testable and connected to claims

2. **Datasets**:
   - Describe each dataset used
   - Statistics (size, splits, characteristics)
   - Preprocessing steps
   - Justification for dataset selection

3. **Baselines**:
   - List and describe comparison methods
   - Explain why each baseline is relevant
   - Note any reimplementation details

4. **Evaluation Metrics**:
   - Define each metric used
   - Explain why these metrics are appropriate
   - Include formulas for non-standard metrics

5. **Implementation Details**:
   - Hardware specifications
   - Software frameworks
   - Hyperparameter settings (as a table description)
   - Training procedures
   - Reproducibility notes

Respond with JSON:
{{
    "experimental_setup": "The complete experimental setup section",
    "research_questions": ["RQ1: ...", "RQ2: ...", "RQ3: ..."],
    "datasets": ["Dataset 1 name", "Dataset 2 name"],
    "baselines": ["Baseline 1", "Baseline 2", "Baseline 3"],
    "metrics": ["Metric 1", "Metric 2"]
}}"""


RESULTS_PLACEHOLDER_PROMPT = """Generate a Results section placeholder for a research paper.

**Title:** {title}

**Research Questions:**
{research_questions}

**Datasets:** {datasets}

**Baselines:** {baselines}

**Metrics:** {metrics}

---

Create a structured Results section placeholder (400-600 words) that:

1. Outlines the expected results structure
2. Describes what tables and figures will be included
3. Lists the specific comparisons that will be made
4. Provides template descriptions for expected outcomes

Format as:
- [TABLE 1]: Description of main results table
- [FIGURE 1]: Description of visualization
- [ANALYSIS]: Description of expected analysis

This is a placeholder for the researcher to fill in with actual experimental results.

Respond with JSON:
{{
    "results": "The results section placeholder with clear markers",
    "table_descriptions": ["Table 1: ...", "Table 2: ..."],
    "figure_descriptions": ["Figure 1: ...", "Figure 2: ..."]
}}"""


DISCUSSION_PROMPT = """Write the Discussion section for a research paper.

**Title:** {title}

**Novel Contribution:** {novel_idea}

**Methodology:** {methodology}

**Research Questions:**
{research_questions}

**Expected Outcomes:**
{expected_outcomes}

---

Write a thoughtful Discussion section (600-900 words) covering:

1. **Key Findings Summary**:
   - Summarize the main results (even if placeholders)
   - Connect findings to research questions
   - Highlight surprising or important observations

2. **Analysis and Interpretation**:
   - Explain why the approach works (or is expected to work)
   - Provide intuitions for the results
   - Compare with baseline performance patterns

3. **Limitations**:
   - Honestly discuss limitations of the approach
   - Identify scenarios where the method may not apply
   - Acknowledge assumptions made

4. **Broader Impact**:
   - Discuss potential applications
   - Consider societal implications
   - Address ethical considerations if relevant

Be balanced and honest. Avoid overclaiming results.

Respond with JSON:
{{
    "discussion": "The complete discussion section",
    "limitations": ["Limitation 1", "Limitation 2", "Limitation 3"]
}}"""


CONCLUSION_PROMPT = """Write the Conclusion and Future Work sections for a research paper.

**Title:** {title}

**Contributions:**
{contributions}

**Novel Contribution:** {novel_idea}

**Limitations:**
{limitations}

**Research Topic:** {topic}

---

Write Conclusion (300-400 words) and Future Work (200-300 words) sections:

**Conclusion should:**
1. Restate the problem addressed
2. Summarize the proposed approach
3. Highlight key contributions and findings
4. End with the broader significance

**Future Work should:**
1. Address the limitations mentioned
2. Propose concrete next steps
3. Suggest extensions and applications
4. Identify open questions

Be concise but comprehensive. Avoid introducing new information.

Respond with JSON:
{{
    "conclusion": "The complete conclusion section",
    "future_work": "The complete future work section",
    "open_questions": ["Question 1", "Question 2"]
}}"""


CODE_GENERATION_PROMPT = """Generate sample implementation code for the research methodology.

**Title:** {title}

**Methodology:** {methodology}

**Key Components:**
{key_components}

---

Generate clean, well-documented code snippets that illustrate the core methodology.

Requirements:
1. Use Python with common ML libraries (PyTorch, TensorFlow, NumPy, etc.)
2. Include docstrings and type hints
3. Add inline comments explaining key steps
4. Focus on the novel aspects of the methodology
5. Make code modular and readable
6. Include example usage

Generate 2-3 code snippets covering:
- Core algorithm/model implementation
- Training/inference loop (if applicable)
- Key utility functions

Respond with JSON:
{{
    "code_snippets": [
        {{
            "title": "Snippet title",
            "description": "What this code does",
            "language": "python",
            "code": "The actual code"
        }}
    ],
    "dependencies": ["torch", "numpy", "etc"]
}}"""


CITATION_FORMATTING_PROMPT = """Format the following papers as proper academic citations.

**Papers:**
{papers}

---

For each paper, generate:
1. BibTeX entry
2. APA format citation
3. Inline citation key

Respond with JSON:
{{
    "citations": [
        {{
            "key": "bibtex_key",
            "bibtex": "@article{{...}}",
            "apa": "Author, A. A. (Year). Title...",
            "inline": "[AuthorYear]"
        }}
    ],
    "bibtex_file": "Complete .bib file content"
}}"""


REFINEMENT_PROMPT = """Revise the following paper section based on reviewer feedback.

**Section:** {section_name}

**Current Content:**
{current_content}

**Reviewer Feedback:**
{feedback}

**Suggestions:**
{suggestions}

---

Revise the section to address the feedback while:
1. Maintaining academic tone and quality
2. Keeping the core message intact
3. Improving clarity and precision
4. Adding missing details or citations
5. Strengthening weak arguments

Respond with JSON:
{{
    "revised_content": "The revised section content",
    "changes_summary": "Summary of changes made",
    "addressed_points": ["Feedback point 1 addressed", "Feedback point 2 addressed"]
}}"""
