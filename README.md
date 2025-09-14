# GenesisX - AI Genetic Engineering Agent

A production-ready AI agent that acts as a senior genetic engineer, researching protein sequences using Google Gemini, designing enzymes, and creating inhibitors with Daytona integration for simulation.

## 🧬 Features

- **AI-Powered Research**: Uses Google Gemini to analyze hypotheses and create research maps
- **Protein Design**: Generates realistic protein sequences for target enzymes
- **Inhibitor Development**: Designs therapeutic inhibitors and cures
- **Daytona Integration**: Runs protein folding simulations in secure environments
- **Production Ready**: Flask API with comprehensive error handling
- **CLI Interface**: Command-line tool for direct usage

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the files
# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your API keys
GEMINI_API_KEY=your_gemini_api_key_here
DAYTONA_URL=https://your-daytona-instance.com  # Optional
```

### 3. Usage Options

#### Option A: CLI Interface
```bash
python genetic_agent.py \
  --hypothesis "Design an enzyme that can break down plastic polymers" \
  --gemini-key "your_api_key" \
  --daytona-url "https://your-daytona.com" \
  --output results.json
```

#### Option B: Web API Server
```bash
# Start the API server
python api_server.py

# Make requests to http://localhost:5000
curl -X POST http://localhost:5000/api/research \
  -H "Content-Type: application/json" \
  -d '{"hypothesis": "Design an enzyme that can break down plastic polymers"}'
```

## 📡 API Endpoints

### Complete Research Cycle
```http
POST /api/research
Content-Type: application/json

{
  "hypothesis": "Your research hypothesis here"
}
```

### Individual Steps
- `POST /api/analyze` - Analyze hypothesis only
- `POST /api/design-protein` - Design target protein
- `POST /api/design-inhibitor` - Design inhibitor/cure
- `POST /api/simulate` - Run Daytona simulation

### Health Check
```http
GET /health
```

## 🔬 How It Works

### 1. Hypothesis Analysis
The agent (Dr. Genesis) analyzes your hypothesis and breaks it down into:
- Research components
- Target enzyme identification
- Systematic research steps
- Expected outcomes

### 2. Protein Design
Based on the research map, designs:
- Realistic amino acid sequences (100-300 residues)
- Catalytic site requirements
- Structural stability considerations
- Expression feasibility

### 3. Inhibitor Development
Creates therapeutic agents:
- Competitive inhibitors
- Allosteric modulators
- Binding proteins
- Small molecule mimics

### 4. Simulation Integration
Integrates with Daytona for:
- Protein folding predictions
- Structure validation
- Confidence scoring

## 🧪 Example Usage

```python
from genetic_agent import GeneticEngineerAgent

# Initialize agent
agent = GeneticEngineerAgent(
    gemini_api_key="your_key",
    daytona_url="https://your-daytona.com"
)

# Run complete research cycle
results = agent.complete_research_cycle(
    "Design an enzyme that can neutralize snake venom toxins"
)

print(f"Target Protein: {results['target_protein']['name']}")
print(f"Inhibitor: {results['inhibitor']['name']}")
print(f"Summary: {results['summary']}")
```

## 🏗️ Daytona Integration

The agent integrates seamlessly with Daytona environments:

1. **Automatic Deployment**: Sends protein sequences to Daytona simulation endpoints
2. **Secure Execution**: Runs in isolated environments
3. **Real-time Results**: Gets folding predictions and confidence scores
4. **PDB Generation**: Receives 3D structure files

### Daytona Endpoint Requirements
Your Daytona instance should expose:
```http
POST /api/simulate
{
  "sequence": "PROTEIN_SEQUENCE",
  "name": "protein_name",
  "simulation_type": "folding_prediction"
}
```

## 🔧 Configuration

### Environment Variables
- `GEMINI_API_KEY` (required): Google Gemini API key
- `DAYTONA_URL` (optional): Daytona simulation endpoint
- `PORT` (optional): API server port (default: 5000)
- `DEBUG` (optional): Enable debug mode (default: false)

### System Prompt Customization
The agent uses a comprehensive system prompt defining Dr. Genesis as a senior genetic engineer. You can customize this in `genetic_agent.py`:

```python
self.system_prompt = """
You are Dr. Genesis, a senior genetic engineer...
"""
```

## 📊 Response Format

### Complete Research Results
```json
{
  "research_map": {
    "hypothesis": "...",
    "breakdown": ["..."],
    "target_enzyme": "...",
    "research_steps": ["..."],
    "expected_outcome": "..."
  },
  "target_protein": {
    "sequence": "MKTAYIAK...",
    "name": "Enzyme Name",
    "function": "...",
    "structure_prediction": "...",
    "confidence_score": 0.85
  },
  "target_simulation": {
    "status": "success",
    "pdb_url": "...",
    "confidence": 0.92
  },
  "inhibitor": {
    "sequence": "GLYPRO...",
    "name": "Inhibitor Name",
    "function": "...",
    "structure_prediction": "...",
    "confidence_score": 0.80
  },
  "inhibitor_simulation": {
    "status": "success",
    "pdb_url": "...",
    "confidence": 0.88
  },
  "summary": "Research cycle completed..."
}
```

## 🛡️ Production Considerations

### Security
- API key validation
- Input sanitization
- Rate limiting (implement as needed)
- CORS configuration

### Scalability
- Stateless design
- Async processing capability
- Database integration (add as needed)
- Load balancing ready

### Monitoring
- Health check endpoint
- Comprehensive error handling
- Logging integration
- Performance metrics

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Submit pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

For issues and questions:
1. Check the health endpoint: `GET /health`
2. Review logs for error details
3. Verify API key configuration
4. Test Daytona connectivity

## 🔬 Example Hypotheses

Try these research hypotheses:

1. **Environmental**: "Design an enzyme that can break down microplastics in ocean water"
2. **Medical**: "Create a protein that can neutralize COVID-19 spike protein"
3. **Industrial**: "Develop an enzyme for efficient cellulose breakdown in biofuel production"
4. **Agricultural**: "Design a protein that protects crops from fungal infections"
5. **Therapeutic**: "Create an inhibitor for Alzheimer's disease-related proteins"

---

**GenesisX** - Turning biological discovery into a software development lifecycle. 🧬✨
