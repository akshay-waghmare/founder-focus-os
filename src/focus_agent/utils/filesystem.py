"""Filesystem utilities for Focus Agent.

Handles .focus/ directory operations including creation, validation,
and file management.
"""

from pathlib import Path
from typing import Optional

# Default directory and file names
FOCUS_DIR_NAME = ".focus"
CONFIG_FILE_NAME = "config.yaml"
MEMORY_FILE_NAME = "memory.json"
PERSONAS_DIR_NAME = "personas"
CHECKPOINTS_DIR_NAME = "checkpoints"


def get_focus_dir(project_path: Optional[Path] = None) -> Path:
    """Get the .focus directory path for a project.

    Args:
        project_path: Project root directory (defaults to current directory)

    Returns:
        Path to the .focus directory
    """
    if project_path is None:
        project_path = Path.cwd()
    return project_path / FOCUS_DIR_NAME


def get_config_path(project_path: Optional[Path] = None) -> Path:
    """Get the config.yaml path for a project.

    Args:
        project_path: Project root directory (defaults to current directory)

    Returns:
        Path to config.yaml
    """
    return get_focus_dir(project_path) / CONFIG_FILE_NAME


def get_memory_path(project_path: Optional[Path] = None) -> Path:
    """Get the memory.json path for a project.

    Args:
        project_path: Project root directory (defaults to current directory)

    Returns:
        Path to memory.json
    """
    return get_focus_dir(project_path) / MEMORY_FILE_NAME


def get_personas_dir(project_path: Optional[Path] = None) -> Path:
    """Get the personas directory path for a project.

    Args:
        project_path: Project root directory (defaults to current directory)

    Returns:
        Path to personas directory
    """
    return get_focus_dir(project_path) / PERSONAS_DIR_NAME


def get_checkpoints_dir(project_path: Optional[Path] = None) -> Path:
    """Get the checkpoints directory path for a project.

    Args:
        project_path: Project root directory (defaults to current directory)

    Returns:
        Path to checkpoints directory
    """
    return get_focus_dir(project_path) / CHECKPOINTS_DIR_NAME


def is_initialized(project_path: Optional[Path] = None) -> bool:
    """Check if Focus Agent is initialized in the given directory.

    Args:
        project_path: Project root directory (defaults to current directory)

    Returns:
        True if .focus/ directory exists with valid structure
    """
    focus_dir = get_focus_dir(project_path)
    config_path = get_config_path(project_path)
    memory_path = get_memory_path(project_path)

    return (
        focus_dir.is_dir()
        and config_path.is_file()
        and memory_path.is_file()
    )


def create_focus_directory(project_path: Optional[Path] = None, force: bool = False) -> Path:
    """Create the .focus directory structure.

    Creates:
    - .focus/
    - .focus/personas/
    - .focus/checkpoints/

    Args:
        project_path: Project root directory (defaults to current directory)
        force: If True, overwrite existing directory

    Returns:
        Path to the created .focus directory

    Raises:
        FileExistsError: If directory exists and force is False
    """
    focus_dir = get_focus_dir(project_path)
    personas_dir = get_personas_dir(project_path)
    checkpoints_dir = get_checkpoints_dir(project_path)

    if focus_dir.exists() and not force:
        raise FileExistsError(
            f"Focus Agent already initialized at {focus_dir}. "
            "Use --force to reinitialize."
        )

    # Create directories
    focus_dir.mkdir(parents=True, exist_ok=True)
    personas_dir.mkdir(parents=True, exist_ok=True)
    checkpoints_dir.mkdir(parents=True, exist_ok=True)

    return focus_dir


def find_project_root(start_path: Optional[Path] = None) -> Optional[Path]:
    """Find the project root by looking for .focus directory upward.

    Args:
        start_path: Starting directory (defaults to current directory)

    Returns:
        Path to project root containing .focus/, or None if not found
    """
    if start_path is None:
        start_path = Path.cwd()

    current = start_path.resolve()

    while current != current.parent:
        if (current / FOCUS_DIR_NAME).is_dir():
            return current
        current = current.parent

    # Check root directory too
    if (current / FOCUS_DIR_NAME).is_dir():
        return current

    return None


def list_persona_files(project_path: Optional[Path] = None) -> list[Path]:
    """List all persona markdown files in the project.

    Args:
        project_path: Project root directory (defaults to current directory)

    Returns:
        List of paths to persona markdown files
    """
    personas_dir = get_personas_dir(project_path)
    if not personas_dir.is_dir():
        return []
    return sorted(personas_dir.glob("*.md"))


def atomic_write(path: Path, content: str, encoding: str = "utf-8") -> None:
    """Write content to a file atomically (write to temp, then rename).

    This prevents corruption if the write is interrupted.

    Args:
        path: Destination file path
        content: Content to write
        encoding: File encoding
    """
    import tempfile

    # Write to temp file in same directory
    parent = path.parent
    parent.mkdir(parents=True, exist_ok=True)

    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding=encoding,
        dir=parent,
        delete=False,
        suffix=".tmp"
    ) as tmp:
        tmp.write(content)
        tmp_path = Path(tmp.name)

    # Rename atomically
    tmp_path.replace(path)


def safe_read(path: Path, encoding: str = "utf-8", default: Optional[str] = None) -> Optional[str]:
    """Read file content safely, returning default on error.

    Args:
        path: File path to read
        encoding: File encoding
        default: Value to return if file doesn't exist or can't be read

    Returns:
        File content or default value
    """
    try:
        return path.read_text(encoding=encoding)
    except (FileNotFoundError, PermissionError, OSError):
        return default


def ensure_parent_exists(path: Path) -> None:
    """Ensure the parent directory of a path exists.

    Args:
        path: File path whose parent should exist
    """
    path.parent.mkdir(parents=True, exist_ok=True)
