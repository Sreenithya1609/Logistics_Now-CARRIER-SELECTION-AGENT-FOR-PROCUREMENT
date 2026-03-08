"""Test data models."""

import pytest
from datetime import datetime
from src.common.models import (
    # Domain entities
    ShipmentRecord,
    CarrierPerformance,
    MarketData,
    DisruptionEvent,
    # Core domain models
    Carrier,
    Lane,
    Shipment,
    # Feature types
    CarrierFeatures,
    LaneFeatures,
    CarrierLaneFeatures,
    ContextualFeatures,
    # API models
    CarrierRecommendationRequest,
    CarrierRecommendationResponse,
    CarrierScore,
)


class TestDomainEntities:
    """Test domain entity data models."""
    
    def test_shipment_record_creation(self):
        """Test ShipmentRecord can be created with all required fields."""
        record = ShipmentRecord(
            lane_id="LANE001",
            origin="New York",
            destination="Los Angeles",
            carrier_id="CARRIER001",
            shipment_date=datetime(2024, 1, 1),
            delivery_date=datetime(2024, 1, 5),
            cost=1500.0,
            delay_hours=2.5,
            weather_condition="clear",
            traffic_condition="normal"
        )
        
        assert record.lane_id == "LANE001"
        assert record.origin == "New York"
        assert record.destination == "Los Angeles"
        assert record.carrier_id == "CARRIER001"
        assert record.cost == 1500.0
        assert record.delay_hours == 2.5
    
    def test_carrier_performance_creation(self):
        """Test CarrierPerformance can be created with all required fields."""
        performance = CarrierPerformance(
            carrier_id="CARRIER001",
            sla_compliance_rate=0.95,
            average_cost=1200.0,
            cancellation_rate=0.02,
            damage_rate=0.01,
            reliability_score=0.92
        )
        
        assert performance.carrier_id == "CARRIER001"
        assert performance.sla_compliance_rate == 0.95
        assert performance.average_cost == 1200.0
        assert performance.reliability_score == 0.92
    
    def test_market_data_creation(self):
        """Test MarketData can be created with all required fields."""
        market_data = MarketData(
            date=datetime(2024, 1, 1),
            fuel_price=3.50,
            seasonal_demand_index=1.2,
            regional_capacity={"west": 0.8, "east": 0.9}
        )
        
        assert market_data.fuel_price == 3.50
        assert market_data.seasonal_demand_index == 1.2
        assert "west" in market_data.regional_capacity
    
    def test_disruption_event_creation(self):
        """Test DisruptionEvent can be created with all required fields."""
        event = DisruptionEvent(
            event_id="EVENT001",
            timestamp=datetime(2024, 1, 1, 10, 0),
            event_type="weather",
            location="Chicago",
            severity=0.7,
            affected_carriers=["CARRIER001", "CARRIER002"]
        )
        
        assert event.event_id == "EVENT001"
        assert event.event_type == "weather"
        assert event.severity == 0.7
        assert len(event.affected_carriers) == 2


class TestCoreDomainModels:
    """Test core domain models."""
    
    def test_carrier_creation(self):
        """Test Carrier can be created with all required fields."""
        carrier = Carrier(
            carrier_id="CARRIER001",
            name="Fast Shipping Co",
            service_regions=["west", "midwest"],
            capacity=10000.0,
            contract_terms={"min_volume": 100, "max_volume": 5000}
        )
        
        assert carrier.carrier_id == "CARRIER001"
        assert carrier.name == "Fast Shipping Co"
        assert len(carrier.service_regions) == 2
        assert carrier.capacity == 10000.0
    
    def test_lane_creation(self):
        """Test Lane can be created with all required fields."""
        lane = Lane(
            lane_id="LANE001",
            origin="New York",
            destination="Los Angeles",
            distance=2800.0,
            typical_transit_time=72.0
        )
        
        assert lane.lane_id == "LANE001"
        assert lane.origin == "New York"
        assert lane.destination == "Los Angeles"
        assert lane.distance == 2800.0
    
    def test_shipment_creation(self):
        """Test Shipment can be created with all required fields."""
        shipment = Shipment(
            shipment_id="SHIP001",
            lane_id="LANE001",
            carrier_id="CARRIER001",
            shipment_date=datetime(2024, 1, 1),
            delivery_date=datetime(2024, 1, 5),
            cost=1500.0,
            on_time=True,
            disrupted=False
        )
        
        assert shipment.shipment_id == "SHIP001"
        assert shipment.on_time is True
        assert shipment.disrupted is False


class TestFeatureTypes:
    """Test feature type models."""
    
    def test_carrier_features_creation(self):
        """Test CarrierFeatures can be created with all required fields."""
        features = CarrierFeatures(
            carrier_id="CARRIER001",
            carrier_on_time_rate=0.95,
            carrier_cost_stability=0.85,
            carrier_reliability_score=0.92,
            carrier_cancellation_rate=0.02,
            carrier_damage_rate=0.01
        )
        
        assert features.carrier_id == "CARRIER001"
        assert features.carrier_on_time_rate == 0.95
        assert features.carrier_reliability_score == 0.92
    
    def test_lane_features_creation(self):
        """Test LaneFeatures can be created with all required fields."""
        features = LaneFeatures(
            lane_id="LANE001",
            lane_delay_trend=2.5,
            lane_volume=500,
            lane_seasonality=1.2,
            lane_distance=2800.0
        )
        
        assert features.lane_id == "LANE001"
        assert features.lane_volume == 500
        assert features.lane_distance == 2800.0
    
    def test_carrier_lane_features_creation(self):
        """Test CarrierLaneFeatures can be created with all required fields."""
        features = CarrierLaneFeatures(
            carrier_id="CARRIER001",
            lane_id="LANE001",
            rolling_cost_variance=150.0,
            carrier_lane_experience=50,
            recent_performance_score=0.93
        )
        
        assert features.carrier_id == "CARRIER001"
        assert features.lane_id == "LANE001"
        assert features.carrier_lane_experience == 50
    
    def test_contextual_features_creation(self):
        """Test ContextualFeatures can be created with all required fields."""
        features = ContextualFeatures(
            date=datetime(2024, 1, 1),
            fuel_cost_index=1.15,
            seasonal_demand_index=1.2,
            disruption_risk_score=0.3,
            regional_capacity_utilization=0.85
        )
        
        assert features.fuel_cost_index == 1.15
        assert features.seasonal_demand_index == 1.2
        assert features.disruption_risk_score == 0.3


class TestAPIModels:
    """Test API request/response models."""
    
    def test_carrier_recommendation_request_creation(self):
        """Test CarrierRecommendationRequest can be created."""
        request = CarrierRecommendationRequest(
            lane_id="LANE001",
            origin="New York",
            destination="Los Angeles",
            shipment_date=datetime(2024, 1, 1),
            priority_weights={"cost_priority": 0.4, "reliability_priority": 0.4, "risk_priority": 0.2},
            constraints={"max_cost": 2000.0}
        )
        
        assert request.lane_id == "LANE001"
        assert request.priority_weights is not None
        assert request.constraints is not None
    
    def test_carrier_recommendation_request_optional_fields(self):
        """Test CarrierRecommendationRequest with optional fields as None."""
        request = CarrierRecommendationRequest(
            lane_id="LANE001",
            origin="New York",
            destination="Los Angeles",
            shipment_date=datetime(2024, 1, 1)
        )
        
        assert request.priority_weights is None
        assert request.constraints is None
    
    def test_carrier_score_creation(self):
        """Test CarrierScore can be created with all required fields."""
        score = CarrierScore(
            carrier_id="CARRIER001",
            carrier_name="Fast Shipping Co",
            sla_probability=0.95,
            expected_cost=1500.0,
            risk_score=0.2,
            overall_score=0.85,
            rank=1
        )
        
        assert score.carrier_id == "CARRIER001"
        assert score.sla_probability == 0.95
        assert score.rank == 1
    
    def test_carrier_recommendation_response_creation(self):
        """Test CarrierRecommendationResponse can be created."""
        carrier_scores = [
            CarrierScore(
                carrier_id="CARRIER001",
                carrier_name="Fast Shipping Co",
                sla_probability=0.95,
                expected_cost=1500.0,
                risk_score=0.2,
                overall_score=0.85,
                rank=1
            ),
            CarrierScore(
                carrier_id="CARRIER002",
                carrier_name="Reliable Transport",
                sla_probability=0.92,
                expected_cost=1600.0,
                risk_score=0.25,
                overall_score=0.82,
                rank=2
            )
        ]
        
        response = CarrierRecommendationResponse(
            recommended_carrier="CARRIER001",
            sla_probability=0.95,
            expected_cost=1500.0,
            risk_score=0.2,
            overall_score=0.85,
            feature_explanation={"carrier_on_time_rate": 0.3, "lane_delay_trend": 0.2},
            carrier_ranking=carrier_scores
        )
        
        assert response.recommended_carrier == "CARRIER001"
        assert len(response.carrier_ranking) == 2
        assert "carrier_on_time_rate" in response.feature_explanation
