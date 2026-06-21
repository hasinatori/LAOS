from pathlib import Path


class WorktreeGuard:
    """Restrict self-modify operations to the LAOS project root."""

    SKIP_DIRS = {".git", "__pycache__", ".laos", "memory"}

    def __init__(self, root: Path, config: dict):
        self.root = root.resolve()
        self.config = config
        self.protected = {self._norm(p) for p in config.get("protected_paths", [])}
        self.extensions = set(config.get("allowed_extensions", [".py", ".json", ".md", ".txt"]))

    def _norm(self, rel: str) -> str:
        return rel.replace("\\", "/").lstrip("./")

    def resolve(self, raw: str) -> Path:
        path = Path(raw).expanduser()
        if not path.is_absolute():
            path = self.root / path
        resolved = path.resolve()
        self._assert_inside_root(resolved)
        return resolved

    def _assert_inside_root(self, path: Path) -> None:
        try:
            path.relative_to(self.root)
        except ValueError as exc:
            raise PermissionError(f"Path outside worktree: {path}") from exc

    def is_protected(self, rel_path: str) -> bool:
        normalized = self._norm(str(rel_path))
        if Path(normalized).is_absolute():
            try:
                normalized = str(Path(normalized).resolve().relative_to(self.root)).replace("\\", "/")
            except ValueError:
                return False
        return normalized in self.protected

    def assert_editable(self, path: Path, force_protected: bool = False) -> None:
        rel = self._norm(str(path.relative_to(self.root)))
        if path.suffix and path.suffix not in self.extensions:
            raise PermissionError(f"Extension not allowed for self-modify: {path.suffix}")
        if self.is_protected(rel) and not force_protected:
            raise PermissionError(
                f"Protected file: {rel} (set allow_protected=true in config to override)"
            )

    def list_files(self, subdir: str = ".") -> list[str]:
        base = self.resolve(subdir)
        if not base.is_dir():
            raise FileNotFoundError(f"Not a directory: {base}")

        results: list[str] = []
        for item in sorted(base.rglob("*")):
            if not item.is_file():
                continue
            rel = item.relative_to(self.root)
            if any(part in self.SKIP_DIRS for part in rel.parts):
                continue
            tag = " [PROTECTED]" if self.is_protected(str(rel).replace("\\", "/")) else ""
            results.append(f"{rel.as_posix()}{tag}")
        return results
