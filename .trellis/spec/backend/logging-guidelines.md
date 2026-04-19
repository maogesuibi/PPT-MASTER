# Logging Guidelines

> How logging is done in this project.

---

## Overview

This project uses Python's standard `logging` module for structured logging. Log levels follow standard conventions. The project is primarily a CLI tool, so logging should be minimal by default with verbose mode available.

---

## Log Levels

| Level | When to Use | Example |
|-------|-------------|---------|
| `DEBUG` | Detailed diagnostic info, only in verbose mode | Internal state, parsed structure |
| `INFO` | High-level operation progress | "Converting document...", "Generated 5 slides" |
| `WARNING` | Non-critical issues that don't stop execution | Missing optional feature, deprecated config |
| `ERROR` | Operation failed but can continue | Single slide failed, API rate limit |
| `CRITICAL` | Application cannot continue | Missing required dependency, config error |

---

## Logging Pattern

### Basic Setup

```python
import logging

logger = logging.getLogger(__name__)

def some_function():
    logger.debug("Processing item %s", item_id)
    logger.info("Conversion complete: %d slides", slides_count)
    logger.warning("Template not found, using default")
    logger.error("Failed to generate image: %s", error)
```

### CLI Verbose Mode

Respect the `verbose` flag from CLI:

```python
# In cli.py
import logging

if verbose:
    logging.basicConfig(level=logging.DEBUG)
else:
    logging.basicConfig(level=logging.WARNING)
```

---

## What to Log

### DO Log

- **Operation start/end**: "Converting {filename}..."
- **Progress for long operations**: "Processing slide {n}/{total}"
- **External API calls**: "Calling OpenAI API for image generation"
- **Configuration changes**: "Using custom template: {path}"
- **Warnings about defaults**: "No API key found, skipping AI features"
- **Performance metrics**: "Conversion completed in {time:.2f}s"

### Example

```python
class PPTGenerator:
    def generate(self, document: DocumentStructure) -> Path:
        logger.info("Generating presentation: %d slides", len(document.all_slides))

        for i, slide_content in enumerate(document.all_slides):
            logger.debug("Processing slide %d: %s", i + 1, slide_content.title)
            self._add_slide(prs, slide_content)

        logger.info("Saved presentation to: %s", output_path)
        return output_path
```

---

## What NOT to Log

### ❌ Never Log

- **API keys and secrets**: `api_key`, `password`, `token`
- **Personal Identifiable Information (PII)**: User names, email addresses
- **File contents in full**: Log summaries or counts instead
- **Binary data**: Images, document bytes

### Sensitive Data Handling

```python
# BAD - exposes API key
logger.debug("Using API key: %s", api_key)

# GOOD - mask sensitive data
logger.debug("Using API key: %s***", api_key[:4] if api_key else "(none)")

# Or just log presence
logger.debug("API key configured: %s", bool(api_key))
```

---

## Structured Logging

For machine-readable logs, use key-value format:

```python
logger.info(
    "Conversion completed",
    extra={
        "input_file": str(input_path),
        "output_file": str(output_path),
        "slides_count": slides_count,
        "processing_time_ms": int(time_ms),
    }
)
```

---

## Common Patterns

### Lazy Evaluation

Use % formatting for lazy evaluation:

```python
# GOOD - only formatted if log level is enabled
logger.debug("Processing %d items", len(items))

# BAD - always evaluates the string
logger.debug(f"Processing {len(items)} items")
```

### Exception Logging

Use `exc_info=True` or `logger.exception()` for exceptions:

```python
try:
    result = api_call()
except Exception as e:
    logger.exception("API call failed")
    # or
    logger.error("API call failed: %s", e, exc_info=True)
```

---

## Testing with Logs

In tests, you can capture and assert on logs:

```python
import pytest
import logging

def test_logs_warning(caplog):
    """Test that a warning is logged."""
    with caplog.at_level(logging.WARNING):
        function_that_logs_warning()

    assert "expected warning message" in caplog.text
```

---

## Common Mistakes

### ❌ Don't: Print instead of logging

```python
# BAD
print(f"Processing {filename}")
```

### ✅ Do: Use logging

```python
# GOOD
logger.info("Processing %s", filename)
```

### ❌ Don't: Log sensitive data

```python
# BAD
logger.debug("User credentials: %s", credentials)
```

### ❌ Don't: Over-log in production

```python
# BAD - too verbose for normal operation
logger.debug("Entering function foo")
logger.debug("Variable x = %s", x)
logger.debug("Exiting function foo")
```
