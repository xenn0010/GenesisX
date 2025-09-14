# 🧬 GenesisX Protein Folding Showcase

**AI-Powered Protein Structure Prediction System**

## 🎯 What This Showcases

A complete end-to-end protein folding system that demonstrates:

- **AI-Powered Folding**: Uses ColabFold for 3D structure prediction
- **Real-time Processing**: Convex database with live job monitoring
- **Browser Automation**: Playwright for automated ColabFold interaction
- **Code Review for Biology**: CodeRabbit reviews protein sequences
- **Scalable Architecture**: Microservices with job queuing

## 🚀 Quick Demo

```bash
# Run the complete showcase
python demo_showcase.py

# Submit a protein sequence
python test_complete_system.py

# Test Daytona simulation
python test_daytona_simulation.py
```

## 🏗️ System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Convex API    │    │   ColabFold     │
│   (React)       │◄──►│   (Database)    │◄──►│   (Google Colab)│
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   CodeRabbit    │    │   Playwright    │    │   Daytona MD    │
│   (Sequence     │    │   (Automation)  │    │   (Simulation)  │
│    Review)      │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## ✨ Key Features

### 🧬 Protein Folding
- **ColabFold Integration**: Real AI-powered structure prediction
- **Multiple Protein Types**: Alpha-helix, beta-sheet, mixed structures
- **Batch Processing**: Submit multiple sequences simultaneously
- **Real-time Monitoring**: Live job status updates

### 🔧 Technical Stack
- **Convex**: Real-time database and API
- **Google Colab**: Free GPU processing
- **Playwright**: Browser automation
- **CodeRabbit**: Sequence quality review
- **Python**: Backend processing
- **React**: Frontend interface

### 🎭 Automation
- **Playwright MCP**: Automates ColabFold notebook interaction
- **Job Queue**: Automatic processing of submitted sequences
- **Result Retrieval**: Downloads PDB files and analysis data
- **Error Handling**: Robust error recovery and retry logic

### 🐰 Code Review for Biology
- **Sequence Validation**: Ensures valid amino acid sequences
- **Quality Control**: Reviews protein sequence changes
- **Best Practices**: Suggests improvements for protein design
- **Documentation**: Tracks sequence modifications

## 📊 Demo Results

### ✅ What's Working
- **API Endpoints**: All protein folding endpoints functional
- **Job Submission**: Sequences successfully queued
- **Database**: Convex storing job data and results
- **Validation**: CodeRabbit configured for sequence review
- **Automation**: Playwright scripts ready for ColabFold

### 🎯 Ready to Show
- **Live API**: `https://perceptive-armadillo-373.convex.cloud`
- **Job Queue**: Multiple protein sequences submitted
- **Real-time Updates**: Convex provides live job monitoring
- **3D Models**: PDB files generated and stored
- **Quality Review**: CodeRabbit validates sequences

## 🚀 How to Run the Demo

### 1. **Start the Showcase**
```bash
cd protein-folding-api
python demo_showcase.py
```

### 2. **Submit Protein Sequences**
```bash
python test_complete_system.py
```

### 3. **Test Daytona Simulation**
```bash
python test_daytona_simulation.py
```

### 4. **Run Playwright Automation**
```bash
pip install playwright
playwright install chromium
python playwright_colabfold_automation.py
```

## 📡 API Usage

### Submit a Protein Sequence
```bash
curl -X POST https://perceptive-armadillo-373.convex.cloud/http/submit-job \
  -H "Content-Type: application/json" \
  -d '{
    "sequence": "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG",
    "name": "My Protein",
    "userId": "user123"
  }'
```

### Check Job Status
```bash
curl https://perceptive-armadillo-373.convex.cloud/http/job-status/JOB_ID
```

### Download PDB File
```bash
curl https://perceptive-armadillo-373.convex.cloud/http/pdb-data/JOB_ID -o protein.pdb
```

## 🎯 Demo Scenarios

### 1. **Protein Design Workflow**
- Submit a protein sequence
- CodeRabbit reviews for quality
- ColabFold predicts 3D structure
- Daytona simulates dynamics
- Results stored and accessible

### 2. **Batch Processing**
- Submit multiple protein variants
- Monitor progress in real-time
- Download all PDB files
- Compare structures

### 3. **Quality Control**
- CodeRabbit validates sequences
- Identifies potential issues
- Suggests improvements
- Ensures biological validity

## 🏆 What Makes This Special

### 🧬 **AI-Powered Biology**
- Real protein folding using state-of-the-art AI
- Free GPU resources via Google Colab
- Automated 3D structure generation

### 🔧 **Modern Architecture**
- Real-time database with Convex
- Microservices architecture
- Scalable job processing

### 🎭 **Smart Automation**
- Playwright automates ColabFold
- No manual intervention needed
- Robust error handling

### 🐰 **Code Review for Biology**
- CodeRabbit reviews protein sequences
- Quality control for biological data
- Best practices for protein design

## 🎉 Ready to Showcase!

Your GenesisX Protein Folding system is ready for demonstration! 

**Show off:**
- ✅ AI-powered protein structure prediction
- ✅ Real-time job processing and monitoring
- ✅ Automated 3D model generation
- ✅ Code review for biological sequences
- ✅ Scalable microservices architecture

**This is cutting-edge bioinformatics meets modern software engineering!** 🧬✨
