from utils.logger import log


class RecoveryAgent:
    """Suggest recovery steps after failed actions."""

    def handle(self, result: dict, action: dict) -> dict | None:
        if result.get("ok"):
            return None

        error = result.get("error", "Unknown error")
        suggestions: list[str] = []
        action_type = action.get("type", "")
        op = action.get("action", "")

        if action_type == "self":
            if op == "patch":
                suggestions.extend([
                    "self backups",
                    "self rollback <backup_id> <path>",
                ])
            elif op == "rollback":
                suggestions.append("self backups")
        elif action_type == "file" and op in ("read", "write", "delete"):
            suggestions.append("Check path exists and permissions")
        elif action_type == "process":
            suggestions.append("Verify program name or full path")

        if not suggestions:
            log(f"Recovery: no suggestion for {action_type}/{op}", "DEBUG")
            return None

        hint = "Recovery: " + " | ".join(suggestions)
        log(hint, "INFO")
        return {"ok": False, "error": error, "recovery": hint}
