"""Template management for PPT generation."""

from pathlib import Path
from typing import Any

from pptplux.core.models import SlideLayoutType


class TemplateManager:
    """Manage PPT templates for presentation generation."""

    def __init__(self, template_path: Path | None = None) -> None:
        """
        Initialize template manager.

        Args:
            template_path: Path to a custom PPTX template file
        """
        self.template_path = template_path
        self._template = None

    def load_template(self) -> Any:
        """
        Load the template presentation.

        Returns:
            python-pptx Presentation object

        Raises:
            FileNotFoundError: If template file doesn't exist
            ValueError: If template is not a valid PPTX file
        """
        if self._template is not None:
            return self._template

        if self.template_path is None:
            raise ValueError("No template path provided")

        if not self.template_path.exists():
            raise FileNotFoundError(f"Template not found: {self.template_path}")

        if self.template_path.suffix.lower() != ".pptx":
            raise ValueError(f"Expected .pptx file, got: {self.template_path.suffix}")

        try:
            from pptx import Presentation
        except ImportError as e:
            raise ImportError(
                "python-pptx is required. Install with: pip install python-pptx"
            ) from e

        self._template = Presentation(str(self.template_path))
        return self._template

    def get_layout_index(self, layout_type: SlideLayoutType) -> int:
        """
        Get the slide layout index for a given layout type.

        This method attempts to match layout types to the template's
        actual layouts by name, falling back to index-based mapping.

        Args:
            layout_type: The desired layout type

        Returns:
            Slide layout index in the template
        """
        try:
            prs = self.load_template()
        except (ValueError, FileNotFoundError):
            # Return default layout index mapping
            return self._default_layout_index(layout_type)

        # Try to find layout by name
        layout_name_map = {
            SlideLayoutType.TITLE: ["Title Slide", "Title", "title"],
            SlideLayoutType.TITLE_AND_CONTENT: [
                "Title and Content", "Title & Content", "title and content"
            ],
            SlideLayoutType.SECTION_HEADER: [
                "Section Header", "Section", "section header"
            ],
            SlideLayoutType.TWO_CONTENT: ["Two Content", "Two Column", "two content"],
            SlideLayoutType.COMPARISON: ["Comparison", "comparison"],
            SlideLayoutType.TITLE_ONLY: ["Title Only", "title only"],
            SlideLayoutType.BLANK: ["Blank", "blank"],
            SlideLayoutType.CONTENT_WITH_CAPTION: [
                "Content with Caption", "content with caption"
            ],
        }

        target_names = layout_name_map.get(layout_type, [])

        for idx, layout in enumerate(prs.slide_layouts):
            layout_name = layout.name.lower()
            for target in target_names:
                if target.lower() in layout_name:
                    return idx

        # Fall back to index-based mapping
        return self._default_layout_index(layout_type)

    def _default_layout_index(self, layout_type: SlideLayoutType) -> int:
        """Return default layout index mapping."""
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
        return layout_map.get(layout_type, 1)

    def get_available_layouts(self) -> list[str]:
        """
        Get list of available layout names in the template.

        Returns:
            List of layout names
        """
        try:
            prs = self.load_template()
            return [layout.name for layout in prs.slide_layouts]
        except (ValueError, FileNotFoundError):
            return [
                "Title Slide",
                "Title and Content",
                "Section Header",
                "Two Content",
                "Comparison",
                "Title Only",
                "Blank",
                "Content with Caption",
            ]

    def get_template_metadata(self) -> dict[str, Any]:
        """
        Get metadata about the template.

        Returns:
            Dict with template information
        """
        try:
            prs = self.load_template()
            return {
                "slide_count": len(prs.slides),
                "layout_count": len(prs.slide_layouts),
                "layouts": self.get_available_layouts(),
                "slide_width": prs.slide_width,
                "slide_height": prs.slide_height,
            }
        except (ValueError, FileNotFoundError):
            return {
                "slide_count": 0,
                "layout_count": 8,
                "layouts": self.get_available_layouts(),
                "slide_width": None,
                "slide_height": None,
            }

    def validate_template(self) -> tuple[bool, list[str]]:
        """
        Validate the template file.

        Returns:
            Tuple of (is_valid, list of issues)
        """
        issues: list[str] = []

        if self.template_path is None:
            return True, ["No custom template, using default"]

        if not self.template_path.exists():
            return False, [f"Template file not found: {self.template_path}"]

        if self.template_path.suffix.lower() != ".pptx":
            return False, [f"Expected .pptx file, got: {self.template_path.suffix}"]

        try:
            prs = self.load_template()

            if len(prs.slide_layouts) == 0:
                issues.append("Template has no slide layouts")

            # Check for common layouts
            layout_names = [layout.name.lower() for layout in prs.slide_layouts]
            if not any("title" in name for name in layout_names):
                issues.append("Template missing title slide layout")
            if not any("content" in name for name in layout_names):
                issues.append("Template missing content slide layout")

            if issues:
                return False, issues

            return True, ["Template is valid"]

        except Exception as e:
            return False, [f"Failed to load template: {e}"]


class AIStyleGenerator:
    """Generate PPT styles using AI."""

    def __init__(self, ai_service: Any = None) -> None:
        """
        Initialize AI style generator.

        Args:
            ai_service: AI service for style generation
        """
        self.ai_service = ai_service

    async def suggest_color_scheme(
        self,
        theme_description: str,
    ) -> dict[str, str]:
        """
        Suggest a color scheme based on theme description.

        Args:
            theme_description: Description of desired theme

        Returns:
            Dict with color scheme (primary, secondary, accent, background, text)
        """
        if not self.ai_service:
            return self._default_color_scheme()

        prompt = f"""Generate a professional color scheme for a presentation.

Theme: {theme_description}

Return a JSON object with these keys:
- primary: Main color (hex)
- secondary: Secondary color (hex)
- accent: Accent color for highlights (hex)
- background: Background color (hex)
- text: Text color (hex)

Return only the JSON object, no other text."""

        try:
            import json
            result = await self.ai_service.generate_text(prompt, max_tokens=200)
            return json.loads(result)
        except Exception:
            return self._default_color_scheme()

    def _default_color_scheme(self) -> dict[str, str]:
        """Return default professional color scheme."""
        return {
            "primary": "#2B579A",
            "secondary": "#5B9BD5",
            "accent": "#ED7D31",
            "background": "#FFFFFF",
            "text": "#333333",
        }

    async def suggest_font_pair(self, theme_description: str) -> dict[str, str]:
        """
        Suggest font pairing based on theme.

        Args:
            theme_description: Description of desired theme

        Returns:
            Dict with font suggestions (heading, body)
        """
        if not self.ai_service:
            return self._default_font_pair()

        prompt = f"""Suggest a font pairing for a professional presentation.

Theme: {theme_description}

Return a JSON object with:
- heading: Font for headings (common web-safe font)
- body: Font for body text (common web-safe font)

Return only the JSON object."""

        try:
            import json
            result = await self.ai_service.generate_text(prompt, max_tokens=100)
            return json.loads(result)
        except Exception:
            return self._default_font_pair()

    def _default_font_pair(self) -> dict[str, str]:
        """Return default font pairing."""
        return {
            "heading": "Calibri Light",
            "body": "Calibri",
        }
