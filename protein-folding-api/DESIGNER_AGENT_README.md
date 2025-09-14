# 🧬 Designer Agent for Protein Sequences

An automated agent that generates protein sequences and submits them to your Convex protein folding API for structure prediction.

## ✨ Features

- **Automatic Sequence Generation**: Creates realistic protein sequences
- **Multiple Styles**: Helix-friendly, balanced, or custom patterns
- **Batch Processing**: Submit multiple sequences at once
- **No LLM Required**: Pure algorithmic sequence generation
- **Convex Integration**: Directly submits to your protein folding API

## 🚀 Quick Start

### 1. Set Environment Variables

```bash
# Windows PowerShell
$env:CONVEX_BASE = "https://perceptive-armadillo-373.convex.cloud"
$env:GOAL = "helix"
$env:N = "5"

# Windows CMD
set CONVEX_BASE=https://perceptive-armadillo-373.convex.cloud
set GOAL=helix
set N=5

# Linux/Mac
export CONVEX_BASE=https://perceptive-armadillo-373.convex.cloud
export GOAL=helix
export N=5
```

### 2. Run the Designer Agent

```bash
# Basic usage
node designer_agent.js

# Or use the provided scripts
.\run_designer_agent.ps1    # PowerShell
.\run_designer_agent.bat    # CMD
```

## 📋 Configuration Options

### Environment Variables

| Variable | Description | Default | Example |
|----------|-------------|---------|---------|
| `CONVEX_BASE` | Your Convex deployment URL | Required | `https://perceptive-armadillo-373.convex.cloud` |
| `GOAL` | Sequence generation style | `"short helix peptide demo"` | `"helix"`, `"balanced"`, `"demo"` |
| `N` | Number of sequences to generate | `10` | `5`, `20`, `50` |

### Sequence Styles

#### 🌀 Helix-Friendly (`GOAL=helix`)
- Enriched with A, L, E, K amino acids
- Optimized for alpha-helix formation
- Length: 30-54 amino acids

#### ⚖️ Balanced (`GOAL=balanced`)
- Equal representation of all amino acids
- Natural protein-like composition
- Length: 30-54 amino acids

#### 🎯 Demo (`GOAL=demo`)
- Quick test sequences
- Mixed patterns
- Length: 30-54 amino acids

## 🔧 Usage Examples

### Generate Helix Sequences
```bash
$env:GOAL="helix"; $env:N="10"; node designer_agent.js
```

### Generate Balanced Sequences
```bash
$env:GOAL="balanced"; $env:N="20"; node designer_agent.js
```

### Quick Demo
```bash
$env:GOAL="demo"; $env:N="3"; node designer_agent.js
```

## 📊 Output

The Designer Agent will:
1. Generate protein sequences based on your goal
2. Submit each sequence to your Convex API
3. Display job IDs for tracking
4. Show progress and completion status

Example output:
```
🧬 Designer Agent: goal="helix"  count=5
🔗 Convex URL: https://perceptive-armadillo-373.convex.cloud
✅ variant_01 enqueued (len=45)  jobId=jd79dngp9vvyggx2k8kk2gh8zd7qk53d
✅ variant_02 enqueued (len=33)  jobId=jd757vzn814kv38g3wj0qsnpan7qk0gt
✅ variant_03 enqueued (len=37)  jobId=jd7ac47wrhzdeyxxag44xcba217qk09r
🎉 All sequences submitted. Open your Colab worker and run the worker cell.
```

## 🔄 Workflow

1. **Designer Agent** generates sequences
2. **Convex API** queues the folding jobs
3. **Colab Worker** processes the jobs
4. **Results** are stored in Convex
5. **Frontend** displays the results

## 🧪 Testing

Test the Designer Agent with a small batch:

```bash
$env:CONVEX_BASE="https://perceptive-armadillo-373.convex.cloud"
$env:GOAL="demo"
$env:N="3"
node designer_agent.js
```

## 🔗 Integration

The Designer Agent integrates with:
- **Convex Protein Folding API**: Submits sequences for processing
- **Colab Worker**: Processes the submitted sequences
- **React Frontend**: Displays results and job status

## 📁 Files

- `designer_agent.js` - Main agent script
- `run_designer_agent.ps1` - PowerShell runner
- `run_designer_agent.bat` - CMD runner
- `designer_agent_package.json` - Package configuration

## 🎯 Next Steps

1. **Run the Designer Agent** to generate sequences
2. **Start your Colab Worker** to process them
3. **Monitor Results** in your Convex dashboard
4. **View Structures** in your React frontend

---

**Ready to design some proteins? Run the Designer Agent and watch the magic happen! 🧬✨**
