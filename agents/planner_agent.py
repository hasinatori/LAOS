import re


def _strip_quotes(value: str) -> str:
    return value.strip().strip('"').strip("'")


class PlannerAgent:
    """Phase 3 – multi-step task decomposition via simple pattern matching."""

    def run(self, action: dict) -> dict:
        text = action.get("data", {}).get("text", "").strip()
        if not text:
            return {"ok": False, "error": "No task description provided."}

        create_file = re.search(
            r"(?:create|write) file\s+['\"]?(.+?)['\"]?\s+with content\s+(.+)$",
            text,
            re.IGNORECASE,
        )
        if create_file:
            path = _strip_quotes(create_file.group(1))
            content = _strip_quotes(create_file.group(2))
            return {
                "ok": True,
                "result": f"Planned file creation and content write for {path}.",
                "actions": [
                    {"type": "file", "action": "create", "data": {"path": path}},
                    {"type": "file", "action": "write", "data": {"path": path, "content": content}},
                ],
                "display": True,
            }

        append_file = re.search(
            r"append(?: to)? file\s+['\"]?(.+?)['\"]?\s+with content\s+(.+)$",
            text,
            re.IGNORECASE,
        )
        if append_file:
            path = _strip_quotes(append_file.group(1))
            content = _strip_quotes(append_file.group(2))
            return {
                "ok": True,
                "result": f"Planned append to {path}.",
                "actions": [
                    {"type": "file", "action": "append", "data": {"path": path, "content": content}},
                ],
                "display": True,
            }

        delete_file = re.search(
            r"(?:delete|remove) file\s+['\"]?(.+?)['\"]?$",
            text,
            re.IGNORECASE,
        )
        if delete_file:
            path = _strip_quotes(delete_file.group(1))
            return {
                "ok": True,
                "result": f"Planned deletion of {path}.",
                "actions": [
                    {"type": "file", "action": "delete", "data": {"path": path}},
                ],
                "display": True,
            }

        create_directory = re.search(
            r"(?:create|make) directory\s+['\"]?(.+?)['\"]?$",
            text,
            re.IGNORECASE,
        )
        if create_directory:
            path = _strip_quotes(create_directory.group(1))
            return {
                "ok": True,
                "result": f"Planned directory creation for {path}.",
                "actions": [
                    {"type": "file", "action": "mkdir", "data": {"path": path}},
                ],
                "display": True,
            }

        return {
            "ok": False,
            "error": (
                "PlannerAgent could not decompose that task. Supported patterns: "
                "create file <path> with content <text>, append file <path> with content <text>, "
                "delete file <path>, create directory <path>"
            ),
        }
