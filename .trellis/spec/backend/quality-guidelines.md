# Quality Guidelines

> Code quality standards for backend development.

---

## Overview

This project enforces code quality through:
- **Ruff** for linting and formatting
- **MyPy** for type checking (strict mode)
- **Pytest** for testing with coverage
- **Pydantic** for runtime validation

---

## Tool Configuration

Configuration is in `pyproject.toml`:

```toml
[tool.ruff]
target-version = "py310"
line-length = 100
select = ["E", "F", "I", "N", "W", "UP", "B", "C4", "SIM"]
ignore = ["E501", "B027"]

[tool.mypy]
python_version = "3.10"
strict = true
warn_return_any = true
warn_unused_ignores = true

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v --cov=src/pptplux --cov-report=term-missing"
```

---

## Commands

```bash
# Lint check
ruff check src/

# Format check
ruff format --check src/

# Type check
mypy src/

# Run tests
pytest

# Run tests with coverage
pytest --cov=src/pptplux --cov-report=html
```

---

## Forbidden Patterns

### ❌ Never Use

| Pattern | Reason |
|---------|--------|
| `# type: ignore` without justification | Hides real type errors |
| `Any` without necessity | Defeats type safety |
| Bare `except:` | Catches KeyboardInterrupt, SystemExit |
| `pass` in except blocks | Silently swallows errors |
| `from typing import *` | Pollutes namespace |
| Global mutable state | Causes unpredictable behavior |

### Type Safety

```python
# BAD - using Any
def process(data: Any) -> Any:
    return data.something  # No type checking

# GOOD - use specific types
def process(data: DocumentStructure) -> ConversionResult:
    return ConversionResult(success=True, ...)
```

### No Silent Failures

```python
# BAD
try:
    do_something()
except Exception:
    pass

# GOOD
try:
    do_something()
except SpecificError as e:
    logger.warning("Operation failed, using fallback: %s", e)
    return fallback_value()
```

---

## Required Patterns

### Pydantic Models for Data

All data structures should use Pydantic models:

```python
from pydantic import BaseModel, Field

class SlideContent(BaseModel):
    title: str = Field(..., min_length=1, description="Slide title")
    subtitle: str | None = Field(default=None, description="Optional subtitle")

    model_config = {"extra": "forbid"}  # Reject unknown fields
```

### Field Validation

Use Pydantic validators for business rules:

```python
from pydantic import field_validator
from typing import Any

class ConversionConfig(BaseModel):
    @field_validator("input_path")
    @classmethod
    def validate_input_exists(cls, v: Path) -> Path:
        if not v.exists():
            raise FileNotFoundError(f"Input file not found: {v}")
        return v
```

### Docstrings for Public APIs

All public functions and classes need docstrings:

```python
def generate_ppt(
    input_path: Path,
    output_path: Path | None = None,
    config: ConversionConfig | None = None,
) -> ConversionResult:
    """
    Convert a Word document to PowerPoint.

    Args:
        input_path: Path to the input Word document.
        output_path: Optional output path. Defaults to input_path with .pptx extension.
        config: Optional conversion configuration.

    Returns:
        ConversionResult with success status and output details.

    Raises:
        FileNotFoundError: If input file doesn't exist.
        ValueError: If input is not a .docx file.
    """
```

### Type Hints Everywhere

All functions must have complete type hints:

```python
# GOOD
async def generate_image(
    self,
    prompt: str,
    size: tuple[int, int] = (1024, 1024),
    **kwargs: Any,
) -> ImageGenerationResult:
    ...

# BAD - missing type hints
async def generate_image(self, prompt, size=(1024, 1024), **kwargs):
    ...
```

---

## Testing Requirements

### Test Organization

```
tests/
├── conftest.py          # Shared fixtures
├── test_models.py       # Model validation tests
├── test_parser.py       # Parser tests
├── test_generator.py    # Generator tests
└── test_config.py       # Configuration tests
```

### Test Class Pattern

Group related tests in classes:

```python
class TestSlideContent:
    """Tests for SlideContent model."""

    def test_slide_content_creation(self):
        """Test creating a basic slide content."""
        slide = SlideContent(title="Test Slide", text="Content")
        assert slide.title == "Test Slide"

    def test_slide_content_validation(self):
        """Test that text is required when content_type is TEXT."""
        with pytest.raises(ValueError):
            SlideContent(title="Invalid", content_type=ContentType.TEXT, text=None)
```

### Test Naming

- Test files: `test_<module>.py`
- Test classes: `Test<Feature>`
- Test methods: `test_<scenario>`

### Fixtures

Use pytest fixtures for setup:

```python
# conftest.py
@pytest.fixture
def temp_dir(tmp_path):
    """Provide a temporary directory for tests."""
    return tmp_path

@pytest.fixture
def sample_docx_path(temp_dir):
    """Create a sample docx file for testing."""
    doc_path = temp_dir / "sample.docx"
    doc_path.touch()
    return doc_path
```

### Skip for Optional Dependencies

```python
def test_with_docx():
    pytest.importorskip("docx")  # Skip test if docx not installed
    from docx import Document
    # ... test code
```

---

## Code Review Checklist

Before submitting code, verify:

### Functionality
- [ ] Code does what it's supposed to do
- [ ] Edge cases are handled
- [ ] Error messages are clear and helpful

### Type Safety
- [ ] All functions have type hints
- [ ] `mypy src/` passes with no errors
- [ ] No `# type: ignore` without justification

### Code Quality
- [ ] `ruff check src/` passes
- [ ] No code duplication (DRY)
- [ ] Functions are not too long (<50 lines)
- [ ] Complex logic has comments

### Testing
- [ ] New code has tests
- [ ] All tests pass: `pytest`
- [ ] Coverage maintained or improved

### Documentation
- [ ] Public APIs have docstrings
- [ ] Complex logic is commented
- [ ] README updated if needed
