import logging
from logging.handlers import RotatingFileHandler

from app.config import LOG_DIR, LOG_LEVEL


def setup_logging():
    """Configure console and rotating file logging (logs/app.log)."""
    root = logging.getLogger()
    if getattr(root, "_sc_configured", False):
        return
    LOG_DIR.mkdir(exist_ok=True)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    file_handler = RotatingFileHandler(
        LOG_DIR / "app.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)

    root.setLevel(LOG_LEVEL)
    root.addHandler(console)
    root.addHandler(file_handler)
    root._sc_configured = True