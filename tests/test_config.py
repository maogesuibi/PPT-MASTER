"""Tests for configuration management."""

import pytest
from pathlib import Path
from tempfile import TemporaryDirectory

from pptplux.config.settings import (
    Settings,
    load_config,
    find_config_file,
    create_conversion_config,
)
from pptplux.core.models import AIProviderType


class TestSettings:
    """Tests for Settings model."""

    def test_default_settings(self):
        """Test default settings values."""
        settings = Settings()
        assert settings.ai_image_provider == AIProviderType.OPENAI
        assert settings.generate_title_slide is True

    def test_settings_from_env(self, monkeypatch):
        """Test settings from environment variables."""
        monkeypatch.setenv("PPTPLUX_AI_IMAGE_MODEL", "dall-e-2")
        monkeypatch.setenv("PPTPLUX_GENERATE_TITLE_SLIDE", "false")

        settings = Settings()
        assert settings.ai_image_model == "dall-e-2"


class TestLoadConfig:
    """Tests for load_config function."""

    def test_load_config_no_file(self):
        """Test loading config when no file exists."""
        settings = load_config(config_path=None)
        assert isinstance(settings, Settings)

    def test_load_config_from_file(self):
        """Test loading config from YAML file."""
        pytest.importorskip("yaml")

        with TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "pptplux.yaml"
            config_path.write_text("""
ai_image_model: dall-e-2
generate_title_slide: false
""")

            settings = load_config(config_path)
            assert settings.ai_image_model == "dall-e-2"
            assert settings.generate_title_slide is False


class TestCreateConversionConfig:
    """Tests for create_conversion_config function."""

    def test_create_from_settings(self):
        """Test creating conversion config from settings."""
        with TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "test.docx"
            input_path.touch()

            settings = Settings()
            config = create_conversion_config(
                input_path=input_path,
                settings=settings,
            )

            assert config.input_path == input_path
            assert config.generate_title_slide is True

    def test_create_with_overrides(self):
        """Test creating config with overrides."""
        with TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "test.docx"
            input_path.touch()
            output_path = Path(tmpdir) / "output.pptx"

            config = create_conversion_config(
                input_path=input_path,
                output_path=output_path,
            )

            assert config.output_path == output_path