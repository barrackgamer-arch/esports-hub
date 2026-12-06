"""
Disclaimer: Made by DeepSeek

Shared logger for the Esports project. Console-only (no file output).

Usage:
    from logger import get_logger
    log = get_logger(__name__)

    log.info("User %s logged in", user.username)
    log.warning("Slow query: %.2fs", elapsed)
    log.error("Profile missing for user %s", user.pk)
    log.critical("Database unreachable")
"""

import logging
import os
import sys


# --------------------------------------------------------------------------- #
# Colors (ANSI). Each level gets its own shade.
# --------------------------------------------------------------------------- #
class Color:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    GREY    = "\033[90m"   # INFO
    YELLOW  = "\033[33m"   # WARNING
    RED     = "\033[31m"   # ERROR
    MAGENTA = "\033[35m"   # CRITICAL
    CYAN    = "\033[36m"   # DEBUG
    WHITE   = "\033[97m"


LEVEL_COLORS = {
    logging.DEBUG:    Color.CYAN,
    logging.INFO:     Color.GREY,
    logging.WARNING:  Color.YELLOW,
    logging.ERROR:    Color.RED,
    logging.CRITICAL: Color.MAGENTA,
}

LEVEL_LABELS = {
    logging.DEBUG:    "DEBUG",
    logging.INFO:     "INFO",
    logging.WARNING:  "WARN",
    logging.ERROR:    "ERROR",
    logging.CRITICAL: "CRIT",
}


class ColorFormatter(logging.Formatter):
    """Console formatter: colored level + timestamp + module + message."""

    def format(self, record: logging.LogRecord) -> str:
        color = LEVEL_COLORS.get(record.levelno, Color.WHITE)
        label = LEVEL_LABELS.get(record.levelno, record.levelname)
        timestamp = self.formatTime(record, "%d/%m/%Y %H:%M:%S")

        prefix = (
            f"{Color.BOLD}{color}[{label:<5}]{Color.RESET} "
            f"{Color.GREY}{timestamp}{Color.RESET} "
            f"{Color.CYAN}{record.name}{Color.RESET}: "
        )

        message = record.getMessage()

        if record.exc_info:
            message += "\n" + self.formatException(record.exc_info)

        return prefix + message


# --------------------------------------------------------------------------- #
# Singleton logger — configured once, reused everywhere.
# --------------------------------------------------------------------------- #
_LOGGER_NAME = "esports"
_configured = False


def _configure_once() -> logging.Logger:
    global _configured
    logger = logging.getLogger(_LOGGER_NAME)

    if _configured:
        return logger

    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    logger.setLevel(level)

    # Guard against duplicate handlers if the module is imported twice
    if logger.handlers:
        _configured = True
        return logger

    console = logging.StreamHandler(sys.stdout)
    console.setLevel(level)
    console.setFormatter(ColorFormatter())
    logger.addHandler(console)

    # Avoid escalation to root, so it doesnt grab Django logger
    logger.propagate = False

    _configured = True
    return logger


def get_logger(name: str | None = None) -> logging.Logger:
    """Return the shared logger. Pass __name__ so lines show the module."""
    base = _configure_once()
    if name:
        return base.getChild(name)
    return base