"""CLI interface for PPTXFlow."""

from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt
from rich.table import Table

from pptxflow import __version__
from pptxflow.config import (
    create_default_config,
    find_config_file,
    load_settings,
)
from pptxflow.core import Workflow, WorkflowState
from pptxflow.models.document import Workspace

app = typer.Typer(
    name="pptxflow",
    help="Human-AI collaborative PPT building tool",
    no_args_is_help=True,
)
console = Console()


def version_callback(value: bool) -> None:
    """Print version and exit."""
    if value:
        console.print(f"pptxflow version {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool,
        typer.Option("--version", "-v", callback=version_callback, is_eager=True),
    ] = False,
) -> None:
    """PPTXFlow - Human-AI collaborative PPT building tool."""
    pass


@app.command()
def init(
    name: Annotated[
        str,
        typer.Argument(help="Project name"),
    ],
    path: Annotated[
        Path | None,
        typer.Option("--path", "-p", help="Parent directory"),
    ] = None,
) -> None:
    """
    Initialize a new PPTXFlow project.

    Creates the workspace structure:
    - docx/     <- Word documents
    - picture/  <- Images
    - output/   <- Generated PPTs
    """
    # Determine project path
    project_path = (path / name) if path else (Path.cwd() / name)

    if project_path.exists():
        console.print(f"[red]Error:[/red] Directory already exists: {project_path}")
        raise typer.Exit(1)

    # Create workspace
    Workspace.create(project_path)

    # Display result
    console.print(Panel.fit(
        f"[green]OK[/green] Created project: {name}\n\n"
        f"Location: {project_path}\n\n"
        f"Directory structure:\n"
        f"  +-- docx/     <- Word documents\n"
        f"  +-- picture/  <- Images\n"
        f"  +-- output/   <- Generated PPTs",
        title="PPTXFlow Project",
    ))

    console.print("\n[cyan]Next steps:[/cyan]")
    console.print(f"  1. cd {name}")
    console.print("  2. Put Word documents in docx/ folder")
    console.print("  3. Put images in picture/ folder")
    console.print("  4. pptxflow build")


@app.command()
def build(
    project_path: Annotated[
        Path,
        typer.Argument(help="Project directory", exists=True),
    ] = Path.cwd(),
    config_file: Annotated[
        Path | None,
        typer.Option("--config", "-c", help="Configuration file path"),
    ] = None,
    provider: Annotated[
        str | None,
        typer.Option("--provider", help="AI provider to use"),
    ] = None,
    auto: Annotated[
        bool,
        typer.Option("--auto", help="Skip confirmations"),
    ] = False,
    verbose: Annotated[
        bool,
        typer.Option("--verbose", help="Enable verbose output"),
    ] = False,
) -> None:
    """
    Build a PPT from documents in the workspace.

    Interactive workflow:
    1. Select AI provider
    2. Load document
    3. Review outline
    4. Review structure plan
    5. Build PPT
    6. AI review
    7. User confirm
    """
    # Load settings
    settings = load_settings(config_file)
    settings.auto_confirm = auto
    settings.verbose = verbose

    if provider:
        settings.default_provider = provider

    # Load workspace
    workspace = Workspace.create(project_path)

    # Show workspace info
    console.print(Panel.fit(
        f"Workspace: {workspace.root}\n"
        f"+-- docx/     <- Word documents\n"
        f"+-- picture/  <- Images\n"
        f"+-- output/   <- Generated PPTs",
        title="PPTXFlow Workspace",
    ))

    # Check for documents
    documents = workspace.list_documents()
    if not documents:
        console.print("[red]Error:[/red] No documents found")
        console.print("Please put Word documents (.docx) in docx/ folder")
        raise typer.Exit(1)

    # Start workflow
    workflow = Workflow(workspace, settings)
    workflow.ctx.state = WorkflowState.SELECT_AI

    # Run interactive workflow
    while not workflow.is_complete():
        result = workflow.run_step()

        # Display message
        if result.message:
            console.print(result.message)

        # Handle user input if required
        if result.requires_input:
            if settings.auto_confirm:
                # Auto-confirm
                action = result.input_options[0] if result.input_options else "y"
            else:
                # Get user input
                options_str = " / ".join(result.input_options) if result.input_options else ""
                if options_str:
                    prompt = f"{result.input_prompt} [{options_str}]"
                else:
                    prompt = result.input_prompt

                action = Prompt.ask(prompt, default=result.input_options[0] if result.input_options else "y")

            workflow.transition(action)

    # Final status
    if workflow.ctx.state == WorkflowState.COMPLETE:
        console.print("\n[green]OK PPT build complete![/green]")
        if workflow.ctx.output_path:
            console.print(f"Output: {workflow.ctx.output_path}")
    else:
        console.print("\n[red]ERROR Build failed[/red]")
        for error in workflow.ctx.errors:
            console.print(f"  [red]Error:[/red] {error}")
        raise typer.Exit(1)


@app.command()
def config(
    show: Annotated[
        bool,
        typer.Option("--show", help="Show current configuration"),
    ] = False,
    generate: Annotated[
        bool,
        typer.Option("--generate", "-g", help="Generate example config file"),
    ] = False,
    output: Annotated[
        Path | None,
        typer.Option("--output", "-o", help="Output path for generated config"),
    ] = None,
) -> None:
    """
    Manage PPTXFlow configuration.

    Examples:
        pptxflow config --show
        pptxflow config --generate
        pptxflow config --generate -o ./pptxflow.yaml
    """
    if show:
        settings = load_settings()
        config_path = find_config_file()

        if config_path:
            console.print(f"[cyan]Config file:[/cyan] {config_path}")
        else:
            console.print("[cyan]Config file:[/cyan] (using defaults)")

        console.print("\n[cyan]Current Settings:[/cyan]")
        for key, value in settings.model_dump().items():
            console.print(f"  {key}: {value}")

    if generate:
        output_path = output or Path.home() / ".pptxflow" / "config.yaml"

        if output_path.exists():
            console.print(f"[yellow]Warning:[/yellow] {output_path} already exists")
            if not typer.confirm("Overwrite?"):
                raise typer.Abort()

        create_default_config(output_path)
        console.print(f"[green]✓[/green] Generated: {output_path}")

    if not show and not generate:
        console.print("Use --show to display current config or --generate to create a config file")


@app.command()
def status(
    project_path: Annotated[
        Path,
        typer.Argument(help="Project directory", exists=True),
    ] = Path.cwd(),
) -> None:
    """
    Show project status.

    Displays:
    - Documents in workspace
    - Images in workspace
    - Configuration info
    """
    workspace = Workspace.create(project_path)

    # Documents table
    documents = workspace.list_documents()
    doc_table = Table(title="Documents")
    doc_table.add_column("File", style="cyan")
    doc_table.add_column("Size")

    for doc in documents:
        size = doc.stat().st_size if doc.exists() else 0
        doc_table.add_row(doc.name, f"{size / 1024:.1f} KB")

    console.print(doc_table)

    # Images table
    images = workspace.list_images()
    img_table = Table(title="Images")
    img_table.add_column("File", style="cyan")
    img_table.add_column("Type")

    for img in images:
        img_table.add_row(img.filename, img.extension)

    console.print(img_table)

    # Config info
    config_path = find_config_file()
    if config_path:
        console.print(f"\n[cyan]Config:[/cyan] {config_path}")
    else:
        console.print("\n[cyan]Config:[/cyan] (using defaults)")


@app.command()
def review(
    ppt_path: Annotated[
        Path,
        typer.Argument(help="PPT file to review", exists=True),
    ],
    config_file: Annotated[
        Path | None,
        typer.Option("--config", "-c", help="Configuration file path"),
    ] = None,
) -> None:
    """
    Run AI review on an existing PPT file.

    Uses multiple AI reviewers to analyze the PPT content.
    """
    from pptxflow.ai.reviewer import ReviewerService

    settings = load_settings(config_file)

    if not settings.review.enabled:
        console.print("[yellow]AI review is disabled in settings[/yellow]")
        raise typer.Exit(0)

    console.print(f"[cyan]Reviewing:[/cyan] {ppt_path}")

    # For now, just show a placeholder
    # In real implementation, would extract text from PPT
    content = f"PPT file: {ppt_path.name}"

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        progress.add_task(
            "AI 审核中...",
            total=None,
        )

        reviewer = ReviewerService(settings)
        report = reviewer.review_sync(content)

        for task_id in progress.task_ids:
            progress.remove_task(task_id)

    # Display report
    console.print(str(report))


if __name__ == "__main__":
    app()
