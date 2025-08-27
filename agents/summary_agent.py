from .base_agent import BaseAgent
from core.risk_rules import RiskLevel
import json
import pandas as pd

class SummaryAgent(BaseAgent):
    """Agent responsible for generating executive summaries and BOM health scores"""
    
    def __init__(self):
        super().__init__("SummaryAgent")
    
    def analyze(self, compliance_results: pd.DataFrame, cost_results: pd.DataFrame, 
               sourcing_results: pd.DataFrame) -> dict:
        """
        Generate comprehensive summary from all agent results
        
        Args:
            compliance_results: Results from ComplianceAgent
            cost_results: Results from CostAgent  
            sourcing_results: Results from SourcingAgent
            
        Returns:
            Dictionary with summary metrics, top risks, and recommendations
        """
        self.log_analysis_start(len(compliance_results))
        
        # Merge all results
        merged_df = self._merge_results(compliance_results, cost_results, sourcing_results)
        
        # Calculate BOM Health Score
        health_score = self._calculate_bom_health_score(merged_df)
        
        # Identify top risks
        top_risks = self._identify_top_risks(merged_df)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(merged_df, top_risks)
        
        # Create executive summary
        executive_summary = self._create_executive_summary(health_score, top_risks, len(merged_df))
        
        summary = {
            'bom_health_score': health_score,
            'total_components': len(merged_df),
            'risk_distribution': self._calculate_risk_distribution(merged_df),
            'top_risks': top_risks,
            'recommendations': recommendations,
            'executive_summary': executive_summary,
            'detailed_results': merged_df.to_dict('records')
        }
        
        self.log_analysis_complete(1)
        return summary
    
    def _merge_results(self, compliance_df: pd.DataFrame, cost_df: pd.DataFrame, 
                      sourcing_df: pd.DataFrame) -> pd.DataFrame:
        """Merge results from all agents"""
        # Start with compliance results
        merged = compliance_df.copy()
        
        # Add cost results
        cost_cols = ['CostRisk', 'CostReason', 'Cost', 'PriceVolatility', 'CostScore']
        merged = merged.merge(cost_df[['PartNumber'] + cost_cols], on='PartNumber', how='left')
        
        # Add sourcing results
        sourcing_cols = ['SourcingRisk', 'SourcingReason', 'LeadTime', 'Lifecycle', 'SourcingScore']
        merged = merged.merge(sourcing_df[['PartNumber'] + sourcing_cols], on='PartNumber', how='left')
        
        return merged
    
    def _calculate_bom_health_score(self, merged_df: pd.DataFrame) -> int:
        """Calculate overall BOM health score (0-100, higher is better)"""
        risk_weights = {
            'Critical': 0,
            'High': 25,
            'Medium': 60,
            'Low': 90
        }
        
        scores = []
        
        # Compliance score
        compliance_scores = [risk_weights.get(risk, 50) for risk in merged_df['ComplianceRisk']]
        scores.extend(compliance_scores)
        
        # Cost score (invert since CostScore is risk-based)
        cost_scores = [100 - score for score in merged_df['CostScore'].fillna(50)]
        scores.extend(cost_scores)
        
        # Sourcing score (invert since SourcingScore is risk-based)
        sourcing_scores = [100 - score for score in merged_df['SourcingScore'].fillna(50)]
        scores.extend(sourcing_scores)
        
        return int(sum(scores) / len(scores)) if scores else 50
    
    def _identify_top_risks(self, merged_df: pd.DataFrame, limit: int = 5) -> list:
        """Identify top risks across all categories"""
        risks = []
        
        for idx, row in merged_df.iterrows():
            part_number = row['PartNumber']
            
            # Compliance risks
            if row['ComplianceRisk'] in ['Critical', 'High']:
                risks.append({
                    'part_number': part_number,
                    'risk_type': 'Compliance',
                    'severity': row['ComplianceRisk'],
                    'description': row['ComplianceReason'],
                    'score': 100 if row['ComplianceRisk'] == 'Critical' else 80
                })
            
            # Cost risks
            if row.get('CostScore', 0) > 70:
                risks.append({
                    'part_number': part_number,
                    'risk_type': 'Cost',
                    'severity': row.get('CostRisk', 'Medium'),
                    'description': row.get('CostReason', 'High cost risk'),
                    'score': row.get('CostScore', 70)
                })
            
            # Sourcing risks
            if row.get('SourcingScore', 0) > 70:
                risks.append({
                    'part_number': part_number,
                    'risk_type': 'Sourcing',
                    'severity': row.get('SourcingRisk', 'Medium'),
                    'description': row.get('SourcingReason', 'High sourcing risk'),
                    'score': row.get('SourcingScore', 70)
                })
        
        # Sort by score and return top risks
        risks.sort(key=lambda x: x['score'], reverse=True)
        return risks[:limit]
    
    def _calculate_risk_distribution(self, merged_df: pd.DataFrame) -> dict:
        """Calculate distribution of risk levels"""
        distribution = {
            'Critical': 0,
            'High': 0,
            'Medium': 0,
            'Low': 0
        }
        
        # Count compliance risks
        for risk in merged_df['ComplianceRisk']:
            distribution[risk] = distribution.get(risk, 0) + 1
        
        return distribution
    
    def _generate_recommendations(self, merged_df: pd.DataFrame, top_risks: list) -> list:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Analyze top risks and generate recommendations
        risk_types = set(risk['risk_type'] for risk in top_risks)
        
        if 'Compliance' in risk_types:
            recommendations.append({
                'category': 'Compliance',
                'priority': 'High',
                'action': 'Review and replace non-compliant materials with approved alternatives',
                'timeline': 'Immediate',
                'impact': 'Prevents regulatory violations and potential recalls'
            })
        
        if 'Cost' in risk_types:
            recommendations.append({
                'category': 'Cost Management',
                'priority': 'Medium',
                'action': 'Diversify supplier base for high-cost components and negotiate long-term contracts',
                'timeline': '3-6 months',
                'impact': 'Reduces cost volatility and supply chain dependencies'
            })
        
        if 'Sourcing' in risk_types:
            recommendations.append({
                'category': 'Supply Chain',
                'priority': 'High',
                'action': 'Identify alternative suppliers and qualify backup sources for critical components',
                'timeline': '1-3 months',
                'impact': 'Improves supply chain resilience and reduces lead time risks'
            })
        
        # Add general recommendations
        recommendations.append({
            'category': 'Monitoring',
            'priority': 'Medium',
            'action': 'Implement continuous BOM monitoring with automated alerts for risk changes',
            'timeline': 'Ongoing',
            'impact': 'Enables proactive risk management and faster response times'
        })
        
        return recommendations
    
    def _create_executive_summary(self, health_score: int, top_risks: list, component_count: int) -> str:
        """Create executive summary text"""
        risk_count = len(top_risks)
        health_status = "Excellent" if health_score >= 85 else "Good" if health_score >= 70 else "Fair" if health_score >= 50 else "Poor"
        
        summary = f"""
        BOM Risk Assessment Summary
        
        Overall Health Score: {health_score}/100 ({health_status})
        
        Your bill of materials contains {component_count} components with {risk_count} significant risks identified.
        
        Key Findings:
        - {len([r for r in top_risks if r['severity'] == 'Critical'])} critical risks requiring immediate attention
        - {len([r for r in top_risks if r['severity'] == 'High'])} high risks that should be addressed within 30 days
        - Primary risk categories: {', '.join(set(r['risk_type'] for r in top_risks[:3]))}
        
        Recommendation: {"Immediate action required for critical compliance issues" if health_score < 50 else "Focus on supply chain diversification and cost optimization" if health_score < 70 else "Maintain current monitoring and optimize where possible"}
        """
        
        return summary.strip()