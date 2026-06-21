from vision.ocr import OCR
from vision.screen import ScreenCapture


class VisionAgent:
    def __init__(self):
        self.ocr = OCR()
        self.screen = ScreenCapture()

    def run(self, action: dict) -> dict:
        op = action.get("action", "")
        data = action.get("data", {})

        if op in ("capture", "screenshot"):
            output = data.get("output") or data.get("path") or "screenshot.png"
            return self.screen.capture(output)

        if op in ("ocr", "read_text"):
            path = data.get("path", "")
            return self.ocr.read(path)

        return {"ok": False, "error": f"Unknown vision action: {op}"}
