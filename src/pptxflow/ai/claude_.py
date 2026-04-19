"""Claude adapter for AI services."""

from collections.abc import AsyncIterator
from typing import Any

from pptxflow.ai.providers import AIProvider, ProviderRegistry


class ClaudeProvider(AIProvider):
    """Anthropic Claude API adapter for text generation."""

    def __init__(
        self,
        api_key: str | None = None,
        api_base_url: str | None = None,
        model: str = "claude-sonnet-4-20250514",
        **kwargs: Any,
    ) -> None:
        """Initialize Claude provider."""
        super().__init__(
            api_key=api_key,
            api_base_url=api_base_url,
            model=model,
            **kwargs,
        )

    def _create_client(self) -> Any:
        """Create Anthropic client."""
        try:
            from anthropic import AsyncAnthropic
        except ImportError as e:
            raise ImportError(
                "anthropic package is required. Install with: pip install anthropic"
            ) from e

        return AsyncAnthropic(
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
        Generate text using Claude models.

        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt
            **kwargs: Additional parameters (temperature, max_tokens, etc.)

        Returns:
            Generated text
        """
        client = self._get_client()
        model = self.model or "claude-sonnet-4-20250514"

        try:
            response = await client.messages.create(
                model=model,
                max_tokens=kwargs.get("max_tokens", 2000),
                temperature=kwargs.get("temperature", 0.7),
                system=system_prompt,
                messages=[{"role": "user", "content": prompt}],
            )

            return response.content[0].text

        except Exception as e:
            raise RuntimeError(f"Claude generation failed: {e}") from e

    async def stream(
        self,
        prompt: str,
        system_prompt: str | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """
        Stream text generation using Claude models.

        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt
            **kwargs: Additional parameters

        Yields:
            Chunks of generated text
        """
        client = self._get_client()
        model = self.model or "claude-sonnet-4-20250514"

        try:
            async with client.messages.stream(
                model=model,
                max_tokens=kwargs.get("max_tokens", 2000),
                temperature=kwargs.get("temperature", 0.7),
                system=system_prompt,
                messages=[{"role": "user", "content": prompt}],
            ) as stream:
                async for text in stream.text_stream:
                    yield text

        except Exception as e:
            raise RuntimeError(f"Claude streaming failed: {e}") from e


# Register the provider
ProviderRegistry.register("claude", ClaudeProvider)
ProviderRegistry.register("anthropic", ClaudeProvider)
