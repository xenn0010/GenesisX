"""
Logging configuration
"""

import logging
import sys
from app.core.config import settings


def setup_logging() -> logging.Logger:
    """Setup logging configuration"""

    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL),
        format=settings.LOG_FORMAT,
        stream=sys.stdout,
    )

    # Get logger
    logger = logging.getLogger("colabfold-api")

    # Add Sentry if configured
    if settings.SENTRY_DSN:
        try:
            import sentry_sdk
            from sentry_sdk.integrations.logging import LoggingIntegration

            sentry_logging = LoggingIntegration(
                level=logging.INFO,
                event_level=logging.ERROR
            )

            sentry_sdk.init(
                dsn=settings.SENTRY_DSN,
                integrations=[sentry_logging],
                environment=settings.ENVIRONMENT,
            )

            logger.info("Sentry integration initialized")
        except ImportError:
            logger.warning("Sentry SDK not installed")

    return logger