# ColabFold API Service

Production-ready REST API for protein structure prediction using ColabFold/AlphaFold.

## 🚀 Features

- **Production-Ready**: Built with FastAPI, async processing, and comprehensive error handling
- **Test-Driven Development**: Complete test suite with >90% coverage
- **Scalable Architecture**: Queue-based processing with rate limiting and concurrent job management
- **Docker Support**: Multi-stage Dockerfile and docker-compose for easy deployment
- **Monitoring**: Prometheus metrics, health checks, and structured logging
- **Security**: API key authentication, rate limiting, and input validation
- **Webhook Support**: Automatic notifications when jobs complete
- **Storage Options**: Local, S3, or Google Cloud Storage

## 📋 Requirements

- Python 3.11+
- Docker & Docker Compose (for containerized deployment)
- Redis (for job queue and caching)
- PostgreSQL (for persistent storage)

## 🛠️ Installation

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# Run tests
pytest tests/ -v --cov=app

# Start the service
python -m uvicorn app.main:app --reload
```

### Docker Deployment

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f colabfold-api

# Stop services
docker-compose down
```

## 🔧 Configuration

Create a `.env` file with the following variables:

```env
# Environment
ENVIRONMENT=production
DEBUG=false

# API Configuration
API_KEYS=your-api-key-1,your-api-key-2
SECRET_KEY=your-secret-key-change-in-production

# ColabFold Settings
MAX_SEQUENCE_LENGTH=2000
DEFAULT_NUM_MODELS=5
COLABFOLD_USE_GPU=true

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/colabfold
REDIS_URL=redis://localhost:6379/0

# Storage (choose one)
STORAGE_TYPE=local  # or 's3' or 'gcs'
S3_BUCKET=your-bucket  # if using S3
GCS_BUCKET=your-bucket  # if using GCS

# Monitoring
SENTRY_DSN=your-sentry-dsn  # Optional
```

## 📡 API Endpoints

### Submit Job
```http
POST /api/v1/fold
X-API-Key: your-api-key

{
  "sequence": "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG",
  "job_id": "unique_job_id",
  "webhook_url": "https://your-domain.com/webhook",
  "options": {
    "num_models": 5,
    "num_recycles": 3,
    "use_templates": false,
    "use_amber": false
  }
}
```

### Check Status
```http
GET /api/v1/status/{job_id}
```

### Get Results
```http
GET /api/v1/results/{job_id}
```

### Download PDB
```http
GET /api/v1/results/{job_id}/pdb
```

### Health Check
```http
GET /health
```

### Metrics
```http
GET /metrics
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=app --cov-report=html

# Run specific test file
pytest tests/test_api.py -v

# Run integration tests
pytest tests/test_integration.py -v
```

## 📊 Monitoring

### Prometheus Metrics
- `colabfold_jobs_total`: Total number of jobs processed
- `colabfold_processing_time`: Job processing time histogram
- `colabfold_active_jobs`: Currently active jobs gauge
- `colabfold_failed_jobs_total`: Total failed jobs counter

### Grafana Dashboard
Access at `http://localhost:3001` (default credentials: admin/admin)

## 🚀 Production Deployment

### Using Docker Swarm
```bash
docker stack deploy -c docker-compose.yml colabfold
```

### Using Kubernetes
```bash
kubectl apply -f k8s/
```

### Cloud Deployment Options

#### AWS ECS
```bash
# Build and push to ECR
aws ecr get-login-password | docker login --username AWS --password-stdin $ECR_URI
docker build -t colabfold-api .
docker tag colabfold-api:latest $ECR_URI/colabfold-api:latest
docker push $ECR_URI/colabfold-api:latest

# Deploy with ECS
aws ecs update-service --cluster your-cluster --service colabfold-api --force-new-deployment
```

#### Google Cloud Run
```bash
# Build and deploy
gcloud builds submit --tag gcr.io/PROJECT-ID/colabfold-api
gcloud run deploy colabfold-api --image gcr.io/PROJECT-ID/colabfold-api
```

#### Heroku
```bash
heroku create colabfold-api
heroku addons:create heroku-postgresql:hobby-dev
heroku addons:create heroku-redis:hobby-dev
git push heroku main
```

## 🔐 Security

- API key authentication required for all mutation endpoints
- Rate limiting: 10 requests per minute per IP
- Input validation for all sequences
- CORS configuration for allowed origins
- SQL injection protection via SQLAlchemy ORM
- XSS protection headers

## 📈 Performance

- Handles 100+ concurrent requests
- Average response time: <100ms for status checks
- Processing time: ~30-300 seconds per protein (depends on length)
- Auto-scaling based on queue depth

## 🤝 Integration with Convex

The service integrates seamlessly with Convex backend:

```typescript
// In your Convex action
import { processWithColabFold } from "./colabfoldClient";

// Process a job
const result = await processWithColabFold(ctx, {
  jobId: "job_123",
});
```

## 📝 License

MIT License - see LICENSE file for details

## 🆘 Support

For issues and questions:
- GitHub Issues: [github.com/yourorg/colabfold-api/issues](https://github.com)
- Documentation: [docs.colabfold-api.com](https://docs.example.com)

## 🙏 Acknowledgments

- ColabFold team for the amazing protein folding implementation
- AlphaFold team at DeepMind for the revolutionary algorithm
- FastAPI for the excellent web framework