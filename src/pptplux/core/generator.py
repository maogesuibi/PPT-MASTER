"""PPT generator module."""

from pathlib import Path
from typing import TYPE_CHECKING, Any

from pptplux.core.models import (
    ContentType,
    ConversionConfig,
    DocumentStructure,
    SlideContent,
    SlideLayoutType,
)

if TYPE_CHECKING:
    from pptx import Presentation
    from pptx.slide import Slide


class PPTGenerator:
    """Generator for PowerPoint presentations."""

    def __init__(self, config: ConversionConfig) -> None:
        """Initialize the generator with configuration."""
        self.config = config
        self.template_path = config.template_path

    def generate(self, document: DocumentStructure) -> Path:
        """
        Generate a PowerPoint presentation from a document structure.

        Args:
            document: The parsed document structure

        Returns:
            Path to the generated PPT file

        Raises:
            ValueError: If no slides to generate
        """
        # Import python-pptx here to allow lazy loading
        try:
            from pptx import Presentation
        except ImportError as e:
            raise ImportError(
                "python-pptx is required. Install with: pip install python-pptx"
            ) from e

        # Determine output path
        output_path = self._get_output_path()

        # Create presentation from template or blank
        if self.template_path and self.template_path.exists():
            prs = Presentation(str(self.template_path))
        else:
            prs = Presentation()

        # Add title slide if configured
        if self.config.generate_title_slide:
            self._add_title_slide(prs, document)

        # Add content slides
        for slide_content in document.all_slides:
            self._add_slide(prs, slide_content)

        # Save the presentation
        output_path.parent.mkdir(parents=True, exist_ok=True)
        prs.save(str(output_path))

        return output_path

    def _get_output_path(self) -> Path:
        """Determine the output file path."""
        if self.config.output_path:
            return self.config.output_path

        # Default to same name as input with .pptx extension
        input_path = self.config.input_path
        return input_path.with_suffix(".pptx")

    def _add_title_slide(
        self, prs: "Presentation", document: DocumentStructure
    ) -> None:
        """Add a title slide to the presentation."""

        # Use title slide layout (index 0 typically)
        slide_layout = prs.slide_layouts[0]
        slide = prs.slides.add_slide(slide_layout)

        # Set title
        if slide.shapes.title:
            slide.shapes.title.text = document.title

        # Set subtitle with author if available
        for shape in slide.shapes:
            if shape.has_text_frame and shape != slide.shapes.title:
                if document.author:
                    shape.text_frame.paragraphs[0].text = f"By {document.author}"
                break

    def _add_slide(self, prs: "Presentation", content: SlideContent) -> None:
        """Add a content slide to the presentation."""
        # Map layout type to slide layout index
        layout_index = self._get_layout_index(content.layout)
        slide_layout = prs.slide_layouts[layout_index]
        slide = prs.slides.add_slide(slide_layout)

        # Set title
        if slide.shapes.title:
            slide.shapes.title.text = content.title

        # Add content based on type
        if content.content_type == ContentType.TEXT and content.text:
            self._add_text_content(slide, content.text)
        elif content.content_type == ContentType.BULLET_LIST and content.bullets:
            self._add_bullet_content(slide, content.bullets)

        # Add speaker notes
        if content.speaker_notes:
            notes_slide = slide.notes_slide
            notes_slide.notes_text_frame.text = content.speaker_notes

    def _get_layout_index(self, layout: SlideLayoutType) -> int:
        """Map layout type to PowerPoint layout index."""
        layout_map = {
            SlideLayoutType.TITLE: 0,
            SlideLayoutType.TITLE_AND_CONTENT: 1,
            SlideLayoutType.SECTION_HEADER: 2,
            SlideLayoutType.TWO_CONTENT: 3,
            SlideLayoutType.COMPARISON: 4,
            SlideLayoutType.TITLE_ONLY: 5,
            SlideLayoutType.BLANK: 6,
            SlideLayoutType.CONTENT_WITH_CAPTION: 7,
        }
        return layout_map.get(layout, 1)

    def _add_text_content(self, slide: "Slide", text: str) -> None:
        """Add text content to a slide."""
        for shape in slide.shapes:
            if shape.has_text_frame and shape != slide.shapes.title:
                shape.text_frame.paragraphs[0].text = text
                break

    def _add_bullet_content(
        self, slide: "Slide", bullets: list[Any]
    ) -> None:
        """Add bullet content to a slide."""

        for shape in slide.shapes:
            if shape.has_text_frame and shape != slide.shapes.title:
                text_frame = shape.text_frame
                text_frame.clear()

                for i, bullet in enumerate(bullets):
                    p = text_frame.paragraphs[0] if i == 0 else text_frame.add_paragraph()
                    p.text = bullet.text
                    p.level = bullet.level

                break
