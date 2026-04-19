"""Core pipeline for PPT generation."""

from pathlib import Path
from time import perf_counter

from pptplux.core.generator import PPTGenerator
from pptplux.core.models import (
    ConversionConfig,
    ConversionResult,
)
from pptplux.core.parser import WordParser


def generate_ppt(
    input_path: Path | str,
    output_path: Path | str | None = None,
    template_path: Path | str | None = None,
    config: ConversionConfig | None = None,
) -> ConversionResult:
    """
    Convert a Word document to a PowerPoint presentation.

    This is the main entry point for the library API.

    Args:
        input_path: Path to the input Word document (.docx)
        output_path: Path for the output PPT file. Defaults to input_name.pptx
        template_path: Optional custom PPT template to use
        config: Optional full configuration object. If provided, other params are ignored.

    Returns:
        ConversionResult with success status and output path

    Example:
        >>> from pptplux import generate_ppt
        >>> result = generate_ppt("input.docx", "output.pptx")
        >>> print(f"Generated {result.slides_count} slides")
    """
    start_time = perf_counter()

    # Build config if not provided
    if config is None:
        input_path = Path(input_path)
        output = Path(output_path) if output_path else None
        template = Path(template_path) if template_path else None
        config = ConversionConfig(
            input_path=input_path,
            output_path=output,
            template_path=template,
        )

    try:
        # Step 1: Parse the Word document
        parser = WordParser()
        document = parser.parse(config.input_path)

        # Step 2: Generate the PPT
        generator = PPTGenerator(config)
        output_path = generator.generate(document)

        elapsed = perf_counter() - start_time

        return ConversionResult(
            success=True,
            output_path=output_path,
            slides_count=len(document.all_slides),
            processing_time=elapsed,
        )

    except Exception as e:
        elapsed = perf_counter() - start_time
        return ConversionResult(
            success=False,
            errors=[str(e)],
            processing_time=elapsed,
        )


async def generate_ppt_async(
    input_path: Path | str,
    output_path: Path | str | None = None,
    template_path: Path | str | None = None,
    config: ConversionConfig | None = None,
) -> ConversionResult:
    """
    Async version of generate_ppt for use in async applications.

    This is useful for web applications or when processing multiple files concurrently.
    """
    import asyncio

    # Run the sync version in a thread pool
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(
        None,
        generate_ppt,
        input_path,
        output_path,
        template_path,
        config,
    )
