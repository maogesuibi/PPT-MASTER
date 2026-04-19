"""Configuration management for PPTXFlow."""

from pathlib import Path
from typing import Any

import yaml

from pptxflow.models.config import (
    ProviderConfig,
    ReviewerConfig,
    ReviewSettings,
    Settings,
    WorkspaceSettings,
)

__all__ = [
    "Settings",
    "ProviderConfig",
    "ReviewerConfig",
    "ReviewSettings",
    "WorkspaceSettings",
    "load_settings",
    "find_config_file",
    "save_settings",
    "create_default_config",
]


def find_config_file() -> Path | None:
    """Find configuration file in standard locations.

    Search order:
    1. ./pptxflow.yaml (current directory)
    2. ./pptxflow.yml
    3. ~/.config/pptxflow/config.yaml (user config)
    4. ~/.pptxflow/config.yaml (alternative user config)

    Returns:
        Path to first found config file, or None if not found.
    """
    search_paths = [
        Path.cwd() / "pptxflow.yaml",
        Path.cwd() / "pptxflow.yml",
        Path.home() / ".config" / "pptxflow" / "config.yaml",
        Path.home() / ".pptxflow" / "config.yaml",
    ]

    for path in search_paths:
        if path.exists():
            return path

    return None


def _expand_env_vars(value: Any) -> Any:
    """Expand environment variables in configuration values."""
    import os
    import re

    if isinstance(value, str):
        # Match ${VAR_NAME} pattern
        pattern = r"\$\{([^}]+)\}"

        def replace(match: re.Match[str]) -> str:
            var_name = match.group(1)
            return os.environ.get(var_name, match.group(0))

        return re.sub(pattern, replace, value)

    if isinstance(value, dict):
        return {k: _expand_env_vars(v) for k, v in value.items()}

    if isinstance(value, list):
        return [_expand_env_vars(item) for item in value]

    return value


def load_settings(config_path: Path | None = None) -> Settings:
    """Load configuration from file and merge with environment variables.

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

    # Expand environment variables
    config_data = _expand_env_vars(config_data)

    # Convert providers dict to proper format
    if "providers" in config_data:
        providers = {}
        for name, provider_config in config_data["providers"].items():
            if isinstance(provider_config, dict):
                providers[name] = ProviderConfig(**provider_config)
        config_data["providers"] = providers

    # Convert review settings
    if "review" in config_data:
        review_data = config_data["review"]
        if isinstance(review_data, dict):
            if "reviewers" in review_data:
                review_data["reviewers"] = [
                    ReviewerConfig(**r) if isinstance(r, dict) else r
                    for r in review_data["reviewers"]
                ]
            config_data["review"] = ReviewSettings(**review_data)

    # Convert workspace settings
    if "workspace" in config_data:
        workspace_data = config_data["workspace"]
        if isinstance(workspace_data, dict):
            config_data["workspace"] = WorkspaceSettings(**workspace_data)

    return Settings(**config_data)


def save_settings(settings: Settings, output_path: Path) -> None:
    """Save current settings to a YAML file.

    Args:
        settings: Settings object to save
        output_path: Path to output YAML file
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Convert to dict and save
    config_dict = settings.model_dump(mode="json", exclude_none=True)

    with open(output_path, "w", encoding="utf-8") as f:
        yaml.dump(config_dict, f, default_flow_style=False, sort_keys=True)


def create_default_config(output_path: Path) -> None:
    """Create a default configuration file.

    Args:
        output_path: Path to output YAML file
    """
    default_config = """# PPTXFlow Configuration File
# Copy this to ~/.pptxflow/config.yaml and customize

# AI Provider Settings
providers:
  openai:
    api_key: ${OPENAI_API_KEY}  # Set via environment variable
    model: gpt-4o
  claude:
    api_key: ${ANTHROPIC_API_KEY}
    model: claude-sonnet-4-20250514
  ollama:
    api_base_url: http://localhost:11434
    model: llama3

# Default provider to use
default_provider: openai

# AI Review Settings
review:
  enabled: true
  chatgptbox_url: http://127.0.0.1:18080
  reviewers:
    - model: gpt-4o
      name: "审核官 A (创意)"
      focus:
        - 结构
        - 表达
        - 创意
    - model: claude-sonnet-4-20250514
      name: "审核官 B (逻辑)"
      focus:
        - 逻辑
        - 数据
        - 准确性
  timeout: 60

# Workspace Settings
workspace:
  docx_dir: docx
  picture_dir: picture
  output_dir: output

# Processing Settings
auto_confirm: false
verbose: false
"""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(default_config, encoding="utf-8")
