"""AI services module for PPT PLUX."""

from pptplux.ai.base import AIServiceBase, ImageGenerationResult
from pptplux.ai.content import ContentProcessor, ImageSuggester, ProcessingContext
from pptplux.ai.openai_ import OpenAIService
from pptplux.ai.stability import StabilityService

__all__ = [
    # Base
    "AIServiceBase",
    "ImageGenerationResult",
    # Providers
    "OpenAIService",
    "StabilityService",
    # Content processing
    "ContentProcessor",
    "ImageSuggester",
    "ProcessingContext",
]


def create_ai_service(config) -> AIServiceBase | None:
    """
    Create an AI service from configuration.

    Args:
        config: AIProviderConfig or None

    Returns:
        Configured AI service or None if config is None
    """
    if config is None:
        return None

    from pptplux.core.models import AIProviderType

    if config.provider == AIProviderType.OPENAI:
        return OpenAIService(config)
    elif config.provider == AIProviderType.STABILITY:
        return StabilityService(config)
    elif config.provider == AIProviderType.CUSTOM:
        # Treat custom as OpenAI-compatible
        return OpenAIService(config)
    else:
        raise ValueError(f"Unsupported AI provider: {config.provider}")
