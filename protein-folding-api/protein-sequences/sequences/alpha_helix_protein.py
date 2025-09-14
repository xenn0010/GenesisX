"""
Protein Sequence: Alpha-Helix Protein
Description: Classic alpha-helix rich protein for structural studies
Created: 2025-09-14T13:26:54.655703
"""

from typing import List, Dict, Any
from dataclasses import dataclass

@dataclass
class ProteinSequence:
    """Protein sequence with validation and analysis methods"""
    
    # Sequence data
    name: str = "Alpha-Helix Protein"
    sequence: str = "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG"
    description: str = "Classic alpha-helix rich protein for structural studies"
    length: int = 65
    
    # Metadata
    created_at: str = "2025-09-14T13:26:54.655733"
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
        composition = {}
        for aa in "ACDEFGHIKLMNPQRSTVWY":
            composition[aa] = self.sequence.count(aa)
        return composition
    
    def _calculate_molecular_weight(self) -> float:
        """Calculate approximate molecular weight"""
        # Amino acid molecular weights (Da)
        aa_weights = {
            'A': 89.09, 'R': 174.20, 'N': 132.12, 'D': 133.10, 'C': 121.16,
            'Q': 146.15, 'E': 147.13, 'G': 75.07, 'H': 155.16, 'I': 131.17,
            'L': 131.17, 'K': 146.19, 'M': 149.21, 'F': 165.19, 'P': 115.13,
            'S': 105.09, 'T': 119.12, 'W': 204.23, 'Y': 181.19, 'V': 117.15
        }
        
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
            errors.append(f"Invalid amino acids: {', '.join(invalid_chars)}")
        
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
        
        return {
            "is_valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "score": max(0, 100 - len(errors) * 20 - len(warnings) * 5)
        }
    
    def get_biological_properties(self) -> Dict[str, Any]:
        """Get comprehensive biological properties"""
        composition = self._calculate_composition()
        
        # Calculate ratios
        hydrophobic = sum(composition[aa] for aa in "AILMFWYV") / self.length
        charged = sum(composition[aa] for aa in "RHKD") / self.length
        polar = sum(composition[aa] for aa in "NQST") / self.length
        
        return {
            "length": self.length,
            "molecular_weight": self.molecular_weight,
            "isoelectric_point": self.isoelectric_point,
            "composition": composition,
            "hydrophobic_ratio": hydrophobic,
            "charged_ratio": charged,
            "polar_ratio": polar,
            "cysteine_count": composition['C'],
            "proline_count": composition['P']
        }
    
    def to_fasta(self) -> str:
        """Convert to FASTA format"""
        return f">{self.name}\n{self.sequence}\n"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "name": self.name,
            "sequence": self.sequence,
            "description": self.description,
            "length": self.length,
            "created_at": self.created_at,
            "version": self.version,
            "status": self.status,
            "biological_properties": self.get_biological_properties(),
            "validation": self.validate_sequence()
        }

# Example usage
if __name__ == "__main__":
    # Create protein instance
    protein = ProteinSequence()
    
    # Validate sequence
    validation = protein.validate_sequence()
    print(f"Validation: {validation}")
    
    # Get properties
    properties = protein.get_biological_properties()
    print(f"Properties: {properties}")
    
    # Export to FASTA
    print("FASTA format:")
    print(protein.to_fasta())
