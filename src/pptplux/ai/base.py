"""Base classes for AI services."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from pptplux.core.models import AIProviderConfig


@dataclass
class ImageGenerationResult:
    """Result of an image generation request."""

    success: bool
    image_url: str | None = None
    image_data: bytes | None = None
    local_path: str | None = None
    error: str | None = None
    metadata: dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class AIServiceBase(ABC):
    """Base class for AI service providers."""

    def __init__(self, config: AIProviderConfig) -> None:
        """Initialize the service with configuration."""
        self.config = config
        self._client = None

    @abstractmethod
    async def generate_image(
        self,
        prompt: str,
        size: tuple[int, int] = (1024, 1024),
        **kwargs: Any,
    ) -> ImageGenerationResult:
        """
        Generate an image from a prompt.

        Args:
            prompt: The image generation prompt
            size: Desired image size (width, height)
            **kwargs: Provider-specific parameters

        Returns:
            ImageGenerationResult with the generated image
        """
        pass

    @abstractmethod
    async def generate_text(
        self,
        prompt: str,
        system_prompt: str | None = None,
        **kwargs: Any,
    ) -> str:
        """
        Generate text from a prompt.

        Args:
            prompt: The text generation prompt
            system_prompt: Optional system prompt
            **kwargs: Provider-specific parameters

        Returns:
            Generated text
        """
        pass

    def _get_client(self) -> Any:
        """Get or create the API client."""
        if self._client is None:
            self._client = self._create_client()
        return self._client

    @abstractmethod
    def _create_client(self) -> Any:
        """Create the API client for this provider."""
        pass

    async def close(self) -> None:
        """Close the client connection."""
        if self._client is not None:
            await self._cleanup_client()
            self._client = None

    async def _cleanup_client(self) -> None:
        """Clean up client resources. Override if needed."""
        pass  # noqa: B027
