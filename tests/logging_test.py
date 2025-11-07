"""Simple test harness for the queue-based logging system.

Run this script to exercise logging from multiple threads and asyncio tasks.

It creates a temporary logs/test.log and writes many messages concurrently.
"""

import asyncio
import logging
import os
import threading
import time

from src.logging_config import configure_logging, shutdown_logging, get_logger


def thread_worker(name: str, count: int = 100):
    logger = get_logger(f"thread-worker.{name}")
    for i in range(count):
        logger.info("thread %s message %d", name, i)
        time.sleep(0.001)


async def async_worker(name: str, count: int = 100):
    logger = get_logger(f"async-worker.{name}")
    for i in range(count):
        logger.info("async %s message %d", name, i)
        await asyncio.sleep(0.001)


def main():
    log_path = os.path.join(os.path.dirname(__file__), "..", "logs", "test.log")
    log_path = os.path.abspath(log_path)
    listener, q = configure_logging(log_path, level=logging.DEBUG)

    try:
        # start some threads
        threads = [
            threading.Thread(target=thread_worker, args=(str(i),), name=f"T{i}")
            for i in range(4)
        ]
        for t in threads:
            t.start()

        # run some async tasks
        async def run_async():
            await asyncio.gather(*(async_worker(str(i), 100) for i in range(4)))

        asyncio.run(run_async())

        for t in threads:
            t.join()

        print("Finished logging; check", log_path)
    finally:
        shutdown_logging(listener)


if __name__ == "__main__":
    main()
