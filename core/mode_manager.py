class ModeManager:
    MODES = {
        "A": "general",
        "B": "automation",
        "C": "task",
        "D": "optimize",
        "E": "self_modify",
    }

    def __init__(self, default: str = "A"):
        self.default = default
        self.current = default

    def select(self, user_input: str, context: list) -> str:
        text = user_input.lower()

        if any(kw in text for kw in ("optimize", "optimier", "aufräumen", "cleanup")):
            self.current = "D"
        elif any(kw in text for kw in ("task", "aufgabe", "plan", "schritt")):
            self.current = "C"
        elif any(kw in text for kw in ("click", "klick", "fenster", "ui", "automatis")):
            self.current = "B"
        elif text.strip().lower().startswith("self ") or "patch" in text.lower():
            self.current = "E"
        else:
            self.current = self.default

        return self.current

    def label(self, mode: str) -> str:
        return self.MODES.get(mode, "unknown")
