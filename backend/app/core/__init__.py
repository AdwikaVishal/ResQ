from .config import settings
from .logging import configure_logging, get_logger

configure_logging()
logger = get_logger("resq.core")

__all__ = ["settings", "logger"]