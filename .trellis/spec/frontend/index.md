# Frontend Development Guidelines

> This is a **backend-only Python project** with no frontend code.

---

## Overview

PPT PLUX is a command-line tool and Python library for converting Word documents to PowerPoint. It has:

- **No web frontend** - Uses Typer CLI with Rich for terminal output
- **No JavaScript/TypeScript** - Pure Python project
- **No UI components** - Document processing library

---

## CLI Interface

The "user interface" is the command line:

```bash
pptplux convert input.docx -o output.pptx
pptplux config --show
pptplux info
```

CLI implementation is in `src/pptplux/cli.py` using:
- **Typer** - CLI framework
- **Rich** - Terminal formatting and progress display

---

## Terminal Output Patterns

For CLI output, use Rich:

```python
from rich.console import Console
from rich.table import Table

console = Console()

# Simple output
console.print("[green]✓[/green] Generated: output.pptx")

# Tables
table = Table(title="Conversion Summary")
table.add_column("File", style="cyan")
table.add_column("Status", style="bold")
table.add_row("input.docx", "[green]Success[/green]")
console.print(table)

# Progress
with Progress(console=console) as progress:
    task = progress.add_task("Converting...", total=None)
    # do work
    progress.remove_task(task)
```

---

## Future Considerations

If a web UI is added in the future, refer to this section for technology choices:

### Recommended Stack

- **FastAPI** - Backend API (Python)
- **React** or **Vue** - Frontend framework
- **TypeScript** - Type-safe frontend code
- **Tailwind CSS** - Styling

### API Pattern

```python
# FastAPI endpoint example
from fastapi import FastAPI, UploadFile

app = FastAPI()

@app.post("/api/convert")
async def convert(file: UploadFile) -> ConversionResult:
    # Convert and return result
    pass
```

---

## See Also

For actual development guidelines, see:
- [Backend Guidelines](../backend/index.md)
- [Thinking Guides](../guides/index.md)
