#Shared rules and logics for all risk assessment
import pandas as pd
from enum import Enum
from typing import List, Dict, Tuple

class RiskLevel(Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"

class ComplianceRules:
    """Rules for EU PPWR, RoHS, REACH compliance checks"""
    ROHS_LIMITS = {
        'lead': 1000,
        'mercury': 1000,
        'cadmium': 100,
        'hexavalent_chromium': 1000,
        'pbb': 1000,  # Polybrominated biphenyls
        'pbde': 1000  # Polybrominated diphenyl ethers
    }
    
    # REACH Substances of Very High Concern (SVHCs) - simplified list
    SVHC_MATERIALS = [
        'bis(2-ethylhexyl) phthalate', 'dibutyl phthalate', 'benzyl butyl phthalate',
        'diisobutyl phthalate', 'anthracene', 'triethyl arsenate', 'cobalt dichloride'
    ]
    
    # EU PPWR restricted materials
    PPWR_RESTRICTED = [
        'pvc', 'polyvinyl chloride', 'bisphenol a', 'formaldehyde',
        'heavy metals', 'phthalates'
    ]

    @staticmethod
    def check_material_compliance(material: str) -> Tuple[bool, str, RiskLevel]:
        """Check if material complies with regulations"""
        material_lower = material.lower()
        
        # Check PPWR restrictions
        for restricted in ComplianceRules.PPWR_RESTRICTED:
            if restricted in material_lower:
                return False, f"PPWR violation: {material} contains restricted substance", RiskLevel.CRITICAL
        
        # Check SVHC list
        for svhc in ComplianceRules.SVHC_MATERIALS:
            if svhc in material_lower:
                return False, f"REACH SVHC: {material} is a substance of very high concern", RiskLevel.HIGH
        
        # Additional risk checks
        if any(word in material_lower for word in ['lead', 'cadmium', 'mercury']):
            return False, f"RoHS concern: {material} may contain restricted heavy metals", RiskLevel.HIGH
            
        return True, "Material compliant", RiskLevel.LOW
    
class CostRules:
    """Rules for cost and pricing risk assessment"""
    
    # Cost volatility thresholds
    HIGH_VOLATILITY_THRESHOLD = 0.20  # 20%
    MEDIUM_VOLATILITY_THRESHOLD = 0.10  # 10%
    
    # Price ranges that indicate high risk
    HIGH_COST_THRESHOLD = 100.0  # USD
    
    @staticmethod
    def assess_cost_risk(cost: float, supplier_count: int = 1) -> Tuple[RiskLevel, str]:
        """Assess cost-related risks"""
        risks = []
        risk_level = RiskLevel.LOW
        
        # High-cost component risk
        if cost > CostRules.HIGH_COST_THRESHOLD:
            risks.append("High-value component")
            risk_level = RiskLevel.MEDIUM
        
        # Single/dual sourcing risk
        if supplier_count == 1:
            risks.append("Single source dependency")
            risk_level = RiskLevel.HIGH
        elif supplier_count == 2:
            risks.append("Dual source risk")
            if risk_level == RiskLevel.LOW:
                risk_level = RiskLevel.MEDIUM
        
        # Simulated volatility check (in real implementation, would use historical data)
        if cost > 50:  # Assume higher cost parts have higher volatility
            risks.append("High price volatility potential")
            if risk_level == RiskLevel.LOW:
                risk_level = RiskLevel.MEDIUM
        
        explanation = "; ".join(risks) if risks else "Low cost risk"
        return risk_level, explanation
    
class SourcingRules:
    """Rules for sourcing and supply chain risk assessment"""
    
    # Lead time thresholds (weeks)
    HIGH_LEAD_TIME = 16
    MEDIUM_LEAD_TIME = 8
    
    # Lifecycle risk mapping
    LIFECYCLE_RISK = {
        'Active': RiskLevel.LOW,
        'NRND': RiskLevel.MEDIUM,  # Not Recommended for New Designs
        'EOL': RiskLevel.HIGH,      # End of Life
        'Obsolete': RiskLevel.CRITICAL
    }
    
    @staticmethod
    def assess_sourcing_risk(lead_time: int, lifecycle: str, supplier_count: int = 1) -> Tuple[RiskLevel, str]:
        """Assess sourcing and supply chain risks"""
        risks = []
        risk_level = RiskLevel.LOW
        
        # Lead time risk
        if lead_time >= SourcingRules.HIGH_LEAD_TIME:
            risks.append(f"Long lead time ({lead_time} weeks)")
            risk_level = RiskLevel.HIGH
        elif lead_time >= SourcingRules.MEDIUM_LEAD_TIME:
            risks.append(f"Medium lead time ({lead_time} weeks)")
            risk_level = RiskLevel.MEDIUM
        
        # Lifecycle risk
        lifecycle_risk = SourcingRules.LIFECYCLE_RISK.get(lifecycle, RiskLevel.MEDIUM)
        if lifecycle_risk.value == RiskLevel.CRITICAL.value:
            risks.append(f"Component {lifecycle}")
            risk_level = RiskLevel.CRITICAL
        elif lifecycle_risk.value == RiskLevel.HIGH.value and risk_level != RiskLevel.CRITICAL:
            risks.append(f"Component {lifecycle}")
            risk_level = RiskLevel.HIGH
        
        # Supplier availability risk
        if supplier_count <= 2:
            risks.append("Limited supplier base")
            if risk_level == RiskLevel.LOW:
                risk_level = RiskLevel.MEDIUM
        
        explanation = "; ".join(risks) if risks else "Low sourcing risk"
        return risk_level, explanation