"""PPT PLUX - Word to PPT conversion tool with AI capabilities."""

from pptplux.core.models import (
    ConversionConfig,
    DocumentStructure,
    SlideContent,
)
from pptplux.core.pipeline import generate_ppt

__version__ = "0.1.0"
__all__ = [
    "generate_ppt",
    "SlideContent",
    "DocumentStructure",
    "ConversionConfig",
]
