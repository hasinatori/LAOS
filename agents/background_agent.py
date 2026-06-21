import threading
import time

from utils.logger import log


class BackgroundAgent:
    """Phase 4 – optional background agent loop."""

    def __init__(self):
        self._thread = None
        self._stop_event = threading.Event()

    def run(self, action: dict) -> dict:
        op = action.get("action", "status")

        if op == "start":
            if self._thread and self._thread.is_alive():
                return {"ok": True, "result": "Background agent already running"}
            self._stop_event.clear()
            self._thread = threading.Thread(target=self._loop, daemon=True)
            self._thread.start()
            return {"ok": True, "result": "Background agent started"}

        if op == "stop":
            if not self._thread or not self._thread.is_alive():
                return {"ok": True, "result": "Background agent not running"}
            self._stop_event.set()
            self._thread.join(timeout=5)
            return {"ok": True, "result": "Background agent stopped"}

        if op == "status":
            running = bool(self._thread and self._thread.is_alive())
            return {"ok": True, "result": f"Background agent running: {running}"}

        return {"ok": False, "error": f"Unknown background action: {op}"}

    def _loop(self) -> None:
        log("Background agent loop started", "INFO")
        while not self._stop_event.is_set():
            log("Background agent heartbeat", "DEBUG")
            time.sleep(5)
        log("Background agent loop stopped", "INFO")
