"""Outline models for PPTXFlow."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class OutlineItem:
    """An item in the document outline."""

    level: int
    title: str
    order: int = 0
    content_summary: str | None = None
    suggested_image: str | None = None
    children: list["OutlineItem"] = field(default_factory=list)

    def __str__(self) -> str:
        """String representation for display."""
        indent = "  " * self.level
        return f"{indent}{self.level + 1}. {self.title}"

    def to_tree_string(self) -> str:
        """Generate tree-style string representation."""
        lines = [str(self)]
        for child in self.children:
            lines.append(child.to_tree_string())
        return "\n".join(lines)


@dataclass
class Outline:
    """Document outline structure."""

    title: str
    items: list[OutlineItem] = field(default_factory=list)

    def __str__(self) -> str:
        """String representation for display."""
        lines = [f"Title: {self.title}", ""]
        for item in self.items:
            lines.append(item.to_tree_string())
        return "\n".join(lines)

    def to_slide_count(self) -> int:
        """Estimate number of slides needed."""
        count = 1  # Title slide
        for item in self.items:
            count += self._count_items(item)
        return count

    def _count_items(self, item: OutlineItem) -> int:
        """Recursively count items."""
        count = 1
        for child in item.children:
            count += self._count_items(child)
        return count


@dataclass
class SlidePlan:
    """Plan for a single slide."""

    order: int
    title: str
    content: str | None = None
    layout: str = "title_and_content"
    needs_image: bool = False
    image_suggestion: str | None = None
    image_path: str | None = None
    notes: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "order": self.order,
            "title": self.title,
            "content": self.content,
            "layout": self.layout,
            "needs_image": self.needs_image,
            "image_suggestion": self.image_suggestion,
            "image_path": self.image_path,
            "notes": self.notes,
        }


@dataclass
class PresentationPlan:
    """Complete plan for a presentation."""

    title: str
    slides: list[SlidePlan] = field(default_factory=list)
    total_images_needed: int = 0
    images_available: list[str] = field(default_factory=list)
    images_missing: list[str] = field(default_factory=list)

    def __str__(self) -> str:
        """String representation for display."""
        lines = [f"Presentation: {self.title}", ""]
        lines.append(f"Total slides: {len(self.slides)}")
        lines.append(f"Images needed: {self.total_images_needed}")
        lines.append("")

        lines.append("Slide Plan:")
        lines.append("-" * 50)
        for slide in self.slides:
            img_status = "📷" if slide.needs_image else "   "
            lines.append(f"{slide.order:2}. {img_status} {slide.title}")
            if slide.image_suggestion:
                lines.append(f"      → {slide.image_suggestion}")

        return "\n".join(lines)
