"""Unit tests for PPT PLUX."""

import pytest
from pathlib import Path
from tempfile import TemporaryDirectory

from pptplux.core.models import (
    SlideContent,
    SlideLayoutType,
    ContentType,
    BulletItem,
    DocumentStructure,
    DocumentSection,
    ConversionConfig,
    ConversionResult,
    AIProviderConfig,
    AIProviderType,
    AIContentFeatures,
)


class TestSlideContent:
    """Tests for SlideContent model."""

    def test_slide_content_creation(self):
        """Test creating a basic slide content."""
        slide = SlideContent(
            title="Test Slide",
            text="This is test content",
        )
        assert slide.title == "Test Slide"
        assert slide.text == "This is test content"
        assert slide.layout == SlideLayoutType.TITLE_AND_CONTENT
        assert slide.content_type == ContentType.TEXT

    def test_slide_content_with_bullets(self):
        """Test creating a slide with bullet points."""
        bullets = [
            BulletItem(text="First point"),
            BulletItem(text="Second point", level=1),
        ]
        slide = SlideContent(
            title="Bullet Slide",
            content_type=ContentType.BULLET_LIST,
            bullets=bullets,
        )
        assert len(slide.bullets) == 2
        assert slide.bullets[0].text == "First point"
        assert slide.bullets[1].level == 1

    def test_slide_content_validation(self):
        """Test that text is required when content_type is TEXT."""
        with pytest.raises(ValueError):
            SlideContent(
                title="Invalid Slide",
                content_type=ContentType.TEXT,
                text=None,
            )


class TestDocumentStructure:
    """Tests for DocumentStructure model."""

    def test_document_structure_creation(self):
        """Test creating a document structure."""
        doc = DocumentStructure(
            title="Test Document",
            author="Test Author",
            sections=[
                DocumentSection(title="Section 1", level=1, content="Content"),
            ],
        )
        assert doc.title == "Test Document"
        assert doc.author == "Test Author"
        assert len(doc.sections) == 1

    def test_document_structure_with_slides(self):
        """Test document structure with slides."""
        doc = DocumentStructure(
            title="Test",
            all_slides=[
                SlideContent(title="Slide 1"),
                SlideContent(title="Slide 2"),
            ],
        )
        assert len(doc.all_slides) == 2


class TestConversionConfig:
    """Tests for ConversionConfig model."""

    def test_conversion_config_creation(self):
        """Test creating a conversion config."""
        with TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "test.docx"
            input_path.touch()

            config = ConversionConfig(input_path=input_path)
            assert config.input_path == input_path
            assert config.generate_title_slide is True

    def test_conversion_config_with_ai(self):
        """Test conversion config with AI settings."""
        with TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "test.docx"
            input_path.touch()

            ai_config = AIProviderConfig(
                provider=AIProviderType.OPENAI,
                api_key="test-key",
            )
            config = ConversionConfig(
                input_path=input_path,
                ai_content_provider=ai_config,
            )
            assert config.ai_content_provider is not None
            assert config.ai_content_provider.api_key == "test-key"


class TestConversionResult:
    """Tests for ConversionResult model."""

    def test_success_result(self):
        """Test a successful conversion result."""
        result = ConversionResult(
            success=True,
            output_path=Path("/output/test.pptx"),
            slides_count=5,
            processing_time=1.5,
        )
        assert result.success is True
        assert result.slides_count == 5
        assert len(result.errors) == 0

    def test_failure_result(self):
        """Test a failed conversion result."""
        result = ConversionResult(
            success=False,
            errors=["File not found", "Invalid format"],
        )
        assert result.success is False
        assert len(result.errors) == 2


class TestAIContentFeatures:
    """Tests for AIContentFeatures model."""

    def test_default_features(self):
        """Test default feature settings."""
        features = AIContentFeatures()
        assert features.structure_transform is True
        assert features.title_optimization is False
        assert features.image_suggestion is True

    def test_custom_features(self):
        """Test custom feature settings."""
        features = AIContentFeatures(
            title_optimization=True,
            speaker_notes=True,
        )
        assert features.title_optimization is True
        assert features.speaker_notes is True


class TestBulletItem:
    """Tests for BulletItem model."""

    def test_bullet_item_creation(self):
        """Test creating a bullet item."""
        item = BulletItem(text="Test bullet")
        assert item.text == "Test bullet"
        assert item.level == 0
        assert item.sub_items == []

    def test_nested_bullets(self):
        """Test nested bullet items."""
        item = BulletItem(
            text="Parent",
            level=0,
            sub_items=[
                BulletItem(text="Child 1", level=1),
                BulletItem(text="Child 2", level=1),
            ],
        )
        assert len(item.sub_items) == 2
        assert item.sub_items[0].level == 1