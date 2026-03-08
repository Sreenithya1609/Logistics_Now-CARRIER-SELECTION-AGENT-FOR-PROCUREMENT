# Carrier Selection Agent - Demo Guide

This guide will help you run a complete demo of the Carrier Selection Agent system with the UI and API integration.

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the FastAPI Backend

Open a terminal and run:

```bash
python run_api.py
```

The API will start at: **http://localhost:8000**

You can verify it's running by visiting: http://localhost:8000/docs

### 3. Start the Streamlit Dashboard

Open a **second terminal** and run:

```bash
python run_dashboard.py
```

The dashboard will start at: **http://localhost:8501**

Your browser should open automatically.

## Using the Demo

### Step 1: Enter Shipment Details

In the dashboard sidebar:
1. **Origin**: Enter starting location (e.g., "Los Angeles, CA")
2. **Destination**: Enter ending location (e.g., "New York, NY")
3. **Shipment Date**: Select a date from the picker

### Step 2: Configure Priorities

Use the sliders to set your priorities:

- **Cost Priority**: How important is minimizing cost?
- **Reliability Priority**: How important is on-time delivery?
- **Risk Priority**: How important is avoiding disruptions?

Try these example configurations:

**Cost-Focused** (Price-sensitive):
- Cost: 60%
- Reliability: 25%
- Risk: 15%

**Reliability-Focused** (Time-critical):
- Cost: 20%
- Reliability: 60%
- Risk: 20%

**Risk-Averse** (High-risk periods):
- Cost: 20%
- Reliability: 30%
- Risk: 50%

### Step 3: Get Recommendation

Click the **"Get Carrier Recommendation"** button.

The system will:
1. Send your request to the FastAPI backend
2. Generate carrier recommendations using the mock service
3. Display results including:
   - **Top recommended carrier** with overall score
   - **Key metrics**: SLA probability, expected cost, risk score
   - **Carrier comparison table**: All carriers ranked by overall score
   - **Feature importance chart**: Factors influencing the recommendation

### Step 4: Experiment

Try different configurations:
- Change the priority weights and see how recommendations change
- Try different origin/destination pairs
- Observe how the overall scores adjust based on your priorities

## What's Happening Behind the Scenes

### API Flow

1. **Dashboard** → Sends POST request to `/recommend_carrier`
2. **FastAPI** → Receives request, validates data
3. **Mock Service** → Generates realistic carrier scores
4. **Optimization** → Ranks carriers based on priority weights
5. **Response** → Returns recommendation with detailed scores
6. **Dashboard** → Displays results with visualizations

### Mock Data

The current implementation uses a mock service that:
- Generates 4 sample carriers with realistic scores
- Calculates overall scores based on your priority weights
- Provides feature importance explanations
- Demonstrates the full end-to-end flow

### Real Implementation

In the full production system (not yet implemented):
- **ML Models** would predict SLA probability, cost variance, and disruption risk
- **Feature Store** would provide real-time carrier and lane features
- **Optimization Engine** would solve multi-objective optimization
- **Explainability Module** would generate SHAP-based feature importance

## API Endpoints

### Health Check
```bash
curl http://localhost:8000/health
```

### Readiness Check
```bash
curl http://localhost:8000/ready
```

### Get Recommendation
```bash
curl -X POST http://localhost:8000/recommend_carrier \
  -H "Content-Type: application/json" \
  -d '{
    "lane_id": "LA_to_NY",
    "origin": "Los Angeles, CA",
    "destination": "New York, NY",
    "shipment_date": "2024-01-15",
    "priority_weights": {
      "cost_priority": 0.33,
      "reliability_priority": 0.33,
      "risk_priority": 0.34
    }
  }'
```

## Troubleshooting

### API Not Running
**Error**: "API Error: Connection refused"

**Solution**: Make sure the FastAPI backend is running:
```bash
python run_api.py
```

### Dashboard Not Starting
**Error**: "Port 8501 is already in use"

**Solution**: Stop any other Streamlit instances or use a different port:
```bash
streamlit run src/dashboard/procurement_app.py --server.port=8502
```

### Import Errors
**Error**: "ModuleNotFoundError"

**Solution**: Install dependencies:
```bash
pip install -r requirements.txt
```

### Database Connection Errors
**Note**: The current demo uses a mock service and doesn't require a database. Database connections are only needed for the full implementation with Feature Store.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     User Browser                             │
│                  http://localhost:8501                       │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ HTTP
                         │
┌────────────────────────▼────────────────────────────────────┐
│              Streamlit Dashboard                             │
│         (src/dashboard/procurement_app.py)                   │
│                                                              │
│  • Input form for lane details                              │
│  • Priority weight sliders                                   │
│  • Results visualization                                     │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ REST API
                         │ POST /recommend_carrier
                         │
┌────────────────────────▼────────────────────────────────────┐
│                FastAPI Backend                               │
│              (src/inference/app.py)                          │
│                                                              │
│  • Request validation                                        │
│  • Logging middleware                                        │
│  • Error handling                                            │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │
┌────────────────────────▼────────────────────────────────────┐
│              Mock Service                                    │
│         (src/inference/mock_service.py)                      │
│                                                              │
│  • Generate sample carriers                                  │
│  • Calculate scores based on weights                         │
│  • Return formatted response                                 │
└──────────────────────────────────────────────────────────────┘
```

## Next Steps

To build the full production system, the following components need to be implemented:

1. **Feature Store** (Tasks 4.1, 4.2) - Store and retrieve carrier/lane features
2. **Feature Engineering** (Task 6) - Compute features from raw data
3. **ML Models** (Tasks 9, 10, 11) - Train SLA, cost, and risk prediction models
4. **Optimization Engine** (Task 15) - Multi-objective carrier selection
5. **Explainability** (Task 16) - SHAP-based feature importance
6. **Authentication** (Task 18) - Secure API access
7. **Monitoring** (Task 19) - Logging and metrics

## Demo Video Script

If you're recording a demo:

1. **Introduction** (30 seconds)
   - "This is the Carrier Selection Agent, an AI-powered system for optimal carrier selection"
   - Show both terminals running (API and Dashboard)

2. **Dashboard Tour** (1 minute)
   - Show the input form
   - Explain the priority sliders
   - Demonstrate weight normalization

3. **Get Recommendation** (1 minute)
   - Enter sample data
   - Click the button
   - Show the loading spinner
   - Highlight the results

4. **Results Explanation** (2 minutes)
   - Point out the recommended carrier
   - Explain the metrics (SLA, cost, risk)
   - Show the comparison table
   - Discuss the feature importance chart

5. **Experimentation** (1 minute)
   - Change priority weights
   - Show how recommendations change
   - Demonstrate different scenarios

6. **Conclusion** (30 seconds)
   - Summarize the value proposition
   - Mention future enhancements

## Support

For questions or issues:
- Check the [README.md](README.md)
- Review the [Dashboard README](src/dashboard/README.md)
- Check the [API Documentation](http://localhost:8000/docs)
- Review the task list in `.kiro/specs/carrier-selection-agent/tasks.md`

## Conclusion

You now have a working demo of the Carrier Selection Agent with:
- ✅ FastAPI backend with health checks and recommendation endpoint
- ✅ Streamlit dashboard with interactive UI
- ✅ Full integration between UI and API
- ✅ Mock service demonstrating the complete flow
- ✅ Professional visualizations and user experience

Enjoy exploring the system!
