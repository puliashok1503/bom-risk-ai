from abc import ABC, abstractmethod
import logging
import pandas as pd

class BaseAgent(ABC):
    """Base class for all BOM analysis agents"""
    
    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(name)
        
    @abstractmethod
    def analyze(self, bom_df: pd.DataFrame) -> pd.DataFrame:
        """Analyze BOM and return results with risk assessments"""
        pass
    
    def log_analysis_start(self, bom_size: int):
        """Log the start of analysis"""
        self.logger.info(f"{self.name} starting analysis of {bom_size} components")
    
    def log_analysis_complete(self, results_size: int):
        """Log the completion of analysis"""
        self.logger.info(f"{self.name} completed analysis, {results_size} results generated")