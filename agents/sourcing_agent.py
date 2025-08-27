from .base_agent import BaseAgent
from core.risk_rules import SourcingRules, RiskLevel
import numpy as np
import random
import pandas as pd

class SourcingAgent(BaseAgent):
    """Agent responsible for sourcing and supply chain risk analysis"""
    
    def __init__(self):
        super().__init__("SourcingAgent")
        # In production, would initialize API clients (SiliconExpert, Octopart, etc.)
        self.api_client = None  # Mock API client
    
    def analyze(self, bom_df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze BOM for sourcing and supply chain risks
        
        Args:
            bom_df: DataFrame with columns including 'PartNumber', 'Lifecycle', 'LeadTime'
            
        Returns:
            DataFrame with sourcing risk assessment
        """
        self.log_analysis_start(len(bom_df))
        
        results = []
        
        for idx, row in bom_df.iterrows():
            part_number = row.get('PartNumber', 'Unknown')
            lifecycle = row.get('Lifecycle', 'Unknown')
            lead_time = int(row.get('LeadTime', 0))
            
            # Simulate API call for additional sourcing data
            sourcing_data = self._fetch_sourcing_data(part_number)
            
            # Assess sourcing risk
            risk_level, explanation = SourcingRules.assess_sourcing_risk(
                lead_time, lifecycle, sourcing_data['supplier_count']
            )
            
            results.append({
                'PartNumber': part_number,
                'Lifecycle': lifecycle,
                'LeadTime': lead_time,
                'SupplierCount': sourcing_data['supplier_count'],
                'AlternativeCount': sourcing_data['alternative_count'],
                'SourcingRisk': risk_level.value,
                'SourcingReason': explanation,
                'SupplierRegions': sourcing_data['supplier_regions'],
                'SourcingScore': self._calculate_sourcing_score(risk_level, lead_time, sourcing_data)
            })
        
        results_df = pd.DataFrame(results)
        self.log_analysis_complete(len(results_df))
        
        return results_df
    
    def _fetch_sourcing_data(self, part_number: str) -> dict:
        """
        Mock API call to fetch sourcing data
        In production, would call SiliconExpert, Octopart, or other APIs
        """
        # Simulate API response
        supplier_count = random.randint(1, 6)
        alternative_count = random.randint(0, 8)
        
        regions = ['North America', 'Europe', 'Asia-Pacific', 'Other']
        supplier_regions = random.sample(regions, random.randint(1, 3))
        
        return {
            'supplier_count': supplier_count,
            'alternative_count': alternative_count,
            'supplier_regions': '; '.join(supplier_regions),
            'last_updated': '2025-08-26'
        }
    
    def _calculate_sourcing_score(self, risk_level: RiskLevel, lead_time: int, sourcing_data: dict) -> int:
        """Calculate numerical sourcing risk score (0-100)"""
        base_score = {
            RiskLevel.LOW: 15,
            RiskLevel.MEDIUM: 45,
            RiskLevel.HIGH: 75,
            RiskLevel.CRITICAL: 90
        }
        
        # Adjust based on lead time
        lead_time_modifier = min(20, lead_time - 4) if lead_time > 4 else 0
        
        # Adjust based on supplier diversity
        supplier_modifier = max(0, 5 - sourcing_data['supplier_count']) * 3
        
        return min(100, base_score.get(risk_level, 50) + lead_time_modifier + supplier_modifier)