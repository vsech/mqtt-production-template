import asyncio
import logging
import signal
import sys
from typing import Any, Callable

import structlog

from app.core.config import settings

logger = structlog.get_logger()


def setup_logging():
    """Configures structured JSON logging."""
    logging.basicConfig(
        stream=sys.stdout,
        level=settings.LOG_LEVEL,
        format="%(message)s",
    )
    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.format_exc_info,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


class GracefulShutdown:
    """Handles SIGTERM and SIGINT to ensure graceful application exit."""

    def __init__(self, shutdown_callback: Callable[[], Any]):
        self.shutdown_callback = shutdown_callback
        self._loop = asyncio.get_running_loop()

    def start(self):
        for sig in (signal.SIGTERM, signal.SIGINT):
            try:
                self._loop.add_signal_handler(
                    sig, lambda: asyncio.create_task(self._handle_signal(sig))
                )
            except NotImplementedError:
                # signal handlers for asyncio can't be added in some environments/OS
                pass

    async def _handle_signal(self, sig: signal.Signals):
        logger.info("shutdown_signal_received", signal=sig.name)
        await self.shutdown_callback()
        sys.exit(0)
