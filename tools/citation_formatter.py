"""Citation formatting tool for generating BibTeX and other citation formats."""

import re
from typing import Optional
from models.schemas import Paper, Citation


class CitationFormatter:
    """Formats academic citations in various styles."""

    def __init__(self):
        """Initialize the citation formatter."""
        self._citation_counter = 0

    def generate_bibtex_key(self, paper: Paper) -> str:
        """Generate a unique BibTeX key for a paper.

        Args:
            paper: Paper to generate key for.

        Returns:
            BibTeX key string.
        """
        # Get first author's last name
        if paper.authors:
            first_author = paper.authors[0]
            # Handle "First Last" or "Last, First" formats
            if "," in first_author:
                last_name = first_author.split(",")[0].strip()
            else:
                last_name = first_author.split()[-1] if first_author.split() else "unknown"
        else:
            last_name = "unknown"

        # Clean the last name
        last_name = re.sub(r"[^a-zA-Z]", "", last_name).lower()

        # Get year
        year = paper.year or "0000"

        # Get first significant word from title
        title_words = paper.title.split()
        title_word = ""
        stop_words = {"a", "an", "the", "on", "in", "for", "of", "and", "to", "with"}
        for word in title_words:
            clean_word = re.sub(r"[^a-zA-Z]", "", word).lower()
            if clean_word and clean_word not in stop_words:
                title_word = clean_word
                break

        if not title_word and title_words:
            title_word = re.sub(r"[^a-zA-Z]", "", title_words[0]).lower()

        return f"{last_name}{year}{title_word}"

    def format_authors_bibtex(self, authors: list[str]) -> str:
        """Format authors for BibTeX.

        Args:
            authors: List of author names.

        Returns:
            BibTeX formatted author string.
        """
        if not authors:
            return "Unknown Author"

        formatted = []
        for author in authors:
            # Handle "First Last" format
            if "," not in author:
                parts = author.split()
                if len(parts) >= 2:
                    author = f"{parts[-1]}, {' '.join(parts[:-1])}"
            formatted.append(author)

        return " and ".join(formatted)

    def format_authors_apa(self, authors: list[str]) -> str:
        """Format authors for APA style.

        Args:
            authors: List of author names.

        Returns:
            APA formatted author string.
        """
        if not authors:
            return "Unknown Author"

        formatted = []
        for i, author in enumerate(authors):
            # Convert to "Last, F. M." format
            if "," in author:
                parts = author.split(",")
                last = parts[0].strip()
                first = parts[1].strip() if len(parts) > 1 else ""
            else:
                name_parts = author.split()
                if len(name_parts) >= 2:
                    last = name_parts[-1]
                    first = " ".join(name_parts[:-1])
                else:
                    last = author
                    first = ""

            # Get initials
            initials = ". ".join([n[0].upper() for n in first.split() if n]) + "." if first else ""

            if i < 6:  # APA shows first 6 authors
                formatted.append(f"{last}, {initials}".strip(", "))
            elif i == 6:
                formatted.append("...")
                break

        if len(formatted) == 1:
            return formatted[0]
        elif len(formatted) == 2:
            return f"{formatted[0]} & {formatted[1]}"
        else:
            return ", ".join(formatted[:-1]) + f", & {formatted[-1]}"

    def paper_to_bibtex(self, paper: Paper, entry_type: str = "article") -> str:
        """Convert a Paper to BibTeX format.

        Args:
            paper: Paper to convert.
            entry_type: BibTeX entry type (article, inproceedings, misc, etc.).

        Returns:
            BibTeX entry string.
        """
        key = self.generate_bibtex_key(paper)
        authors = self.format_authors_bibtex(paper.authors)

        # Escape special characters in title
        title = paper.title.replace("{", "\\{").replace("}", "\\}")
        title = "{" + title + "}"  # Preserve capitalization

        lines = [f"@{entry_type}{{{key},"]
        lines.append(f"  author = {{{authors}}},")
        lines.append(f"  title = {title},")

        if paper.year:
            lines.append(f"  year = {{{paper.year}}},")

        if paper.venue:
            if entry_type == "inproceedings":
                lines.append(f"  booktitle = {{{paper.venue}}},")
            else:
                lines.append(f"  journal = {{{paper.venue}}},")

        if paper.doi:
            lines.append(f"  doi = {{{paper.doi}}},")

        if paper.url:
            lines.append(f"  url = {{{paper.url}}},")

        if paper.abstract:
            abstract = paper.abstract[:500].replace("\n", " ")
            lines.append(f"  abstract = {{{abstract}}},")

        lines.append("}")

        return "\n".join(lines)

    def paper_to_apa(self, paper: Paper) -> str:
        """Convert a Paper to APA format.

        Args:
            paper: Paper to convert.

        Returns:
            APA citation string.
        """
        authors = self.format_authors_apa(paper.authors)
        year = f"({paper.year})" if paper.year else "(n.d.)"
        title = paper.title

        # Italicize journal/venue names in APA
        venue = f"*{paper.venue}*" if paper.venue else ""

        citation = f"{authors} {year}. {title}."

        if venue:
            citation += f" {venue}."

        if paper.doi:
            citation += f" https://doi.org/{paper.doi}"
        elif paper.url:
            citation += f" Retrieved from {paper.url}"

        return citation

    def paper_to_inline_citation(self, paper: Paper) -> str:
        """Generate inline citation for a paper.

        Args:
            paper: Paper to cite.

        Returns:
            Inline citation string.
        """
        if paper.authors:
            first_author = paper.authors[0]
            if "," in first_author:
                last_name = first_author.split(",")[0].strip()
            else:
                last_name = first_author.split()[-1] if first_author.split() else "Unknown"
        else:
            last_name = "Unknown"

        year = paper.year or "n.d."

        if len(paper.authors) == 1:
            return f"[{last_name}, {year}]"
        elif len(paper.authors) == 2:
            second = paper.authors[1]
            if "," in second:
                second_last = second.split(",")[0].strip()
            else:
                second_last = second.split()[-1] if second.split() else ""
            return f"[{last_name} & {second_last}, {year}]"
        else:
            return f"[{last_name} et al., {year}]"

    def format_paper(self, paper: Paper, entry_type: str = "article") -> Citation:
        """Format a paper into all citation formats.

        Args:
            paper: Paper to format.
            entry_type: BibTeX entry type.

        Returns:
            Citation object with all formats.
        """
        return Citation(
            key=self.generate_bibtex_key(paper),
            bibtex=self.paper_to_bibtex(paper, entry_type),
            apa=self.paper_to_apa(paper),
            inline=self.paper_to_inline_citation(paper),
        )

    def format_papers(
        self,
        papers: list[Paper],
        entry_type: str = "article",
    ) -> tuple[list[Citation], str]:
        """Format multiple papers and generate a .bib file.

        Args:
            papers: List of papers to format.
            entry_type: BibTeX entry type.

        Returns:
            Tuple of (list of citations, complete .bib file content).
        """
        citations = []
        bibtex_entries = []

        # Track used keys to avoid duplicates
        used_keys = set()

        for paper in papers:
            citation = self.format_paper(paper, entry_type)

            # Handle duplicate keys
            original_key = citation.key
            counter = 1
            while citation.key in used_keys:
                citation.key = f"{original_key}{chr(ord('a') + counter - 1)}"
                # Update bibtex with new key
                citation.bibtex = citation.bibtex.replace(
                    f"@{entry_type}{{{original_key},",
                    f"@{entry_type}{{{citation.key},",
                    1
                )
                counter += 1

            used_keys.add(citation.key)
            citations.append(citation)
            bibtex_entries.append(citation.bibtex)

        bib_content = "\n\n".join(bibtex_entries)

        return citations, bib_content

    def generate_references_section(
        self,
        citations: list[Citation],
        style: str = "apa",
    ) -> str:
        """Generate a formatted references section.

        Args:
            citations: List of citations.
            style: Citation style (apa, numbered).

        Returns:
            Formatted references section.
        """
        lines = ["## References", ""]

        if style == "numbered":
            for i, citation in enumerate(citations, 1):
                lines.append(f"[{i}] {citation.apa}")
        else:
            # Sort alphabetically by first author
            sorted_citations = sorted(citations, key=lambda c: c.apa.lower())
            for citation in sorted_citations:
                lines.append(f"- {citation.apa}")

        return "\n".join(lines)


def infer_entry_type(paper: Paper) -> str:
    """Infer the appropriate BibTeX entry type for a paper.

    Args:
        paper: Paper to analyze.

    Returns:
        Appropriate BibTeX entry type.
    """
    title_lower = paper.title.lower()
    venue_lower = (paper.venue or "").lower()

    # Check for conference papers
    conference_keywords = [
        "conference", "proceedings", "workshop", "symposium",
        "neurips", "icml", "iclr", "cvpr", "iccv", "eccv",
        "acl", "emnlp", "naacl", "aaai", "ijcai"
    ]
    for keyword in conference_keywords:
        if keyword in venue_lower or keyword in title_lower:
            return "inproceedings"

    # Check for arXiv
    if paper.source == "arxiv" or "arxiv" in paper.url.lower():
        return "misc"

    # Check for books
    if "book" in venue_lower:
        return "book"

    # Default to article (journal)
    return "article"
