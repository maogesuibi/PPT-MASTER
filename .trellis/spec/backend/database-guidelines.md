# Database Guidelines

> Database patterns and conventions for this project.

---

## Overview

**This project does not use a database.**

PPT PLUX is a document conversion tool that:
- Reads Word documents from the filesystem
- Generates PowerPoint presentations
- Optionally calls external AI APIs

No persistent data storage is required.

---

## Data Persistence

### File-Based

Input and output are file-based:

```python
# Input: Word document
input_path: Path  # .docx file

# Output: PowerPoint presentation
output_path: Path  # .pptx file
```

### Configuration Storage

Configuration is stored in YAML files:

```yaml
# pptplux.yaml
ai_image_provider: openai
ai_image_model: dall-e-3
generate_title_slide: true
```

Config file search locations:

1. `./pptplux.yaml` (current directory)
2. `./pptplux.yml`
3. `./config/pptplux.yaml`
4. `~/.config/pptplux/config.yaml` (user config)
5. `/etc/pptplux/config.yaml` (system config)

### Environment Variables

Sensitive data (API keys) should use environment variables:

```bash
PPTPLUX_AI_IMAGE_API_KEY=sk-...
PPTPLUX_AI_CONTENT_API_KEY=sk-...
```

---

## In-Memory Data Models

All data structures are Pydantic models that exist only in memory during processing:

```python
# Core data flow
Word Document → DocumentStructure → SlideContent[] → PowerPoint File
```

Key models:

| Model | Purpose |
|-------|---------|
| `DocumentStructure` | Parsed Word document |
| `DocumentSection` | A section within the document |
| `SlideContent` | Content for one slide |
| `ConversionConfig` | Conversion settings |
| `ConversionResult` | Result of conversion |

---

## If Database Support Is Added

If database support is added in the future, follow these guidelines:

### Recommended Stack

- **SQLAlchemy** (async) with **Alembic** for migrations
- **SQLite** for single-user / CLI mode
- **PostgreSQL** for server mode

### Model Pattern

```python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class Conversion(Base):
    __tablename__ = "conversions"

    id: Mapped[int] = mapped_column(primary_key=True)
    input_path: Mapped[str]
    output_path: Mapped[str]
    slides_count: Mapped[int]
    created_at: Mapped[datetime]
```

### Migration Pattern

```bash
# Create migration
alembic revision --autogenerate -m "add conversions table"

# Apply migrations
alembic upgrade head
```

---

## No-Database Decision

Why no database?

1. **Simplicity**: Single-purpose tool, no user accounts or history needed
2. **Portability**: Works anywhere Python runs, no DB setup
3. **Stateless**: Each conversion is independent
4. **File-based output**: Results are saved as files, not database records

If you need conversion history, batch tracking, or user management, consider adding a database using the patterns above.
