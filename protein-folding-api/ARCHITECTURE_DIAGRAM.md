# 🧬 GenesisX Protein Folding Architecture

## System Overview

```mermaid
graph TB
    subgraph "Frontend Layer"
        A[React Frontend] --> B[Protein Sequence Input]
        A --> C[Job Monitoring Dashboard]
        A --> D[3D Model Viewer]
    end
    
    subgraph "API Layer"
        E[Convex API] --> F[Job Submission]
        E --> G[Status Monitoring]
        E --> H[Result Retrieval]
    end
    
    subgraph "Processing Layer"
        I[Playwright Automation] --> J[ColabFold Notebook]
        J --> K[Google Colab GPU]
        K --> L[3D Structure Prediction]
    end
    
    subgraph "Data Layer"
        M[Convex Database] --> N[Job Queue]
        M --> O[PDB Files]
        M --> P[Analysis Results]
    end
    
    subgraph "Quality Control"
        Q[CodeRabbit] --> R[Sequence Validation]
        Q --> S[Biological Quality Review]
    end
    
    subgraph "Simulation Layer"
        T[Daytona MD] --> U[Molecular Dynamics]
        U --> V[Stability Analysis]
    end
    
    A --> E
    E --> M
    E --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> A
    
    B --> Q
    Q --> R
    R --> S
    
    L --> T
    T --> U
    U --> V
    V --> M
```

## Data Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant C as Convex API
    participant P as Playwright
    participant G as Google Colab
    participant CR as CodeRabbit
    participant D as Daytona
    
    U->>F: Submit Protein Sequence
    F->>CR: Validate Sequence
    CR-->>F: Validation Results
    F->>C: Submit Job
    C->>C: Queue Job
    C-->>F: Job ID
    
    P->>C: Get Next Job
    C-->>P: Job Details
    P->>G: Open ColabFold
    P->>G: Submit Sequence
    G->>G: Predict Structure
    G-->>P: PDB File
    P->>C: Upload Results
    C->>C: Update Job Status
    
    C->>D: Trigger Simulation
    D->>D: Run MD Simulation
    D-->>C: Simulation Results
    
    F->>C: Check Job Status
    C-->>F: Status & Results
    F->>U: Display 3D Model
```

## Component Details

### 🎯 Frontend (React)
- **Protein Sequence Input**: Text area for sequence submission
- **Job Monitoring**: Real-time status updates
- **3D Model Viewer**: Interactive PDB visualization
- **Results Dashboard**: Analysis and download interface

### 🔧 API Layer (Convex)
- **Job Submission**: `/http/submit-job`
- **Status Monitoring**: `/http/job-status/:jobId`
- **Result Retrieval**: `/http/pdb-data/:jobId`
- **User Management**: Job history and preferences

### 🎭 Automation (Playwright)
- **Browser Control**: Automated ColabFold interaction
- **Sequence Submission**: Fills notebook cells
- **Result Extraction**: Downloads PDB files
- **Error Handling**: Robust retry logic

### 🧬 Processing (ColabFold)
- **Structure Prediction**: AI-powered 3D modeling
- **Confidence Scoring**: pLDDT and PAE analysis
- **Multiple Models**: Ensemble predictions
- **Free GPU**: Google Colab resources

### 🗄️ Database (Convex)
- **Job Queue**: Priority-based processing
- **Artifact Storage**: PDB files and plots
- **Results Cache**: Analysis data
- **Real-time Updates**: Live status changes

### 🐰 Quality Control (CodeRabbit)
- **Sequence Validation**: Amino acid verification
- **Length Checking**: Appropriate protein size
- **Format Normalization**: FASTA handling
- **Biological Review**: Quality assessment

### ⚗️ Simulation (Daytona)
- **Molecular Dynamics**: Protein behavior simulation
- **Stability Analysis**: Folding pathway detection
- **Energy Calculations**: Thermodynamic properties
- **Binding Site Prediction**: Functional analysis

## Key Features

### ✅ **Real-time Processing**
- Live job status updates
- Instant result availability
- Real-time error handling

### ✅ **AI-Powered Folding**
- State-of-the-art ColabFold
- Free GPU processing
- High-quality 3D models

### ✅ **Automated Workflow**
- No manual intervention
- Robust error recovery
- Scalable processing

### ✅ **Quality Assurance**
- Sequence validation
- Biological quality review
- Best practices enforcement

### ✅ **Comprehensive Analysis**
- 3D structure prediction
- Molecular dynamics simulation
- Stability and binding analysis

## Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| Frontend | React + Vite | User interface |
| API | Convex | Real-time database |
| Automation | Playwright | Browser automation |
| Folding | ColabFold | AI structure prediction |
| Simulation | Daytona | Molecular dynamics |
| Quality | CodeRabbit | Sequence review |
| Backend | Python | Processing logic |

## Scalability

### 🔄 **Horizontal Scaling**
- Multiple Colab workers
- Load balancing
- Queue management

### 📊 **Performance**
- Real-time updates
- Efficient data storage
- Optimized processing

### 🛡️ **Reliability**
- Error handling
- Retry logic
- Data persistence

---

**This architecture demonstrates cutting-edge bioinformatics meets modern software engineering!** 🧬✨
