"""Word document parser for PPTXFlow."""

from pathlib import Path
from typing import TYPE_CHECKING

from pptxflow.models.document import ParsedDocument, Section

if TYPE_CHECKING:
    from docx.document import Document


class DocxParser:
    """Parser for Word documents (.docx)."""

    def parse(self, input_path: Path) -> ParsedDocument:
        """
        Parse a Word document into a structured format.

        Args:
            input_path: Path to the Word document

        Returns:
            ParsedDocument containing the parsed content

        Raises:
            FileNotFoundError: If the input file doesn't exist
            ValueError: If the file is not a valid .docx file
        """
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")

        if input_path.suffix.lower() != ".docx":
            raise ValueError(f"Expected .docx file, got: {input_path.suffix}")

        # Import python-docx here to allow lazy loading
        try:
            from docx import Document
        except ImportError as e:
            raise ImportError(
                "python-docx is required. Install with: pip install python-docx"
            ) from e

        doc = Document(str(input_path))

        # Extract document metadata
        title = self._extract_title(doc)
        raw_text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())

        # Parse document structure
        sections = self._parse_sections(doc)

        return ParsedDocument(
            title=title,
            source_path=input_path,
            sections=sections,
            raw_text=raw_text,
            metadata={
                "source_file": str(input_path),
                "paragraph_count": len(doc.paragraphs),
            },
        )

    def _extract_title(self, doc: "Document") -> str:
        """Extract the document title."""
        # Try to get from core properties first
        if doc.core_properties.title:
            return doc.core_properties.title

        # Fall back to the first heading
        for para in doc.paragraphs:
            if para.style.name.startswith("Heading 1"):
                return para.text.strip()

        # Fall back to first non-empty paragraph
        for para in doc.paragraphs:
            if para.text.strip():
                return para.text.strip()[:100]  # Limit to 100 chars

        return "Untitled Document"

    def _parse_sections(self, doc: "Document") -> list[Section]:
        """Parse the document into sections based on headings."""
        sections: list[Section] = []
        current_section: Section | None = None
        current_content: list[str] = []

        for para in doc.paragraphs:
            style_name = para.style.name

            if style_name.startswith("Heading"):
                # Save current section if exists
                if current_section is not None:
                    current_section.content = "\n".join(current_content)
                    self._add_section_to_hierarchy(sections, current_section)

                # Start new section
                level = self._get_heading_level(style_name)
                current_section = Section(
                    level=level,
                    title=para.text.strip(),
                )
                current_content = []
            else:
                # Accumulate content
                if para.text.strip():
                    current_content.append(para.text.strip())

        # Don't forget the last section
        if current_section is not None:
            current_section.content = "\n".join(current_content)
            self._add_section_to_hierarchy(sections, current_section)

        return sections

    def _get_heading_level(self, style_name: str) -> int:
        """Extract heading level from style name."""
        try:
            return int(style_name.split()[-1])
        except (ValueError, IndexError):
            return 1

    def _add_section_to_hierarchy(
        self, sections: list[Section], new_section: Section
    ) -> None:
        """Add a section to the correct position in the hierarchy."""
        if new_section.level == 1:
            sections.append(new_section)
            return

        # Find the parent section
        if not sections:
            sections.append(new_section)
            return

        parent = self._find_parent_section(sections, new_section.level)
        if parent:
            parent.subsections.append(new_section)
        else:
            sections.append(new_section)

    def _find_parent_section(
        self, sections: list[Section], target_level: int
    ) -> Section | None:
        """Find the parent section for a given heading level."""
        if not sections:
            return None

        # Start from the last section
        current = sections[-1]

        # Walk up the hierarchy to find the right parent
        while current.level >= target_level:
            if not current.subsections:
                break
            current = current.subsections[-1]

        # Check if current can be a parent
        if current.level < target_level:
            return current

        return None
