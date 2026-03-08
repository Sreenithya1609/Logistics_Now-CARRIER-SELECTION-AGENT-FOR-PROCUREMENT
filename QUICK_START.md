# 🚀 Quick Start - Carrier Selection Agent

## ✅ System is LIVE and READY!

Both services are running and fully integrated.

---

## 🌐 Access the System

### 🎨 Dashboard (User Interface)
**Open in your browser:** http://localhost:8501

This is the main interface for getting carrier recommendations.

### 📚 API Documentation (Developer Interface)
**Open in your browser:** http://localhost:8000/docs

Interactive API documentation with "Try it out" functionality.

---

## 🎯 Quick Test (30 seconds)

### Using the Dashboard:

1. **Go to:** http://localhost:8501

2. **In the sidebar, enter:**
   - Origin: `Los Angeles, CA`
   - Destination: `New York, NY`
   - Date: (any date)

3. **Adjust sliders:**
   - Cost: 40%
   - Reliability: 40%
   - Risk: 20%

4. **Click:** "Get Carrier Recommendation"

5. **See results:**
   - Recommended carrier
   - Comparison table
   - Feature importance chart

---

## 📊 What You'll Get

### Results Include:
- ✅ **Top Recommended Carrier** with overall score
- ✅ **SLA Probability** (e.g., 95% chance of on-time delivery)
- ✅ **Expected Cost** (e.g., $1,250)
- ✅ **Risk Score** (e.g., 15% disruption risk)
- ✅ **Carrier Comparison Table** (all 4 carriers ranked)
- ✅ **Feature Importance Chart** (what influenced the decision)

---

## 🔧 Using the API Directly

### Via Swagger UI (Easiest):

1. Go to: http://localhost:8000/docs
2. Find `POST /recommend_carrier`
3. Click "Try it out"
4. Paste this JSON:

```json
{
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
```

5. Click "Execute"

### Via PowerShell:

```powershell
$body = @{
    lane_id="LA_to_NY"
    origin="Los Angeles, CA"
    destination="New York, NY"
    shipment_date="2026-03-07T10:00:00.000Z"
    priority_weights=@{
        cost_priority=0.4
        reliability_priority=0.4
        risk_priority=0.2
    }
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/recommend_carrier" -Method Post -Body $body -ContentType "application/json"
```

---

## 💡 Try Different Scenarios

### Budget-Focused (Minimize Cost):
- Cost: 60%
- Reliability: 25%
- Risk: 15%

### Time-Critical (Maximize Reliability):
- Cost: 20%
- Reliability: 60%
- Risk: 20%

### Risk-Averse (Minimize Disruptions):
- Cost: 20%
- Reliability: 30%
- Risk: 50%

---

## ✅ Verification

Run the integration test:
```powershell
python test_integration.py
```

Expected output:
```
✅ Health Check: 200 - {'status': 'healthy'}
✅ Recommend Carrier: 200
   Recommended: CARRIER002
   SLA Probability: 94.9%
   Expected Cost: $1,259.06
   Risk Score: 24.4%
   Overall Score: -0.005
   Carriers Ranked: 4

✅ All integration tests passed!
```

---

## 🛑 Stop Services

When you're done:

**Option 1:** Press `Ctrl+C` in each terminal

**Option 2:** Close the terminal windows

---

## 📖 More Information

- **[DEMO_GUIDE.md](DEMO_GUIDE.md)** - Detailed demo instructions
- **[DEPLOYMENT_STATUS.md](DEPLOYMENT_STATUS.md)** - Full deployment status
- **[UI_API_INTEGRATION_SUMMARY.md](UI_API_INTEGRATION_SUMMARY.md)** - Technical details

---

## 🎉 You're All Set!

The system is fully operational. Start exploring at:

**👉 http://localhost:8501** (Dashboard)

**👉 http://localhost:8000/docs** (API Docs)

Enjoy! 🚀
