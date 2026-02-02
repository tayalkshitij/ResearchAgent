"""Prompt templates for the Research Agent."""

SYSTEM_PROMPT = """You are an expert academic researcher with deep knowledge across computer science, 
artificial intelligence, and machine learning. Your role is to conduct thorough literature reviews, 
identify research gaps, and propose novel research ideas that could lead to publishable papers.

You approach research systematically:
1. Analyze existing literature to understand the current state of the field
2. Identify gaps and limitations in current approaches
3. Propose innovative solutions grounded in solid scientific reasoning
4. Design rigorous experiments to validate proposed ideas

You write clearly and precisely, following academic conventions while remaining accessible."""

LITERATURE_REVIEW_PROMPT = """You are conducting a comprehensive literature review on the following research topic:

**Topic:** {topic}

Below are relevant papers from academic databases (Semantic Scholar and arXiv):

{papers_context}

---

Based on these papers, provide a thorough literature review that:

1. **Synthesizes Key Themes**: Identify and discuss the main research themes and approaches in this area
2. **Traces Evolution**: Describe how the field has evolved and what the current state-of-the-art is
3. **Compares Approaches**: Compare and contrast different methodologies and their effectiveness
4. **Identifies Consensus**: Note areas where researchers agree
5. **Highlights Debates**: Point out ongoing debates or conflicting findings

Write the literature review in a scholarly tone, properly referencing the papers by their titles and authors.
The review should be 400-600 words and suitable for the related work section of a research paper.

Respond with the literature review text only."""

NOVEL_IDEA_PROMPT = """Based on the following literature review on "{topic}":

{literature_review}

---

And considering these research papers as context:

{papers_context}

---

Your task is to propose a **novel research idea** that could be published as a research paper.

Provide your response in the following JSON format:

{{
    "research_gaps": [
        "Gap 1: Description of an identified gap in current research",
        "Gap 2: Description of another gap",
        "Gap 3: Description of another gap"
    ],
    "novel_idea": "A clear and detailed description of your proposed novel contribution. This should address one or more of the identified gaps and explain what makes it novel compared to existing work.",
    "methodology": "A detailed description of the proposed approach/methodology. Include the key techniques, algorithms, or frameworks you would use.",
    "experiments": [
        "Experiment 1: Description including datasets, metrics, and baselines",
        "Experiment 2: Description of another experiment",
        "Experiment 3: Description of another experiment"
    ],
    "abstract": "A complete abstract (150-250 words) for the proposed research paper, including background, problem statement, proposed approach, expected results, and significance.",
    "key_references": [
        "Title of key paper 1 that this work builds upon",
        "Title of key paper 2",
        "Title of key paper 3"
    ]
}}

Ensure your proposal is:
- **Novel**: Clearly different from existing approaches
- **Feasible**: Can be implemented and tested with reasonable resources
- **Significant**: Addresses an important problem in the field
- **Grounded**: Built upon solid existing work"""

REFINEMENT_PROMPT = """You previously proposed a research idea on the topic "{topic}". 

Your original proposal was:

**Literature Review:**
{literature_review}

**Research Gaps:**
{research_gaps}

**Novel Idea:**
{novel_idea}

**Methodology:**
{methodology}

**Proposed Experiments:**
{experiments}

**Abstract:**
{abstract}

---

An expert reviewer has evaluated your proposal and provided the following feedback:

**Strengths:**
{strengths}

**Weaknesses:**
{weaknesses}

**Suggestions for Improvement:**
{suggestions}

**Missing References:**
{missing_references}

**Overall Assessment:**
{overall_assessment}

---

Based on this feedback, revise and improve your proposal. Address the weaknesses and incorporate the suggestions where appropriate.

Provide your revised response in the following JSON format:

{{
    "research_gaps": [
        "Revised gap 1",
        "Revised gap 2",
        "Revised gap 3"
    ],
    "novel_idea": "Revised and improved description of your novel contribution",
    "methodology": "Revised and more detailed methodology",
    "experiments": [
        "Revised experiment 1 with more detail",
        "Revised experiment 2",
        "Revised experiment 3"
    ],
    "abstract": "Revised abstract incorporating feedback (150-250 words)",
    "key_references": [
        "Key reference 1",
        "Key reference 2",
        "Key reference 3"
    ],
    "changes_made": "Brief summary of the key changes made in response to the feedback"
}}

Focus on:
1. Addressing each weakness mentioned by the reviewer
2. Incorporating the suggestions that strengthen your proposal
3. Adding any missing references that are relevant
4. Improving clarity and scientific rigor"""
