import os
import platform
import shutil
import subprocess
import webbrowser

from utils.logger import log


class ProcessManager:
    def run(self, action: dict) -> dict:
        op = action.get("action", "start")
        data = action.get("data", {})

        if op == "start":
            return self._start(data)
        if op == "open_url":
            return self._open_url(data)
        return {"ok": False, "error": f"Unknown process action: {op}"}

    def _start(self, data: dict) -> dict:
        target = data.get("target", "").strip()
        if not target:
            return {"ok": False, "error": "No target specified"}

        system = platform.system()
        try:
            if system == "Windows":
                proc = subprocess.Popen(["cmd", "/c", "start", "", target], shell=False)
            elif system == "Darwin":
                proc = subprocess.Popen(["open", target], shell=False)
            else:
                opener = shutil.which("xdg-open")
                if os.path.exists(target):
                    if opener:
                        proc = subprocess.Popen([opener, target], shell=False)
                    else:
                        proc = subprocess.Popen([target], shell=False)
                else:
                    proc = subprocess.Popen(target, shell=True)

            log(f"Started process for: {target}", "INFO")
            return {"ok": True, "result": f"Started: {target}", "pid": proc.pid}
        except FileNotFoundError:
            return {"ok": False, "error": f"Unable to start target: {target}"}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def _open_url(self, data: dict) -> dict:
        url = data.get("url", "")
        if not url:
            return {"ok": False, "error": "No URL specified"}
        webbrowser.open(url)
        return {"ok": True, "result": f"Opened URL: {url}"}
