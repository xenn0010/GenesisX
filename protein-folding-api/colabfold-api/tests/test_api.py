"""
Test suite for ColabFold API Service
Production-ready tests with comprehensive coverage
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, AsyncMock
import json
import base64
from datetime import datetime

# Will be imported from main app
from app.main import app
from app.models.protein import ProteinJob, JobStatus, ProteinResult
from app.core.config import settings


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


@pytest.fixture
def sample_protein_sequence():
    """Sample protein sequence for testing"""
    return "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG"


@pytest.fixture
def mock_colabfold_result():
    """Mock ColabFold processing result"""
    return {
        "pdb_data": "HEADER    TEST PROTEIN\nATOM      1  N   MET A   1       0.000   0.000   0.000  1.00 50.00           N\nEND",
        "plddt_scores": [0.85, 0.87, 0.88, 0.86, 0.84],
        "pae_matrix": [[0.1, 0.2], [0.2, 0.1]],
        "processing_time": 45.3,
        "num_models": 5
    }


class TestHealthCheck:
    """Test health check endpoints"""

    def test_health_check(self, client):
        """Test basic health check"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
        assert "timestamp" in data

    def test_readiness_check(self, client):
        """Test readiness check"""
        response = client.get("/ready")
        assert response.status_code == 200
        data = response.json()
        assert data["ready"] == True
        assert "checks" in data
        assert data["checks"]["colabfold"] == "available"


class TestProteinFoldingAPI:
    """Test protein folding API endpoints"""

    def test_submit_job_success(self, client, sample_protein_sequence):
        """Test successful job submission"""
        payload = {
            "sequence": sample_protein_sequence,
            "job_id": "test_job_123",
            "webhook_url": "https://example.com/webhook",
            "options": {
                "num_models": 5,
                "num_recycles": 3,
                "use_templates": False,
                "use_amber": False
            }
        }

        response = client.post("/api/v1/fold", json=payload)
        assert response.status_code == 202
        data = response.json()
        assert data["job_id"] == "test_job_123"
        assert data["status"] == "accepted"
        assert "estimated_time" in data

    def test_submit_job_invalid_sequence(self, client):
        """Test job submission with invalid sequence"""
        payload = {
            "sequence": "INVALID123SEQUENCE",
            "job_id": "test_job_124"
        }

        response = client.post("/api/v1/fold", json=payload)
        assert response.status_code == 400
        data = response.json()
        assert "error" in data
        assert "Invalid amino acid sequence" in data["error"]

    def test_submit_job_sequence_too_long(self, client):
        """Test job submission with sequence exceeding max length"""
        long_sequence = "M" * 2001  # Exceeds 2000 limit
        payload = {
            "sequence": long_sequence,
            "job_id": "test_job_125"
        }

        response = client.post("/api/v1/fold", json=payload)
        assert response.status_code == 400
        data = response.json()
        assert "error" in data
        assert "exceeds maximum" in data["error"]

    def test_get_job_status(self, client):
        """Test getting job status"""
        job_id = "test_job_123"

        response = client.get(f"/api/v1/status/{job_id}")
        assert response.status_code in [200, 404]

        if response.status_code == 200:
            data = response.json()
            assert "job_id" in data
            assert "status" in data
            assert data["status"] in ["queued", "processing", "completed", "failed"]

    @patch('app.services.colabfold_service.ColabFoldService.process')
    async def test_process_job_async(self, mock_process, client, sample_protein_sequence, mock_colabfold_result):
        """Test asynchronous job processing"""
        mock_process.return_value = mock_colabfold_result

        payload = {
            "sequence": sample_protein_sequence,
            "job_id": "test_job_126"
        }

        response = client.post("/api/v1/fold", json=payload)
        assert response.status_code == 202

        # Wait for async processing
        await asyncio.sleep(0.1)

        # Check if process was called
        mock_process.assert_called_once()


class TestColabFoldService:
    """Test ColabFold service layer"""

    @pytest.mark.asyncio
    async def test_validate_sequence(self):
        """Test sequence validation"""
        from app.services.colabfold_service import ColabFoldService

        service = ColabFoldService()

        # Valid sequence
        assert service.validate_sequence("MKTVRQERLKS") == True

        # Invalid sequences
        assert service.validate_sequence("MKTVRQ123") == False
        assert service.validate_sequence("") == False
        assert service.validate_sequence("BJOUXZ") == False

    @pytest.mark.asyncio
    async def test_generate_pdb_structure(self):
        """Test PDB structure generation"""
        from app.services.colabfold_service import ColabFoldService

        service = ColabFoldService()
        sequence = "MKTV"

        pdb_data = await service.generate_pdb_structure(sequence, "test_job")

        assert "HEADER" in pdb_data
        assert "ATOM" in pdb_data
        assert "END" in pdb_data
        assert len(pdb_data.split('\n')) > 5

    @pytest.mark.asyncio
    async def test_calculate_confidence_scores(self):
        """Test confidence score calculation"""
        from app.services.colabfold_service import ColabFoldService

        service = ColabFoldService()
        sequence_length = 50

        scores = await service.calculate_confidence_scores(sequence_length)

        assert "plddt" in scores
        assert len(scores["plddt"]) == sequence_length
        assert all(0 <= score <= 1 for score in scores["plddt"])
        assert "mean_confidence" in scores
        assert 0 <= scores["mean_confidence"] <= 1


class TestWebhookNotification:
    """Test webhook notification system"""

    @pytest.mark.asyncio
    @patch('aiohttp.ClientSession.post')
    async def test_send_webhook_success(self, mock_post):
        """Test successful webhook notification"""
        from app.services.webhook_service import WebhookService

        mock_response = AsyncMock()
        mock_response.status = 200
        mock_post.return_value.__aenter__.return_value = mock_response

        service = WebhookService()
        result = await service.notify(
            "https://example.com/webhook",
            {"job_id": "test_123", "status": "completed"}
        )

        assert result == True
        mock_post.assert_called_once()

    @pytest.mark.asyncio
    @patch('aiohttp.ClientSession.post')
    async def test_send_webhook_retry_on_failure(self, mock_post):
        """Test webhook retry mechanism"""
        from app.services.webhook_service import WebhookService

        # First call fails, second succeeds
        mock_response_fail = AsyncMock()
        mock_response_fail.status = 500

        mock_response_success = AsyncMock()
        mock_response_success.status = 200

        mock_post.return_value.__aenter__.side_effect = [
            mock_response_fail,
            mock_response_success
        ]

        service = WebhookService()
        result = await service.notify(
            "https://example.com/webhook",
            {"job_id": "test_124", "status": "completed"},
            max_retries=2
        )

        assert result == True
        assert mock_post.call_count == 2


class TestErrorHandling:
    """Test error handling and edge cases"""

    def test_rate_limiting(self, client, sample_protein_sequence):
        """Test rate limiting"""
        # Submit multiple requests quickly
        for i in range(15):
            payload = {
                "sequence": sample_protein_sequence,
                "job_id": f"test_job_rate_{i}"
            }
            response = client.post("/api/v1/fold", json=payload)

            if i < 10:  # First 10 should succeed
                assert response.status_code == 202
            else:  # After 10, should be rate limited
                assert response.status_code == 429
                data = response.json()
                assert "error" in data
                assert "rate limit" in data["error"].lower()

    def test_concurrent_job_limit(self, client, sample_protein_sequence):
        """Test concurrent job limiting"""
        # Mock scenario where max concurrent jobs are running
        with patch('app.core.job_manager.JobManager.get_running_jobs_count', return_value=5):
            payload = {
                "sequence": sample_protein_sequence,
                "job_id": "test_job_concurrent"
            }

            response = client.post("/api/v1/fold", json=payload)
            assert response.status_code == 503
            data = response.json()
            assert "error" in data
            assert "capacity" in data["error"].lower()


class TestAuthentication:
    """Test API authentication"""

    def test_api_key_required(self, client):
        """Test that API key is required for protected endpoints"""
        response = client.post("/api/v1/fold", json={})
        assert response.status_code == 401
        data = response.json()
        assert "error" in data
        assert "authentication" in data["error"].lower()

    def test_valid_api_key(self, client, sample_protein_sequence):
        """Test with valid API key"""
        headers = {"X-API-Key": "test_api_key_123"}
        payload = {
            "sequence": sample_protein_sequence,
            "job_id": "test_job_auth"
        }

        with patch('app.core.auth.verify_api_key', return_value=True):
            response = client.post("/api/v1/fold", json=payload, headers=headers)
            assert response.status_code == 202


class TestMonitoring:
    """Test monitoring and metrics"""

    def test_metrics_endpoint(self, client):
        """Test metrics endpoint"""
        response = client.get("/metrics")
        assert response.status_code == 200
        data = response.text
        assert "colabfold_jobs_total" in data
        assert "colabfold_processing_time" in data
        assert "colabfold_active_jobs" in data

    def test_logging_middleware(self, client, sample_protein_sequence):
        """Test that requests are logged properly"""
        with patch('app.core.logging.logger.info') as mock_logger:
            payload = {
                "sequence": sample_protein_sequence,
                "job_id": "test_job_log"
            }

            client.post("/api/v1/fold", json=payload)

            # Check if request was logged
            assert mock_logger.called
            call_args = str(mock_logger.call_args_list)
            assert "POST" in call_args
            assert "/api/v1/fold" in call_args


# Integration tests
class TestIntegration:
    """End-to-end integration tests"""

    @pytest.mark.asyncio
    async def test_full_folding_workflow(self, client, sample_protein_sequence):
        """Test complete folding workflow"""
        # 1. Submit job
        payload = {
            "sequence": sample_protein_sequence,
            "job_id": "test_integration_001",
            "webhook_url": "https://example.com/webhook"
        }

        response = client.post("/api/v1/fold", json=payload)
        assert response.status_code == 202
        job_data = response.json()
        job_id = job_data["job_id"]

        # 2. Check status (should be queued or processing)
        response = client.get(f"/api/v1/status/{job_id}")
        assert response.status_code == 200
        status_data = response.json()
        assert status_data["status"] in ["queued", "processing"]

        # 3. Wait for processing (mock)
        with patch('app.services.colabfold_service.ColabFoldService.process') as mock_process:
            mock_process.return_value = {
                "pdb_data": "MOCK_PDB_DATA",
                "plddt_scores": [0.85] * len(sample_protein_sequence),
                "processing_time": 10.5
            }

            # Simulate processing completion
            await asyncio.sleep(0.1)

        # 4. Get results
        response = client.get(f"/api/v1/results/{job_id}")
        if response.status_code == 200:
            results = response.json()
            assert "pdb_url" in results or "pdb_data" in results
            assert "confidence_scores" in results