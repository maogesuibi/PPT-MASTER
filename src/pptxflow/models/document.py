"""Document models for PPTXFlow."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pptxflow.models.outline import Outline, OutlineItem


@dataclass
class Section:
    """A section within a document."""

    level: int
    title: str
    content: str = ""
    subsections: list[Section] = field(default_factory=list)

    def to_outline_item(self, order: int = 0) -> OutlineItem:
        """Convert section to outline item."""
        from pptxflow.models.outline import OutlineItem

        return OutlineItem(
            level=self.level,
            title=self.title,
            content_summary=self.content[:200] if self.content else None,
            order=order,
            children=[s.to_outline_item(i) for i, s in enumerate(self.subsections)],
        )


@dataclass
class ParsedDocument:
    """Parsed structure of a Word document."""

    title: str
    source_path: Path
    sections: list[Section] = field(default_factory=list)
    raw_text: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def all_sections(self) -> list[Section]:
        """Flattened list of all sections."""
        result: list[Section] = []

        def flatten(sections: list[Section]) -> None:
            for section in sections:
                result.append(section)
                flatten(section.subsections)

        flatten(self.sections)
        return result

    def to_outline(self) -> Outline:
        """Convert document to outline."""
        from pptxflow.models.outline import Outline

        items = [s.to_outline_item(i) for i, s in enumerate(self.sections)]
        return Outline(title=self.title, items=items)


@dataclass
class ImageInfo:
    """Information about an image in the workspace."""

    path: Path
    filename: str
    extension: str
    width: int | None = None
    height: int | None = None
    description: str | None = None

    @classmethod
    def from_path(cls, path: Path) -> ImageInfo:
        """Create ImageInfo from a path."""
        return cls(
            path=path,
            filename=path.name,
            extension=path.suffix.lower(),
        )


@dataclass
class Workspace:
    """Represents a PPTXFlow workspace."""

    root: Path
    docx_dir: Path
    picture_dir: Path
    output_dir: Path

    @classmethod
    def create(cls, root: Path) -> Workspace:
        """Create a new workspace with default structure."""
        workspace = cls(
            root=root,
            docx_dir=root / "docx",
            picture_dir=root / "picture",
            output_dir=root / "output",
        )
        workspace.ensure_directories()
        return workspace

    def ensure_directories(self) -> None:
        """Ensure all workspace directories exist."""
        self.docx_dir.mkdir(parents=True, exist_ok=True)
        self.picture_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def list_documents(self) -> list[Path]:
        """List all Word documents in the workspace."""
        if not self.docx_dir.exists():
            return []
        return list(self.docx_dir.glob("*.docx"))

    def list_images(self) -> list[ImageInfo]:
        """List all images in the workspace."""
        if not self.picture_dir.exists():
            return []
        extensions = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"}
        return [
            ImageInfo.from_path(p)
            for p in self.picture_dir.iterdir()
            if p.suffix.lower() in extensions
        ]


# Import OutlineItem here to avoid circular import - moved to to_outline method
