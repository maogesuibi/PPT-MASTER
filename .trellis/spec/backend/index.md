# Backend Development Guidelines

> Best practices for backend development in this project.

---

## Overview

This directory contains guidelines for backend development. These guidelines are **filled and ready to use**.

---

## Guidelines Index

| Guide | Description | Status |
|-------|-------------|--------|
| [Directory Structure](./directory-structure.md) | Module organization and file layout | ✅ Filled |
| [Database Guidelines](./database-guidelines.md) | Data persistence (note: project has no database) | ✅ Filled |
| [Error Handling](./error-handling.md) | Error types, handling strategies | ✅ Filled |
| [Quality Guidelines](./quality-guidelines.md) | Code standards, testing requirements | ✅ Filled |
| [Logging Guidelines](./logging-guidelines.md) | Structured logging, log levels | ✅ Filled |

---

## Quick Reference

### Before Coding

1. Read [Directory Structure](./directory-structure.md) to understand where code goes
2. Check [Quality Guidelines](./quality-guidelines.md) for standards
3. Follow [Error Handling](./error-handling.md) patterns

### Running Quality Checks

```bash
# Lint
ruff check src/

# Format
ruff format src/

# Type check
mypy src/

# Test
pytest
```

### Key Patterns

| Area | Pattern |
|------|---------|
| Data Models | Pydantic `BaseModel` with `Field` validators |
| Configuration | `pydantic-settings` with env var support |
| CLI | Typer with Rich output |
| Testing | pytest with class-based test organization |

---

## Pre-Development Checklist

Before starting any backend task:

- [ ] Read [Directory Structure](./directory-structure.md) - know where code goes
- [ ] Read [Quality Guidelines](./quality-guidelines.md) - know the standards
- [ ] Check [Error Handling](./error-handling.md) - use consistent error patterns

---

**Language**: All documentation is written in **English**.
