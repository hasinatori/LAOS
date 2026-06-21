RISK_LEVELS = {
    0: "auto",
    1: "auto",
    2: "log",
    3: "confirm_optional",
    4: "allow_required",
    5: "strict_allow_required",
}


class RiskEngine:
    def __init__(self, protected_paths: list[str] | None = None):
        self.protected_paths = {p.replace("\\", "/") for p in (protected_paths or [])}

    def evaluate(self, action: dict) -> int:
        action_type = action.get("type", "")
        op = action.get("action", "")

        if action_type == "self":
            if op == "patch":
                path = action.get("data", {}).get("path", "").replace("\\", "/")
                if path.lstrip("./") in self.protected_paths:
                    return 5
                return 5
            if op == "preview":
                return 1
            if op == "rollback":
                return 4
            return 1

        if action_type == "terminal":
            return 5
        if action_type == "process":
            return 4
        if action_type == "file" and op in ("delete", "move"):
            return 3
        if action_type == "windows":
            return 3
        if action_type == "memory":
            return 1
        if action_type == "system":
            return 5
        return 1

    def label(self, level: int) -> str:
        return RISK_LEVELS.get(level, "unknown")

    def is_protected_self_patch(self, action: dict) -> bool:
        if action.get("type") != "self" or action.get("action") != "patch":
            return False
        path = action.get("data", {}).get("path", "").replace("\\", "/").lstrip("./")
        return path in self.protected_paths
