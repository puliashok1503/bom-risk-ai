from .base_agent import BaseAgent
from core.risk_rules import ComplianceRules, RiskLevel
import pandas as pd

class ComplianceAgent(BaseAgent):
    """Agent responsible for regulatory compliance checking"""
    
    def __init__(self):
        super().__init__("ComplianceAgent")
    
    def analyze(self, bom_df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze BOM for compliance with EU PPWR, RoHS, REACH regulations
        
        Args:
            bom_df: DataFrame with columns including 'Material', 'PartNumber'
            
        Returns:
            DataFrame with compliance risk assessment
        """
        self.log_analysis_start(len(bom_df))
        
        results = []
        
        for idx, row in bom_df.iterrows():
            part_number = row.get('PartNumber', 'Unknown')
            material = row.get('Material', 'Unknown')
            
            # Check material compliance
            is_compliant, reason, risk_level = ComplianceRules.check_material_compliance(material)
            
            results.append({
                'PartNumber': part_number,
                'Material': material,
                'ComplianceStatus': 'Compliant' if is_compliant else 'Non-Compliant',
                'ComplianceRisk': risk_level.value,
                'ComplianceReason': reason,
                'RegulatoryFlags': self._get_regulatory_flags(material)
            })
        
        results_df = pd.DataFrame(results)
        self.log_analysis_complete(len(results_df))
        
        return results_df
    
    def _get_regulatory_flags(self, material: str) -> str:
        """Get specific regulatory flags for material"""
        flags = []
        material_lower = material.lower()
        
        if any(word in material_lower for word in ['pvc', 'polyvinyl']):
            flags.append('PPWR')
        
        if any(word in material_lower for word in ['lead', 'cadmium', 'mercury']):
            flags.append('RoHS')
        
        if any(svhc in material_lower for svhc in ComplianceRules.SVHC_MATERIALS):
            flags.append('REACH-SVHC')
        
        return '; '.join(flags) if flags else 'None'
