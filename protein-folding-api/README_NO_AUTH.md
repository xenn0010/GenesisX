# 🧬 Protein Structure Prediction API (No Authentication)

A complete protein structure prediction API using Convex as the backend and Google Colab for ColabFold processing.

## ✨ Features

- **No Authentication Required** - Simple API access
- **Real-time Job Queue** - Submit jobs and get live updates
- **ColabFold Integration** - Leverages Google Colab's free GPU
- **Persistent Storage** - All results stored in Convex
- **Modern UI** - React frontend with real-time updates
- **REST API** - Easy integration with any application

## 🚀 Quick Start

### 1. Deploy Convex Backend

```bash
cd protein-folding-api
npx convex deploy
```

### 2. Update Configuration

Get your Convex URL from the deployment output and update:

- **Colab Notebook**: Update `CONVEX_URL` in `colab_worker.ipynb`
- **Frontend**: Update API calls to use your Convex URL

### 3. Start Colab Worker

1. Upload `colab_worker.ipynb` to Google Colab
2. Update the `CONVEX_URL` variable
3. Run all cells to start processing jobs

### 4. Use the API

Visit your deployed frontend or use the REST API directly.

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/submit-job` | Submit protein sequence for prediction |
| `GET` | `/job-status/:jobId` | Get job status and details |
| `GET` | `/user-jobs/:userId` | Get user's job history |
| `GET` | `/pdb-data/:jobId` | Download PDB file |
| `GET` | `/job-artifacts/:jobId` | Get all artifacts for a job |

## 🔧 Example Usage

### Submit a Job

```bash
curl -X POST https://your-convex-deployment.convex.cloud/submit-job \
  -H "Content-Type: application/json" \
  -d '{
    "sequence": "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG",
    "name": "My Protein",
    "userId": "user123"
  }'
```

### Get Job Status

```bash
curl https://your-convex-deployment.convex.cloud/job-status/job_id_here
```

### Download PDB File

```bash
curl https://your-convex-deployment.convex.cloud/pdb-data/job_id_here -o protein.pdb
```

## 🏗️ Architecture

```
Client → Convex API → Job Queue → Google Colab (ColabFold) → Results → Convex DB → Client
```

## 📁 Project Structure

```
protein-folding-api/
├── convex/                 # Convex backend
│   ├── schema.ts          # Database schema
│   ├── proteinJobs.ts     # Job management functions
│   └── http.ts            # REST API endpoints
├── src/                   # React frontend
│   └── App.tsx            # Main application
├── colab_worker.ipynb     # Google Colab worker
└── test_simple.py         # API test script
```

## 🧪 Testing

Run the test script to verify your setup:

```bash
python test_simple.py
```

## 🔑 Key Benefits

- **No Authentication** - Simple to use and integrate
- **Cost-Effective** - Uses free tiers of Convex and Google Colab
- **Scalable** - Can handle multiple concurrent jobs
- **Real-time** - Live status updates via Convex subscriptions
- **Persistent** - All results stored and accessible
- **Open** - Easy to extend and customize

## 🚀 Next Steps

1. **Deploy** your Convex backend
2. **Configure** the Colab worker with your Convex URL
3. **Test** with real protein sequences
4. **Scale** by running multiple Colab workers
5. **Customize** the UI and add features as needed

## 📚 Documentation

- [Convex Documentation](https://docs.convex.dev)
- [ColabFold Documentation](https://github.com/sokrypton/ColabFold)
- [React Documentation](https://react.dev)

---

**Ready to predict protein structures? Deploy and start folding! 🧬✨**
