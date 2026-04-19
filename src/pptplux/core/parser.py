"""Word document parser module."""

from pathlib import Path
from typing import TYPE_CHECKING

from pptplux.core.models import (
    BulletItem,
    ContentType,
    DocumentSection,
    DocumentStructure,
    SlideContent,
    SlideLayoutType,
)

if TYPE_CHECKING:
    from docx.document import Document


class WordParser:
    """Parser for Word documents (.docx)."""

    def __init__(self) -> None:
        """Initialize the parser."""
        pass

    def parse(self, input_path: Path) -> DocumentStructure:
        """
        Parse a Word document into a structured format.

        Args:
            input_path: Path to the Word document

        Returns:
            DocumentStructure containing the parsed content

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
        author = doc.core_properties.author or None

        # Parse document structure
        sections = self._parse_sections(doc)

        # Generate slides from sections
        all_slides = self._generate_slides(sections)

        return DocumentStructure(
            title=title,
            author=author,
            sections=sections,
            all_slides=all_slides,
            metadata={
                "source_file": str(input_path),
                "page_count": len(doc.paragraphs),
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

    def _parse_sections(self, doc: "Document") -> list[DocumentSection]:
        """Parse the document into sections based on headings."""
        sections: list[DocumentSection] = []
        current_section: DocumentSection | None = None
        current_content: list[str] = []

        for para in doc.paragraphs:
            style_name = para.style.name

            if style_name.startswith("Heading"):
                # Save current section if exists
                if current_section is not None:
                    current_section.content = "\n".join(current_content)
                    sections.append(current_section)

                # Start new section
                level = self._get_heading_level(style_name)
                current_section = DocumentSection(
                    title=para.text.strip(),
                    level=level,
                )
                current_content = []
            else:
                # Accumulate content
                if para.text.strip():
                    current_content.append(para.text.strip())

        # Don't forget the last section
        if current_section is not None:
            current_section.content = "\n".join(current_content)
            sections.append(current_section)

        return sections

    def _get_heading_level(self, style_name: str) -> int:
        """Extract heading level from style name."""
        try:
            return int(style_name.split()[-1])
        except (ValueError, IndexError):
            return 1

    def _generate_slides(self, sections: list[DocumentSection]) -> list[SlideContent]:
        """Generate slides from document sections."""
        slides: list[SlideContent] = []

        for order, section in enumerate(sections):
            # Create a slide for each section
            slide = self._section_to_slide(section, order)
            slides.append(slide)

        return slides

    def _section_to_slide(self, section: DocumentSection, order: int) -> SlideContent:
        """Convert a document section to a slide."""
        # Determine layout based on section level
        if section.level == 1:
            layout = SlideLayoutType.SECTION_HEADER
        else:
            layout = SlideLayoutType.TITLE_AND_CONTENT

        # Convert content to bullet points if multi-line
        bullets = []
        content_lines = [
            line.strip() for line in section.content.split("\n") if line.strip()
        ]
        if len(content_lines) > 1:
            bullets = [BulletItem(text=line) for line in content_lines]
            content_type = ContentType.BULLET_LIST
            text = None
        elif content_lines:
            text = content_lines[0]
            content_type = ContentType.TEXT
        else:
            text = None
            content_type = ContentType.TEXT

        return SlideContent(
            title=section.title,
            layout=layout,
            content_type=content_type,
            text=text,
            bullets=bullets,
            section=section.title if section.level == 1 else None,
            order=order,
        )
