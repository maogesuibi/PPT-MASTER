# Error Handling

> How errors are handled in this project.

---

## Overview

This project uses standard Python exceptions with specific error types for different failure modes. Errors are propagated as exceptions and caught at appropriate boundaries (CLI, pipeline). Pydantic is used for input validation.

---

## Error Types

### Built-in Exceptions

Use Python's built-in exceptions when appropriate:

| Exception | When to Use | Example |
|-----------|-------------|---------|
| `FileNotFoundError` | Input file doesn't exist | Word document not found |
| `ValueError` | Invalid input value | Wrong file extension |
| `ImportError` | Missing dependency | `python-pptx` not installed |
| `RuntimeError` | Runtime failure | API call failed |

### Custom Validation

Use Pydantic's `@field_validator` for model validation:

```python
from pydantic import BaseModel, field_validator
from typing import Any

class SlideContent(BaseModel):
    content_type: ContentType = Field(default=ContentType.TEXT)
    text: str | None = Field(default=None)

    @field_validator("text")
    @classmethod
    def validate_text_content(cls, v: str | None, info: Any) -> str | None:
        """Validate text is provided when content_type is TEXT."""
        if info.data.get("content_type") == ContentType.TEXT and not v:
            raise ValueError("text is required when content_type is TEXT")
        return v
```

### Error Result Pattern

For operations that may partially succeed, use a result model:

```python
class ConversionResult(BaseModel):
    """Result of a conversion operation."""
    success: bool = Field(..., description="Whether conversion succeeded")
    output_path: Path | None = Field(default=None)
    slides_count: int = Field(default=0, ge=0)
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    processing_time: float = Field(default=0.0, ge=0.0)
```

---

## Error Handling Patterns

### Fail Fast with Descriptive Messages

Validate early and provide clear error messages:

```python
def parse(self, input_path: Path) -> DocumentStructure:
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    if input_path.suffix.lower() != ".docx":
        raise ValueError(f"Expected .docx file, got: {input_path.suffix}")
```

### Dependency Check Pattern

Check for optional dependencies with helpful install instructions:

```python
try:
    from pptx import Presentation
except ImportError as e:
    raise ImportError(
        "python-pptx is required. Install with: pip install python-pptx"
    ) from e
```

### Graceful Degradation with continue_on_error

For batch operations, collect errors instead of failing immediately:

```python
# In ConversionConfig
continue_on_error: bool = Field(
    default=True, description="Continue processing if one slide fails"
)

# In result
errors: list[str] = Field(default_factory=list)
warnings: list[str] = Field(default_factory=list)
```

### Async Error Handling

In async code, wrap exceptions and re-raise with context:

```python
async def generate_text(self, prompt: str, ...) -> str:
    try:
        response = await client.chat.completions.create(...)
        return response.choices[0].message.content or ""
    except Exception as e:
        raise RuntimeError(f"Text generation failed: {e}") from e
```

---

## CLI Error Handling

### User-Facing Errors

Display errors with `rich` formatting:

```python
from rich.console import Console

console = Console()

if result.success:
    console.print(f"[green]✓[/green] Generated: {result.output_path}")
    if result.warnings:
        for warning in result.warnings:
            console.print(f"  [yellow]Warning:[/yellow] {warning}")
else:
    console.print("[red]✗ Conversion failed[/red]")
    for error in result.errors:
        console.print(f"  [red]Error:[/red] {error}")
    raise typer.Exit(1)
```

### Exit Codes

Use appropriate exit codes in CLI:

```python
import typer

if failed > 0:
    raise typer.Exit(1)  # Non-zero for failure
```

---

## Common Mistakes

### ❌ Don't: Swallow exceptions silently

```python
# BAD
try:
    do_something()
except Exception:
    pass  # Error is lost
```

### ❌ Don't: Use bare except

```python
# BAD
try:
    do_something()
except:  # Catches KeyboardInterrupt, SystemExit, etc.
    pass
```

### ✅ Do: Catch specific exceptions

```python
# GOOD
try:
    from pptx import Presentation
except ImportError as e:
    raise ImportError("python-pptx is required. Install with: pip install python-pptx") from e
```

### ✅ Do: Preserve exception chain

```python
# GOOD - use 'from e' to preserve traceback
raise RuntimeError(f"Operation failed: {e}") from e
```

### ❌ Don't: Return None on error

```python
# BAD - caller must check for None
def parse_file(path: Path) -> DocumentStructure | None:
    if not path.exists():
        return None
```

### ✅ Do: Raise exceptions for errors

```python
# GOOD - forces caller to handle the error
def parse_file(path: Path) -> DocumentStructure:
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")
```
