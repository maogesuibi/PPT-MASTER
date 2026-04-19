"""Utility functions for PPT PLUX."""

import hashlib
import tempfile
import urllib.request
from pathlib import Path
from typing import Any


def ensure_directory(path: Path) -> Path:
    """
    Ensure a directory exists, creating it if necessary.

    Args:
        path: Directory path

    Returns:
        The path (for chaining)
    """
    path.mkdir(parents=True, exist_ok=True)
    return path


def download_image(url: str, output_dir: Path | None = None) -> Path:
    """
    Download an image from a URL.

    Args:
        url: Image URL
        output_dir: Directory to save the image. Defaults to temp directory.

    Returns:
        Path to the downloaded image
    """
    if output_dir is None:
        output_dir = Path(tempfile.gettempdir())

    ensure_directory(output_dir)

    # Generate filename from URL hash
    url_hash = hashlib.md5(url.encode()).hexdigest()[:12]
    filename = f"image_{url_hash}.png"
    output_path = output_dir / filename

    if output_path.exists():
        return output_path

    urllib.request.urlretrieve(url, output_path)
    return output_path


def sanitize_filename(name: str, max_length: int = 200) -> str:
    """
    Sanitize a string for use as a filename.

    Args:
        name: Original name
        max_length: Maximum filename length

    Returns:
        Sanitized filename
    """
    import re

    # Replace invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*]', "_", name)

    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip(" .")

    # Truncate if too long
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]

    return sanitized or "untitled"


def get_file_hash(path: Path) -> str:
    """
    Calculate MD5 hash of a file.

    Args:
        path: File path

    Returns:
        Hexadecimal hash string
    """
    hash_md5 = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def format_duration(seconds: float) -> str:
    """
    Format a duration in seconds to human-readable format.

    Args:
        seconds: Duration in seconds

    Returns:
        Formatted string (e.g., "1m 30s" or "45s")
    """
    if seconds < 60:
        return f"{seconds:.1f}s"

    minutes = int(seconds // 60)
    remaining_seconds = seconds % 60

    if minutes < 60:
        return f"{minutes}m {remaining_seconds:.0f}s"

    hours = minutes // 60
    remaining_minutes = minutes % 60
    return f"{hours}h {remaining_minutes}m"


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to a maximum length.

    Args:
        text: Original text
        max_length: Maximum length
        suffix: Suffix to add when truncated

    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text

    return text[: max_length - len(suffix)] + suffix


def batch_process(items: list[Any], batch_size: int = 10) -> list[list[Any]]:
    """
    Split a list into batches.

    Args:
        items: List of items
        batch_size: Maximum batch size

    Returns:
        List of batches
    """
    return [items[i : i + batch_size] for i in range(0, len(items), batch_size)]
