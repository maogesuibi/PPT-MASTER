"""Core data models for PPT PLUX."""

from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, field_validator


class SlideLayoutType(str, Enum):
    """Available slide layout types."""

    TITLE = "title"
    TITLE_AND_CONTENT = "title_and_content"
    SECTION_HEADER = "section_header"
    TWO_CONTENT = "two_content"
    COMPARISON = "comparison"
    TITLE_ONLY = "title_only"
    BLANK = "blank"
    CONTENT_WITH_CAPTION = "content_with_caption"


class ContentType(str, Enum):
    """Types of content within a slide."""

    TEXT = "text"
    BULLET_LIST = "bullet_list"
    NUMBERED_LIST = "numbered_list"
    IMAGE = "image"
    TABLE = "table"
    CODE = "code"


class BulletItem(BaseModel):
    """A single bullet point item."""

    text: str = Field(..., min_length=1, description="Bullet point text")
    level: int = Field(default=0, ge=0, le=5, description="Indentation level (0-5)")
    sub_items: list["BulletItem"] = Field(
        default_factory=list, description="Nested bullet items"
    )


class ImageInfo(BaseModel):
    """Information about an image to be placed in a slide."""

    source: str = Field(..., description="Image source: URL, file path, or 'ai://<prompt>'")
    alt_text: str = Field(default="", description="Alternative text for accessibility")
    width: int | None = Field(default=None, ge=1, description="Image width in pixels")
    height: int | None = Field(default=None, ge=1, description="Image height in pixels")
    position: tuple[float, float] | None = Field(
        default=None, description="Position as (left, top) in EMUs or percentage"
    )


class TableData(BaseModel):
    """Table data for a slide."""

    headers: list[str] = Field(default_factory=list, description="Table header row")
    rows: list[list[str]] = Field(default_factory=list, description="Table data rows")


class CodeBlock(BaseModel):
    """Code block for a slide."""

    code: str = Field(..., min_length=1, description="The code content")
    language: str = Field(default="text", description="Programming language for syntax highlighting")
    filename: str | None = Field(default=None, description="Optional filename to display")


class SlideContent(BaseModel):
    """Content for a single slide."""

    title: str = Field(..., min_length=1, description="Slide title")
    subtitle: str | None = Field(default=None, description="Optional subtitle")
    layout: SlideLayoutType = Field(
        default=SlideLayoutType.TITLE_AND_CONTENT,
        description="Slide layout type",
    )

    # Content fields (mutually exclusive in practice)
    content_type: ContentType = Field(
        default=ContentType.TEXT, description="Type of main content"
    )
    text: str | None = Field(default=None, description="Plain text content")
    bullets: list[BulletItem] = Field(default_factory=list, description="Bullet points")
    image: ImageInfo | None = Field(default=None, description="Image to display")
    table: TableData | None = Field(default=None, description="Table data")
    code: CodeBlock | None = Field(default=None, description="Code block")

    # Additional content
    images: list[ImageInfo] = Field(
        default_factory=list, description="Additional images"
    )
    speaker_notes: str | None = Field(default=None, description="Speaker notes")

    # Metadata
    section: str | None = Field(default=None, description="Section this slide belongs to")
    order: int = Field(default=0, ge=0, description="Slide order in presentation")

    model_config = {"extra": "forbid"}

    @field_validator("text")
    @classmethod
    def validate_text_content(cls, v: str | None, info: Any) -> str | None:
        """Validate text is provided when content_type is TEXT."""
        if info.data.get("content_type") == ContentType.TEXT and not v:
            raise ValueError("text is required when content_type is TEXT")
        return v


class DocumentSection(BaseModel):
    """A section within a document."""

    title: str = Field(..., min_length=1, description="Section title")
    level: int = Field(ge=1, le=6, description="Heading level (1-6)")
    content: str = Field(default="", description="Section content text")
    slides: list[SlideContent] = Field(
        default_factory=list, description="Generated slides for this section"
    )
    subsections: list["DocumentSection"] = Field(
        default_factory=list, description="Nested subsections"
    )


class DocumentStructure(BaseModel):
    """Parsed structure of a Word document."""

    title: str = Field(..., description="Document title")
    author: str | None = Field(default=None, description="Document author")
    sections: list[DocumentSection] = Field(
        default_factory=list, description="Document sections"
    )
    all_slides: list[SlideContent] = Field(
        default_factory=list, description="Flattened list of all slides"
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict, description="Additional document metadata"
    )

    model_config = {"extra": "allow"}


class AIProviderType(str, Enum):
    """Supported AI providers."""

    OPENAI = "openai"
    STABILITY = "stability"
    CUSTOM = "custom"


class AIProviderConfig(BaseModel):
    """Configuration for an AI provider."""

    provider: AIProviderType = Field(..., description="AI provider type")
    api_key: str | None = Field(default=None, description="API key (can use env var)")
    api_base_url: str | None = Field(
        default=None, description="Custom API base URL"
    )
    model: str | None = Field(default=None, description="Model to use")
    extra_params: dict[str, Any] = Field(
        default_factory=dict, description="Provider-specific parameters"
    )

    model_config = {"extra": "allow"}


class AIContentFeatures(BaseModel):
    """Configurable AI content processing features."""

    structure_transform: bool = Field(
        default=True, description="Transform document structure to slides"
    )
    title_optimization: bool = Field(
        default=False, description="Optimize slide titles using AI"
    )
    summary_generation: bool = Field(
        default=False, description="Generate summaries for long content"
    )
    text_simplification: bool = Field(
        default=False, description="Simplify long text into bullet points"
    )
    image_suggestion: bool = Field(
        default=True, description="Suggest images based on content"
    )
    speaker_notes: bool = Field(
        default=False, description="Generate speaker notes"
    )


class ConversionConfig(BaseModel):
    """Configuration for document conversion."""

    # Input/Output
    input_path: Path = Field(..., description="Input Word document path")
    output_path: Path | None = Field(
        default=None, description="Output PPT file path (defaults to input_name.pptx)"
    )
    template_path: Path | None = Field(
        default=None, description="Custom PPT template path"
    )

    # AI Configuration
    ai_image_provider: AIProviderConfig | None = Field(
        default=None, description="AI image generation provider config"
    )
    ai_content_provider: AIProviderConfig | None = Field(
        default=None, description="AI content processing provider config"
    )
    ai_features: AIContentFeatures = Field(
        default_factory=AIContentFeatures, description="AI feature toggles"
    )

    # Output options
    generate_title_slide: bool = Field(
        default=True, description="Generate a title slide from document title"
    )
    max_slides: int | None = Field(
        default=None, ge=1, description="Maximum number of slides to generate"
    )
    image_size: tuple[int, int] = Field(
        default=(800, 600), description="Default image size (width, height)"
    )

    # Processing options
    batch_mode: bool = Field(
        default=False, description="Process multiple documents in batch"
    )
    continue_on_error: bool = Field(
        default=True, description="Continue processing if one slide fails"
    )
    verbose: bool = Field(default=False, description="Enable verbose output")

    model_config = {"extra": "forbid", "arbitrary_types_allowed": True}

    @field_validator("input_path")
    @classmethod
    def validate_input_exists(cls, v: Path) -> Path:
        """Validate input file exists (skip for batch mode check at runtime)."""
        # Note: We don't validate existence here because it may be set
        # before the file is created or in batch mode
        return v

    @field_validator("output_path", "template_path")
    @classmethod
    def validate_paths_are_absolute(cls, v: Path | None) -> Path | None:
        """Ensure paths are absolute."""
        if v is not None and not v.is_absolute():
            v = v.absolute()
        return v


class ConversionResult(BaseModel):
    """Result of a conversion operation."""

    success: bool = Field(..., description="Whether conversion succeeded")
    output_path: Path | None = Field(default=None, description="Path to generated PPT file")
    slides_count: int = Field(default=0, ge=0, description="Number of slides generated")
    images_generated: int = Field(default=0, ge=0, description="Number of AI images generated")
    errors: list[str] = Field(default_factory=list, description="Error messages")
    warnings: list[str] = Field(default_factory=list, description="Warning messages")
    processing_time: float = Field(default=0.0, ge=0.0, description="Processing time in seconds")

    model_config = {"extra": "forbid"}


class BatchResult(BaseModel):
    """Result of a batch conversion operation."""

    total_files: int = Field(..., ge=0, description="Total number of files processed")
    successful: int = Field(default=0, ge=0, description="Number of successful conversions")
    failed: int = Field(default=0, ge=0, description="Number of failed conversions")
    results: list[ConversionResult] = Field(
        default_factory=list, description="Individual conversion results"
    )
    total_time: float = Field(default=0.0, ge=0.0, description="Total processing time")

    model_config = {"extra": "forbid"}
