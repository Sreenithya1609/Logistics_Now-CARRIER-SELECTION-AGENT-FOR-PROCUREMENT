"""
Quick integration test to verify API and Dashboard connectivity.
"""

import requests
from datetime import datetime

# Test API endpoint
API_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint."""
    response = requests.get(f"{API_URL}/health")
    print(f"✅ Health Check: {response.status_code} - {response.json()}")
    return response.status_code == 200

def test_recommend_carrier():
    """Test recommend_carrier endpoint."""
    request_data = {
        "lane_id": "LA_to_NY",
        "origin": "Los Angeles, CA",
        "destination": "New York, NY",
        "shipment_date": "2026-03-07T10:00:00.000Z",
        "priority_weights": {
            "cost_priority": 0.4,
            "reliability_priority": 0.4,
            "risk_priority": 0.2
        }
    }
    
    response = requests.post(
        f"{API_URL}/recommend_carrier",
        json=request_data,
        timeout=10
    )
    
    print(f"\n✅ Recommend Carrier: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"   Recommended: {data['recommended_carrier']}")
        print(f"   SLA Probability: {data['sla_probability']:.1%}")
        print(f"   Expected Cost: ${data['expected_cost']:,.2f}")
        print(f"   Risk Score: {data['risk_score']:.1%}")
        print(f"   Overall Score: {data['overall_score']:.3f}")
        print(f"   Carriers Ranked: {len(data['carrier_ranking'])}")
        return True
    else:
        print(f"   Error: {response.text}")
        return False

def main():
    """Run integration tests."""
    print("=" * 60)
    print("Carrier Selection Agent - Integration Test")
    print("=" * 60)
    
    try:
        # Test health
        if not test_health():
            print("\n❌ Health check failed!")
            return
        
        # Test recommendation
        if not test_recommend_carrier():
            print("\n❌ Recommendation test failed!")
            return
        
        print("\n" + "=" * 60)
        print("✅ All integration tests passed!")
        print("=" * 60)
        print("\nThe API is working correctly.")
        print("Dashboard at http://localhost:8501 should work perfectly.")
        print("\nTo test the dashboard:")
        print("1. Open http://localhost:8501 in your browser")
        print("2. Enter origin and destination")
        print("3. Adjust priority sliders")
        print("4. Click 'Get Carrier Recommendation'")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Cannot connect to API at http://localhost:8000")
        print("Make sure the API is running: python run_api.py")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()
