"""
GenesisX API Server
Flask web API for the Genetic Engineering Agent
"""

import os
import json
from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
from dotenv import load_dotenv
from genetic_agent import GeneticEngineerAgent

# Load environment variables
load_dotenv()

app = Flask(__name__, static_folder='protein-folding-api/dist', static_url_path='')
CORS(app)

# Initialize the agent
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
DAYTONA_URL = os.getenv('DAYTONA_URL')

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable is required")

agent = GeneticEngineerAgent(
    gemini_api_key=GEMINI_API_KEY,
    daytona_url=DAYTONA_URL
)

# Frontend routes
@app.route('/')
def serve_frontend():
    """Serve the main frontend application"""
    try:
        return send_file('protein-folding-api/dist/index.html')
    except FileNotFoundError:
        return jsonify({
            "error": "Frontend not built. Please run 'npm run build' in protein-folding-api directory"
        }), 404

@app.route('/<path:path>')
def serve_static(path):
    """Serve static frontend assets"""
    try:
        return send_from_directory('protein-folding-api/dist', path)
    except FileNotFoundError:
        # Fallback to index.html for React Router
        try:
            return send_file('protein-folding-api/dist/index.html')
        except FileNotFoundError:
            return jsonify({
                "error": "Frontend not built. Please run 'npm run build' in protein-folding-api directory"
            }), 404

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "GenesisX Genetic Engineering Agent",
        "version": "1.0.0",
        "frontend_available": os.path.exists('protein-folding-api/dist/index.html')
    })

@app.route('/api/research', methods=['POST'])
def run_research():
    """Run complete research cycle"""
    try:
        data = request.get_json()
        
        if not data or 'hypothesis' not in data:
            return jsonify({
                "error": "Missing 'hypothesis' in request body"
            }), 400
        
        hypothesis = data['hypothesis']
        
        # Run the complete research cycle
        results = agent.complete_research_cycle(hypothesis)
        
        return jsonify({
            "success": True,
            "results": results
        })
        
    except Exception as e:
        return jsonify({
            "error": f"Research failed: {str(e)}"
        }), 500

@app.route('/api/analyze', methods=['POST'])
def analyze_hypothesis():
    """Analyze hypothesis and create research map only"""
    try:
        data = request.get_json()
        
        if not data or 'hypothesis' not in data:
            return jsonify({
                "error": "Missing 'hypothesis' in request body"
            }), 400
        
        hypothesis = data['hypothesis']
        research_map = agent.analyze_hypothesis(hypothesis)
        
        return jsonify({
            "success": True,
            "research_map": research_map.__dict__
        })
        
    except Exception as e:
        return jsonify({
            "error": f"Analysis failed: {str(e)}"
        }), 500

@app.route('/api/design-protein', methods=['POST'])
def design_protein():
    """Design target protein from research map"""
    try:
        data = request.get_json()
        
        required_fields = ['hypothesis', 'target_enzyme', 'research_steps']
        if not data or not all(field in data for field in required_fields):
            return jsonify({
                "error": f"Missing required fields: {required_fields}"
            }), 400
        
        # Create research map from provided data
        from genetic_agent import ResearchMap
        research_map = ResearchMap(
            hypothesis=data['hypothesis'],
            breakdown=data.get('breakdown', []),
            target_enzyme=data['target_enzyme'],
            research_steps=data['research_steps'],
            expected_outcome=data.get('expected_outcome', '')
        )
        
        protein = agent.design_target_protein(research_map)
        
        return jsonify({
            "success": True,
            "protein": protein.__dict__
        })
        
    except Exception as e:
        return jsonify({
            "error": f"Protein design failed: {str(e)}"
        }), 500

@app.route('/api/design-inhibitor', methods=['POST'])
def design_inhibitor():
    """Design inhibitor for target protein"""
    try:
        data = request.get_json()
        
        required_fields = ['sequence', 'name', 'function']
        if not data or not all(field in data for field in required_fields):
            return jsonify({
                "error": f"Missing required fields: {required_fields}"
            }), 400
        
        # Create protein design from provided data
        from genetic_agent import ProteinDesign
        target_protein = ProteinDesign(
            sequence=data['sequence'],
            name=data['name'],
            function=data['function'],
            structure_prediction=data.get('structure_prediction', ''),
            confidence_score=data.get('confidence_score', 0.5)
        )
        
        inhibitor = agent.design_inhibitor(target_protein)
        
        return jsonify({
            "success": True,
            "inhibitor": inhibitor.__dict__
        })
        
    except Exception as e:
        return jsonify({
            "error": f"Inhibitor design failed: {str(e)}"
        }), 500

@app.route('/api/simulate', methods=['POST'])
def run_simulation():
    """Run Daytona simulation for protein"""
    try:
        data = request.get_json()
        
        required_fields = ['sequence', 'name']
        if not data or not all(field in data for field in required_fields):
            return jsonify({
                "error": f"Missing required fields: {required_fields}"
            }), 400
        
        # Create protein design from provided data
        from genetic_agent import ProteinDesign
        protein = ProteinDesign(
            sequence=data['sequence'],
            name=data['name'],
            function=data.get('function', ''),
            structure_prediction=data.get('structure_prediction', ''),
            confidence_score=data.get('confidence_score', 0.5)
        )
        
        simulation_result = agent.run_daytona_simulation(protein)
        
        return jsonify({
            "success": True,
            "simulation": simulation_result
        })
        
    except Exception as e:
        return jsonify({
            "error": f"Simulation failed: {str(e)}"
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Endpoint not found",
        "available_endpoints": [
            "GET /health",
            "POST /api/research",
            "POST /api/analyze", 
            "POST /api/design-protein",
            "POST /api/design-inhibitor",
            "POST /api/simulate"
        ]
    }), 404

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    
    print("🧬 Starting GenesisX API Server...")
    print(f"📡 Server will run on port {port}")
    print(f"🔧 Debug mode: {debug}")
    
    if DAYTONA_URL:
        print(f"⚡ Daytona integration enabled: {DAYTONA_URL}")
    else:
        print("⚠️  Daytona integration disabled (no DAYTONA_URL)")
    
    app.run(host='0.0.0.0', port=port, debug=debug)
