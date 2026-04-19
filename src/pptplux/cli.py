"""CLI interface for PPT PLUX."""

from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from pptplux import __version__
from pptplux.config import (
    Settings,
    create_conversion_config,
    find_config_file,
    load_config,
)
from pptplux.core import ConversionResult, generate_ppt

app = typer.Typer(
    name="pptplux",
    help="Word to PPT conversion tool with AI capabilities",
    no_args_is_help=True,
)
console = Console()


def version_callback(value: bool) -> None:
    """Print version and exit."""
    if value:
        console.print(f"pptplux version {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool,
        typer.Option("--version", "-v", callback=version_callback, is_eager=True),
    ] = False,
) -> None:
    """PPT PLUX - Word to PPT conversion tool with AI capabilities."""
    pass


@app.command()
def convert(
    input_files: Annotated[
        list[Path],
        typer.Argument(
            ...,
            exists=True,
            help="Input Word document(s) or glob pattern",
        ),
    ],
    output: Annotated[
        Path | None,
        typer.Option("--output", "-o", help="Output file or directory"),
    ] = None,
    template: Annotated[
        Path | None,
        typer.Option("--template", "-t", help="PPT template file"),
    ] = None,
    config_file: Annotated[
        Path | None,
        typer.Option("--config", "-c", help="Configuration file path"),
    ] = None,
    # AI options
    ai_image_key: Annotated[
        str | None,
        typer.Option("--ai-image-key", help="API key for AI image generation"),
    ] = None,
    ai_content_key: Annotated[
        str | None,
        typer.Option("--ai-content-key", help="API key for AI content processing"),
    ] = None,
    # Feature toggles
    title_optimize: Annotated[
        bool,
        typer.Option("--title-optimize/--no-title-optimize", help="Optimize slide titles"),
    ] = False,
    summary: Annotated[
        bool,
        typer.Option("--summary/--no-summary", help="Generate summaries"),
    ] = False,
    simplify: Annotated[
        bool,
        typer.Option("--simplify/--no-simplify", help="Simplify text to bullets"),
    ] = False,
    speaker_notes: Annotated[
        bool,
        typer.Option("--speaker-notes/--no-speaker-notes", help="Generate speaker notes"),
    ] = False,
    # Output options
    max_slides: Annotated[
        int | None,
        typer.Option("--max-slides", help="Maximum slides per document"),
    ] = None,
    no_title_slide: Annotated[
        bool,
        typer.Option("--no-title-slide", help="Skip generating title slide"),
    ] = False,
    verbose: Annotated[
        bool,
        typer.Option("--verbose", help="Enable verbose output"),
    ] = False,
) -> None:
    """
    Convert Word document(s) to PowerPoint presentations.

    Examples:
        pptplux convert input.docx
        pptplux convert input.docx -o output.pptx
        pptplux convert *.docx -o ./output/
        pptplux convert input.docx --template my_template.pptx
    """
    # Load configuration
    settings = load_config(config_file)

    # Apply CLI overrides to settings
    if ai_image_key:
        settings.ai_image_api_key = ai_image_key
    if ai_content_key:
        settings.ai_content_api_key = ai_content_key

    # Override AI features
    settings.ai_features.title_optimization = title_optimize
    settings.ai_features.summary_generation = summary
    settings.ai_features.text_simplification = simplify
    settings.ai_features.speaker_notes = speaker_notes

    if max_slides:
        settings.max_slides = max_slides
    if no_title_slide:
        settings.generate_title_slide = False

    # Process files
    if len(input_files) == 1:
        _convert_single(input_files[0], output, template, settings, verbose)
    else:
        _convert_batch(input_files, output, template, settings, verbose)


def _convert_single(
    input_path: Path,
    output_path: Path | None,
    template_path: Path | None,
    settings: Settings,
    verbose: bool,
) -> None:
    """Convert a single document."""
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task(f"Converting {input_path.name}...", total=None)

        config = create_conversion_config(
            input_path=input_path,
            output_path=output_path,
            template_path=template_path,
            settings=settings,
            verbose=verbose,
        )

        result = generate_ppt(config=config)

        progress.remove_task(task)

    # Display result
    if result.success:
        console.print(f"[green]✓[/green] Generated: {result.output_path}")
        console.print(f"  Slides: {result.slides_count}")
        console.print(f"  Time: {result.processing_time:.2f}s")

        if result.warnings:
            for warning in result.warnings:
                console.print(f"  [yellow]Warning:[/yellow] {warning}")
    else:
        console.print("[red]✗ Conversion failed[/red]")
        for error in result.errors:
            console.print(f"  [red]Error:[/red] {error}")
        raise typer.Exit(1)


def _convert_batch(
    input_files: list[Path],
    output_dir: Path | None,
    template_path: Path | None,
    settings: Settings,
    verbose: bool,
) -> None:
    """Convert multiple documents."""
    if output_dir:
        output_dir.mkdir(parents=True, exist_ok=True)

    results: list[ConversionResult] = []
    successful = 0
    failed = 0

    with Progress(console=console) as progress:
        task = progress.add_task("Converting files...", total=len(input_files))

        for input_path in input_files:
            output_path = None
            if output_dir:
                output_path = output_dir / input_path.with_suffix(".pptx").name

            config = create_conversion_config(
                input_path=input_path,
                output_path=output_path,
                template_path=template_path,
                settings=settings,
                verbose=verbose,
            )

            result = generate_ppt(config=config)
            results.append(result)

            if result.success:
                successful += 1
                status = "[green]✓[/green]"
            else:
                failed += 1
                status = "[red]✗[/red]"

            progress.advance(task)
            if verbose:
                console.print(f"  {status} {input_path.name}")

    # Display summary
    table = Table(title="Conversion Summary")
    table.add_column("File", style="cyan")
    table.add_column("Status", style="bold")
    table.add_column("Slides")
    table.add_column("Time")

    for i, result in enumerate(results):
        status = "[green]Success[/green]" if result.success else "[red]Failed[/red]"
        table.add_row(
            input_files[i].name,
            status,
            str(result.slides_count) if result.success else "-",
            f"{result.processing_time:.2f}s" if result.success else "-",
        )

    console.print(table)
    console.print(f"\nTotal: {successful} succeeded, {failed} failed")

    if failed > 0:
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
    Manage PPT PLUX configuration.

    Examples:
        pptplux config --show
        pptplux config --generate
        pptplux config --generate -o ./pptplux.yaml
    """
    from pptplux.config import EXAMPLE_CONFIG

    if show:
        settings = load_config()
        config_path = find_config_file()

        if config_path:
            console.print(f"[cyan]Config file:[/cyan] {config_path}")
        else:
            console.print("[cyan]Config file:[/cyan] (using defaults)")

        console.print("\n[cyan]Current Settings:[/cyan]")
        for key, value in settings.model_dump().items():
            console.print(f"  {key}: {value}")

    if generate:
        output_path = output or Path.cwd() / "pptplux.yaml"

        if output_path.exists():
            console.print(f"[yellow]Warning:[/yellow] {output_path} already exists")
            if not typer.confirm("Overwrite?"):
                raise typer.Abort()

        output_path.write_text(EXAMPLE_CONFIG, encoding="utf-8")
        console.print(f"[green]✓[/green] Generated: {output_path}")

    if not show and not generate:
        console.print("Use --show to display current config or --generate to create a config file")


@app.command()
def info() -> None:
    """Display system information and check dependencies."""
    console.print("[bold]PPT PLUX System Information[/bold]\n")

    # Version
    console.print(f"[cyan]Version:[/cyan] {__version__}")

    # Python version
    import sys
    console.print(f"[cyan]Python:[/cyan] {sys.version}")

    # Check dependencies
    console.print("\n[cyan]Dependencies:[/cyan]")
    dependencies = ["python-docx", "python-pptx", "typer", "pydantic", "httpx", "PIL"]

    for dep in dependencies:
        try:
            if dep == "PIL":
                import PIL
                version = PIL.__version__
            else:
                module = __import__(dep.replace("-", "_"))
                version = getattr(module, "__version__", "installed")
            console.print(f"  [green]✓[/green] {dep}: {version}")
        except ImportError:
            console.print(f"  [red]✗[/red] {dep}: not installed")

    # Config location
    config_path = find_config_file()
    if config_path:
        console.print(f"\n[cyan]Config file:[/cyan] {config_path}")
    else:
        console.print("\n[cyan]Config file:[/cyan] not found (using defaults)")


if __name__ == "__main__":
    app()
