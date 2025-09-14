"""
Metrics and monitoring
"""

import time
from prometheus_client import Counter, Histogram, Gauge, generate_latest
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

# Define metrics
job_counter = Counter('colabfold_jobs_total', 'Total number of jobs processed')
job_failed_counter = Counter('colabfold_failed_jobs_total', 'Total number of failed jobs')
processing_time_histogram = Histogram('colabfold_processing_time', 'Job processing time in seconds')
active_jobs_gauge = Gauge('colabfold_active_jobs', 'Number of currently active jobs')
request_duration_histogram = Histogram('http_request_duration_seconds', 'HTTP request duration')


class MetricsMiddleware(BaseHTTPMiddleware):
    """Middleware for collecting metrics"""

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        response = await call_next(request)

        # Record request duration
        duration = time.time() - start_time
        request_duration_histogram.observe(duration)

        return response


def metrics_middleware(app):
    """Apply metrics middleware to app"""
    app.add_middleware(MetricsMiddleware)
    return app


def get_metrics():
    """Get Prometheus metrics"""
    return generate_latest()