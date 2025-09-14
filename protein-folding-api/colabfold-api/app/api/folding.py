"""
API routes for protein folding
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends, Header
from typing import Optional
import logging

from app.models.protein import (
    ProteinJobRequest,
    ProteinJobResponse,
    ProteinJobStatus,
    ProteinResult,
    JobStatus,
    ErrorResponse,
)
from app.services.job_manager import job_manager
from app.services.colabfold_service import colabfold_service
from app.services.webhook_service import webhook_service
from app.core.auth import verify_api_key
from app.core.rate_limiter import rate_limiter

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/fold", response_model=ProteinJobResponse, status_code=202)
async def submit_folding_job(
    request: ProteinJobRequest,
    background_tasks: BackgroundTasks,
    x_api_key: Optional[str] = Header(None),
    authorized: bool = Depends(verify_api_key),
):
    """
    Submit a protein folding job

    - **sequence**: Amino acid sequence (10-2000 residues)
    - **job_id**: Unique identifier for the job
    - **webhook_url**: Optional URL for completion notifications
    - **options**: Folding parameters (models, recycles, etc.)
    """
    try:
        # Check rate limit
        if not await rate_limiter.check_limit(request.job_id):
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded. Please wait before submitting more jobs."
            )

        # Check if job ID already exists
        if job_manager.get_job(request.job_id):
            raise HTTPException(
                status_code=409,
                detail=f"Job with ID {request.job_id} already exists"
            )

        # Check concurrent job limit
        if not job_manager.can_accept_job():
            raise HTTPException(
                status_code=503,
                detail="Service at capacity. Please try again later."
            )

        # Create and queue job
        job = job_manager.create_job(request)

        # Schedule processing in background
        background_tasks.add_task(process_job_async, job.job_id)

        # Calculate estimated time
        estimated_time = job.calculate_estimated_time()

        return ProteinJobResponse(
            job_id=job.job_id,
            status=job.status,
            estimated_time=estimated_time,
            queue_position=job_manager.get_queue_position(job.job_id),
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to submit job: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/status/{job_id}", response_model=ProteinJobStatus)
async def get_job_status(job_id: str):
    """Get the status of a folding job"""
    job = job_manager.get_job(job_id)

    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    return job.to_status_response()


@router.get("/results/{job_id}", response_model=ProteinResult)
async def get_job_results(job_id: str):
    """Get the results of a completed folding job"""
    job = job_manager.get_job(job_id)

    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    if job.status != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=400,
            detail=f"Job {job_id} is not completed (status: {job.status})"
        )

    if not job.result:
        raise HTTPException(
            status_code=500,
            detail=f"Results not available for job {job_id}"
        )

    return job.result


@router.get("/results/{job_id}/pdb")
async def get_pdb_file(job_id: str):
    """Download PDB file for a completed job"""
    job = job_manager.get_job(job_id)

    if not job or job.status != JobStatus.COMPLETED or not job.result:
        raise HTTPException(status_code=404, detail="PDB file not found")

    return {
        "content": job.result.pdb_data,
        "media_type": "text/plain",
        "headers": {
            "Content-Disposition": f"attachment; filename=protein_{job_id}.pdb"
        }
    }


@router.delete("/jobs/{job_id}")
async def cancel_job(
    job_id: str,
    x_api_key: Optional[str] = Header(None),
    authorized: bool = Depends(verify_api_key),
):
    """Cancel a pending or running job"""
    job = job_manager.get_job(job_id)

    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    if job.status in [JobStatus.COMPLETED, JobStatus.FAILED]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot cancel job in {job.status} status"
        )

    job_manager.cancel_job(job_id)

    return {"message": f"Job {job_id} cancelled successfully"}


@router.get("/queue")
async def get_queue_status():
    """Get current queue status"""
    return {
        "queued_jobs": job_manager.get_queued_count(),
        "processing_jobs": job_manager.get_processing_count(),
        "total_capacity": job_manager.max_concurrent_jobs,
        "available_slots": job_manager.get_available_slots(),
    }


async def process_job_async(job_id: str):
    """Process a job asynchronously"""
    try:
        logger.info(f"Starting async processing for job {job_id}")

        # Get job
        job = job_manager.get_job(job_id)
        if not job:
            logger.error(f"Job {job_id} not found for processing")
            return

        # Wait for slot to become available
        await job_manager.wait_for_slot()

        # Process with ColabFold
        result = await colabfold_service.process(job)

        # Update job with result
        job_manager.complete_job(job_id, result)

        # Send webhook notification if configured
        if job.webhook_url:
            await webhook_service.notify(
                job.webhook_url,
                {
                    "job_id": job_id,
                    "status": "completed",
                    "result": result.dict(),
                }
            )

        logger.info(f"Successfully completed job {job_id}")

    except Exception as e:
        logger.error(f"Failed to process job {job_id}: {str(e)}")
        job_manager.fail_job(job_id, str(e))

        # Send failure webhook
        job = job_manager.get_job(job_id)
        if job and job.webhook_url:
            await webhook_service.notify(
                job.webhook_url,
                {
                    "job_id": job_id,
                    "status": "failed",
                    "error": str(e),
                }
            )