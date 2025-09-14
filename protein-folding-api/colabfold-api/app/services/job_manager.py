"""
Job Manager for handling protein folding jobs
"""

import asyncio
from typing import Dict, Optional, List
from datetime import datetime
import logging

from app.models.protein import ProteinJob, ProteinJobRequest, ProteinResult, JobStatus
from app.core.config import settings

logger = logging.getLogger(__name__)


class JobManager:
    """Manages protein folding jobs"""

    def __init__(self):
        self.jobs: Dict[str, ProteinJob] = {}
        self.max_concurrent_jobs = settings.MAX_CONCURRENT_JOBS
        self.processing_slots = asyncio.Semaphore(self.max_concurrent_jobs)
        self.initialized = False

    async def initialize(self):
        """Initialize job manager"""
        if self.initialized:
            return

        logger.info("Initializing Job Manager")
        self.initialized = True

    async def cleanup(self):
        """Cleanup resources"""
        logger.info("Cleaning up Job Manager")
        # Cancel any pending jobs
        for job_id, job in self.jobs.items():
            if job.status in [JobStatus.QUEUED, JobStatus.PROCESSING]:
                job.status = JobStatus.CANCELLED
                logger.info(f"Cancelled job {job_id} during cleanup")

    def create_job(self, request: ProteinJobRequest) -> ProteinJob:
        """Create a new job from request"""
        job = ProteinJob(
            job_id=request.job_id,
            sequence=request.sequence,
            status=JobStatus.QUEUED,
            options=request.options or FoldingOptions(),
            webhook_url=request.webhook_url,
            metadata=request.metadata,
        )

        self.jobs[job.job_id] = job
        logger.info(f"Created job {job.job_id} with sequence length {len(job.sequence)}")

        return job

    def get_job(self, job_id: str) -> Optional[ProteinJob]:
        """Get a job by ID"""
        return self.jobs.get(job_id)

    def can_accept_job(self) -> bool:
        """Check if we can accept a new job"""
        processing_count = sum(
            1 for job in self.jobs.values()
            if job.status == JobStatus.PROCESSING
        )
        return processing_count < self.max_concurrent_jobs

    async def wait_for_slot(self):
        """Wait for a processing slot to become available"""
        async with self.processing_slots:
            pass

    def get_queue_position(self, job_id: str) -> Optional[int]:
        """Get position in queue"""
        queued_jobs = [
            j for j in self.jobs.values()
            if j.status == JobStatus.QUEUED
        ]
        queued_jobs.sort(key=lambda x: x.submitted_at)

        for i, job in enumerate(queued_jobs):
            if job.job_id == job_id:
                return i + 1

        return None

    def get_queued_count(self) -> int:
        """Get number of queued jobs"""
        return sum(1 for job in self.jobs.values() if job.status == JobStatus.QUEUED)

    def get_processing_count(self) -> int:
        """Get number of processing jobs"""
        return sum(1 for job in self.jobs.values() if job.status == JobStatus.PROCESSING)

    def get_available_slots(self) -> int:
        """Get number of available processing slots"""
        return self.max_concurrent_jobs - self.get_processing_count()

    def complete_job(self, job_id: str, result: ProteinResult):
        """Mark job as completed with results"""
        job = self.get_job(job_id)
        if job:
            job.status = JobStatus.COMPLETED
            job.completed_at = datetime.utcnow()
            job.result = result
            logger.info(f"Completed job {job_id}")

    def fail_job(self, job_id: str, error: str):
        """Mark job as failed"""
        job = self.get_job(job_id)
        if job:
            job.status = JobStatus.FAILED
            job.completed_at = datetime.utcnow()
            job.error_message = error
            logger.error(f"Failed job {job_id}: {error}")

    def cancel_job(self, job_id: str):
        """Cancel a job"""
        job = self.get_job(job_id)
        if job:
            job.status = JobStatus.CANCELLED
            job.completed_at = datetime.utcnow()
            logger.info(f"Cancelled job {job_id}")

    def get_running_jobs_count(self) -> int:
        """Get count of running jobs"""
        return self.get_processing_count()


# Singleton instance
job_manager = JobManager()


from app.models.protein import FoldingOptions