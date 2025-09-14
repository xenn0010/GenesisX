"""
Health check endpoints
"""

from fastapi import APIRouter
from datetime import datetime
import time
import psutil
import os

from app.models.protein import HealthCheck, ReadinessCheck
from app.core.config import settings
from app.services.job_manager import job_manager

router = APIRouter()

# Track start time
START_TIME = time.time()


@router.get("/health", response_model=HealthCheck)
async def health_check():
    """Basic health check endpoint"""
    uptime = int(time.time() - START_TIME)

    return HealthCheck(
        status="healthy",
        version=settings.VERSION,
        timestamp=datetime.utcnow(),
        uptime=uptime,
        jobs_processed=job_manager.get_processing_count(),
        active_jobs=job_manager.get_processing_count(),
    )


@router.get("/ready", response_model=ReadinessCheck)
async def readiness_check():
    """Readiness check for Kubernetes/Docker"""
    checks = {}

    # Check ColabFold service
    try:
        from app.services.colabfold_service import colabfold_service
        if colabfold_service.initialized:
            checks["colabfold"] = "available"
        else:
            checks["colabfold"] = "initializing"
    except Exception as e:
        checks["colabfold"] = f"error: {str(e)}"

    # Check job manager
    try:
        if job_manager.initialized:
            checks["job_manager"] = "ready"
        else:
            checks["job_manager"] = "initializing"
    except Exception as e:
        checks["job_manager"] = f"error: {str(e)}"

    # Check system resources
    try:
        memory = psutil.virtual_memory()
        if memory.percent < 90:
            checks["memory"] = f"ok ({memory.percent:.1f}% used)"
        else:
            checks["memory"] = f"warning ({memory.percent:.1f}% used)"
    except:
        checks["memory"] = "unknown"

    # Overall readiness
    ready = all(
        "error" not in str(v).lower() and "initializing" not in str(v).lower()
        for v in checks.values()
    )

    return ReadinessCheck(
        ready=ready,
        checks=checks,
        timestamp=datetime.utcnow(),
    )