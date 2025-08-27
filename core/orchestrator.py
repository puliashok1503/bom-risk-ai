import logging
import pandas as pd
from typing import Dict, Any
from agents.compliance_agent import ComplianceAgent
from agents.cost_agent import CostAgent
from agents.sourcing_agent import SourcingAgent
from agents.summary_agent import SummaryAgent

class BOMRiskOrchestrator:
    """Orchestrates the multi-agent BOM risk analysis workflow"""
    
    def __init__(self):
        self.logger = logging.getLogger("BOMRiskOrchestrator")
        
        # Initialize agents
        self.compliance_agent = ComplianceAgent()
        self.cost_agent = CostAgent()
        self.sourcing_agent = SourcingAgent()
        self.summary_agent = SummaryAgent()
        
        self.logger.info("BOM Risk Orchestrator initialized with all agents")
    
    def analyze_bom(self, bom_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Execute complete BOM risk analysis workflow
        
        Args:
            bom_df: DataFrame with BOM data
            
        Returns:
            Complete risk analysis results
        """
        self.logger.info(f"Starting BOM analysis for {len(bom_df)} components")
        
        try:
            # Step 1: Compliance Analysis
            self.logger.info("Step 1: Running compliance analysis...")
            compliance_results = self.compliance_agent.analyze(bom_df)
            
            # Step 2: Cost Analysis
            self.logger.info("Step 2: Running cost analysis...")
            cost_results = self.cost_agent.analyze(bom_df)
            
            # Step 3: Sourcing Analysis
            self.logger.info("Step 3: Running sourcing analysis...")
            sourcing_results = self.sourcing_agent.analyze(bom_df)
            
            # Step 4: Summary Generation
            self.logger.info("Step 4: Generating summary and recommendations...")
            summary = self.summary_agent.analyze(compliance_results, cost_results, sourcing_results)
            
            # Compile final results
            final_results = {
                'summary': summary,
                'compliance_details': compliance_results.to_dict('records'),
                'cost_details': cost_results.to_dict('records'),
                'sourcing_details': sourcing_results.to_dict('records'),
                'metadata': {
                    'analysis_timestamp': pd.Timestamp.now().isoformat(),
                    'component_count': len(bom_df),
                    'agents_used': ['ComplianceAgent', 'CostAgent', 'SourcingAgent', 'SummaryAgent']
                }
            }
            
            self.logger.info("BOM analysis completed successfully")
            return final_results
            
        except Exception as e:
            self.logger.error(f"Error during BOM analysis: {str(e)}")
            raise
    
    def validate_bom_format(self, bom_df: pd.DataFrame) -> tuple:
        """
        Validate BOM DataFrame format
        
        Returns:
            (is_valid, error_message)
        """
        required_columns = ['PartNumber', 'Material', 'Cost', 'Lifecycle', 'LeadTime', 'Supplier']
        
        missing_columns = [col for col in required_columns if col not in bom_df.columns]
        
        if missing_columns:
            return False, f"Missing required columns: {', '.join(missing_columns)}"
        
        if len(bom_df) == 0:
            return False, "BOM is empty"
        
        return True, "BOM format is valid"