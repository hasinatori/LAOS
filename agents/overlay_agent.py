class OverlayAgent:
    """Phase 4 – desktop overlay agent."""

    def run(self, action: dict) -> dict:
        op = action.get("action", "show")
        data = action.get("data", {})

        if op == "show":
            message = data.get("message", "LAOS Overlay")
            try:
                from ui.overlay import launch
                launch(message)
                return {"ok": True, "result": f"Overlay shown: {message}"}
            except Exception as exc:
                return {
                    "ok": True,
                    "result": f"Overlay not available in this environment. Fallback message: {message}",
                }

        return {"ok": False, "error": f"Unknown overlay action: {op}"}
