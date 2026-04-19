"""OpenAI adapter for AI services."""

from collections.abc import AsyncIterator
from typing import Any

from pptxflow.ai.providers import AIProvider, ProviderRegistry


class OpenAIProvider(AIProvider):
    """OpenAI API adapter for text generation."""

    def __init__(
        self,
        api_key: str | None = None,
        api_base_url: str | None = None,
        model: str = "gpt-4o",
        **kwargs: Any,
    ) -> None:
        """Initialize OpenAI provider."""
        super().__init__(
            api_key=api_key,
            api_base_url=api_base_url,
            model=model,
            **kwargs,
        )

    def _create_client(self) -> Any:
        """Create OpenAI client."""
        try:
            from openai import AsyncOpenAI
        except ImportError as e:
            raise ImportError(
                "openai package is required. Install with: pip install openai"
            ) from e

        return AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.api_base_url,
        )

    async def generate(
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
        model = self.model or "gpt-4o"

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
            raise RuntimeError(f"OpenAI generation failed: {e}") from e

    async def stream(
        self,
        prompt: str,
        system_prompt: str | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """
        Stream text generation using GPT models.

        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt
            **kwargs: Additional parameters

        Yields:
            Chunks of generated text
        """
        client = self._get_client()
        model = self.model or "gpt-4o"

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        try:
            stream = await client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=kwargs.get("temperature", 0.7),
                max_tokens=kwargs.get("max_tokens", 2000),
                stream=True,
            )

            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            raise RuntimeError(f"OpenAI streaming failed: {e}") from e

    async def _cleanup_client(self) -> None:
        """Close the OpenAI client."""
        if self._client is not None:
            await self._client.close()


# Register the provider
ProviderRegistry.register("openai", OpenAIProvider)
