# BOM Risk & Supply Chain Intelligence Platform

A multi-agent AI system for comprehensive Bill of Materials (BOM) risk analysis and supply chain intelligence.

## Features

### 🤖 Multi-Agent Architecture
- **ComplianceAgent**: EU PPWR, RoHS, REACH compliance checking
- **CostAgent**: Price volatility and supplier dependency analysis  
- **SourcingAgent**: Lifecycle status and lead time risk assessment
- **SummaryAgent**: Executive reporting and recommendations

### 📊 Key Capabilities
- **BOM Health Score**: 0-100 scoring system for overall BOM risk
- **Risk Categorization**: Critical, High, Medium, Low risk levels
- **Regulatory Compliance**: Automated checking against EU regulations
- **Supply Chain Intelligence**: Lead time and lifecycle monitoring
- **Cost Risk Analysis**: Price volatility and supplier concentration risks
- **Executive Reporting**: Leadership-friendly summaries and recommendations

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd bom-risk-ai
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
streamlit run app.py
```

## Usage

### BOM File Format
Your CSV file should contain these columns:
- `PartNumber`: Component identifier
- `Material`: Component material description
- `Cost`: Unit cost in USD
- `Lifecycle`: Component lifecycle (Active/NRND/EOL/Obsolete)
- `LeadTime`: Lead time in weeks
- `Supplier`: Primary supplier name

### Example BOM Entry
```csv
PartNumber,Material,Cost,Lifecycle,LeadTime,Supplier
IC001,Silicon,125.50,Active,12,TechCorp
```

## Architecture

### Agent Workflow
1. **Data Ingestion**: BOM file upload and validation
2. **Parallel Analysis**: All agents process BOM simultaneously
3. **Risk Aggregation**: Summary agent compiles results
4. **Executive Reporting**: Dashboard displays insights

### Risk Rules
- **Compliance**: Material restrictions, SVHC checking
- **Cost**: Volatility thresholds, supplier concentration
- **Sourcing**: Lead time limits, lifecycle status

## API Extensions

The platform is designed for easy integration with:
- **SiliconExpert API**: Component lifecycle and pricing data
- **Octopart API**: Supplier and availability information
- **Internal Systems**: ERP, PLM, and procurement systems

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Support

For questions and support, please open an issue in the repository.
"""

print("✅ BOM Risk & Supply Chain Intelligence Platform - Complete Implementation Generated!")
print("\n📁 Generated Files:")
print("├── core/")
print("│   ├── risk_rules.py       # Shared risk assessment rules")
print("│   └── orchestrator.py     # Multi-agent workflow manager")
print("├── agents/")
print("│   ├── base_agent.py       # Base class for all agents")
print("│   ├── compliance_agent.py # EU regulations compliance")
print("│   ├── cost_agent.py       # Cost and pricing risk analysis")
print("│   ├── sourcing_agent.py   # Supply chain risk assessment")
print("│   └── summary_agent.py    # Executive reporting")
print("├── data/")
print("│   └── sample_bom.csv      # Sample BOM data")
print("├── app.py                  # Streamlit dashboard")
print("├── requirements.txt        # Python dependencies")
print("└── README.md              # Project documentation")
print("\n🚀 Ready to run: streamlit run app.py")
