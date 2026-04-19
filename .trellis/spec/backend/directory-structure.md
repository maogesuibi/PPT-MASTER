# Directory Structure

> How backend code is organized in this project.

---

## Overview

This is a Python CLI/library project for Word-to-PowerPoint conversion. The codebase follows a layered architecture with clear separation between CLI, core logic, AI services, configuration, and utilities.

---

## Directory Layout

```
src/pptplux/
├── __init__.py              # Public API exports
├── __main__.py              # Entry point for `python -m pptplux`
├── cli.py                   # CLI commands (Typer-based)
├── core/                    # Core business logic
│   ├── __init__.py          # Exports: generate_ppt, models
│   ├── models.py            # Pydantic data models
│   ├── parser.py            # Word document parser
│   ├── generator.py         # PPT generator
│   └── pipeline.py          # Main conversion pipeline
├── ai/                      # AI service integrations
│   ├── __init__.py
│   ├── base.py              # Abstract base classes
│   ├── openai_.py           # OpenAI adapter (note: underscore suffix)
│   ├── stability.py         # Stability AI adapter
│   └── content.py           # Content processing logic
├── config/                  # Configuration management
│   ├── __init__.py
│   └── settings.py          # Settings and config loading
├── templates/               # Template management
│   ├── __init__.py
│   └── base.py              # Template handling
└── utils/                   # Utility functions
    ├── __init__.py
    └── helpers.py           # Helper functions

tests/
├── __init__.py
├── conftest.py              # Pytest fixtures
├── test_models.py           # Model tests
├── test_parser.py           # Parser tests
├── test_generator.py        # Generator tests
└── test_config.py           # Config tests
```

---

## Module Organization

### Core Layer (`core/`)

Contains the main business logic, independent of external services:

| Module | Purpose |
|--------|---------|
| `models.py` | Pydantic models for data structures |
| `parser.py` | Input parsing (Word documents) |
| `generator.py` | Output generation (PowerPoint) |
| `pipeline.py` | Orchestrates the conversion flow |

### AI Layer (`ai/`)

External AI service integrations:

| Module | Purpose |
|--------|---------|
| `base.py` | Abstract base classes for AI services |
| `openai_.py` | OpenAI API adapter |
| `stability.py` | Stability AI adapter |
| `content.py` | AI-powered content processing |

### Config Layer (`config/`)

Configuration management:

| Module | Purpose |
|--------|---------|
| `settings.py` | Global settings, config loading, defaults |

### CLI (`cli.py`)

Command-line interface using Typer. Each command is a function decorated with `@app.command()`.

---

## Naming Conventions

| Type | Convention | Example |
|------|------------|---------|
| Files | `snake_case.py` | `word_parser.py`, `ppt_generator.py` |
| Classes | `PascalCase` | `WordParser`, `PPTGenerator`, `ConversionConfig` |
| Functions | `snake_case` | `parse_document()`, `generate_ppt()` |
| Constants | `UPPER_SNAKE_CASE` | `EXAMPLE_CONFIG`, `DEFAULT_IMAGE_SIZE` |
| Private methods | `_leading_underscore` | `_extract_title()`, `_get_layout_index()` |
| Module names that shadow builtins | `trailing_underscore` | `openai_.py` (avoids shadowing `openai` package) |

---

## Import Patterns

### Public API Pattern

`__init__.py` files should expose the public API:

```python
# src/pptplux/__init__.py
from pptplux.core import generate_ppt, generate_ppt_async
from pptplux.core.models import (
    SlideContent,
    ConversionConfig,
    ConversionResult,
)

__version__ = "0.1.0"
__all__ = [
    "generate_ppt",
    "generate_ppt_async",
    "SlideContent",
    "ConversionConfig",
    "ConversionResult",
]
```

### TYPE_CHECKING Pattern

Use `TYPE_CHECKING` for import-time type hints to avoid circular imports:

```python
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from docx.document import Document
    from pptx import Presentation
```

### Lazy Imports

Import heavy dependencies inside functions when used:

```python
def generate(self, document: DocumentStructure) -> Path:
    # Import python-pptx here to allow lazy loading
    try:
        from pptx import Presentation
    except ImportError as e:
        raise ImportError(
            "python-pptx is required. Install with: pip install python-pptx"
        ) from e
```

---

## Examples

### Well-organized modules

- `src/pptplux/core/models.py` - Comprehensive Pydantic models with clear field documentation
- `src/pptplux/config/settings.py` - Layered configuration with env vars, file, and CLI support
- `src/pptplux/ai/base.py` - Abstract base class pattern with clean interface
