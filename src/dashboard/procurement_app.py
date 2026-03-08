"""
Streamlit dashboard for Carrier Selection Agent - Procurement Team.

This dashboard allows procurement teams to:
- Enter lane and shipment details
- Configure priority weights for cost, reliability, and risk
- View carrier recommendations with scores
- Compare multiple carriers
- Understand feature importance for recommendations

Requirements: 11.1, 11.2, 11.5
"""

import streamlit as st
import requests
from datetime import datetime, date
from typing import Dict, Any, Optional
import pandas as pd


# ============================================================================
# Configuration
# ============================================================================

# API endpoint configuration
API_BASE_URL = st.secrets.get("API_BASE_URL", "http://localhost:8000")

# Page configuration
st.set_page_config(
    page_title="Carrier Selection Agent",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================================
# Helper Functions
# ============================================================================

def call_api(endpoint: str, method: str = "GET", data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Call the FastAPI backend.
    
    Args:
        endpoint: API endpoint path
        method: HTTP method (GET or POST)
        data: Request data for POST requests
        
    Returns:
        API response as dictionary
        
    Raises:
        Exception: If API call fails
    """
    url = f"{API_BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=10)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")
        
        response.raise_for_status()
        return response.json()
    
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {str(e)}")
        if hasattr(e, 'response') and e.response is not None:
            try:
                error_detail = e.response.json()
                st.error(f"Details: {error_detail}")
            except:
                pass
        raise


# ============================================================================
# Main Application
# ============================================================================

def main():
    """Main dashboard application."""
    
    # Title and description
    st.title("🚚 Carrier Selection Agent")
    st.markdown("""
    Welcome to the Carrier Selection Agent dashboard. This AI-powered tool helps you select 
    the optimal carrier for your shipments by balancing cost, reliability, and risk.
    """)
    
    # Sidebar for inputs
    st.sidebar.header("📋 Shipment Details")
    
    # Lane details input form
    st.sidebar.subheader("Lane Information")
    
    origin = st.sidebar.text_input(
        "Origin",
        value="Los Angeles, CA",
        help="Enter the origin location for the shipment"
    )
    
    destination = st.sidebar.text_input(
        "Destination",
        value="New York, NY",
        help="Enter the destination location for the shipment"
    )
    
    # Generate lane_id from origin and destination
    lane_id = f"{origin.replace(' ', '_').replace(',', '')}_to_{destination.replace(' ', '_').replace(',', '')}"
    
    shipment_date = st.sidebar.date_input(
        "Shipment Date",
        value=date.today(),
        help="Select the planned shipment date"
    )
    
    # Priority weights configuration
    st.sidebar.subheader("⚖️ Priority Configuration")
    st.sidebar.markdown("Adjust the weights to reflect your priorities:")
    
    cost_priority = st.sidebar.slider(
        "Cost Priority",
        min_value=0.0,
        max_value=1.0,
        value=0.33,
        step=0.01,
        help="Higher values prioritize lower costs"
    )
    
    reliability_priority = st.sidebar.slider(
        "Reliability Priority (SLA)",
        min_value=0.0,
        max_value=1.0,
        value=0.33,
        step=0.01,
        help="Higher values prioritize on-time delivery"
    )
    
    risk_priority = st.sidebar.slider(
        "Risk Priority",
        min_value=0.0,
        max_value=1.0,
        value=0.34,
        step=0.01,
        help="Higher values prioritize avoiding disruption risks"
    )
    
    # Normalize weights to sum to 1.0
    total_weight = cost_priority + reliability_priority + risk_priority
    if total_weight > 0:
        cost_priority_norm = cost_priority / total_weight
        reliability_priority_norm = reliability_priority / total_weight
        risk_priority_norm = risk_priority / total_weight
    else:
        cost_priority_norm = 0.33
        reliability_priority_norm = 0.33
        risk_priority_norm = 0.34
    
    # Display normalized weights
    st.sidebar.markdown("**Normalized Weights:**")
    st.sidebar.markdown(f"- Cost: {cost_priority_norm:.2%}")
    st.sidebar.markdown(f"- Reliability: {reliability_priority_norm:.2%}")
    st.sidebar.markdown(f"- Risk: {risk_priority_norm:.2%}")
    
    # Get recommendation button
    get_recommendation = st.sidebar.button(
        "🔍 Get Carrier Recommendation",
        type="primary",
        use_container_width=True
    )
    
    # Main content area
    if get_recommendation:
        # Validate inputs
        if not origin or not destination:
            st.error("Please enter both origin and destination.")
            return
        
        # Show loading spinner
        with st.spinner("Analyzing carriers and generating recommendations..."):
            try:
                # Prepare request data
                # Convert date to datetime with time component
                from datetime import datetime as dt
                shipment_datetime = dt.combine(shipment_date, dt.min.time())
                
                request_data = {
                    "lane_id": lane_id,
                    "origin": origin,
                    "destination": destination,
                    "shipment_date": shipment_datetime.isoformat() + "Z",
                    "priority_weights": {
                        "cost_priority": cost_priority_norm,
                        "reliability_priority": reliability_priority_norm,
                        "risk_priority": risk_priority_norm,
                    }
                }
                
                # Call API
                response = call_api("/recommend_carrier", method="POST", data=request_data)
                
                # Display recommended carrier
                st.success("✅ Recommendation generated successfully!")
                
                st.subheader("🏆 Recommended Carrier")
                
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"### {response['recommended_carrier']}")
                    st.markdown(f"**Overall Score:** {response['overall_score']:.3f}")
                
                with col2:
                    st.metric("SLA Probability", f"{response['sla_probability']:.1%}")
                    st.metric("Expected Cost", f"${response['expected_cost']:,.2f}")
                    st.metric("Risk Score", f"{response['risk_score']:.1%}")
                
                # Display carrier comparison table
                st.subheader("📊 Carrier Comparison")
                
                # Convert carrier ranking to DataFrame
                carriers_df = pd.DataFrame(response['carrier_ranking'])
                
                # Format the DataFrame for display
                display_df = carriers_df[[
                    'rank', 'carrier_name', 'overall_score', 
                    'sla_probability', 'expected_cost', 'risk_score'
                ]].copy()
                
                display_df.columns = [
                    'Rank', 'Carrier', 'Overall Score',
                    'SLA Probability', 'Expected Cost', 'Risk Score'
                ]
                
                # Format numeric columns
                display_df['Overall Score'] = display_df['Overall Score'].apply(lambda x: f"{x:.3f}")
                display_df['SLA Probability'] = display_df['SLA Probability'].apply(lambda x: f"{x:.1%}")
                display_df['Expected Cost'] = display_df['Expected Cost'].apply(lambda x: f"${x:,.2f}")
                display_df['Risk Score'] = display_df['Risk Score'].apply(lambda x: f"{x:.1%}")
                
                st.dataframe(
                    display_df,
                    use_container_width=True,
                    hide_index=True
                )
                
                # Display feature importance
                st.subheader("🔍 Feature Importance")
                st.markdown("Top factors influencing the recommendation:")
                
                # Convert feature importance to DataFrame and sort
                features_df = pd.DataFrame([
                    {"Feature": k, "Importance": v}
                    for k, v in response['feature_explanation'].items()
                ]).sort_values('Importance', ascending=False)
                
                # Create bar chart
                st.bar_chart(
                    features_df.set_index('Feature')['Importance'],
                    use_container_width=True
                )
                
                # Show feature importance table
                with st.expander("View Feature Importance Details"):
                    features_display = features_df.copy()
                    features_display['Importance'] = features_display['Importance'].apply(lambda x: f"{x:.1%}")
                    st.dataframe(
                        features_display,
                        use_container_width=True,
                        hide_index=True
                    )
                
            except Exception as e:
                st.error(f"Failed to get recommendation: {str(e)}")
                st.info("Make sure the FastAPI backend is running at: " + API_BASE_URL)
    
    else:
        # Show welcome message and instructions
        st.info("""
        ### Getting Started
        
        1. **Enter Lane Details**: Use the sidebar to specify your origin and destination
        2. **Set Shipment Date**: Choose when you plan to ship
        3. **Configure Priorities**: Adjust the sliders to reflect your priorities:
           - **Cost Priority**: How important is minimizing cost?
           - **Reliability Priority**: How important is on-time delivery?
           - **Risk Priority**: How important is avoiding disruptions?
        4. **Get Recommendation**: Click the button to receive AI-powered carrier recommendations
        
        The system will analyze multiple carriers and provide:
        - A top recommendation with detailed scores
        - A comparison of all evaluated carriers
        - Explanations of why each carrier was scored the way it was
        """)
        
        # Show example weights
        st.subheader("💡 Example Priority Configurations")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**Cost-Focused**")
            st.markdown("- Cost: 60%")
            st.markdown("- Reliability: 25%")
            st.markdown("- Risk: 15%")
            st.caption("Best for non-urgent, price-sensitive shipments")
        
        with col2:
            st.markdown("**Reliability-Focused**")
            st.markdown("- Cost: 20%")
            st.markdown("- Reliability: 60%")
            st.markdown("- Risk: 20%")
            st.caption("Best for time-critical deliveries")
        
        with col3:
            st.markdown("**Risk-Averse**")
            st.markdown("- Cost: 20%")
            st.markdown("- Reliability: 30%")
            st.markdown("- Risk: 50%")
            st.caption("Best during high-risk periods (weather, strikes)")


# ============================================================================
# Entry Point
# ============================================================================

if __name__ == "__main__":
    main()
