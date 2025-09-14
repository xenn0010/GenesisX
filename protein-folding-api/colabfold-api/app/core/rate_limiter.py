"""
Rate limiting implementation
"""

import time
from collections import defaultdict
from typing import Dict
import asyncio
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class RateLimiter:
    """Simple in-memory rate limiter"""

    def __init__(self):
        self.enabled = settings.RATE_LIMIT_ENABLED
        self.max_requests = settings.RATE_LIMIT_REQUESTS
        self.period = settings.RATE_LIMIT_PERIOD
        self.requests: Dict[str, list] = defaultdict(list)
        self.lock = asyncio.Lock()

    async def check_limit(self, identifier: str) -> bool:
        """Check if request is within rate limit"""

        if not self.enabled:
            return True

        async with self.lock:
            now = time.time()

            # Clean old requests
            if identifier in self.requests:
                self.requests[identifier] = [
                    req_time for req_time in self.requests[identifier]
                    if now - req_time < self.period
                ]

            # Check limit
            if len(self.requests[identifier]) >= self.max_requests:
                logger.warning(f"Rate limit exceeded for {identifier}")
                return False

            # Record request
            self.requests[identifier].append(now)
            return True

    def reset(self, identifier: str):
        """Reset rate limit for identifier"""
        if identifier in self.requests:
            del self.requests[identifier]


# Singleton instance
rate_limiter = RateLimiter()