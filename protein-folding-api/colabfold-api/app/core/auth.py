"""
Authentication and authorization utilities
"""

from fastapi import HTTPException, Header
from typing import Optional
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


async def verify_api_key(x_api_key: Optional[str] = Header(None)) -> bool:
    """Verify API key for authentication"""

    # Skip auth if disabled
    if not settings.API_KEY_ENABLED:
        return True

    # Check if API key is provided
    if not x_api_key:
        logger.warning("Missing API key in request")
        raise HTTPException(
            status_code=401,
            detail="Missing authentication: X-API-Key header required"
        )

    # Validate API key
    if x_api_key not in settings.API_KEYS:
        logger.warning(f"Invalid API key attempted: {x_api_key[:8]}...")
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication credentials"
        )

    return True