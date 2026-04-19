"""Tests for Word document parser."""

import pytest
from pathlib import Path
from tempfile import TemporaryDirectory

from pptplux.core.parser import WordParser
from pptplux.core.models import DocumentStructure


class TestWordParser:
    """Tests for WordParser."""

    def test_parse_nonexistent_file(self):
        """Test parsing a file that doesn't exist."""
        parser = WordParser()
        with pytest.raises(FileNotFoundError):
            parser.parse(Path("/nonexistent/file.docx"))

    def test_parse_invalid_extension(self):
        """Test parsing a file with wrong extension."""
        parser = WordParser()
        with TemporaryDirectory() as tmpdir:
            txt_path = Path(tmpdir) / "test.txt"
            txt_path.write_text("test content")

            with pytest.raises(ValueError, match="Expected .docx"):
                parser.parse(txt_path)

    @pytest.fixture
    def sample_docx(self):
        """Create a sample docx file for testing."""
        pytest.importorskip("docx")
        from docx import Document

        with TemporaryDirectory() as tmpdir:
            doc_path = Path(tmpdir) / "test.docx"
            doc = Document()

            # Add title
            doc.core_properties.title = "Test Document"

            # Add heading and paragraph
            doc.add_heading("Introduction", level=1)
            doc.add_paragraph("This is the introduction content.")
            doc.add_paragraph("Another paragraph here.")

            doc.add_heading("Details", level=2)
            doc.add_paragraph("Some details about the topic.")

            doc.save(str(doc_path))
            yield doc_path

    def test_parse_basic_document(self, sample_docx):
        """Test parsing a basic document."""
        parser = WordParser()
        result = parser.parse(sample_docx)

        assert isinstance(result, DocumentStructure)
        assert result.title == "Test Document"
        assert len(result.sections) == 2
        assert result.sections[0].title == "Introduction"
        assert result.sections[1].title == "Details"

    def test_parse_generates_slides(self, sample_docx):
        """Test that parsing generates slides."""
        parser = WordParser()
        result = parser.parse(sample_docx)

        assert len(result.all_slides) == 2
        assert result.all_slides[0].title == "Introduction"