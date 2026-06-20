import re

from self_modify.engine import SelfModifyEngine


class Planner:
    BASE_HELP = """
LAOS Befehle:
  help                          – diese Hilfe
  health                        – System-Diagnose
  ls [pfad]                     – Dateien auflisten
  read <datei>                  – Datei lesen
  write <datei> <inhalt>        – Datei schreiben
  create <datei>                – leere Datei erstellen
  delete <pfad>                 – Datei/Ordner löschen
  start <programm>              – Programm starten (Allow nötig)
  open <url>                    – URL im Browser öffnen
  remember <key> = <wert>       – ins Gedächtnis speichern
  recall <key>                  – aus Gedächtnis abrufen
  mode                          – aktuellen Modus anzeigen
  exit / quit                   – beenden

Self-Modify (nur innerhalb des LAOS-Worktrees):
  self list [ordner]            – Projektdateien anzeigen
  self read <pfad>              – Quellcode lesen
  self patch <pfad> |||alt|||neu||| – Code patchen (Allow + Backup)
  self validate [pfad]          – Python-Syntax prüfen
  self backups [datei]          – Backups auflisten
  self rollback <id> <pfad>     – Backup wiederherstellen
  self reload                   – Hinweis: Neustart nach Patch
""".strip()

    def create(self, user_input: str, mode: str) -> list[dict]:
        text = user_input.strip()
        lower = text.lower()

        if not text:
            return []

        if lower in ("help", "?", "hilfe"):
            return [{"type": "meta", "action": "help", "data": self.BASE_HELP}]

        if lower == "health":
            return [{"type": "meta", "action": "health", "data": {}}]

        if lower == "mode":
            return [{"type": "meta", "action": "mode", "data": mode}]

        if lower.startswith("self "):
            return self._parse_self(text)

        if lower.startswith(("ls", "list", "dir")):
            path = self._extract_path_after_keyword(text, ("ls", "list", "dir"))
            return [{"type": "file", "action": "list", "data": {"path": path or "."}}]

        if lower.startswith(("read ", "lese ", "lies ")):
            path = text.split(maxsplit=1)[1] if " " in text else ""
            return [{"type": "file", "action": "read", "data": {"path": path}}]

        if lower.startswith(("create ", "erstelle ")):
            path = text.split(maxsplit=1)[1] if " " in text else ""
            return [{"type": "file", "action": "create", "data": {"path": path}}]

        if lower.startswith(("delete ", "lösche ", "loesche ")):
            path = text.split(maxsplit=1)[1] if " " in text else ""
            return [{"type": "file", "action": "delete", "data": {"path": path}}]

        if lower.startswith(("write ", "schreibe ")):
            parts = text.split(maxsplit=2)
            if len(parts) < 3:
                return [{"type": "meta", "action": "error", "data": "Usage: write <file> <content>"}]
            return [{"type": "file", "action": "write", "data": {"path": parts[1], "content": parts[2]}}]

        if lower.startswith(("start ", "open ", "öffne ", "oeffne ", "launch ")):
            keyword = lower.split()[0]
            if keyword == "open" and ("http://" in lower or "https://" in lower):
                url = text.split(maxsplit=1)[1]
                return [{"type": "process", "action": "open_url", "data": {"url": url}}]
            target = text.split(maxsplit=1)[1] if " " in text else ""
            return [{"type": "process", "action": "start", "data": {"target": target}}]

        if lower.startswith(("remember ", "merke ")):
            payload = text.split(maxsplit=1)[1] if " " in text else ""
            if "=" in payload:
                key, value = payload.split("=", 1)
                return [{"type": "memory", "action": "store", "data": {"key": key.strip(), "value": value.strip()}}]
            return [{"type": "meta", "action": "error", "data": "Usage: remember <key> = <value>"}]

        if lower.startswith(("recall ", "erinnerung ")):
            key = text.split(maxsplit=1)[1] if " " in text else ""
            return [{"type": "memory", "action": "recall", "data": {"key": key}}]

        if lower.startswith("run "):
            command = text[4:].strip()
            return [{"type": "terminal", "action": "exec", "data": {"command": command}}]

        return [{"type": "meta", "action": "echo", "data": text}]

    def _parse_self(self, text: str) -> list[dict]:
        lower = text.lower()

        patch_data = SelfModifyEngine.parse_patch_payload(text)
        if patch_data:
            return [{"type": "self", "action": "patch", "data": patch_data}]

        if lower.startswith("self list") or lower.startswith("self tree"):
            rest = text.split(maxsplit=2)
            sub = rest[2] if len(rest) > 2 else "."
            return [{"type": "self", "action": "list", "data": {"path": sub}}]

        if lower.startswith("self read "):
            path = text[len("self read ") :].strip()
            return [{"type": "self", "action": "read", "data": {"path": path}}]

        if lower.startswith("self validate"):
            parts = text.split(maxsplit=2)
            path = parts[2] if len(parts) > 2 else "core/agent.py"
            return [{"type": "self", "action": "validate", "data": {"path": path}}]

        if lower.startswith("self backups"):
            parts = text.split(maxsplit=2)
            hint = parts[2] if len(parts) > 2 else ""
            return [{"type": "self", "action": "backups", "data": {"path": hint}}]

        if lower.startswith("self rollback "):
            parts = text.split(maxsplit=3)
            if len(parts) < 4:
                return [{"type": "meta", "action": "error", "data": "Usage: self rollback <backup_id> <path>"}]
            return [{
                "type": "self",
                "action": "rollback",
                "data": {"backup_id": parts[2], "path": parts[3]},
            }]

        if lower.strip() == "self reload":
            return [{"type": "self", "action": "reload", "data": {}}]

        return [{"type": "meta", "action": "error", "data": "Unknown self command. Type 'help'."}]

    def _extract_path_after_keyword(self, text: str, keywords: tuple) -> str | None:
        for kw in keywords:
            pattern = re.compile(rf"^{kw}\s+(.+)$", re.IGNORECASE)
            match = pattern.match(text)
            if match:
                return match.group(1).strip()
        return None
