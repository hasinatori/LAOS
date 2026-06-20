import ast
from pathlib import Path


class CodeValidator:
    def validate(self, path: Path, content: str | None = None) -> dict:
        text = content if content is not None else path.read_text(encoding="utf-8")
        if path.suffix == ".py":
            try:
                ast.parse(text, filename=str(path))
            except SyntaxError as exc:
                return {"ok": False, "error": f"Syntax error in {path.name}: {exc}"}
        return {"ok": True, "result": f"Valid: {path.as_posix()}"}
