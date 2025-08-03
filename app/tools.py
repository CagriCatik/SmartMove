"""
File operations utility for Smart File Organizer.
"""

from pathlib import Path

async def move_file(src: str, dst_dir: str) -> str:
    """
    Move a file from src to dst_dir, ensuring the destination directory exists.

    Args:
        src: Path to the source file.
        dst_dir: Path to the destination directory.

    Returns:
        Full path to the moved file.
    """
    destination = Path(dst_dir)
    destination.mkdir(parents=True, exist_ok=True)

    source_path = Path(src)
    target_path = destination / source_path.name
    source_path.replace(target_path)

    return str(target_path)
