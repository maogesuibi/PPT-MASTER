"""Stability AI adapter for image generation."""

from typing import Any

from pptplux.ai.base import AIServiceBase, ImageGenerationResult
from pptplux.core.models import AIProviderConfig, AIProviderType


class StabilityService(AIServiceBase):
    """Stability AI (Stable Diffusion) adapter for image generation."""

    # Stability AI API endpoints
    DEFAULT_API_BASE = "https://api.stability.ai"

    # Available models
    MODELS = {
        "stable-diffusion-xl-1024-v1-0": "Stable Diffusion XL",
        "stable-diffusion-v1-6": "Stable Diffusion 1.6",
        "stable-image-core": "Stable Image Core",
        "stable-image-ultra": "Stable Image Ultra",
    }

    def __init__(self, config: AIProviderConfig) -> None:
        """Initialize Stability AI service."""
        if config.provider != AIProviderType.STABILITY:
            raise ValueError(f"StabilityService requires Stability provider, got {config.provider}")
        super().__init__(config)

        # Set default API base if not provided
        if not self.config.api_base_url:
            self.config.api_base_url = self.DEFAULT_API_BASE

    def _create_client(self) -> Any:
        """Create HTTP client for Stability API."""
        import httpx

        return httpx.AsyncClient(
            base_url=self.config.api_base_url,
            headers={
                "Authorization": f"Bearer {self.config.api_key}",
                "Accept": "application/json",
            },
            timeout=60.0,
        )

    async def generate_image(
        self,
        prompt: str,
        size: tuple[int, int] = (1024, 1024),
        **kwargs: Any,
    ) -> ImageGenerationResult:
        """
        Generate an image using Stable Diffusion.

        Args:
            prompt: Image description
            size: Image size (width, height)
            **kwargs: Additional parameters (negative_prompt, steps, etc.)

        Returns:
            ImageGenerationResult
        """
        client = self._get_client()

        # Get model
        model = self.config.model or "stable-diffusion-xl-1024-v1-0"

        # Validate size for SDXL
        valid_sizes = [
            (1024, 1024), (1152, 896), (1216, 832), (1344, 768),
            (1536, 640), (640, 1536), (768, 1344), (832, 1216), (896, 1152),
        ]

        if size not in valid_sizes:
            # Default to 1024x1024 for SDXL
            size = (1024, 1024)

        try:
            # Build request body
            payload = {
                "text_prompts": [
                    {"text": prompt, "weight": 1.0},
                ],
                "cfg_scale": kwargs.get("cfg_scale", 7),
                "samples": 1,
                "steps": kwargs.get("steps", 30),
                "width": size[0],
                "height": size[1],
            }

            # Add negative prompt if provided
            if kwargs.get("negative_prompt"):
                payload["text_prompts"].append({
                    "text": kwargs["negative_prompt"],
                    "weight": -1.0,
                })

            # Add style preset if provided
            if kwargs.get("style_preset"):
                payload["style_preset"] = kwargs["style_preset"]

            response = await client.post(
                f"/v1/generation/{model}/text-to-image",
                json=payload,
            )

            if response.status_code != 200:
                return ImageGenerationResult(
                    success=False,
                    error=f"API error: {response.status_code} - {response.text}",
                )

            data = response.json()

            if data.get("artifacts"):
                artifact = data["artifacts"][0]
                image_data = base64.b64decode(artifact["base64"])

                return ImageGenerationResult(
                    success=True,
                    image_data=image_data,
                    metadata={
                        "model": model,
                        "size": size,
                        "seed": artifact.get("seed"),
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
        Stability AI doesn't support text generation.

        Raises:
            NotImplementedError: Always
        """
        raise NotImplementedError(
            "Stability AI does not support text generation. "
            "Use OpenAI or another text-capable provider."
        )

    async def _cleanup_client(self) -> None:
        """Close the HTTP client."""
        if self._client is not None:
            await self._client.aclose()


# Need base64 for image decoding
import base64  # noqa: E402
