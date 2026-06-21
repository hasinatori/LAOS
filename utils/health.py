import importlib.util
from datetime import datetime
from pathlib import Path

from utils.logger import log


class HealthCheck:
    def __init__(self, root: Path, memory, config: dict, self_config: dict):
        self.root = root
        self.memory = memory
        self.config = config
        self.self_config = self_config

    def run(self) -> dict:
        lines = [
            f"Project root    : {self.root}",
            f"Config loaded   : yes",
            f"Memory DB       : {Path(self.memory.db_path).exists()} ({self.memory.db_path})",
            f"Log file        : {self.config.get('log_file', str(self.root / '.laos' / 'logs' / 'laos.log'))}",
            f"Self-modify     : {self.self_config.get('enabled', False)}",
            f"Terminal allowed: {self.config.get('allow_terminal', False)}",
            f"Default mode    : {self.config.get('default_mode', 'A')}",
        ]

        deps = {
            'requests': 'requests',
            'mss': 'mss',
            'pillow': 'PIL',
            'pytesseract': 'pytesseract',
            'pyautogui': 'pyautogui',
            'pywinauto': 'pywinauto',
        }
        lines.append('Dependencies:')
        for name, module in deps.items():
            lines.append(f"  {name}: {self._check_dependency(module)}")

        backup_dir = self.root / ".laos" / "backups"
        backups = [entry for entry in backup_dir.glob("*") if entry.is_file()] if backup_dir.exists() else []
        lines.append(f"Backups         : {len(backups)} in .laos/backups/")
        if backups:
            latest = max(backups, key=lambda p: p.stat().st_mtime)
            lines.append(f"Last backup     : {latest.name} ({datetime.fromtimestamp(latest.stat().st_mtime)})")

        protected = self.self_config.get("protected_paths", [])
        if protected:
            lines.append(f"Protected files : {len(protected)}")

        log("Health check completed", "DEBUG")
        return {"ok": True, "result": "\n".join(lines), "display": True}

    @staticmethod
    def _check_dependency(module_name: str) -> str:
        if importlib.util.find_spec(module_name) is not None:
            return "installed"
        return "missing"
