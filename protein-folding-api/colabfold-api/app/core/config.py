"""
Configuration management for ColabFold API Service
"""

from pydantic import BaseSettings, Field, validator
from typing import List, Optional
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application settings with validation"""

    # Application
    APP_NAME: str = "ColabFold API Service"
    VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False, env="DEBUG")
    ENVIRONMENT: str = Field(default="production", env="ENVIRONMENT")

    # Server
    HOST: str = Field(default="0.0.0.0", env="HOST")
    PORT: int = Field(default=8000, env="PORT")

    # API
    API_PREFIX: str = "/api/v1"
    ENABLE_DOCS: bool = Field(default=True, env="ENABLE_DOCS")

    # Security
    API_KEY_ENABLED: bool = Field(default=True, env="API_KEY_ENABLED")
    API_KEYS: List[str] = Field(default=[], env="API_KEYS")
    SECRET_KEY: str = Field(default="", env="SECRET_KEY")
    ALLOWED_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "https://utmost-quail-414.convex.cloud"],
        env="ALLOWED_ORIGINS"
    )
    ALLOWED_HOSTS: List[str] = Field(default=["*"], env="ALLOWED_HOSTS")

    # ColabFold settings
    MAX_SEQUENCE_LENGTH: int = Field(default=2000, env="MAX_SEQUENCE_LENGTH")
    MIN_SEQUENCE_LENGTH: int = Field(default=10, env="MIN_SEQUENCE_LENGTH")
    DEFAULT_NUM_MODELS: int = Field(default=5, env="DEFAULT_NUM_MODELS")
    DEFAULT_NUM_RECYCLES: int = Field(default=3, env="DEFAULT_NUM_RECYCLES")
    USE_AMBER_RELAX: bool = Field(default=False, env="USE_AMBER_RELAX")
    USE_TEMPLATES: bool = Field(default=False, env="USE_TEMPLATES")

    # Job management
    MAX_CONCURRENT_JOBS: int = Field(default=5, env="MAX_CONCURRENT_JOBS")
    JOB_TIMEOUT_SECONDS: int = Field(default=3600, env="JOB_TIMEOUT_SECONDS")
    JOB_CLEANUP_INTERVAL: int = Field(default=300, env="JOB_CLEANUP_INTERVAL")

    # Rate limiting
    RATE_LIMIT_ENABLED: bool = Field(default=True, env="RATE_LIMIT_ENABLED")
    RATE_LIMIT_REQUESTS: int = Field(default=10, env="RATE_LIMIT_REQUESTS")
    RATE_LIMIT_PERIOD: int = Field(default=60, env="RATE_LIMIT_PERIOD")

    # Storage
    STORAGE_TYPE: str = Field(default="local", env="STORAGE_TYPE")  # local, s3, gcs
    STORAGE_PATH: Path = Field(default=Path("/tmp/colabfold"), env="STORAGE_PATH")
    S3_BUCKET: Optional[str] = Field(default=None, env="S3_BUCKET")
    S3_REGION: Optional[str] = Field(default="us-east-1", env="S3_REGION")
    GCS_BUCKET: Optional[str] = Field(default=None, env="GCS_BUCKET")

    # Database
    DATABASE_URL: Optional[str] = Field(default=None, env="DATABASE_URL")
    REDIS_URL: Optional[str] = Field(default=None, env="REDIS_URL")

    # Monitoring
    ENABLE_METRICS: bool = Field(default=True, env="ENABLE_METRICS")
    ENABLE_TRACING: bool = Field(default=False, env="ENABLE_TRACING")
    SENTRY_DSN: Optional[str] = Field(default=None, env="SENTRY_DSN")

    # Logging
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_FORMAT: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        env="LOG_FORMAT"
    )

    # Webhook
    WEBHOOK_TIMEOUT: int = Field(default=30, env="WEBHOOK_TIMEOUT")
    WEBHOOK_MAX_RETRIES: int = Field(default=3, env="WEBHOOK_MAX_RETRIES")
    WEBHOOK_RETRY_DELAY: int = Field(default=5, env="WEBHOOK_RETRY_DELAY")

    # ColabFold specific
    COLABFOLD_USE_GPU: bool = Field(default=True, env="COLABFOLD_USE_GPU")
    COLABFOLD_CACHE_DIR: Path = Field(
        default=Path("/tmp/colabfold_cache"),
        env="COLABFOLD_CACHE_DIR"
    )

    @validator("API_KEYS", pre=True)
    def parse_api_keys(cls, v):
        """Parse API keys from comma-separated string or list"""
        if isinstance(v, str):
            return [key.strip() for key in v.split(",") if key.strip()]
        return v

    @validator("ALLOWED_ORIGINS", pre=True)
    def parse_allowed_origins(cls, v):
        """Parse allowed origins from comma-separated string or list"""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    @validator("SECRET_KEY")
    def validate_secret_key(cls, v, values):
        """Ensure secret key is set in production"""
        if values.get("ENVIRONMENT") == "production" and not v:
            raise ValueError("SECRET_KEY must be set in production")
        return v or "dev-secret-key-change-in-production"

    @validator("STORAGE_PATH", "COLABFOLD_CACHE_DIR")
    def create_directories(cls, v):
        """Create necessary directories if they don't exist"""
        if v:
            v.mkdir(parents=True, exist_ok=True)
        return v

    class Config:
        """Pydantic config"""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Create settings instance
settings = Settings()

# Validate critical settings
def validate_settings():
    """Validate critical settings on startup"""
    errors = []

    if settings.ENVIRONMENT == "production":
        if not settings.API_KEYS and settings.API_KEY_ENABLED:
            errors.append("API_KEYS must be set when API_KEY_ENABLED is true")

        if not settings.SECRET_KEY or settings.SECRET_KEY == "dev-secret-key-change-in-production":
            errors.append("SECRET_KEY must be properly set in production")

    if settings.STORAGE_TYPE == "s3" and not settings.S3_BUCKET:
        errors.append("S3_BUCKET must be set when STORAGE_TYPE is 's3'")

    if settings.STORAGE_TYPE == "gcs" and not settings.GCS_BUCKET:
        errors.append("GCS_BUCKET must be set when STORAGE_TYPE is 'gcs'")

    if errors:
        error_msg = "Configuration errors:\n" + "\n".join(f"  - {e}" for e in errors)
        raise ValueError(error_msg)


# Run validation
validate_settings()