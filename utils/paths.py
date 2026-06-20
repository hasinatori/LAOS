from pathlib import Path

_MARKER_FILES = ("main.py", "config.json")


def find_project_root(start: Path | None = None) -> Path:
    """Walk up from start (or this file) until LAOS root markers are found."""
    current = (start or Path(__file__)).resolve()
    if current.is_file():
        current = current.parent

    for candidate in [current, *current.parents]:
        if all((candidate / name).exists() for name in _MARKER_FILES):
            return candidate

    return Path.cwd().resolve()


def resolve_in_root(raw: str, root: Path) -> Path:
    path = Path(raw).expanduser()
    if not path.is_absolute():
        path = root / path
    return path.resolve()
