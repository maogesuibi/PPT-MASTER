"""Configuration management for PPT PLUX."""

from pathlib import Path
from typing import Any

import yaml
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from pptplux.core.models import (
    AIContentFeatures,
    AIProviderConfig,
    AIProviderType,
    ConversionConfig,
)


class Settings(BaseSettings):
    """
    Global settings for PPT PLUX.

    Settings can be configured via:
    1. Configuration file (config.yaml)
    2. Environment variables (PPTPLUX_*)
    3. Command-line arguments

    Priority: CLI > Env vars > Config file > Defaults
    """

    model_config = SettingsConfigDict(
        env_prefix="PPTPLUX_",
        env_nested_delimiter="__",
        extra="ignore",
    )

    # AI Provider Settings
    ai_image_provider: AIProviderType = Field(
        default=AIProviderType.OPENAI,
        description="Default AI provider for image generation",
    )
    ai_image_api_key: str | None = Field(
        default=None,
        description="API key for image generation (or set PPTPLUX_AI_IMAGE_API_KEY)",
    )
    ai_image_api_base: str | None = Field(
        default=None,
        description="Custom API base URL for image generation",
    )
    ai_image_model: str = Field(
        default="dall-e-3",
        description="Default model for image generation",
    )

    ai_content_provider: AIProviderType = Field(
        default=AIProviderType.OPENAI,
        description="Default AI provider for content processing",
    )
    ai_content_api_key: str | None = Field(
        default=None,
        description="API key for content processing (or set PPTPLUX_AI_CONTENT_API_KEY)",
    )
    ai_content_api_base: str | None = Field(
        default=None,
        description="Custom API base URL for content processing",
    )
    ai_content_model: str = Field(
        default="gpt-4o-mini",
        description="Default model for content processing",
    )

    # AI Feature Settings
    ai_features: AIContentFeatures = Field(
        default_factory=AIContentFeatures,
        description="AI content processing feature toggles",
    )

    # Default Paths
    default_template: Path | None = Field(
        default=None,
        description="Default PPT template path",
    )
    output_directory: Path | None = Field(
        default=None,
        description="Default output directory for generated PPTs",
    )

    # Processing Settings
    generate_title_slide: bool = Field(
        default=True,
        description="Generate a title slide from document title",
    )
    max_slides: int | None = Field(
        default=None,
        description="Maximum number of slides to generate",
    )
    image_size: tuple[int, int] = Field(
        default=(800, 600),
        description="Default image size (width, height)",
    )
    continue_on_error: bool = Field(
        default=True,
        description="Continue processing if one slide fails",
    )

    @field_validator("output_directory", "default_template")
    @classmethod
    def validate_path_exists(cls, v: Path | None) -> Path | None:
        """Warn but don't fail if path doesn't exist."""
        if v is not None and not v.exists():
            # Just return it, validation happens at runtime
            pass
        return v


def load_config(config_path: Path | None = None) -> Settings:
    """
    Load configuration from file and merge with environment variables.

    Args:
        config_path: Path to config file. If None, searches default locations.

    Returns:
        Settings object with merged configuration.
    """
    config_data: dict[str, Any] = {}

    # Find config file
    if config_path is None:
        config_path = find_config_file()

    # Load from YAML if exists
    if config_path and config_path.exists():
        with open(config_path, encoding="utf-8") as f:
            config_data = yaml.safe_load(f) or {}

    # Create settings (env vars are loaded automatically via pydantic-settings)
    return Settings(**config_data)


def find_config_file() -> Path | None:
    """
    Find configuration file in standard locations.

    Search order:
    1. ./pptplux.yaml (current directory)
    2. ./pptplux.yml
    3. ./config/pptplux.yaml
    4. ~/.config/pptplux/config.yaml (user config)
    5. /etc/pptplux/config.yaml (system config)

    Returns:
        Path to first found config file, or None if not found.
    """
    search_paths = [
        Path.cwd() / "pptplux.yaml",
        Path.cwd() / "pptplux.yml",
        Path.cwd() / "config" / "pptplux.yaml",
        Path.home() / ".config" / "pptplux" / "config.yaml",
        Path("/etc/pptplux/config.yaml"),
    ]

    for path in search_paths:
        if path.exists():
            return path

    return None


def save_config(settings: Settings, output_path: Path) -> None:
    """
    Save current settings to a YAML file.

    Args:
        settings: Settings object to save
        output_path: Path to output YAML file
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Convert to dict and save
    config_dict = settings.model_dump(mode="json", exclude_none=True)

    with open(output_path, "w", encoding="utf-8") as f:
        yaml.dump(config_dict, f, default_flow_style=False, sort_keys=True)


def create_conversion_config(
    input_path: Path,
    output_path: Path | None = None,
    template_path: Path | None = None,
    settings: Settings | None = None,
    **overrides: Any,
) -> ConversionConfig:
    """
    Create a ConversionConfig from settings and CLI arguments.

    This is a convenience function that merges global settings with
    per-conversion arguments.

    Args:
        input_path: Input Word document path
        output_path: Output PPT path (optional)
        template_path: Custom template path (optional)
        settings: Global settings (loaded if None)
        **overrides: Additional ConversionConfig field overrides

    Returns:
        Fully configured ConversionConfig ready for use.
    """
    if settings is None:
        settings = load_config()

    # Build AI provider configs from settings
    ai_image_provider = None
    if settings.ai_image_api_key:
        ai_image_provider = AIProviderConfig(
            provider=settings.ai_image_provider,
            api_key=settings.ai_image_api_key,
            api_base_url=settings.ai_image_api_base,
            model=settings.ai_image_model,
        )

    ai_content_provider = None
    if settings.ai_content_api_key:
        ai_content_provider = AIProviderConfig(
            provider=settings.ai_content_provider,
            api_key=settings.ai_content_api_key,
            api_base_url=settings.ai_content_api_base,
            model=settings.ai_content_model,
        )

    # Determine output path
    if output_path is None and settings.output_directory:
        output_path = settings.output_directory / input_path.with_suffix(".pptx").name

    return ConversionConfig(
        input_path=input_path,
        output_path=output_path,
        template_path=template_path or settings.default_template,
        ai_image_provider=ai_image_provider,
        ai_content_provider=ai_content_provider,
        ai_features=settings.ai_features,
        generate_title_slide=settings.generate_title_slide,
        max_slides=settings.max_slides,
        image_size=settings.image_size,
        continue_on_error=settings.continue_on_error,
        **overrides,
    )


# Example config file content
EXAMPLE_CONFIG = """# PPT PLUX Configuration File
# Copy this to pptplux.yaml and customize

# AI Image Generation Settings
ai_image_provider: openai  # openai, stability, or custom
ai_image_api_key: null    # Set via PPTPLUX_AI_IMAGE_API_KEY env var
ai_image_api_base: null   # Custom API endpoint (for proxies)
ai_image_model: dall-e-3  # Model to use

# AI Content Processing Settings
ai_content_provider: openai
ai_content_api_key: null    # Set via PPTPLUX_AI_CONTENT_API_KEY env var
ai_content_api_base: null
ai_content_model: gpt-4o-mini

# AI Feature Toggles
ai_features:
  structure_transform: true   # Convert document structure to slides
  title_optimization: false   # Use AI to optimize slide titles
  summary_generation: false   # Generate summaries for long content
  text_simplification: false  # Convert long text to bullet points
  image_suggestion: true      # Suggest images based on content
  speaker_notes: false        # Generate speaker notes

# Default Paths
default_template: null        # Path to default PPT template
output_directory: null        # Default output directory

# Processing Settings
generate_title_slide: true    # Add title slide from document title
max_slides: null              # Maximum slides per document (null = unlimited)
image_size: [800, 600]        # Default image dimensions
continue_on_error: true       # Continue if individual slides fail
"""
