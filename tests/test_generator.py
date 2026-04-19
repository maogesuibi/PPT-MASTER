"""Tests for PPT generator."""

import pytest
from pathlib import Path
from tempfile import TemporaryDirectory

from pptplux.core.generator import PPTGenerator
from pptplux.core.models import (
    ConversionConfig,
    DocumentStructure,
    DocumentSection,
    SlideContent,
)


class TestPPTGenerator:
    """Tests for PPTGenerator."""

    @pytest.fixture
    def sample_document(self):
        """Create a sample document structure."""
        return DocumentStructure(
            title="Test Presentation",
            author="Test Author",
            sections=[
                DocumentSection(
                    title="Introduction",
                    level=1,
                    content="Welcome to the presentation.",
                ),
                DocumentSection(
                    title="Details",
                    level=2,
                    content="Key point 1\nKey point 2",
                ),
            ],
            all_slides=[
                SlideContent(title="Introduction", text="Welcome to the presentation."),
                SlideContent(title="Details", text="Key point 1"),
            ],
        )

    def test_generate_basic_presentation(self, sample_document):
        """Test generating a basic presentation."""
        pytest.importorskip("pptx")

        with TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "test.docx"
            input_path.touch()

            config = ConversionConfig(
                input_path=input_path,
                generate_title_slide=True,
            )
            generator = PPTGenerator(config)
            output_path = generator.generate(sample_document)

            assert output_path.exists()
            assert output_path.suffix == ".pptx"

    def test_generate_custom_output_path(self, sample_document):
        """Test generating with custom output path."""
        pytest.importorskip("pptx")

        with TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "test.docx"
            input_path.touch()
            output_path = Path(tmpdir) / "custom_output.pptx"

            config = ConversionConfig(
                input_path=input_path,
                output_path=output_path,
            )
            generator = PPTGenerator(config)
            result_path = generator.generate(sample_document)

            assert result_path == output_path

    def test_generate_without_title_slide(self, sample_document):
        """Test generating without title slide."""
        pytest.importorskip("pptx")

        with TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "test.docx"
            input_path.touch()

            config = ConversionConfig(
                input_path=input_path,
                generate_title_slide=False,
            )
            generator = PPTGenerator(config)
            output_path = generator.generate(sample_document)

            assert output_path.exists()