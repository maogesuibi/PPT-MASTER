"""Image matcher for PPTXFlow."""

from pathlib import Path


class ImageMatcher:
    """Match images to slides based on content."""

    def __init__(self, picture_dir: Path):
        """Initialize matcher."""
        self.picture_dir = picture_dir
        self.available_images = self._scan_images()

    def _scan_images(self) -> list[Path]:
        """Scan for available images."""
        if not self.picture_dir.exists():
            return []

        extensions = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"}
        return [
            p
            for p in self.picture_dir.iterdir()
            if p.suffix.lower() in extensions
        ]

    def match(self, suggestion: str) -> Path | None:
        """
        Find a matching image for a suggestion.

        Args:
            suggestion: Image suggestion string (e.g., "架构图", "产品截图")

        Returns:
            Path to matching image, or None if no match
        """
        suggestion_lower = suggestion.lower()

        for img_path in self.available_images:
            filename_lower = img_path.stem.lower()

            # Check for keyword matches
            if any(kw in filename_lower for kw in suggestion_lower.split()):
                return img_path

            # Check for common synonyms
            synonyms = self._get_synonyms(suggestion)
            for syn in synonyms:
                if syn in filename_lower:
                    return img_path

        return None

    def _get_synonyms(self, suggestion: str) -> list[str]:
        """Get synonyms for common image types."""
        synonym_map: dict[str, list[str]] = {
            "架构": ["arch", "structure", "框架"],
            "流程": ["flow", "process", "workflow"],
            "界面": ["ui", "interface", "screen", "截图"],
            "产品": ["product", "prod"],
            "logo": ["logo", "标识", "品牌"],
            "案例": ["case", "example", "示例"],
        }

        result: list[str] = []
        for key, synonyms in synonym_map.items():
            if key in suggestion:
                result.extend(synonyms)

        return result

    def suggest_images(self, slide_title: str, slide_content: str) -> list[str]:
        """
        Suggest what images might be useful for a slide.

        Args:
            slide_title: Slide title
            slide_content: Slide content

        Returns:
            List of image suggestions
        """
        text = f"{slide_title} {slide_content}".lower()
        suggestions: list[str] = []

        # Check for common patterns
        if "架构" in text:
            suggestions.append("架构图")
        if "流程" in text:
            suggestions.append("流程图")
        if "界面" in text or "截图" in text:
            suggestions.append("界面截图")
        if "产品" in text:
            suggestions.append("产品图片")
        if "案例" in text or "示例" in text:
            suggestions.append("案例图片")

        return suggestions
