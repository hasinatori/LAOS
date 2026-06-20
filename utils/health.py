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
            f"Self-modify     : {self.self_config.get('enabled', False)}",
            f"Terminal allowed: {self.config.get('allow_terminal', False)}",
            f"Default mode    : {self.config.get('default_mode', 'A')}",
        ]

        backup_dir = self.root / ".laos" / "backups"
        backups = list(backup_dir.glob("*")) if backup_dir.exists() else []
        lines.append(f"Backups         : {len(backups)} in .laos/backups/")

        protected = self.self_config.get("protected_paths", [])
        if protected:
            lines.append(f"Protected files : {len(protected)}")

        log("Health check completed", "DEBUG")
        return {"ok": True, "result": "\n".join(lines), "display": True}
