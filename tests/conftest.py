"""Test configuration for pytest."""

import pytest
from pathlib import Path


@pytest.fixture
def temp_dir(tmp_path):
    """Provide a temporary directory for tests."""
    return tmp_path


@pytest.fixture
def sample_docx_path(temp_dir):
    """Create a sample docx file for testing."""
    doc_path = temp_dir / "sample.docx"
    # Create a minimal docx (just a placeholder for tests that don't parse it)
    doc_path.touch()
    return doc_path