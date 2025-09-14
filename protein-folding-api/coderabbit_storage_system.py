#!/usr/bin/env python3
"""
CodeRabbit Storage System for Protein Sequences
Uses Git repositories to store protein sequences as "code" with AI review
"""

import os
import json
import subprocess
import requests
from datetime import datetime
from pathlib import Path

class ProteinSequenceStorage:
    def __init__(self, repo_path="protein-sequences", convex_url="https://perceptive-armadillo-373.convex.cloud"):
        self.repo_path = Path(repo_path)
        self.convex_url = convex_url
        self.sequences_dir = self.repo_path / "sequences"
        self.analysis_dir = self.repo_path / "analysis"
        self.results_dir = self.repo_path / "results"
        
    def initialize_repository(self):
        """Initialize Git repository for protein sequences"""
        print("🔧 Initializing protein sequence repository...")
        
        # Create directories
        self.sequences_dir.mkdir(parents=True, exist_ok=True)
        self.analysis_dir.mkdir(parents=True, exist_ok=True)
        self.results_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize Git repo if not exists
        if not (self.repo_path / ".git").exists():
            subprocess.run(["git", "init"], cwd=self.repo_path, check=True)
            print("✅ Git repository initialized")
        
        # Create .gitignore
        gitignore_content = """# Protein sequence files
*.pdb
*.fasta
*.log

# Analysis results
analysis/*.json
results/*.pdb

# Keep only source files
!sequences/*.py
!analysis/*.py
!results/*.py
"""
        (self.repo_path / ".gitignore").write_text(gitignore_content)
        
        # Create README
        readme_content = """# Protein Sequences Repository

This repository stores protein sequences as Python code for version control and AI review.

## Structure
- `sequences/` - Protein sequence definitions
- `analysis/` - Analysis and validation code
- `results/` - Folding results and PDB files

## Usage
Each protein sequence is stored as a Python class with:
- Sequence data
- Metadata
- Validation methods
- Analysis results

## CodeRabbit Integration
CodeRabbit reviews protein sequences for:
- Biological validity
- Sequence quality
- Safety assessment
- Optimization suggestions
"""
        (self.repo_path / "README.md").write_text(readme_content)
        
        print("✅ Repository structure created")
    
    def create_protein_sequence_file(self, sequence_data):
        """Create a Python file for a protein sequence"""
        name = sequence_data["name"].replace(" ", "_").replace("-", "_")
        filename = f"{name.lower()}.py"
        filepath = self.sequences_dir / filename
        
        # Generate Python class for the protein
        class_content = f'''"""
Protein Sequence: {sequence_data["name"]}
Description: {sequence_data.get("description", "No description")}
Created: {datetime.now().isoformat()}
"""

from typing import List, Dict, Any
from dataclasses import dataclass

@dataclass
class ProteinSequence:
    """Protein sequence with validation and analysis methods"""
    
    # Sequence data
    name: str = "{sequence_data["name"]}"
    sequence: str = "{sequence_data["sequence"]}"
    description: str = "{sequence_data.get("description", "No description")}"
    length: int = {len(sequence_data["sequence"])}
    
    # Metadata
    created_at: str = "{datetime.now().isoformat()}"
    version: str = "1.0.0"
    status: str = "draft"  # draft, validated, approved, rejected
    
    # Biological properties
    amino_acid_composition: Dict[str, int] = None
    molecular_weight: float = None
    isoelectric_point: float = None
    
    def __post_init__(self):
        """Calculate biological properties after initialization"""
        self.amino_acid_composition = self._calculate_composition()
        self.molecular_weight = self._calculate_molecular_weight()
        self.isoelectric_point = self._calculate_pi()
    
    def _calculate_composition(self) -> Dict[str, int]:
        """Calculate amino acid composition"""
        composition = {{}}
        for aa in "ACDEFGHIKLMNPQRSTVWY":
            composition[aa] = self.sequence.count(aa)
        return composition
    
    def _calculate_molecular_weight(self) -> float:
        """Calculate approximate molecular weight"""
        # Amino acid molecular weights (Da)
        aa_weights = {{
            'A': 89.09, 'R': 174.20, 'N': 132.12, 'D': 133.10, 'C': 121.16,
            'Q': 146.15, 'E': 147.13, 'G': 75.07, 'H': 155.16, 'I': 131.17,
            'L': 131.17, 'K': 146.19, 'M': 149.21, 'F': 165.19, 'P': 115.13,
            'S': 105.09, 'T': 119.12, 'W': 204.23, 'Y': 181.19, 'V': 117.15
        }}
        
        total_weight = sum(aa_weights.get(aa, 0) for aa in self.sequence)
        # Subtract water weight for each peptide bond
        return total_weight - (len(self.sequence) - 1) * 18.015
    
    def _calculate_pi(self) -> float:
        """Calculate isoelectric point (simplified)"""
        # Simplified pI calculation
        charged_aa = self.sequence.count('R') + self.sequence.count('H') + self.sequence.count('K')
        acidic_aa = self.sequence.count('D') + self.sequence.count('E')
        
        if charged_aa == 0 and acidic_aa == 0:
            return 7.0
        
        # Very simplified pI estimation
        return 7.0 + (charged_aa - acidic_aa) * 0.5
    
    def validate_sequence(self) -> Dict[str, Any]:
        """Validate protein sequence"""
        errors = []
        warnings = []
        
        # Check for valid amino acids
        valid_aa = set("ACDEFGHIKLMNPQRSTVWY")
        invalid_chars = set(self.sequence) - valid_aa
        if invalid_chars:
            errors.append(f"Invalid amino acids: {{', '.join(invalid_chars)}}")
        
        # Check length
        if self.length < 10:
            errors.append("Sequence too short (minimum 10 amino acids)")
        elif self.length > 2000:
            errors.append("Sequence too long (maximum 2000 amino acids)")
        
        # Check for unusual patterns
        if 'C' in self.sequence and self.sequence.count('C') % 2 != 0:
            warnings.append("Odd number of cysteines - may cause disulfide bond issues")
        
        if self.sequence.count('P') > self.length * 0.1:
            warnings.append("High proline content may affect structure")
        
        return {{
            "is_valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "score": max(0, 100 - len(errors) * 20 - len(warnings) * 5)
        }}
    
    def get_biological_properties(self) -> Dict[str, Any]:
        """Get comprehensive biological properties"""
        composition = self._calculate_composition()
        
        # Calculate ratios
        hydrophobic = sum(composition[aa] for aa in "AILMFWYV") / self.length
        charged = sum(composition[aa] for aa in "RHKD") / self.length
        polar = sum(composition[aa] for aa in "NQST") / self.length
        
        return {{
            "length": self.length,
            "molecular_weight": self.molecular_weight,
            "isoelectric_point": self.isoelectric_point,
            "composition": composition,
            "hydrophobic_ratio": hydrophobic,
            "charged_ratio": charged,
            "polar_ratio": polar,
            "cysteine_count": composition['C'],
            "proline_count": composition['P']
        }}
    
    def to_fasta(self) -> str:
        """Convert to FASTA format"""
        return f">{{self.name}}\\n{{self.sequence}}\\n"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {{
            "name": self.name,
            "sequence": self.sequence,
            "description": self.description,
            "length": self.length,
            "created_at": self.created_at,
            "version": self.version,
            "status": self.status,
            "biological_properties": self.get_biological_properties(),
            "validation": self.validate_sequence()
        }}

# Example usage
if __name__ == "__main__":
    # Create protein instance
    protein = ProteinSequence()
    
    # Validate sequence
    validation = protein.validate_sequence()
    print(f"Validation: {{validation}}")
    
    # Get properties
    properties = protein.get_biological_properties()
    print(f"Properties: {{properties}}")
    
    # Export to FASTA
    print("FASTA format:")
    print(protein.to_fasta())
'''
        
        filepath.write_text(class_content)
        print(f"✅ Created protein sequence file: {filename}")
        return filepath
    
    def create_analysis_file(self, sequence_data, analysis_results):
        """Create analysis file for protein sequence"""
        name = sequence_data["name"].replace(" ", "_").replace("-", "_")
        filename = f"{name.lower()}_analysis.py"
        filepath = self.analysis_dir / filename
        
        analysis_content = f'''"""
Analysis Results for: {sequence_data["name"]}
Generated: {datetime.now().isoformat()}
"""

from typing import Dict, List, Any
import json

class ProteinAnalysis:
    """Analysis results for protein sequence"""
    
    def __init__(self):
        self.sequence_name = "{sequence_data["name"]}"
        self.analysis_date = "{datetime.now().isoformat()}"
        self.results = {json.dumps(analysis_results, indent=2)}
    
    def get_stability_score(self) -> float:
        """Get predicted stability score"""
        return self.results.get("stability_score", 0.0)
    
    def get_confidence_scores(self) -> List[float]:
        """Get per-residue confidence scores"""
        return self.results.get("confidence_scores", [])
    
    def get_secondary_structure(self) -> Dict[str, float]:
        """Get secondary structure predictions"""
        return self.results.get("secondary_structure", {{}})
    
    def get_binding_sites(self) -> List[Dict[str, Any]]:
        """Get predicted binding sites"""
        return self.results.get("binding_sites", [])
    
    def get_recommendations(self) -> List[str]:
        """Get optimization recommendations"""
        return self.results.get("recommendations", [])
    
    def export_results(self) -> Dict[str, Any]:
        """Export all analysis results"""
        return {{
            "sequence_name": self.sequence_name,
            "analysis_date": self.analysis_date,
            "results": self.results
        }}

# Usage example
if __name__ == "__main__":
    analysis = ProteinAnalysis()
    print(f"Stability Score: {{analysis.get_stability_score()}}")
    print(f"Secondary Structure: {{analysis.get_secondary_structure()}}")
'''
        
        filepath.write_text(analysis_content)
        print(f"✅ Created analysis file: {filename}")
        return filepath
    
    def commit_sequence(self, sequence_data, analysis_results=None):
        """Commit protein sequence to Git repository"""
        print(f"📝 Committing protein sequence: {sequence_data['name']}")
        
        # Create sequence file
        seq_file = self.create_protein_sequence_file(sequence_data)
        
        # Create analysis file if results provided
        if analysis_results:
            analysis_file = self.create_analysis_file(sequence_data, analysis_results)
        
        # Add files to Git
        subprocess.run(["git", "add", "sequences/" + seq_file.name], cwd=self.repo_path, check=True)
        if analysis_results:
            subprocess.run(["git", "add", "analysis/" + analysis_file.name], cwd=self.repo_path, check=True)
        
        # Commit with descriptive message
        commit_message = f"Add protein sequence: {sequence_data['name']}\n\n"
        commit_message += f"Sequence: {sequence_data['sequence'][:50]}...\n"
        commit_message += f"Length: {len(sequence_data['sequence'])} amino acids\n"
        if analysis_results:
            commit_message += f"Stability Score: {analysis_results.get('stability_score', 'N/A')}"
        
        subprocess.run([
            "git", "commit", "-m", commit_message
        ], cwd=self.repo_path, check=True)
        
        print(f"✅ Committed: {sequence_data['name']}")
        return True
    
    def create_pull_request(self, sequence_data, analysis_results=None):
        """Create pull request for protein sequence review"""
        print(f"🔄 Creating pull request for: {sequence_data['name']}")
        
        # Create branch
        branch_name = f"protein-{sequence_data['name'].lower().replace(' ', '-')}-{int(datetime.now().timestamp())}"
        subprocess.run(["git", "checkout", "-b", branch_name], cwd=self.repo_path, check=True)
        
        # Commit sequence
        self.commit_sequence(sequence_data, analysis_results)
        
        # Push branch (if remote exists)
        try:
            subprocess.run(["git", "push", "-u", "origin", branch_name], cwd=self.repo_path, check=True)
            print(f"✅ Pushed branch: {branch_name}")
        except subprocess.CalledProcessError:
            print("⚠️ No remote repository configured")
        
        # Create PR description
        pr_description = f"""## Protein Sequence: {sequence_data['name']}

**Description:** {sequence_data.get('description', 'No description')}

**Sequence:** `{sequence_data['sequence']}`

**Length:** {len(sequence_data['sequence'])} amino acids

### Biological Properties
- Molecular Weight: ~{len(sequence_data['sequence']) * 110:.0f} Da
- Amino Acid Composition: {dict((aa, sequence_data['sequence'].count(aa)) for aa in set(sequence_data['sequence']))}

### Analysis Results
{json.dumps(analysis_results, indent=2) if analysis_results else 'No analysis results available'}

### CodeRabbit Review
This protein sequence will be reviewed by CodeRabbit for:
- ✅ Biological validity
- ✅ Sequence quality
- ✅ Safety assessment
- ✅ Optimization suggestions

### Next Steps
1. Review the sequence for biological plausibility
2. Check for potential issues or improvements
3. Approve or request changes based on analysis
"""
        
        print(f"📋 PR Description:")
        print(pr_description)
        
        return {
            "branch": branch_name,
            "description": pr_description,
            "files": [str(self.sequences_dir / f"{sequence_data['name'].lower().replace(' ', '_')}.py")]
        }
    
    def store_sequence_with_analysis(self, sequence_data, analysis_results=None):
        """Complete workflow: store sequence and create PR for review"""
        print(f"🧬 Storing protein sequence: {sequence_data['name']}")
        
        # Initialize repo if needed
        if not (self.repo_path / ".git").exists():
            self.initialize_repository()
        
        # Create PR
        pr_info = self.create_pull_request(sequence_data, analysis_results)
        
        # Submit to Convex for processing
        self.submit_to_convex(sequence_data, pr_info)
        
        return pr_info
    
    def submit_to_convex(self, sequence_data, pr_info):
        """Submit protein sequence to Convex for processing"""
        try:
            response = requests.post(
                f"{self.convex_url}/http/submit-job",
                json={
                    "sequence": sequence_data["sequence"],
                    "name": sequence_data["name"],
                    "userId": "coderabbit_storage",
                    "metadata": {
                        "git_branch": pr_info["branch"],
                        "pr_description": pr_info["description"],
                        "storage_type": "coderabbit_git"
                    }
                },
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Submitted to Convex: {result.get('jobId')}")
                return result.get('jobId')
            else:
                print(f"❌ Failed to submit to Convex: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Error submitting to Convex: {e}")
            return None

def demo_coderabbit_storage():
    """Demonstrate CodeRabbit storage system"""
    print("🐰 CodeRabbit Protein Sequence Storage Demo")
    print("=" * 60)
    
    # Initialize storage system
    storage = ProteinSequenceStorage()
    
    # Demo sequences
    demo_sequences = [
        {
            "name": "Alpha-Helix Protein",
            "sequence": "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG",
            "description": "Classic alpha-helix rich protein for structural studies"
        },
        {
            "name": "Beta-Sheet Protein",
            "sequence": "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG",
            "description": "Beta-sheet rich protein with high stability"
        },
        {
            "name": "Mixed Structure Protein",
            "sequence": "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG",
            "description": "Mixed alpha-beta protein with complex folding"
        }
    ]
    
    # Mock analysis results
    mock_analysis = {
        "stability_score": 0.85,
        "confidence_scores": [0.9] * 65,
        "secondary_structure": {
            "helix": 0.35,
            "sheet": 0.25,
            "coil": 0.40
        },
        "binding_sites": [
            {
                "residues": [10, 11, 12, 13, 14],
                "affinity": 7.2,
                "ligand_type": "ATP"
            }
        ],
        "recommendations": [
            "Sequence shows good stability",
            "Consider optimizing charged residues",
            "Binding site looks promising"
        ]
    }
    
    print("📁 Initializing repository...")
    storage.initialize_repository()
    
    print("\\n🧬 Storing protein sequences...")
    for seq in demo_sequences:
        print(f"\\n📝 Processing: {seq['name']}")
        pr_info = storage.store_sequence_with_analysis(seq, mock_analysis)
        print(f"✅ Created PR: {pr_info['branch']}")
    
    print("\\n🎉 CodeRabbit Storage Demo Complete!")
    print("=" * 60)
    print("✅ Protein sequences stored as Python code")
    print("✅ Git version control enabled")
    print("✅ Ready for CodeRabbit AI review")
    print("✅ Integration with Convex API")
    print("✅ Biological validation included")
    
    print("\\n🔧 Next Steps:")
    print("1. Push to GitHub repository")
    print("2. Enable CodeRabbit for the repository")
    print("3. Create pull requests for review")
    print("4. Get AI feedback on protein designs")
    print("5. Iterate based on suggestions")

if __name__ == "__main__":
    demo_coderabbit_storage()
