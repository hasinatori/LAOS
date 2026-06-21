import logging
import sys
from pathlib import Path

_LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
}

_configured = False
_logger = None


def setup(level: str = "INFO", log_path: str | None = None) -> None:
    global _configured, _logger
    if _configured:
        return

    handlers = [logging.StreamHandler(sys.stdout)]
    if log_path:
        log_file = Path(log_path)
        log_file.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))

    logging.basicConfig(
        level=_LEVELS.get(level.upper(), logging.INFO),
        format="[%(asctime)s] %(levelname)s %(message)s",
        datefmt="%H:%M:%S",
        handlers=handlers,
    )
    _logger = logging.getLogger("laos")
    _configured = True


def log(msg: str, level: str = "INFO") -> None:
    setup()
    logger = _logger or logging.getLogger("laos")
    getattr(logger, level.lower(), logger.info)(msg)
