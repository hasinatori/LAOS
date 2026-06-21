from pathlib import Path


def _load_ocr_modules():
    try:
        from PIL import Image
        import pytesseract
        return Image, pytesseract
    except Exception:
        return None, None


class OCR:
    """Phase 2 – pytesseract text extraction."""

    def read(self, image_path: str) -> dict:
        Image, pytesseract = _load_ocr_modules()
        if Image is None or pytesseract is None:
            return {"ok": False, "error": "OCR dependencies are not installed. Install pillow and pytesseract."}

        path = Path(image_path)
        if not path.is_file():
            return {"ok": False, "error": f"Image not found: {path}"}

        try:
            image = Image.open(path)
            text = pytesseract.image_to_string(image)
            return {"ok": True, "result": text.strip() or "(no text found)"}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}
