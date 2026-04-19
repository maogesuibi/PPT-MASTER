"""Core module for PPT PLUX."""

from pptplux.core.models import (
    AIContentFeatures,
    AIProviderConfig,
    AIProviderType,
    BatchResult,
    BulletItem,
    CodeBlock,
    ContentType,
    ConversionConfig,
    ConversionResult,
    DocumentSection,
    DocumentStructure,
    ImageInfo,
    SlideContent,
    SlideLayoutType,
    TableData,
)
from pptplux.core.pipeline import generate_ppt, generate_ppt_async

__all__ = [
    # Main functions
    "generate_ppt",
    "generate_ppt_async",
    # Models
    "BulletItem",
    "CodeBlock",
    "ConversionConfig",
    "ConversionResult",
    "DocumentSection",
    "DocumentStructure",
    "ImageInfo",
    "SlideContent",
    "SlideLayoutType",
    "ContentType",
    "TableData",
    "BatchResult",
    # AI models
    "AIProviderConfig",
    "AIProviderType",
    "AIContentFeatures",
]
