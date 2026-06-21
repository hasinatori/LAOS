import shutil
from datetime import datetime
from pathlib import Path

from utils.logger import log


class BackupStore:
    def __init__(self, root: Path):
        self.root = root
        self.backup_dir = root / ".laos" / "backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def create(self, source: Path) -> str:
        rel = source.relative_to(self.root).as_posix().replace("/", "_")
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_id = f"{stamp}_{rel}"
        dest = self.backup_dir / backup_id
        shutil.copy2(source, dest)
        log(f"Backup created: {backup_id}", "INFO")
        return backup_id

    def list_backups(self, file_hint: str = "") -> list[str]:
        entries = sorted(self.backup_dir.iterdir(), reverse=True)
        if file_hint:
            hint = file_hint.replace("/", "_").replace("\\", "_")
            entries = [e for e in entries if hint in e.name]
        return [e.name for e in entries if e.is_file()]

    def restore(self, backup_id: str, target: Path) -> None:
        source = self.backup_dir / backup_id
        if not source.is_file():
            raise FileNotFoundError(f"Backup not found: {backup_id}")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        log(f"Restored {target} from {backup_id}", "INFO")
