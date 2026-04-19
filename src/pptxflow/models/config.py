"""Configuration models for PPTXFlow."""

from typing import Any

from pydantic import BaseModel, Field, field_validator


class ProviderConfig(BaseModel):
    """Configuration for an AI provider."""

    api_key: str | None = Field(default=None, description="API key (can use env var)")
    api_base_url: str | None = Field(default=None, description="Custom API base URL")
    model: str = Field(..., description="Model to use")
    extra_params: dict[str, Any] = Field(
        default_factory=dict, description="Provider-specific parameters"
    )

    model_config = {"extra": "allow"}


class ReviewerConfig(BaseModel):
    """Configuration for an AI reviewer."""

    model: str = Field(..., description="Model to use for review")
    name: str = Field(..., description="Display name for the reviewer")
    focus: list[str] = Field(
        default_factory=lambda: ["结构", "内容", "表达"],
        description="Review focus areas",
    )
    system_prompt: str | None = Field(
        default=None, description="Custom system prompt for reviewer"
    )

    model_config = {"extra": "allow"}


class ReviewSettings(BaseModel):
    """Settings for AI review."""

    enabled: bool = Field(default=True, description="Enable AI review")
    chatgptbox_url: str = Field(
        default="http://127.0.0.1:18080",
        description="ChatGPTBox API server URL",
    )
    reviewers: list[ReviewerConfig] = Field(
        default_factory=lambda: [
            ReviewerConfig(
                model="gpt-4o",
                name="审核官 A (创意)",
                focus=["结构", "表达", "创意"],
            ),
            ReviewerConfig(
                model="claude-sonnet-4-20250514",
                name="审核官 B (逻辑)",
                focus=["逻辑", "数据", "准确性"],
            ),
        ],
        description="List of AI reviewers",
    )
    timeout: int = Field(default=60, description="Review timeout in seconds")


class WorkspaceSettings(BaseModel):
    """Settings for workspace structure."""

    docx_dir: str = Field(default="docx", description="Directory for Word documents")
    picture_dir: str = Field(default="picture", description="Directory for images")
    output_dir: str = Field(default="output", description="Directory for output PPTs")

    model_config = {"extra": "allow"}


class Settings(BaseModel):
    """Global settings for PPTXFlow.

    Settings can be configured via:
    1. Configuration file (~/.pptxflow/config.yaml)
    2. Environment variables (PPTXFLOW_*)
    3. Command-line arguments

    Priority: CLI > Env vars > Config file > Defaults
    """

    # AI Provider Settings
    providers: dict[str, ProviderConfig] = Field(
        default_factory=dict,
        description="AI provider configurations",
    )
    default_provider: str = Field(
        default="openai",
        description="Default AI provider name",
    )

    # Review Settings
    review: ReviewSettings = Field(
        default_factory=ReviewSettings,
        description="AI review settings",
    )

    # Workspace Settings
    workspace: WorkspaceSettings = Field(
        default_factory=WorkspaceSettings,
        description="Workspace structure settings",
    )

    # Processing Settings
    auto_confirm: bool = Field(
        default=False,
        description="Skip confirmation prompts (for automation)",
    )
    verbose: bool = Field(
        default=False,
        description="Enable verbose output",
    )

    model_config = {"extra": "ignore"}

    @field_validator("providers", mode="before")
    @classmethod
    def convert_providers(cls, v: Any) -> dict[str, ProviderConfig]:
        """Convert provider dicts to ProviderConfig objects."""
        if isinstance(v, dict):
            return {
                name: ProviderConfig(**config) if isinstance(config, dict) else config
                for name, config in v.items()
            }
        return v

    def get_provider_config(self, name: str | None = None) -> ProviderConfig | None:
        """Get configuration for a specific provider."""
        provider_name = name or self.default_provider
        return self.providers.get(provider_name)
