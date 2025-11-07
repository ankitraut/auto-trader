"""
Thread- and asyncio-friendly logging setup using a queue + QueueListener.

Usage:
    from src.logging_config import configure_logging, shutdown_logging

    listener, q = configure_logging('logs/app.log')
    logger = logging.getLogger('my.trader')
    logger.info('hello')
    shutdown_logging(listener)

Design:
- Uses queue.Queue (or multiprocessing.Queue optionally) and logging.handlers.QueueHandler so
  all threads / asyncio tasks can emit to the queue cheaply.
- A single QueueListener runs in a background thread and writes to a RotatingFileHandler
  and stdout handler. That centralizes IO and avoids interleaved writes.

This file intentionally avoids global side-effects; call configure_logging() early in your
application startup.
"""

from __future__ import annotations

import logging
import logging.handlers
import os
import queue as _queue
import sys
from typing import Optional, Tuple

try:
    import multiprocessing
except Exception:  # pragma: no cover - very defensive
    multiprocessing = None


def _ensure_log_dir(path: str) -> None:
    directory = os.path.dirname(path) or "."
    os.makedirs(directory, exist_ok=True)


def configure_logging(
    log_file: str = "logs/app.log",
    level: int = logging.INFO,
    max_bytes: int = 10 * 1024 * 1024,
    backup_count: int = 5,
    use_multiprocess: bool = False,
) -> Tuple[logging.handlers.QueueListener, object]:
    """
    Configure and start a queue-based logging system.

    Returns a tuple (listener, queue) where `listener` is a QueueListener you should
    call `stop()` on via `shutdown_logging(listener)` when your process is shutting down.

    Parameters
    - log_file: path to the rotating log file. Directory will be created if needed.
    - level: root logger level.
    - max_bytes, backup_count: rotation for file handler.
    - use_multiprocess: if True and multiprocessing is available, uses multiprocessing.Queue.
      For typical async + multi-threaded apps, keep this False. Use True only if you expect
      logging from child processes (multiprocessing).
    """
    _ensure_log_dir(log_file)

    # Create the queue - thread-safe queue by default, or multiprocessing queue if requested
    if use_multiprocess and multiprocessing is not None:
        q: object = multiprocessing.Queue(-1)
    else:
        q = _queue.Queue()

    # Create handlers that the listener will own (these do the actual IO)
    formatter = logging.Formatter(
        "%(asctime)s %(levelname)-8s [%(processName)s:%(threadName)s] %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.handlers.RotatingFileHandler(
        filename=log_file,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(level)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(level)

    # Create a QueueListener which will read records from the queue and handle them
    # using the real handlers above. The listener runs in its own thread when started.
    listener = logging.handlers.QueueListener(
        q, file_handler, console_handler, respect_handler_level=True
    )

    # Configure root logger to send records to the queue via QueueHandler
    root = logging.getLogger()
    root.setLevel(level)

    # Remove existing handlers on root to avoid duplicate logs when re-configuring.
    # Keep this minimal: when called multiple times it won't keep stacking handlers.
    for h in list(root.handlers):
        root.removeHandler(h)

    queue_handler = logging.handlers.QueueHandler(q)
    queue_handler.setLevel(level)
    root.addHandler(queue_handler)

    # Start the listener. It will run in a background thread and process log records.
    listener.start()

    return listener, q


def shutdown_logging(
    listener: logging.handlers.QueueListener, timeout: Optional[float] = None
) -> None:
    """
    Stop the QueueListener and flush handlers. Call this during shutdown to ensure
    all queued records are processed.

    timeout is forwarded to QueueListener.stop() (seconds). None means block until done.
    """
    if listener is None:
        return
    try:
        listener.stop()
    except Exception:
        # Best-effort shutdown; we don't want to raise during application teardown.
        pass


# Convenience helper used by callers that just want a ready logger
def get_logger(name: Optional[str] = None) -> logging.Logger:
    """Return a logger for `name` configured to propagate to the queue-based root logger."""
    return logging.getLogger(name)
