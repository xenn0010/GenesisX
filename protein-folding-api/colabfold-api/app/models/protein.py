"""
Data models for protein folding jobs
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime
import re


class JobStatus(str, Enum):
    """Job status enumeration"""
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class FoldingOptions(BaseModel):
    """Options for protein folding"""
    num_models: int = Field(default=5, ge=1, le=5, description="Number of models to generate")
    num_recycles: int = Field(default=3, ge=1, le=10, description="Number of recycling iterations")
    use_templates: bool = Field(default=False, description="Use template structures")
    use_amber: bool = Field(default=False, description="Use Amber force field relaxation")
    max_msa_depth: Optional[int] = Field(default=None, ge=1, le=10000, description="Maximum MSA depth")
    num_seeds: int = Field(default=1, ge=1, le=10, description="Number of random seeds")


class ProteinJobRequest(BaseModel):
    """Request model for submitting a protein folding job"""
    sequence: str = Field(..., min_length=10, max_length=2000, description="Protein amino acid sequence")
    job_id: str = Field(..., min_length=1, max_length=100, description="Unique job identifier")
    webhook_url: Optional[str] = Field(default=None, description="URL for webhook notifications")
    options: Optional[FoldingOptions] = Field(default_factory=FoldingOptions, description="Folding options")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional metadata")

    @validator("sequence")
    def validate_sequence(cls, v):
        """Validate amino acid sequence"""
        # Remove whitespace and convert to uppercase
        v = v.strip().upper()

        # Check for valid amino acids only
        valid_amino_acids = set("ACDEFGHIKLMNPQRSTVWY")
        if not all(aa in valid_amino_acids for aa in v):
            invalid_chars = set(v) - valid_amino_acids
            raise ValueError(f"Invalid amino acid sequence. Found invalid characters: {invalid_chars}")

        return v

    @validator("job_id")
    def validate_job_id(cls, v):
        """Validate job ID format"""
        if not re.match(r"^[a-zA-Z0-9_-]+$", v):
            raise ValueError("Job ID must contain only alphanumeric characters, underscores, and hyphens")
        return v

    @validator("webhook_url")
    def validate_webhook_url(cls, v):
        """Validate webhook URL"""
        if v and not v.startswith(("http://", "https://")):
            raise ValueError("Webhook URL must start with http:// or https://")
        return v


class ProteinJobResponse(BaseModel):
    """Response model for job submission"""
    job_id: str
    status: JobStatus
    message: str = Field(default="Job accepted for processing")
    estimated_time: Optional[int] = Field(default=None, description="Estimated processing time in seconds")
    queue_position: Optional[int] = Field(default=None, description="Position in processing queue")


class ProteinJobStatus(BaseModel):
    """Job status response model"""
    job_id: str
    status: JobStatus
    progress: Optional[int] = Field(default=None, ge=0, le=100, description="Processing progress percentage")
    submitted_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    estimated_completion: Optional[datetime] = None


class ProteinResult(BaseModel):
    """Protein folding result model"""
    job_id: str
    status: JobStatus
    sequence: str
    sequence_length: int
    pdb_data: Optional[str] = Field(default=None, description="PDB structure data")
    pdb_url: Optional[str] = Field(default=None, description="URL to download PDB file")
    confidence_scores: Optional[List[float]] = Field(default=None, description="Per-residue confidence scores (pLDDT)")
    pae_matrix: Optional[List[List[float]]] = Field(default=None, description="Predicted Aligned Error matrix")
    global_confidence: Optional[float] = Field(default=None, ge=0, le=100, description="Global confidence score")
    num_models: int
    processing_time: float = Field(..., description="Processing time in seconds")
    artifacts: Optional[Dict[str, str]] = Field(default=None, description="URLs to additional artifacts")
    metadata: Optional[Dict[str, Any]] = None


class HealthCheck(BaseModel):
    """Health check response model"""
    status: str = Field(default="healthy")
    version: str
    timestamp: datetime
    uptime: int = Field(..., description="Uptime in seconds")
    jobs_processed: int = 0
    active_jobs: int = 0


class ReadinessCheck(BaseModel):
    """Readiness check response model"""
    ready: bool
    checks: Dict[str, str]
    timestamp: datetime


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    status_code: int
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    request_id: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class MetricsResponse(BaseModel):
    """Metrics response model"""
    total_jobs: int
    active_jobs: int
    completed_jobs: int
    failed_jobs: int
    average_processing_time: float
    uptime: int
    memory_usage: float
    cpu_usage: float


class ProteinJob(BaseModel):
    """Internal protein job model"""
    job_id: str
    sequence: str
    status: JobStatus
    options: FoldingOptions
    webhook_url: Optional[str] = None
    submitted_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    result: Optional[ProteinResult] = None
    metadata: Optional[Dict[str, Any]] = None
    retry_count: int = 0
    priority: int = Field(default=0, description="Job priority (higher = more important)")

    def to_status_response(self) -> ProteinJobStatus:
        """Convert to status response"""
        return ProteinJobStatus(
            job_id=self.job_id,
            status=self.status,
            submitted_at=self.submitted_at,
            started_at=self.started_at,
            completed_at=self.completed_at,
            error_message=self.error_message,
        )

    def calculate_estimated_time(self, avg_time_per_residue: float = 0.5) -> int:
        """Calculate estimated processing time based on sequence length"""
        base_time = 30  # Base overhead in seconds
        sequence_time = len(self.sequence) * avg_time_per_residue
        model_multiplier = self.options.num_models * 0.8  # Not fully linear
        return int(base_time + sequence_time * model_multiplier)