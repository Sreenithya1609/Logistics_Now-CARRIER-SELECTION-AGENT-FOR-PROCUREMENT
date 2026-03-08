"""
Mock service for carrier recommendation (for demo purposes).

This provides a simple mock implementation to demonstrate the dashboard-API integration
before the full ML pipeline is implemented.
"""

from datetime import datetime
from typing import Dict, List
import random


def generate_mock_recommendation(
    lane_id: str,
    origin: str,
    destination: str,
    shipment_date: datetime,
    priority_weights: Dict[str, float]
) -> Dict:
    """
    Generate a mock carrier recommendation for demonstration purposes.
    
    Args:
        lane_id: Lane identifier
        origin: Origin location
        destination: Destination location
        shipment_date: Planned shipment date
        priority_weights: Priority weights for optimization
        
    Returns:
        Mock recommendation response
    """
    # Mock carrier data
    carriers = [
        {"id": "CARRIER001", "name": "Fast Shipping Co"},
        {"id": "CARRIER002", "name": "Reliable Transport"},
        {"id": "CARRIER003", "name": "Budget Logistics"},
        {"id": "CARRIER004", "name": "Premium Express"},
    ]
    
    # Generate mock scores for each carrier
    carrier_scores = []
    for i, carrier in enumerate(carriers):
        # Generate scores influenced by priority weights
        base_sla = 0.75 + random.random() * 0.2
        base_cost = 1000 + random.random() * 500
        base_risk = 0.1 + random.random() * 0.3
        
        # Calculate overall score based on weights
        overall_score = (
            priority_weights.get("reliability_priority", 0.33) * base_sla -
            priority_weights.get("cost_priority", 0.33) * (base_cost / 1500) -
            priority_weights.get("risk_priority", 0.34) * base_risk
        )
        
        carrier_scores.append({
            "carrier_id": carrier["id"],
            "carrier_name": carrier["name"],
            "sla_probability": round(base_sla, 3),
            "expected_cost": round(base_cost, 2),
            "risk_score": round(base_risk, 3),
            "overall_score": round(overall_score, 3),
            "rank": i + 1  # Will be updated after sorting
        })
    
    # Sort by overall score (descending)
    carrier_scores.sort(key=lambda x: x["overall_score"], reverse=True)
    
    # Update ranks
    for i, score in enumerate(carrier_scores):
        score["rank"] = i + 1
    
    # Get top carrier
    top_carrier = carrier_scores[0]
    
    # Generate mock feature importance
    feature_importance = {
        "carrier_on_time_rate": 0.25,
        "lane_delay_trend": 0.18,
        "rolling_cost_variance": 0.15,
        "disruption_risk_score": 0.12,
        "carrier_reliability_score": 0.10,
        "fuel_cost_index": 0.08,
        "seasonal_demand_index": 0.07,
        "carrier_lane_experience": 0.05,
    }
    
    # Build response
    response = {
        "recommended_carrier": top_carrier["carrier_id"],
        "sla_probability": top_carrier["sla_probability"],
        "expected_cost": top_carrier["expected_cost"],
        "risk_score": top_carrier["risk_score"],
        "overall_score": top_carrier["overall_score"],
        "feature_explanation": feature_importance,
        "carrier_ranking": carrier_scores
    }
    
    return response
