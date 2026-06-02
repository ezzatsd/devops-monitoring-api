import asyncio
import logging
import time

import httpx

from models import Server

logger = logging.getLogger(__name__)


class HealthChecker:
    """Checks the health of servers over HTTP."""

    def __init__(self, timeout: float = 5.0, degraded_threshold_ms: float = 500.0):
        self.timeout = timeout
        self.degraded_threshold_ms = degraded_threshold_ms

    async def check(self, server: Server) -> Server:
        """Check a single server's health endpoint.

        Updates server.status in-place and returns the server.

        Status rules:
          UP        - HTTP 200 and response_time <= threshold
          DEGRADED  - HTTP 200 but slow, OR non-200 response
          DOWN      - connection error or timeout
        """
        url = f"{server.base_url()}/health"
        start = time.perf_counter()

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url)
        except httpx.RequestError as error:
            server.status = "DOWN"
            logger.warning("Health check failed for %s: %s", server.name, error)
            return server

        elapsed_ms = (time.perf_counter() - start) * 1000

        if response.status_code == 200 and elapsed_ms <= self.degraded_threshold_ms:
            server.status = "UP"
        else:
            server.status = "DEGRADED"

        logger.info(
            "Health check for %s returned %s in %.2f ms: %s",
            server.name,
            response.status_code,
            elapsed_ms,
            server.status,
        )
        return server

    async def check_all(self, servers: list[Server]) -> list[Server]:
        """Check all servers concurrently."""
        return await asyncio.gather(*(self.check(server) for server in servers))
