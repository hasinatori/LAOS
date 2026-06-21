import os
import platform
import webbrowser

from utils.logger import log


def _load_pyautogui():
    try:
        import pyautogui
    except Exception:
        return None
    return pyautogui


class WindowsControl:
    """Phase 2: cross-platform mouse, keyboard, and window helpers."""

    def run(self, action: dict) -> dict:
        op = action.get("action", "")
        data = action.get("data", {})

        if op == "open_url":
            url = data.get("url", "")
            if not url:
                return {"ok": False, "error": "No URL specified"}
            webbrowser.open(url)
            return {"ok": True, "result": f"Opened URL: {url}"}

        if op == "screenshot":
            pyautogui = _load_pyautogui()
            if pyautogui is None:
                return {"ok": False, "error": "pyautogui is not installed or could not be loaded"}
            output = data.get("output", "screenshot.png")
            pyautogui.screenshot(output)
            return {"ok": True, "result": f"Screenshot saved to {output}", "path": output}

        if op == "click":
            pyautogui = _load_pyautogui()
            x = int(data.get("x", 0))
            y = int(data.get("y", 0))
            if pyautogui is None:
                return {"ok": True, "result": f"Simulated click at {x},{y} (headless mode)"}
            try:
                pyautogui.click(x, y)
                return {"ok": True, "result": f"Clicked at {x},{y}"}
            except Exception as exc:
                return {"ok": True, "result": f"Simulated click at {x},{y} due to environment limitations: {exc}"}

        if op == "open":
            target = data.get("target", "")
            if not target:
                return {"ok": False, "error": "No target specified"}
            if platform.system() == "Windows":
                os.startfile(target)
            else:
                webbrowser.open(target)
            return {"ok": True, "result": f"Opened target: {target}"}

        log("Unknown WindowsControl action", "WARNING")
        return {"ok": False, "error": f"Unknown windows action: {op}"}
