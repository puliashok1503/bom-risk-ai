from core.risk_rules import RiskItem, clamp_score, sort_top_risks

def main():
    print("=== Testing BOM Risk Rules Module===\n")

    sample_risks = [
        RiskItem(name="Part A", severity=10, description="Low risk"),
        RiskItem(name="Part B", severity=25, description="High risk"),
        RiskItem(name="Part C", severity=15, description="Medium risk"),
    ]

    top_risks = evaluate_risks(sample_risks, top_n=2)
    print("Top 2 Risks (evaluate_risks):")
    for r in top_risks:
        print(f"{r.name} | Severity: {r.severity} | {r.description}")
    print()