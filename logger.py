"""
logger.py - Centralized debug/logging system for Crafted Depths.

Usage:
    from logger import get_logger
    log = get_logger(__name__)
    log.info("Something happened")
    log.warning("Unexpected value: %s from %s", value, source)
    log.error("Crash info")

Debug/environment notes:
  - DEBUG_MODE = False is the default: the app only writes meaningful events
    (crafted, purchase, save/load, warnings, errors) to crafted_depths.log.
  - Set DEBUG_MODE = True for verbose, per-action tracing while developing.
"""
import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

DEBUG_MODE: bool = False  # True = verbose per-action tracing (dev only)

LOG_FILE = Path(__file__).parent / "crafted_depths.log"
_initialized = False


def _setup_root_logger() -> None:
    global _initialized
    if _initialized:
        return
    _initialized = True

    effective_level = logging.DEBUG if DEBUG_MODE else logging.INFO

    root = logging.getLogger("crafted_depths")
    root.setLevel(effective_level)
    root.propagate = False

    fmt = logging.Formatter(
        fmt="%(asctime)s [%(levelname)-8s] %(name)s | %(message)s",
        datefmt="%H:%M:%S",
    )

    # Console — warnings+ in normal play, full trace in dev
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.DEBUG if DEBUG_MODE else logging.WARNING)
    ch.setFormatter(fmt)
    root.addHandler(ch)

    # Rotating file — same threshold as the logger, so normal play only
    # records meaningful INFO/WARNING/ERROR events (not every tick/action).
    fh = RotatingFileHandler(
        LOG_FILE, maxBytes=2 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    fh.setLevel(effective_level)
    fh.setFormatter(fmt)
    root.addHandler(fh)

    root.info("Logger initialized. DEBUG_MODE=%s | log file: %s", DEBUG_MODE, LOG_FILE)


def get_logger(name: str) -> logging.Logger:
    """
    Return a child logger under the 'crafted_depths' namespace.
    Pass __name__ as the argument for automatic module labelling.
    """
    _setup_root_logger()
    # Strip leading package prefix for cleaner names
    short = name.replace("crafted_depths.", "").replace("__main__", "main")
    return logging.getLogger(f"crafted_depths.{short}")
