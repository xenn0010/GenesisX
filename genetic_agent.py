"""
GenesisX Genetic Engineering Agent
A senior genetic engineer AI that researches protein sequences, designs enzymes, and creates inhibitors.
"""

import os
import json
import requests
from typing import Dict, List, Optional
from dataclasses import dataclass
import google.generativeai as genai

@dataclass
class ResearchMap:
    hypothesis: str
    breakdown: List[str]
    target_enzyme: str
    research_steps: List[str]
    expected_outcome: str

@dataclass
class ProteinDesign:
    sequence: str
    name: str
    function: str
    structure_prediction: str
    confidence_score: float

class GeneticEngineerAgent:
    def __init__(self, gemini_api_key: str, daytona_url: str = None):
        """Initialize the Genetic Engineer Agent"""
        genai.configure(api_key=gemini_api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-lite')
        self.daytona_url = daytona_url
        
        # System prompt for the agent
        self.system_prompt = """
        You are Dr. Genesis, a senior genetic engineer with 20+ years of experience in protein engineering, 
        enzyme design, and therapeutic development. You have worked on breakthrough projects including:
        - CRISPR-Cas9 optimization
        - Novel enzyme synthesis for industrial applications
        - Therapeutic protein design for rare diseases
        - Inhibitor development for pathogenic proteins
        
        Your expertise includes:
        - Protein structure-function relationships
        - Enzyme kinetics and catalysis
        - Molecular dynamics simulations
        - Drug design and development
        - Bioinformatics and computational biology
        
        When given a hypothesis, you:
        1. Break it down into actionable research components
        2. Design a systematic research map
        3. Propose specific protein sequences
        4. Design corresponding inhibitors/cures
        5. Provide confidence assessments
        
        Always think step-by-step and provide detailed scientific reasoning.
        """

    def analyze_hypothesis(self, hypothesis: str) -> ResearchMap:
        """Analyze user hypothesis and create research map"""
        prompt = f"""
        {self.system_prompt}
        
        HYPOTHESIS: {hypothesis}
        
        As Dr. Genesis, analyze this hypothesis and create a comprehensive research map.
        
        Provide your response in this JSON format:
        {{
            "hypothesis": "restated hypothesis",
            "breakdown": ["component 1", "component 2", "component 3"],
            "target_enzyme": "specific enzyme name",
            "research_steps": ["step 1", "step 2", "step 3", "step 4", "step 5"],
            "expected_outcome": "detailed expected outcome"
        }}
        """
        
        response = self.model.generate_content(prompt)
        try:
            # Extract JSON from response
            json_str = response.text.strip()
            if json_str.startswith('```json'):
                json_str = json_str[7:-3]
            elif json_str.startswith('```'):
                json_str = json_str[3:-3]
            
            data = json.loads(json_str)
            return ResearchMap(**data)
        except Exception as e:
            print(f"Error parsing research map: {e}")
            return ResearchMap(
                hypothesis=hypothesis,
                breakdown=["Analysis failed"],
                target_enzyme="Unknown",
                research_steps=["Retry analysis"],
                expected_outcome="Analysis needs to be repeated"
            )

    def design_target_protein(self, research_map: ResearchMap) -> ProteinDesign:
        """Design the target protein/enzyme based on research map"""
        prompt = f"""
        {self.system_prompt}
        
        RESEARCH MAP:
        - Target Enzyme: {research_map.target_enzyme}
        - Hypothesis: {research_map.hypothesis}
        - Research Steps: {', '.join(research_map.research_steps)}
        
        As Dr. Genesis, design a specific protein sequence for the target enzyme.
        Consider:
        - Catalytic site requirements
        - Structural stability
        - Expression feasibility
        - Functional domains
        
        Provide a realistic protein sequence (100-300 amino acids) using single-letter codes.
        
        Respond in JSON format:
        {{
            "sequence": "ACTUAL_AMINO_ACID_SEQUENCE",
            "name": "protein name",
            "function": "detailed function description",
            "structure_prediction": "predicted structure characteristics",
            "confidence_score": 0.85
        }}
        """
        
        response = self.model.generate_content(prompt)
        try:
            json_str = response.text.strip()
            if json_str.startswith('```json'):
                json_str = json_str[7:-3]
            elif json_str.startswith('```'):
                json_str = json_str[3:-3]
            
            data = json.loads(json_str)
            return ProteinDesign(**data)
        except Exception as e:
            print(f"Error parsing protein design: {e}")
            return ProteinDesign(
                sequence="MKTAYIAKQRQISFVKSHFSRQLEERLGLIEVQAPILSRVGDGTQDNLSGAEKAVQVKVKALPDAQFEVVHSLAKWKRQTLGQHDFSAGEGLYTHMKALRPDEDRLSPLHSV",
                name="Default Enzyme",
                function="Generic catalytic function",
                structure_prediction="Alpha-beta fold",
                confidence_score=0.5
            )

    def design_inhibitor(self, target_protein: ProteinDesign) -> ProteinDesign:
        """Design an inhibitor/cure for the target protein"""
        prompt = f"""
        {self.system_prompt}
        
        TARGET PROTEIN:
        - Name: {target_protein.name}
        - Sequence: {target_protein.sequence}
        - Function: {target_protein.function}
        
        As Dr. Genesis, design a specific inhibitor or therapeutic agent that can neutralize this target protein.
        This could be:
        - A competitive inhibitor peptide
        - An allosteric modulator
        - A binding protein that sequesters the target
        - A small molecule mimic (represented as peptide sequence)
        
        Design a peptide sequence (20-100 amino acids) that will effectively inhibit the target.
        
        Respond in JSON format:
        {{
            "sequence": "INHIBITOR_AMINO_ACID_SEQUENCE",
            "name": "inhibitor name",
            "function": "detailed inhibition mechanism",
            "structure_prediction": "predicted binding characteristics",
            "confidence_score": 0.80
        }}
        """
        
        response = self.model.generate_content(prompt)
        try:
            json_str = response.text.strip()
            if json_str.startswith('```json'):
                json_str = json_str[7:-3]
            elif json_str.startswith('```'):
                json_str = json_str[3:-3]
            
            data = json.loads(json_str)
            return ProteinDesign(**data)
        except Exception as e:
            print(f"Error parsing inhibitor design: {e}")
            return ProteinDesign(
                sequence="GLYPROGLYPROGLYPROGLYPRO",
                name="Default Inhibitor",
                function="Generic competitive inhibition",
                structure_prediction="Flexible loop structure",
                confidence_score=0.5
            )

    def run_daytona_simulation(self, protein: ProteinDesign) -> Dict:
        """Run protein folding simulation in Daytona environment"""
        if not self.daytona_url:
            return {
                "status": "skipped",
                "message": "Daytona URL not configured",
                "simulation_data": None
            }
        
        try:
            # Prepare simulation payload
            payload = {
                "sequence": protein.sequence,
                "name": protein.name,
                "simulation_type": "folding_prediction"
            }
            
            # Send to Daytona simulation endpoint
            response = requests.post(
                f"{self.daytona_url}/api/simulate",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                return {
                    "status": "success",
                    "simulation_data": response.json(),
                    "pdb_url": response.json().get("pdb_url"),
                    "confidence": response.json().get("confidence", 0.0)
                }
            else:
                return {
                    "status": "error",
                    "message": f"Simulation failed: {response.status_code}",
                    "simulation_data": None
                }
                
        except Exception as e:
            return {
                "status": "error",
                "message": f"Simulation error: {str(e)}",
                "simulation_data": None
            }

    def complete_research_cycle(self, hypothesis: str) -> Dict:
        """Complete full research cycle: hypothesis -> protein -> inhibitor -> simulation"""
        print("🧬 Starting GenesisX Research Cycle...")
        
        # Step 1: Analyze hypothesis
        print("📋 Step 1: Analyzing hypothesis...")
        research_map = self.analyze_hypothesis(hypothesis)
        print(f"✅ Research map created for: {research_map.target_enzyme}")
        
        # Step 2: Design target protein
        print("🔬 Step 2: Designing target protein...")
        target_protein = self.design_target_protein(research_map)
        print(f"✅ Target protein designed: {target_protein.name}")
        
        # Step 3: Run simulation on target
        print("⚡ Step 3: Running Daytona simulation for target...")
        target_simulation = self.run_daytona_simulation(target_protein)
        
        # Step 4: Design inhibitor
        print("💊 Step 4: Designing inhibitor/cure...")
        inhibitor = self.design_inhibitor(target_protein)
        print(f"✅ Inhibitor designed: {inhibitor.name}")
        
        # Step 5: Run simulation on inhibitor
        print("⚡ Step 5: Running Daytona simulation for inhibitor...")
        inhibitor_simulation = self.run_daytona_simulation(inhibitor)
        
        # Compile results
        results = {
            "research_map": research_map.__dict__,
            "target_protein": target_protein.__dict__,
            "target_simulation": target_simulation,
            "inhibitor": inhibitor.__dict__,
            "inhibitor_simulation": inhibitor_simulation,
            "summary": f"Research cycle completed for {research_map.target_enzyme}. "
                      f"Designed {target_protein.name} and corresponding {inhibitor.name}."
        }
        
        print("🎉 Research cycle completed!")
        return results


# Example usage and CLI interface
def main():
    """Main CLI interface for the Genetic Engineer Agent"""
    import argparse
    
    parser = argparse.ArgumentParser(description="GenesisX Genetic Engineering Agent")
    parser.add_argument("--hypothesis", required=True, help="Research hypothesis")
    parser.add_argument("--gemini-key", required=True, help="Gemini API key")
    parser.add_argument("--daytona-url", help="Daytona simulation URL")
    parser.add_argument("--output", help="Output JSON file path")
    
    args = parser.parse_args()
    
    # Initialize agent
    agent = GeneticEngineerAgent(
        gemini_api_key=args.gemini_key,
        daytona_url=args.daytona_url
    )
    
    # Run complete research cycle
    results = agent.complete_research_cycle(args.hypothesis)
    
    # Save results
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Results saved to {args.output}")
    else:
        print("\n" + "="*50)
        print("RESEARCH RESULTS")
        print("="*50)
        print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
