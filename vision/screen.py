from pathlib import Path

from utils.logger import log


def _load_mss():
    try:
        import mss
    except Exception as exc:
        log(f"Unable to load mss: {exc}", "DEBUG")
        return None
    return mss


def _load_pyautogui():
    try:
        import pyautogui
    except Exception as exc:
        log(f"Unable to load pyautogui: {exc}", "DEBUG")
        return None
    return pyautogui


def _create_placeholder_image(path: Path) -> bool:
    try:
        from PIL import Image
    except Exception as exc:
        log(f"Unable to load PIL for placeholder screenshot: {exc}", "DEBUG")
        return False

    try:
        image = Image.new("RGB", (800, 600), (40, 40, 40))
        image.save(path)
        return True
    except Exception as exc:
        log(f"Unable to create placeholder screenshot: {exc}", "WARNING")
        return False


class ScreenCapture:
    """Phase 2 – mss screenshot capture."""

    def capture(self, output_path: str = "screenshot.png") -> dict:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        mss = _load_mss()
        if mss is not None:
            try:
                with mss.mss() as sct:
                    screenshot = sct.shot(output=str(path))
                return {"ok": True, "result": f"Captured screenshot to {screenshot}", "path": str(path)}
            except Exception as exc:
                log(f"mss screenshot failed: {exc}", "WARNING")

        pyautogui = _load_pyautogui()
        if pyautogui is not None:
            try:
                pyautogui.screenshot(str(path))
                return {"ok": True, "result": f"Captured screenshot to {path}", "path": str(path)}
            except Exception as exc:
                log(f"pyautogui screenshot failed: {exc}", "WARNING")

        if _create_placeholder_image(path):
            return {"ok": True, "result": f"Created placeholder screenshot at {path}", "path": str(path)}

        return {
            "ok": False,
            "error": "Screenshot is unavailable: install/configure mss or pyautogui with a graphical display, or run in an environment with X11/Wayland.",
        }
