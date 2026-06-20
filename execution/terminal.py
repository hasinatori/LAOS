import subprocess

from utils.logger import log


class TerminalExecutor:
    def __init__(self, enabled: bool = False):
        self.enabled = enabled

    def run(self, action: dict) -> dict:
        if not self.enabled:
            return {"ok": False, "error": "Terminal disabled in config (allow_terminal=false)"}

        command = action.get("data", {}).get("command", "").strip()
        if not command:
            return {"ok": False, "error": "No command specified"}

        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
            )
            output = result.stdout or result.stderr or "(no output)"
            return {
                "ok": result.returncode == 0,
                "result": output.strip(),
                "returncode": result.returncode,
            }
        except subprocess.TimeoutExpired:
            return {"ok": False, "error": "Command timed out (30s)"}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}
