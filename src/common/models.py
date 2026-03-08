"""
Data models for the Carrier Selection Agent.

This module defines all dataclasses used throughout the system including:
- Domain entities (ShipmentRecord, CarrierPerformance, MarketData, DisruptionEvent)
- Core domain models (Carrier, Lane, Shipment)
- Feature types (CarrierFeatures, LaneFeatures, CarrierLaneFeatures, ContextualFeatures)
- API request/response models (CarrierRecommendationRequest, CarrierRecommendationResponse, CarrierScore)
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any


# ============================================================================
# Domain Entities (Data Ingestion)
# ============================================================================

@dataclass
class ShipmentRecord:
    """Historical shipment data record.
    
    Attributes:
        lane_id: Unique identifier for the shipping lane
        origin: Origin location
        destination: Destination location
        carrier_id: Unique identifier for the carrier
        shipment_date: Date when shipment was initiated
        delivery_date: Date when shipment was delivered
        cost: Total cost of shipment
        delay_hours: Number of hours delayed (0 if on-time)
        weather_condition: Weather condition during shipment
        traffic_condition: Traffic condition during shipment
    """
    lane_id: str
    origin: str
    destination: str
    carrier_id: str
    shipment_date: datetime
    delivery_date: datetime
    cost: float
    delay_hours: float
    weather_condition: str
    traffic_condition: str


@dataclass
class CarrierPerformance:
    """Carrier performance metrics.
    
    Attributes:
        carrier_id: Unique identifier for the carrier
        sla_compliance_rate: Percentage of shipments meeting SLA (0-1)
        average_cost: Average cost per shipment
        cancellation_rate: Percentage of cancelled shipments (0-1)
        damage_rate: Percentage of damaged shipments (0-1)
        reliability_score: Overall reliability metric (0-1)
    """
    carrier_id: str
    sla_compliance_rate: float
    average_cost: float
    cancellation_rate: float
    damage_rate: float
    reliability_score: float


@dataclass
class MarketData:
    """Market conditions data.
    
    Attributes:
        date: Date of the market data
        fuel_price: Current fuel price
        seasonal_demand_index: Seasonal demand indicator
        regional_capacity: Dictionary mapping region to capacity utilization
    """
    date: datetime
    fuel_price: float
    seasonal_demand_index: float
    regional_capacity: Dict[str, float]


@dataclass
class DisruptionEvent:
    """Disruption event data.
    
    Attributes:
        event_id: Unique identifier for the event
        timestamp: When the event occurred
        event_type: Type of disruption ('weather', 'strike', 'congestion', 'geopolitical')
        location: Location affected by the disruption
        severity: Severity of disruption (0-1)
        affected_carriers: List of carrier IDs affected by this event
    """
    event_id: str
    timestamp: datetime
    event_type: str
    location: str
    severity: float
    affected_carriers: List[str]


# ============================================================================
# Core Domain Models
# ============================================================================

@dataclass
class Carrier:
    """Carrier entity.
    
    Attributes:
        carrier_id: Unique identifier for the carrier
        name: Carrier company name
        service_regions: List of regions where carrier operates
        capacity: Total capacity of the carrier
        contract_terms: Dictionary of contract terms and conditions
    """
    carrier_id: str
    name: str
    service_regions: List[str]
    capacity: float
    contract_terms: Dict[str, Any]


@dataclass
class Lane:
    """Shipping lane entity.
    
    Attributes:
        lane_id: Unique identifier for the lane
        origin: Origin location
        destination: Destination location
        distance: Distance in miles/kilometers
        typical_transit_time: Typical transit time in hours
    """
    lane_id: str
    origin: str
    destination: str
    distance: float
    typical_transit_time: float


@dataclass
class Shipment:
    """Shipment entity.
    
    Attributes:
        shipment_id: Unique identifier for the shipment
        lane_id: Lane identifier
        carrier_id: Carrier identifier
        shipment_date: Date when shipment was initiated
        delivery_date: Date when shipment was delivered
        cost: Total cost of shipment
        on_time: Whether shipment was delivered on time
        disrupted: Whether shipment experienced disruption
    """
    shipment_id: str
    lane_id: str
    carrier_id: str
    shipment_date: datetime
    delivery_date: datetime
    cost: float
    on_time: bool
    disrupted: bool


# ============================================================================
# Feature Types
# ============================================================================

@dataclass
class CarrierFeatures:
    """Carrier-level features for ML models.
    
    Attributes:
        carrier_id: Unique identifier for the carrier
        carrier_on_time_rate: Percentage of on-time deliveries (0-1)
        carrier_cost_stability: Inverse of cost variance
        carrier_reliability_score: Composite reliability metric (0-1)
        carrier_cancellation_rate: Percentage of cancelled shipments (0-1)
        carrier_damage_rate: Percentage of damaged shipments (0-1)
    """
    carrier_id: str
    carrier_on_time_rate: float
    carrier_cost_stability: float
    carrier_reliability_score: float
    carrier_cancellation_rate: float
    carrier_damage_rate: float


@dataclass
class LaneFeatures:
    """Lane-level features for ML models.
    
    Attributes:
        lane_id: Unique identifier for the lane
        lane_delay_trend: Moving average of delays
        lane_volume: Historical shipment volume
        lane_seasonality: Seasonal demand pattern
        lane_distance: Distance of the lane
    """
    lane_id: str
    lane_delay_trend: float
    lane_volume: int
    lane_seasonality: float
    lane_distance: float


@dataclass
class CarrierLaneFeatures:
    """Carrier-lane interaction features for ML models.
    
    Attributes:
        carrier_id: Unique identifier for the carrier
        lane_id: Unique identifier for the lane
        rolling_cost_variance: Cost variance over time window
        carrier_lane_experience: Number of historical shipments
        recent_performance_score: Performance in recent shipments (0-1)
    """
    carrier_id: str
    lane_id: str
    rolling_cost_variance: float
    carrier_lane_experience: int
    recent_performance_score: float


@dataclass
class ContextualFeatures:
    """Time-dependent contextual features for ML models.
    
    Attributes:
        date: Date for which features are computed
        fuel_cost_index: Normalized fuel cost
        seasonal_demand_index: Seasonal demand multiplier
        disruption_risk_score: Aggregate disruption risk (0-1)
        regional_capacity_utilization: Regional capacity utilization (0-1)
    """
    date: datetime
    fuel_cost_index: float
    seasonal_demand_index: float
    disruption_risk_score: float
    regional_capacity_utilization: float


# ============================================================================
# API Request/Response Models
# ============================================================================

@dataclass
class CarrierRecommendationRequest:
    """Request for carrier recommendation.
    
    Attributes:
        lane_id: Unique identifier for the lane
        origin: Origin location
        destination: Destination location
        shipment_date: Planned shipment date
        priority_weights: Optional weights for optimization (cost_priority, reliability_priority, risk_priority)
        constraints: Optional business constraints (capacity, availability, etc.)
    """
    lane_id: str
    origin: str
    destination: str
    shipment_date: datetime
    priority_weights: Optional[Dict[str, float]] = None
    constraints: Optional[Dict[str, Any]] = None


@dataclass
class CarrierScore:
    """Score for a single carrier.
    
    Attributes:
        carrier_id: Unique identifier for the carrier
        carrier_name: Carrier company name
        sla_probability: Predicted probability of meeting SLA (0-1)
        expected_cost: Expected cost of shipment
        risk_score: Predicted disruption risk (0-1)
        overall_score: Weighted overall score
        rank: Rank in the recommendation list (1 = best)
    """
    carrier_id: str
    carrier_name: str
    sla_probability: float
    expected_cost: float
    risk_score: float
    overall_score: float
    rank: int


@dataclass
class CarrierRecommendationResponse:
    """Response containing carrier recommendation.
    
    Attributes:
        recommended_carrier: ID of the top recommended carrier
        sla_probability: SLA probability for recommended carrier
        expected_cost: Expected cost for recommended carrier
        risk_score: Risk score for recommended carrier
        overall_score: Overall score for recommended carrier
        feature_explanation: Dictionary of feature names to importance scores
        carrier_ranking: List of all evaluated carriers with scores
    """
    recommended_carrier: str
    sla_probability: float
    expected_cost: float
    risk_score: float
    overall_score: float
    feature_explanation: Dict[str, float]
    carrier_ranking: List[CarrierScore]
