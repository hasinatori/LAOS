import shlex
import subprocess
import webbrowser


class ExecutorAgent:
    """Phase 3 – dedicated execution sub-agent."""

    def run(self, action: dict) -> dict:
        op = action.get("action", "exec")
        data = action.get("data", {})

        if op in ("exec", "run", "command"):
            command = data.get("command", "").strip()
            if not command:
                return {"ok": False, "error": "No command specified"}
            try:
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                output = result.stdout.strip() or result.stderr.strip() or "(no output)"
                return {"ok": result.returncode == 0, "result": output, "returncode": result.returncode}
            except subprocess.TimeoutExpired:
                return {"ok": False, "error": "Command timed out"}
            except Exception as exc:
                return {"ok": False, "error": str(exc)}

        if op in ("open", "open_url"):
            target = data.get("target", data.get("url", "")).strip()
            if not target:
                return {"ok": False, "error": "No target specified"}
            if target.startswith("http://") or target.startswith("https://"):
                webbrowser.open(target)
                return {"ok": True, "result": f"Opened URL: {target}"}
            return {"ok": False, "error": f"Unsupported executor open target: {target}"}

        return {"ok": False, "error": f"Unknown executor action: {op}"}
