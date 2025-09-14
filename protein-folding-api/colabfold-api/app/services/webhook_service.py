"""
Webhook notification service
"""

import aiohttp
import asyncio
import logging
from typing import Dict, Any

from app.core.config import settings

logger = logging.getLogger(__name__)


class WebhookService:
    """Service for sending webhook notifications"""

    def __init__(self):
        self.timeout = settings.WEBHOOK_TIMEOUT
        self.max_retries = settings.WEBHOOK_MAX_RETRIES
        self.retry_delay = settings.WEBHOOK_RETRY_DELAY

    async def notify(
        self,
        webhook_url: str,
        payload: Dict[str, Any],
        max_retries: Optional[int] = None
    ) -> bool:
        """Send webhook notification with retry logic"""

        if max_retries is None:
            max_retries = self.max_retries

        for attempt in range(max_retries):
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.post(
                        webhook_url,
                        json=payload,
                        timeout=aiohttp.ClientTimeout(total=self.timeout)
                    ) as response:
                        if response.status >= 200 and response.status < 300:
                            logger.info(f"Successfully sent webhook to {webhook_url}")
                            return True
                        else:
                            logger.warning(
                                f"Webhook failed with status {response.status} "
                                f"(attempt {attempt + 1}/{max_retries})"
                            )

            except asyncio.TimeoutError:
                logger.error(f"Webhook timeout for {webhook_url} (attempt {attempt + 1})")
            except Exception as e:
                logger.error(f"Webhook error: {str(e)} (attempt {attempt + 1})")

            # Wait before retry
            if attempt < max_retries - 1:
                await asyncio.sleep(self.retry_delay)

        logger.error(f"Failed to send webhook after {max_retries} attempts")
        return False


# Singleton instance
webhook_service = WebhookService()


from typing import Optional