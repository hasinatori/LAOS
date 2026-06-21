import os
from datetime import datetime, timedelta
from pathlib import Path


class SystemOptimizer:
    """Phase 3 – system cleanup and optimization tasks."""

    def run(self, action: dict) -> dict:
        op = action.get("action", "status")
        data = action.get("data", {})
        root = Path.cwd()
        backup_dir = root / ".laos" / "backups"
        memory_file = root / "memory" / "db.sqlite"

        if op in ("status", "info"):
            backups = list(backup_dir.glob("*") if backup_dir.exists() else [])
            total_size = sum(f.stat().st_size for f in backups if f.is_file())
            return {
                "ok": True,
                "result": (
                    f"Root: {root}\n"
                    f"Backups: {len(backups)}\n"
                    f"Backup size: {total_size} bytes\n"
                    f"Memory DB exists: {memory_file.exists()}"
                ),
                "display": True,
            }

        if op in ("cleanup_backups", "cleanup"):
            days = int(data.get("days", 30))
            cutoff = datetime.now() - timedelta(days=days)
            removed = 0
            if backup_dir.exists():
                for entry in backup_dir.iterdir():
                    if not entry.is_file():
                        continue
                    if datetime.fromtimestamp(entry.stat().st_mtime) < cutoff:
                        entry.unlink()
                        removed += 1
            return {"ok": True, "result": f"Removed {removed} backups older than {days} days"}

        return {"ok": False, "error": f"Unknown system optimization action: {op}"}
