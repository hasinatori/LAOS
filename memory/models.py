from dataclasses import dataclass
from datetime import datetime


@dataclass
class MemoryEntry:
    key: str
    value: str
    created_at: str

    @classmethod
    def now(cls, key: str, value: str) -> "MemoryEntry":
        return cls(key=key, value=value, created_at=datetime.now().isoformat())
