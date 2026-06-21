import os
import shutil
import subprocess
from pathlib import Path

from utils.logger import log


class FileSystemExecutor:
    def run(self, action: dict) -> dict:
        op = action.get("action", "")
        data = action.get("data", {})

        handlers = {
            "list": self._list,
            "read": self._read,
            "write": self._write,
            "create": self._create,
            "delete": self._delete,
            "append": self._append,
            "mkdir": self._mkdir,
            "noop": self._noop,
        }

        handler = handlers.get(op, self._unknown)
        return handler(data)

    def _resolve_path(self, raw: str) -> Path:
        return Path(raw).expanduser().resolve()

    def _list(self, data: dict) -> dict:
        path = self._resolve_path(data.get("path", "."))
        if not path.exists():
            return {"ok": False, "error": f"Path not found: {path}"}
        if path.is_file():
            return {"ok": True, "result": path.name, "path": str(path), "display": True}
        entries = sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
        lines = [f"{'[DIR]' if e.is_dir() else '[FILE]'} {e.name}" for e in entries]
        return {"ok": True, "result": "\n".join(lines), "path": str(path), "display": True}

    def _read(self, data: dict) -> dict:
        path = self._resolve_path(data["path"])
        if not path.is_file():
            return {"ok": False, "error": f"Not a file: {path}"}
        content = path.read_text(encoding="utf-8", errors="replace")
        return {"ok": True, "result": content, "path": str(path), "display": True}

    def _write(self, data: dict) -> dict:
        path = self._resolve_path(data["path"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data.get("content", ""), encoding="utf-8")
        return {"ok": True, "result": f"Written {len(data.get('content', ''))} chars", "path": str(path)}

    def _create(self, data: dict) -> dict:
        path = self._resolve_path(data["path"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch(exist_ok=True)
        return {"ok": True, "result": f"Created {path}", "path": str(path)}

    def _append(self, data: dict) -> dict:
        path = self._resolve_path(data["path"])
        path.parent.mkdir(parents=True, exist_ok=True)
        content = data.get("content", "")
        with path.open("a", encoding="utf-8") as handle:
            handle.write(content)
        return {"ok": True, "result": f"Appended {len(content)} chars to {path}", "path": str(path)}

    def _mkdir(self, data: dict) -> dict:
        path = self._resolve_path(data["path"])
        path.mkdir(parents=True, exist_ok=True)
        return {"ok": True, "result": f"Created directory {path}", "path": str(path)}

    def _delete(self, data: dict) -> dict:
        path = self._resolve_path(data["path"])
        if not path.exists():
            return {"ok": False, "error": f"Not found: {path}"}
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()
        return {"ok": True, "result": f"Deleted {path}"}

    def _noop(self, data) -> dict:
        return {"ok": True, "result": data}

    def _unknown(self, data: dict) -> dict:
        return {"ok": False, "error": f"Unknown file action"}
