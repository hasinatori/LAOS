import threading

from utils.logger import log


class VoiceAgent:
    """Phase 4 – placeholder voice agent support."""

    def __init__(self):
        self._listening = False
        self._thread = None

    def run(self, action: dict) -> dict:
        op = action.get("action", "status")

        if op == "start":
            if self._listening:
                return {"ok": True, "result": "Voice agent already running"}
            self._listening = True
            self._thread = threading.Thread(target=self._listen_loop, daemon=True)
            self._thread.start()
            return {"ok": True, "result": "Voice agent started"}

        if op == "stop":
            if not self._listening:
                return {"ok": True, "result": "Voice agent not running"}
            self._listening = False
            if self._thread:
                self._thread.join(timeout=5)
            return {"ok": True, "result": "Voice agent stopped"}

        if op == "status":
            return {"ok": True, "result": f"Voice listening: {self._listening}"}

        return {"ok": False, "error": f"Unknown voice action: {op}"}

    def _listen_loop(self) -> None:
        log("Voice agent loop started", "INFO")
        while self._listening:
            log("Voice agent heartbeat", "DEBUG")
            self._sleep(5)
        log("Voice agent loop stopped", "INFO")

    def _sleep(self, seconds: int) -> None:
        try:
            import time
            time.sleep(seconds)
        except Exception:
            pass
