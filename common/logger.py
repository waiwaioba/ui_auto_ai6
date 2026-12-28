from __future__ import annotations

import sys
from pathlib import Path

from loguru import logger

from common.paths import LOG_FILE

_LOG_FORMAT = (
    "{time:YYYY-MM-DD HH:mm:ss.SSS} | {level:<8} | "
    "{name}:{function}:{line} | [{extra[test_id]}] {message}"
)
_configured: tuple[str, Path] | None = None


def configure_logging(level: str = "INFO", log_file: Path = LOG_FILE) -> None:
    """Configure one console sink and one rotating UTF-8 file sink."""
    global _configured
    key = (level.upper(), Path(log_file).resolve())
    if _configured == key:
        return

    log_file = Path(log_file)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    # Loguru has no handler-discovery API. Removing only its own sinks keeps
    # repeated configuration in one process deterministic.
    logger.remove()
    logger.configure(extra={"test_id": "-"})
    logger.add(
        sys.stderr,
        level=key[0],
        format=_LOG_FORMAT,
        colorize=None,
        backtrace=True,
        diagnose=False,
    )
    logger.add(
        str(log_file),
        level=key[0],
        format=_LOG_FORMAT,
        rotation="10 MB",
        retention="14 days",
        compression="zip",
        encoding="utf-8",
        backtrace=True,
        diagnose=False,
    )
    _configured = key
