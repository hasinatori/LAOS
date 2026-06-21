import re

from agents.planner_agent import PlannerAgent
from self_modify.engine import SelfModifyEngine


class Planner:
    def __init__(self, planner_agent: PlannerAgent | None = None):
        self.planner_agent = planner_agent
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
  plan <task>                   – Aufgabe in ausführbare Aktionen zerlegen
  task <task>                   – Synonym für plan
  execute <kommando>            – Shell-Befehl ausführen
  screenshot [pfad]             – Bildschirmfoto aufnehmen
  ocr <bilddatei>               – Text aus Bild extrahieren
  click <x> <y>                 – Maus-Klick an Position ausführen
  overlay show                  – Desktop-Overlay anzeigen
  background start|stop|status  – Background-Agent steuern
  voice start|stop|status       – Voice-Agent steuern
  web fetch <url>               – HTTP GET ausführen
  fetch <url>                   – HTTP GET ausführen (Alias)
  web open <url>                – URL im Browser öffnen
  browser open <url>            – URL im Browser öffnen (Alias)
  system status                 – System- und Backup-Informationen
  system cleanup [tage]         – alte Backups aufräumen
  remember <key> = <wert>       – ins Gedächtnis speichern
  recall <key>                  – aus Gedächtnis abrufen
  mode                          – aktuellen Modus anzeigen
  exit / quit                   – beenden

Self-Modify (nur innerhalb des LAOS-Worktrees):
  self list [ordner]            – Projektdateien anzeigen
  self read <pfad>              – Quellcode lesen
  self patch <pfad> |||alt|||neu||| – Code patchen (Allow + Backup)
  self preview <pfad> |||alt|||neu||| – Patch-Vorschau ohne Ausführung
  self propose <pfad> |||alt|||neu||| – Patch-Vorschau als Vorschlag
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

        if lower.startswith(("execute ", "executor ")):
            command = text.split(maxsplit=1)[1] if " " in text else ""
            return [{"type": "executor", "action": "exec", "data": {"command": command}}]

        if lower.startswith(("screenshot", "vision capture")):
            path = text.split(maxsplit=1)[1] if " " in text else "screenshot.png"
            return [{"type": "vision", "action": "capture", "data": {"output": path}}]

        if lower.startswith(("ocr ", "vision ocr ")):
            path = text.split(maxsplit=1)[1] if " " in text else ""
            return [{"type": "vision", "action": "ocr", "data": {"path": path}}]

        if lower.startswith("click "):
            parts = text.split()
            if len(parts) < 3:
                return [{"type": "meta", "action": "error", "data": "Usage: click <x> <y>"}]
            try:
                x = int(parts[1])
                y = int(parts[2])
            except ValueError:
                return [{"type": "meta", "action": "error", "data": "Coordinates must be integers"}]
            return [{"type": "windows", "action": "click", "data": {"x": x, "y": y}}]

        if lower.startswith("overlay show"):
            return [{"type": "overlay", "action": "show", "data": {"message": "LAOS Overlay"}}]

        if lower.startswith("background "):
            command = lower.split(maxsplit=1)[1]
            return [{"type": "background", "action": command, "data": {}}]

        if lower.startswith("voice "):
            command = lower.split(maxsplit=1)[1]
            return [{"type": "voice", "action": command, "data": {}}]

        if lower.startswith("web fetch "):
            parts = text.split(maxsplit=2)
            url = parts[2] if len(parts) > 2 else ""
            return [{"type": "web", "action": "fetch", "data": {"url": url}}]
        if lower.startswith("fetch "):
            url = text.split(maxsplit=1)[1] if " " in text else ""
            return [{"type": "web", "action": "fetch", "data": {"url": url}}]

        if lower.startswith("web open "):
            parts = text.split(maxsplit=2)
            url = parts[2] if len(parts) > 2 else ""
            return [{"type": "web", "action": "open", "data": {"url": url}}]
        if lower.startswith("browser open "):
            parts = text.split(maxsplit=2)
            url = parts[2] if len(parts) > 2 else ""
            return [{"type": "web", "action": "open", "data": {"url": url}}]

        if lower.startswith(("system status", "system info", "optimize", "optimization")):
            return [{"type": "system", "action": "status", "data": {}}]

        if lower.startswith("system cleanup"):
            parts = text.split(maxsplit=2)
            days = parts[2] if len(parts) > 2 else "30"
            return [{"type": "system", "action": "cleanup_backups", "data": {"days": days}}]

        if lower.startswith(("plan ", "task ", "decompose ")):
            return self._create_plan_actions(text)

        return [{"type": "meta", "action": "echo", "data": text}]

    def _create_plan_actions(self, text: str) -> list[dict]:
        if not self.planner_agent:
            return [{"type": "meta", "action": "error", "data": "Planner agent not initialized."}]

        plan_result = self.planner_agent.run({"action": "plan", "data": {"text": text}})
        if not plan_result.get("ok"):
            return [{"type": "meta", "action": "error", "data": plan_result.get("error", "Planner failed")}]

        actions = plan_result.get("actions")
        if isinstance(actions, list) and actions:
            return actions

        if plan_result.get("result"):
            return [{"type": "meta", "action": "echo", "data": plan_result["result"]}]

        return [{"type": "meta", "action": "error", "data": "Planner could not generate actions."}]

    def _parse_self(self, text: str) -> list[dict]:
        lower = text.lower()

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

        if lower.startswith(("self preview ", "self patch ", "self propose ")):
            patch_data = SelfModifyEngine.parse_patch_payload(text)
            if patch_data:
                return [{
                    "type": "self",
                    "action": "preview" if patch_data.get("preview") else "patch",
                    "data": patch_data,
                }]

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
