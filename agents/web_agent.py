import webbrowser

try:
    import requests
except ImportError:  # pragma: no cover
    requests = None  # type: ignore


class WebAgent:
    """Phase 3 – web requests and browser automation."""

    def run(self, action: dict) -> dict:
        op = action.get("action", "")
        data = action.get("data", {})

        if op in ("fetch", "get"):
            url = data.get("url", "").strip()
            if not url:
                return {"ok": False, "error": "No URL specified for fetch"}
            if requests is None:
                return {"ok": False, "error": "requests library is not installed"}
            if not url.startswith(("http://", "https://")):
                url = "http://" + url
            try:
                response = requests.get(url, timeout=15)
                return {
                    "ok": True,
                    "result": response.text.strip()[:5000],
                }
            except Exception as exc:
                return {"ok": False, "error": str(exc)}

        if op in ("open", "open_url"):
            url = data.get("url", "").strip()
            if not url:
                return {"ok": False, "error": "No URL specified"}
            webbrowser.open(url)
            return {"ok": True, "result": f"Opened URL: {url}"}

        return {"ok": False, "error": f"Unknown web action: {op}"}
