from .base_agent import BaseAgent
from core.risk_rules import CostRules, RiskLevel
import numpy as np
import pandas as pd

class CostAgent(BaseAgent):
    """Agent responsible for cost and pricing risk analysis"""
    
    def __init__(self):
        super().__init__("CostAgent")
    
    def analyze(self, bom_df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze BOM for cost-related risks
        
        Args:
            bom_df: DataFrame with columns including 'Cost', 'Supplier', 'PartNumber'
            
        Returns:
            DataFrame with cost risk assessment
        """
        self.log_analysis_start(len(bom_df))
        
        results = []
        
        for idx, row in bom_df.iterrows():
            part_number = row.get('PartNumber', 'Unknown')
            cost = float(row.get('Cost', 0))
            supplier = row.get('Supplier', 'Unknown')
            
            # Simulate supplier count (in real implementation, would query supplier database)
            supplier_count = self._simulate_supplier_count(part_number, cost)
            
            # Assess cost risk
            risk_level, explanation = CostRules.assess_cost_risk(cost, supplier_count)
            
            # Calculate price volatility risk (simulated)
            volatility_risk = self._assess_price_volatility(cost, part_number)
            
            results.append({
                'PartNumber': part_number,
                'Cost': cost,
                'Supplier': supplier,
                'SupplierCount': supplier_count,
                'CostRisk': risk_level.value,
                'CostReason': explanation,
                'PriceVolatility': volatility_risk,
                'CostScore': self._calculate_cost_score(risk_level, volatility_risk)
            })
        
        results_df = pd.DataFrame(results)
        self.log_analysis_complete(len(results_df))
        
        return results_df
    
    def _simulate_supplier_count(self, part_number: str, cost: float) -> int:
        """Simulate supplier count based on part characteristics"""
        # Higher cost parts typically have fewer suppliers
        if cost > 100:
            return np.random.choice([1, 2, 3], p=[0.4, 0.4, 0.2])
        elif cost > 50:
            return np.random.choice([2, 3, 4], p=[0.3, 0.4, 0.3])
        else:
            return np.random.choice([3, 4, 5], p=[0.3, 0.4, 0.3])
    
    def _assess_price_volatility(self, cost: float, part_number: str) -> str:
        """Assess price volatility risk (simulated)"""
        # Simulate volatility based on cost and part type
        if cost > 100:
            return np.random.choice(['High', 'Medium'], p=[0.6, 0.4])
        elif cost > 50:
            return np.random.choice(['Medium', 'Low'], p=[0.6, 0.4])
        else:
            return 'Low'
    
    def _calculate_cost_score(self, risk_level: RiskLevel, volatility: str) -> int:
        """Calculate numerical cost risk score (0-100)"""
        base_score = {
            RiskLevel.LOW: 20,
            RiskLevel.MEDIUM: 50,
            RiskLevel.HIGH: 80,
            RiskLevel.CRITICAL: 95
        }
        
        volatility_modifier = {'Low': 0, 'Medium': 10, 'High': 15}
        
        return min(100, base_score.get(risk_level, 50) + volatility_modifier.get(volatility, 0))