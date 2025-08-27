import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from core.orchestrator import BOMRiskOrchestrator
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)

# Page configuration
st.set_page_config(
    page_title="BOM Risk & Supply Chain Intelligence Platform",
    page_icon="📊",
    layout="wide"
)

def create_sample_bom():
    """Create sample BOM data for demonstration"""
    return pd.DataFrame({
        'PartNumber': ['IC001', 'RES002', 'CAP003', 'CONN004', 'MCU005'],
        'Material': ['Silicon', 'Carbon Film', 'Ceramic with Lead', 'PVC Housing', 'Silicon'],
        'Cost': [125.50, 0.25, 2.10, 15.75, 85.00],
        'Lifecycle': ['Active', 'Active', 'NRND', 'Active', 'EOL'],
        'LeadTime': [12, 2, 18, 6, 24],
        'Supplier': ['TechCorp', 'ResistorCo', 'CapSupply', 'ConnectMax', 'ChipMaker']
    })

def create_health_score_gauge(score):
    """Create a gauge chart for BOM health score"""
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "BOM Health Score"},
        delta = {'reference': 80},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 50], 'color': "lightgray"},
                {'range': [50, 80], 'color': "gray"}],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90}}))
    
    fig.update_layout(height=300)
    return fig

def create_risk_distribution_chart(risk_dist):
    """Create risk distribution pie chart"""
    labels = list(risk_dist.keys())
    values = list(risk_dist.values())
    
    colors = ['#ff4444', '#ff8800', '#ffdd00', '#44ff44']  # Critical, High, Medium, Low
    
    fig = px.pie(
        values=values, 
        names=labels, 
        title="Risk Distribution",
        color_discrete_sequence=colors
    )
    fig.update_layout(height=400)
    return fig

def display_risk_cards(top_risks):
    """Display top risks as cards"""
    if not top_risks:
        st.info("No significant risks identified")
        return
    
    cols = st.columns(len(top_risks))
    
    for i, risk in enumerate(top_risks):
        with cols[i % len(cols)]:
            severity_color = {
                'Critical': '🔴',
                'High': '🟠', 
                'Medium': '🟡',
                'Low': '🟢'
            }.get(risk['severity'], '⚪')
            
            st.markdown(f"""
            <div style="border: 1px solid #ddd; border-radius: 5px; padding: 10px; margin: 5px;">
                <h4>{severity_color} {risk['risk_type']} Risk</h4>
                <p><strong>Part:</strong> {risk['part_number']}</p>
                <p><strong>Severity:</strong> {risk['severity']}</p>
                <p><strong>Issue:</strong> {risk['description']}</p>
                <p><strong>Score:</strong> {risk['score']}/100</p>
            </div>
            """, unsafe_allow_html=True)

def display_recommendations(recommendations):
    """Display recommendations with priority styling"""
    for rec in recommendations:
        priority_color = {
            'High': '🔴',
            'Medium': '🟡',
            'Low': '🟢'
        }.get(rec['priority'], '⚪')
        
        with st.expander(f"{priority_color} {rec['category']} - {rec['priority']} Priority"):
            st.write(f"**Action:** {rec['action']}")
            st.write(f"**Timeline:** {rec['timeline']}")
            st.write(f"**Impact:** {rec['impact']}")

def main():
    """Main Streamlit application"""
    st.title("📊 BOM Risk & Supply Chain Intelligence Platform")
    st.markdown("Multi-agent AI system for comprehensive BOM risk analysis")
    
    # Initialize orchestrator
    if 'orchestrator' not in st.session_state:
        st.session_state.orchestrator = BOMRiskOrchestrator()
    
    # Sidebar for file upload and options
    with st.sidebar:
        st.header("Upload BOM Data")
        
        uploaded_file = st.file_uploader(
            "Choose a CSV file",
            type="csv",
            help="Upload your BOM with columns: PartNumber, Material, Cost, Lifecycle, LeadTime, Supplier"
        )
        
        use_sample = st.button("Use Sample BOM")
        
        st.markdown("---")
        st.markdown("### Required Columns")
        st.markdown("""
        - **PartNumber**: Component identifier
        - **Material**: Component material
        - **Cost**: Unit cost in USD
        - **Lifecycle**: Active/NRND/EOL
        - **LeadTime**: Lead time in weeks
        - **Supplier**: Primary supplier name
        """)
    
    # Main content area
    if uploaded_file is not None or use_sample:
        # Load BOM data
        if use_sample:
            bom_df = create_sample_bom()
            st.success("Sample BOM loaded successfully!")
        else:
            try:
                bom_df = pd.read_csv(uploaded_file)
                st.success("BOM file uploaded successfully!")
            except Exception as e:
                st.error(f"Error reading file: {str(e)}")
                return
        
        # Display BOM preview
        with st.expander("📋 BOM Data Preview"):
            st.dataframe(bom_df)
            st.write(f"Total components: {len(bom_df)}")
        
        # Validate BOM format
        is_valid, error_msg = st.session_state.orchestrator.validate_bom_format(bom_df)
        
        if not is_valid:
            st.error(f"BOM validation failed: {error_msg}")
            return
        
        # Run analysis button
        if st.button("🚀 Run BOM Risk Analysis", type="primary"):
            with st.spinner("Running multi-agent BOM analysis..."):
                try:
                    # Run the analysis
                    results = st.session_state.orchestrator.analyze_bom(bom_df)
                    st.session_state.analysis_results = results
                    
                except Exception as e:
                    st.error(f"Analysis failed: {str(e)}")
                    return
        
        # Display results if available
        if 'analysis_results' in st.session_state:
            results = st.session_state.analysis_results
            summary = results['summary']
            
            st.markdown("---")
            st.header("📈 Analysis Results")
            
            # Top-level metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "BOM Health Score",
                    f"{summary['bom_health_score']}/100",
                    delta=summary['bom_health_score'] - 70
                )
            
            with col2:
                st.metric(
                    "Total Components",
                    summary['total_components']
                )
            
            with col3:
                critical_risks = len([r for r in summary['top_risks'] if r['severity'] == 'Critical'])
                st.metric(
                    "Critical Risks",
                    critical_risks,
                    delta=-critical_risks if critical_risks > 0 else None
                )
            
            with col4:
                high_risks = len([r for r in summary['top_risks'] if r['severity'] == 'High'])
                st.metric(
                    "High Risks",
                    high_risks,
                    delta=-high_risks if high_risks > 0 else None
                )
            
            # Health Score Gauge and Risk Distribution
            col1, col2 = st.columns(2)
            
            with col1:
                gauge_fig = create_health_score_gauge(summary['bom_health_score'])
                st.plotly_chart(gauge_fig, use_container_width=True)
            
            with col2:
                risk_chart = create_risk_distribution_chart(summary['risk_distribution'])
                st.plotly_chart(risk_chart, use_container_width=True)
            
            # Executive Summary
            st.markdown("### 📋 Executive Summary")
            st.markdown(summary['executive_summary'])
            
            # Top Risks
            st.markdown("### ⚠️ Top Risks")
            display_risk_cards(summary['top_risks'])
            
            # Recommendations
            st.markdown("### 💡 Recommendations")
            display_recommendations(summary['recommendations'])
            
            # Detailed Results Tabs
            st.markdown("### 📊 Detailed Analysis Results")
            
            tab1, tab2, tab3, tab4 = st.tabs(["Compliance", "Cost", "Sourcing", "Raw Data"])
            
            with tab1:
                st.subheader("Compliance Analysis")
                compliance_df = pd.DataFrame(results['compliance_details'])
                
                # Filter for non-compliant items
                non_compliant = compliance_df[compliance_df['ComplianceStatus'] == 'Non-Compliant']
                if not non_compliant.empty:
                    st.error(f"⚠️ {len(non_compliant)} components have compliance issues")
                    st.dataframe(non_compliant)
                else:
                    st.success("✅ All components are compliant")
                
                st.dataframe(compliance_df)
            
            with tab2:
                st.subheader("Cost Analysis")
                cost_df = pd.DataFrame(results['cost_details'])
                
                # Cost risk visualization
                fig = px.scatter(
                    cost_df, 
                    x='Cost', 
                    y='CostScore',
                    color='CostRisk',
                    hover_data=['PartNumber'],
                    title="Cost vs Risk Score"
                )
                st.plotly_chart(fig, use_container_width=True)
                
                st.dataframe(cost_df)
            
            with tab3:
                st.subheader("Sourcing Analysis")
                sourcing_df = pd.DataFrame(results['sourcing_details'])
                
                # Lead time vs risk visualization
                fig = px.scatter(
                    sourcing_df,
                    x='LeadTime',
                    y='SourcingScore', 
                    color='SourcingRisk',
                    size='SupplierCount',
                    hover_data=['PartNumber', 'Lifecycle'],
                    title="Lead Time vs Sourcing Risk"
                )
                st.plotly_chart(fig, use_container_width=True)
                
                st.dataframe(sourcing_df)
            
            with tab4:
                st.subheader("Raw Analysis Data")
                st.json(results, expanded=False)
            
            # Export functionality
            st.markdown("---")
            st.subheader("📤 Export Results")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Export summary as JSON
                summary_json = json.dumps(summary, indent=2)
                st.download_button(
                    "Download Summary (JSON)",
                    summary_json,
                    file_name="bom_risk_summary.json",
                    mime="application/json"
                )
            
            with col2:
                # Export detailed results as CSV
                detailed_df = pd.DataFrame(summary['detailed_results'])
                csv = detailed_df.to_csv(index=False)
                st.download_button(
                    "Download Detailed Results (CSV)",
                    csv,
                    file_name="bom_risk_detailed.csv",
                    mime="text/csv"
                )

    else:
        # Welcome screen
        st.markdown("""
        ## Welcome to the BOM Risk Intelligence Platform
        
        This multi-agent AI system provides comprehensive risk analysis for your Bill of Materials (BOM), covering:
        
        ### 🔍 **Compliance Analysis**
        - EU PPWR (Packaging and Packaging Waste Regulation)
        - RoHS (Restriction of Hazardous Substances)
        - REACH (Registration, Evaluation, Authorization of Chemicals)
        
        ### 💰 **Cost Risk Assessment**
        - Price volatility analysis
        - Supplier dependency risks
        - Cost optimization opportunities
        
        ### 🏭 **Supply Chain Intelligence**
        - Lifecycle status monitoring
        - Lead time risk assessment
        - Supplier diversification analysis
        
        ### 📈 **Executive Reporting**
        - BOM Health Score (0-100)
        - Top risk identification
        - Actionable recommendations
        
        ---
        
        **Get started by uploading your BOM CSV file or using the sample data.**
        """)
        
        # Display sample BOM format
        st.subheader("📋 Expected BOM Format")
        sample_bom = create_sample_bom()
        st.dataframe(sample_bom)

if __name__ == "__main__":
    main()