"""PPT builder for PPTXFlow."""

from pathlib import Path
from typing import TYPE_CHECKING, Any

from pptxflow.models.config import Settings
from pptxflow.models.document import Workspace
from pptxflow.models.outline import PresentationPlan

if TYPE_CHECKING:
    from pptx import Presentation
    from pptx.slide import Slide

    from pptxflow.models.document import ParsedDocument


class PPTXBuilder:
    """Builder for PowerPoint presentations."""

    def __init__(self, workspace: Workspace, settings: Settings) -> None:
        """Initialize builder."""
        self.workspace = workspace
        self.settings = settings

    def build(
        self,
        plan: PresentationPlan,
        document: "ParsedDocument",
    ) -> Path:
        """
        Build a PowerPoint presentation from a plan.

        Args:
            plan: Presentation plan
            document: Source document

        Returns:
            Path to generated PPT file
        """
        # Import python-pptx here to allow lazy loading
        try:
            from pptx import Presentation
        except ImportError as e:
            raise ImportError(
                "python-pptx is required. Install with: pip install python-pptx"
            ) from e

        # Create presentation
        prs = Presentation()

        # Build slides from plan
        for slide_plan in plan.slides:
            self._add_slide(prs, slide_plan)

        # Save presentation
        output_path = self.workspace.output_dir / f"{plan.title}.pptx"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        prs.save(str(output_path))

        return output_path

    def _add_slide(
        self,
        prs: "Presentation",
        slide_plan: Any,
    ) -> None:
        """Add a slide to the presentation."""
        # Determine layout
        layout_index = self._get_layout_index(slide_plan.layout)

        # Use blank layout and add text boxes manually
        slide_layout = prs.slide_layouts[layout_index]
        slide = prs.slides.add_slide(slide_layout)

        # Add title
        title = slide.shapes.title
        if title:
            title.text = slide_plan.title

        # Add content if available
        if slide_plan.content:
            self._add_content(slide, slide_plan.content)

        # Add image if available
        if slide_plan.image_path:
            self._add_image(slide, slide_plan.image_path)

    def _get_layout_index(self, layout_name: str) -> int:
        """Map layout name to PowerPoint layout index."""
        layout_map = {
            "title": 0,
            "title_and_content": 1,
            "section_header": 2,
            "two_content": 3,
            "comparison": 4,
            "title_only": 5,
            "blank": 6,
        }
        return layout_map.get(layout_name, 1)

    def _add_content(self, slide: "Slide", content: str) -> None:
        """Add content text to a slide."""

        # Find a text placeholder or add a text box
        for shape in slide.shapes:
            if shape.has_text_frame and shape != slide.shapes.title:
                shape.text_frame.paragraphs[0].text = content
                break

    def _add_image(self, slide: "Slide", image_path: str) -> None:
        """Add an image to a slide."""
        from pptx.util import Inches

        # Resolve image path
        img_path = self.workspace.picture_dir / image_path
        if not img_path.exists():
            # Try to find image by partial match
            for ext in [".png", ".jpg", ".jpeg", ".gif"]:
                candidates = list(self.workspace.picture_dir.glob(f"*{image_path}*{ext}"))
                if candidates:
                    img_path = candidates[0]
                    break

        if img_path.exists():
            # Add image to slide
            slide.shapes.add_picture(
                str(img_path),
                Inches(1),
                Inches(2),
                width=Inches(4),
            )
