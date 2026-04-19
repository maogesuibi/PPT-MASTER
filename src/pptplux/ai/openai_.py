"""OpenAI adapter for AI services."""

from typing import Any

from pptplux.ai.base import AIServiceBase, ImageGenerationResult
from pptplux.core.models import AIProviderConfig, AIProviderType


class OpenAIService(AIServiceBase):
    """OpenAI API adapter for image and text generation."""

    def __init__(self, config: AIProviderConfig) -> None:
        """Initialize OpenAI service."""
        if config.provider not in (AIProviderType.OPENAI, AIProviderType.CUSTOM):
            raise ValueError(f"OpenAIService requires OpenAI or Custom provider, got {config.provider}")
        super().__init__(config)

    def _create_client(self) -> Any:
        """Create OpenAI client."""
        try:
            from openai import AsyncOpenAI
        except ImportError as e:
            raise ImportError(
                "openai package is required. Install with: pip install openai"
            ) from e

        return AsyncOpenAI(
            api_key=self.config.api_key,
            base_url=self.config.api_base_url,
        )

    async def generate_image(
        self,
        prompt: str,
        size: tuple[int, int] = (1024, 1024),
        **kwargs: Any,
    ) -> ImageGenerationResult:
        """
        Generate an image using DALL-E.

        Args:
            prompt: Image description
            size: Image size (width, height)
            **kwargs: Additional parameters (quality, style, etc.)

        Returns:
            ImageGenerationResult
        """
        client = self._get_client()

        # Map size to OpenAI format
        size_str = f"{size[0]}x{size[1]}"

        # Get model from config or use default
        model = self.config.model or "dall-e-3"

        try:
            # Build request parameters
            params = {
                "model": model,
                "prompt": prompt,
                "size": size_str,
                "quality": kwargs.get("quality", "standard"),
                "n": 1,
            }

            # DALL-E 3 specific options
            if model == "dall-e-3":
                params["style"] = kwargs.get("style", "vivid")

            response = await client.images.generate(**params)

            if response.data:
                image_url = response.data[0].url
                return ImageGenerationResult(
                    success=True,
                    image_url=image_url,
                    metadata={
                        "model": model,
                        "size": size_str,
                        "revised_prompt": getattr(response.data[0], "revised_prompt", None),
                    },
                )

            return ImageGenerationResult(
                success=False,
                error="No image data in response",
            )

        except Exception as e:
            return ImageGenerationResult(
                success=False,
                error=str(e),
            )

    async def generate_text(
        self,
        prompt: str,
        system_prompt: str | None = None,
        **kwargs: Any,
    ) -> str:
        """
        Generate text using GPT models.

        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt
            **kwargs: Additional parameters (temperature, max_tokens, etc.)

        Returns:
            Generated text
        """
        client = self._get_client()

        model = self.config.model or "gpt-4o-mini"

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        try:
            response = await client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=kwargs.get("temperature", 0.7),
                max_tokens=kwargs.get("max_tokens", 2000),
            )

            return response.choices[0].message.content or ""

        except Exception as e:
            raise RuntimeError(f"Text generation failed: {e}") from e

    async def _cleanup_client(self) -> None:
        """Close the OpenAI client."""
        if self._client is not None:
            await self._client.close()
