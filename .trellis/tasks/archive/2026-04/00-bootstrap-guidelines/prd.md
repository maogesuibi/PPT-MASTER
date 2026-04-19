# Bootstrap: Fill Project Development Guidelines

## Purpose

Welcome to Trellis! This is your first task.

AI agents use `.trellis/spec/` to understand YOUR project's coding conventions.
**Empty templates = AI writes generic code that doesn't match your project style.**

Filling these guidelines is a one-time setup that pays off for every future AI session.

---

## Your Task

Fill in the guideline files based on your **existing codebase**.


### Backend Guidelines

| File | What to Document | Status |
|------|------------------|--------|
| `.trellis/spec/backend/directory-structure.md` | Where different file types go (routes, services, utils) | ✅ Done |
| `.trellis/spec/backend/database-guidelines.md` | ORM, migrations, query patterns, naming conventions | ✅ Done (N/A - no DB) |
| `.trellis/spec/backend/error-handling.md` | How errors are caught, logged, and returned | ✅ Done |
| `.trellis/spec/backend/logging-guidelines.md` | Log levels, format, what to log | ✅ Done |
| `.trellis/spec/backend/quality-guidelines.md` | Code review standards, testing requirements | ✅ Done |


### Frontend Guidelines

**Note**: This is a backend-only Python project with no frontend code.

| File | What to Document | Status |
|------|------------------|--------|
| `.trellis/spec/frontend/index.md` | Explains this is backend-only project | ✅ Done |

Individual frontend guideline files removed (not applicable).


### Thinking Guides (Optional)

The `.trellis/spec/guides/` directory contains thinking guides that are already
filled with general best practices. No changes needed.

---

## How to Fill Guidelines

### Step 0: Import from Existing Specs (Recommended)

Checked for existing config files:
- `AGENTS.md` - Found, contains Trellis instructions only
- No other config files found (`.cursorrules`, `CLAUDE.md`, etc.)

### Step 1: Analyze the Codebase

Analyzed the project structure and extracted patterns from:
- `src/pptplux/core/models.py` - Pydantic model patterns
- `src/pptplux/core/parser.py` - Parser patterns, error handling
- `src/pptplux/core/generator.py` - Generator patterns
- `src/pptplux/config/settings.py` - Configuration patterns
- `src/pptplux/ai/base.py` - Abstract base class patterns
- `src/pptplux/ai/openai_.py` - External API integration patterns
- `src/pptplux/cli.py` - CLI patterns with Typer/Rich
- `tests/` - Testing patterns

### Step 2: Document Reality, Not Ideals

All guidelines document actual patterns found in the codebase with:
- Real file paths as examples
- Code snippets from actual code
- Anti-patterns identified from best practices

---

## Completion Checklist

- [x] Guidelines filled for your project type
- [x] At least 2-3 real code examples in each guideline
- [x] Anti-patterns documented

When done:

```bash
python3 ./.trellis/scripts/task.py finish
python3 ./.trellis/scripts/task.py archive 00-bootstrap-guidelines
```

---

## Summary

**Project Type**: Backend-only Python CLI/library

**Technologies**:
- Python 3.10+
- Pydantic v2 for data models
- Typer for CLI
- Rich for terminal output
- pytest for testing
- Ruff + MyPy for quality

**Guidelines Filled**:
- ✅ Directory Structure - Module organization, naming conventions
- ✅ Database Guidelines - Noted no database, file-based approach
- ✅ Error Handling - Exception patterns, validation, result models
- ✅ Logging Guidelines - Log levels, what to log, CLI integration
- ✅ Quality Guidelines - Ruff, MyPy, pytest requirements

**Frontend**: Not applicable - marked as backend-only project
