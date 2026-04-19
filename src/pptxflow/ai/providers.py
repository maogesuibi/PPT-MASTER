"""AI provider abstraction for PPTXFlow."""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from typing import Any


class AIProvider(ABC):
    """Base class for AI service providers."""

    def __init__(
        self,
        api_key: str | None = None,
        api_base_url: str | None = None,
        model: str | None = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the service with configuration."""
        self.api_key = api_key
        self.api_base_url = api_base_url
        self.model = model
        self.extra_params = kwargs
        self._client: Any = None

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        **kwargs: Any,
    ) -> str:
        """
        Generate text from a prompt.

        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt
            **kwargs: Provider-specific parameters

        Returns:
            Generated text
        """
        pass

    @abstractmethod
    async def stream(
        self,
        prompt: str,
        system_prompt: str | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """
        Stream text generation from a prompt.

        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt
            **kwargs: Provider-specific parameters

        Yields:
            Chunks of generated text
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


class ProviderRegistry:
    """Registry for AI providers."""

    _providers: dict[str, type[AIProvider]] = {}

    @classmethod
    def register(cls, name: str, provider: type[AIProvider]) -> None:
        """Register a provider class."""
        cls._providers[name.lower()] = provider

    @classmethod
    def get(cls, name: str) -> type[AIProvider] | None:
        """Get a provider class by name."""
        return cls._providers.get(name.lower())

    @classmethod
    def create(cls, name: str, **kwargs: Any) -> AIProvider:
        """Create a provider instance by name."""
        provider_class = cls.get(name)
        if provider_class is None:
            raise ValueError(f"Unknown provider: {name}. Available: {list(cls._providers.keys())}")
        return provider_class(**kwargs)

    @classmethod
    def list_providers(cls) -> list[str]:
        """List all registered provider names."""
        return list(cls._providers.keys())
