from pathlib import Path

from self_modify.backup import BackupStore
from self_modify.validator import CodeValidator
from self_modify.worktree import WorktreeGuard
from utils.logger import log


class SelfModifyEngine:
    PATCH_DELIMITER = "|||"

    def __init__(self, root: Path, config: dict):
        self.root = root
        self.config = config
        self.guard = WorktreeGuard(root, config)
        self.backups = BackupStore(root)
        self.validator = CodeValidator()

    def run(self, action: dict) -> dict:
        if not self.config.get("enabled", True):
            return {"ok": False, "error": "Self-modify disabled in config"}

        op = action.get("action", "")
        data = action.get("data", {})

        handlers = {
            "list": self._list,
            "read": self._read,
            "patch": self._patch,
            "validate": self._validate,
            "backups": self._backups,
            "rollback": self._rollback,
            "reload": self._reload,
            "tree": self._list,
        }
        handler = handlers.get(op)
        if not handler:
            return {"ok": False, "error": f"Unknown self action: {op}"}
        try:
            return handler(data)
        except (PermissionError, FileNotFoundError, ValueError) as exc:
            return {"ok": False, "error": str(exc)}

    def _list(self, data: dict) -> dict:
        subdir = data.get("path", ".")
        files = self.guard.list_files(subdir)
        return {"ok": True, "result": "\n".join(files) if files else "(empty)", "display": True}

    def _read(self, data: dict) -> dict:
        path = self.guard.resolve(data["path"])
        if not path.is_file():
            return {"ok": False, "error": f"Not a file: {path}"}
        content = path.read_text(encoding="utf-8", errors="replace")
        header = f"--- {path.relative_to(self.root).as_posix()} ---"
        return {"ok": True, "result": f"{header}\n{content}", "display": True}

    def _patch(self, data: dict) -> dict:
        path = self.guard.resolve(data["path"])
        if not path.is_file():
            return {"ok": False, "error": f"Not a file: {path}"}

        force = data.get("force", False)
        self.guard.assert_editable(path, force_protected=force and self.config.get("allow_protected", False))

        find = data.get("find", "")
        replace = data.get("replace", "")
        if not find:
            return {"ok": False, "error": "Patch requires 'find' text"}

        original = path.read_text(encoding="utf-8")
        count = original.count(find)
        if count == 0:
            return {"ok": False, "error": "Find text not found in file"}
        if count > 1:
            return {"ok": False, "error": f"Find text matches {count} times – patch refused (must be unique)"}

        updated = original.replace(find, replace, 1)
        check = self.validator.validate(path, updated)
        if not check.get("ok"):
            return check

        backup_id = self.backups.create(path)
        path.write_text(updated, encoding="utf-8")

        restart = ""
        if self.config.get("require_restart_after_patch", True):
            restart = " Restart LAOS to load changes."

        return {
            "ok": True,
            "result": f"Patched {path.relative_to(self.root).as_posix()} (backup: {backup_id}).{restart}",
            "backup_id": backup_id,
        }

    def _validate(self, data: dict) -> dict:
        path = self.guard.resolve(data.get("path", "core/agent.py"))
        if not path.exists():
            return {"ok": False, "error": f"Not found: {path}"}
        return self.validator.validate(path)

    def _backups(self, data: dict) -> dict:
        hint = data.get("path", "")
        items = self.backups.list_backups(hint)
        if not items:
            return {"ok": True, "result": "(no backups)"}
        return {"ok": True, "result": "\n".join(items), "display": True}

    def _rollback(self, data: dict) -> dict:
        backup_id = data.get("backup_id", "").strip()
        target_rel = data.get("path", "").strip()
        if not backup_id or not target_rel:
            return {"ok": False, "error": "Usage: self rollback <backup_id> <path>"}

        path = self.guard.resolve(target_rel)
        self.backups.restore(backup_id, path)
        return {
            "ok": True,
            "result": f"Rolled back {path.relative_to(self.root).as_posix()} from {backup_id}",
        }

    def _reload(self, _data: dict) -> dict:
        return {
            "ok": True,
            "result": "Self-modify changes apply on next start. Exit and run main.py again.",
        }

    @staticmethod
    def parse_patch_payload(text: str) -> dict | None:
        """Parse: self patch <path> |||find|||replace|||"""
        if SelfModifyEngine.PATCH_DELIMITER not in text:
            return None
        prefix, rest = text.split(SelfModifyEngine.PATCH_DELIMITER, 1)
        prefix = prefix.strip()
        if not prefix.lower().startswith("self patch "):
            return None
        path = prefix[len("self patch ") :].strip()
        parts = rest.split(SelfModifyEngine.PATCH_DELIMITER)
        if len(parts) < 2:
            return None
        find, replace = parts[0], SelfModifyEngine.PATCH_DELIMITER.join(parts[1:]).rstrip(SelfModifyEngine.PATCH_DELIMITER)
        return {"path": path, "find": find, "replace": replace}
