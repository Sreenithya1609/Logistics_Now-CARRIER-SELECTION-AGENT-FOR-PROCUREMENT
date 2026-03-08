# Dashboard Quick Start Guide

This guide will help you get the Carrier Selection Agent procurement dashboard up and running quickly.

## Prerequisites

- Python 3.8 or higher
- pip package manager
- Virtual environment (recommended)

## Installation

### 1. Install Dependencies

If you haven't already installed the project dependencies:

```bash
pip install -r requirements.txt
```

This will install:
- `streamlit==1.29.0` - Dashboard framework
- `requests==2.31.0` - HTTP client for API calls
- All other project dependencies

### 2. Configure API Endpoint (Optional)

The dashboard needs to connect to the FastAPI backend. By default, it connects to `http://localhost:8000`.

To customize the API endpoint:

```bash
# Create the secrets file
cp .streamlit/secrets.toml.example .streamlit/secrets.toml

# Edit the file and set your API URL
# API_BASE_URL = "http://your-api-server:8000"
```

## Running the Dashboard

### Option 1: Using the Run Script (Recommended)

```bash
python run_dashboard.py
```

### Option 2: Using Streamlit Directly

```bash
streamlit run src/dashboard/procurement_app.py
```

### Option 3: Using Make (if available)

```bash
make dashboard
```

## Accessing the Dashboard

Once started, the dashboard will be available at:

**http://localhost:8501**

Your browser should open automatically. If not, manually navigate to the URL above.

## Using the Dashboard

### Step 1: Enter Shipment Details

In the left sidebar, enter:

1. **Origin**: e.g., "Los Angeles, CA"
2. **Destination**: e.g., "New York, NY"
3. **Shipment Date**: Select from the date picker

### Step 2: Configure Priorities

Use the sliders to set your priorities:

- **Cost Priority**: How important is minimizing cost?
- **Reliability Priority**: How important is on-time delivery?
- **Risk Priority**: How important is avoiding disruptions?

The weights are automatically normalized to sum to 100%.

#### Example Configurations

**Cost-Focused** (Price-sensitive shipments):
- Cost: 60%
- Reliability: 25%
- Risk: 15%

**Reliability-Focused** (Time-critical deliveries):
- Cost: 20%
- Reliability: 60%
- Risk: 20%

**Risk-Averse** (High-risk periods):
- Cost: 20%
- Reliability: 30%
- Risk: 50%

### Step 3: Get Recommendations

Click the **"Get Carrier Recommendation"** button to:

1. Send your requirements to the AI backend
2. Receive carrier recommendations with detailed scores
3. View comparison tables and explanations

## Current Status

### ✅ Implemented Features

- Clean, intuitive input form for lane details
- Interactive priority weight sliders
- Automatic weight normalization
- API integration setup
- Example configurations and help text

### 🚧 Coming Soon (Task 23.2 & 23.3)

- Display recommended carrier with scores
- Carrier comparison table
- Feature importance visualization
- Historical performance trends

**Note**: The `/recommend_carrier` API endpoint is not yet implemented. The dashboard is ready to integrate once the endpoint becomes available.

## Troubleshooting

### Dashboard Won't Start

**Problem**: Error when running `python run_dashboard.py`

**Solutions**:
1. Ensure all dependencies are installed: `pip install -r requirements.txt`
2. Check Python version: `python --version` (should be 3.8+)
3. Try running directly: `streamlit run src/dashboard/procurement_app.py`

### Port Already in Use

**Problem**: "Port 8501 is already in use"

**Solutions**:
1. Stop any other Streamlit instances
2. Use a different port: `streamlit run src/dashboard/procurement_app.py --server.port=8502`
3. Kill the process using port 8501

### API Connection Errors

**Problem**: "API Error: Connection refused"

**Solutions**:
1. Ensure the FastAPI backend is running: `python run_api.py`
2. Check the API URL in `.streamlit/secrets.toml`
3. Verify network connectivity: `curl http://localhost:8000/health`

### Display Issues

**Problem**: Dashboard looks broken or doesn't render properly

**Solutions**:
1. Clear browser cache (Ctrl+Shift+Delete)
2. Try a different browser (Chrome, Firefox, Edge)
3. Check browser console for JavaScript errors (F12)
4. Restart the dashboard

### Import Errors

**Problem**: "ModuleNotFoundError: No module named 'streamlit'"

**Solutions**:
1. Activate your virtual environment
2. Install dependencies: `pip install -r requirements.txt`
3. Verify installation: `pip list | grep streamlit`

## Development

### Making Changes

To modify the dashboard:

1. Edit `src/dashboard/procurement_app.py`
2. Save the file
3. Streamlit will automatically reload (if running)
4. Refresh your browser to see changes

### Testing

Run the dashboard tests:

```bash
pytest tests/test_dashboard.py -v
```

### Styling

Customize the theme by editing `.streamlit/config.toml`:

```toml
[theme]
primaryColor = "#FF4B4B"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
font = "sans serif"
```

## Next Steps

1. **Start the FastAPI Backend**: `python run_api.py`
2. **Implement the `/recommend_carrier` endpoint** (Task 17.2)
3. **Add recommendation display** (Task 23.2)
4. **Add historical trends** (Task 23.3)

## Resources

- [Streamlit Documentation](https://docs.streamlit.io/)
- [Dashboard README](../src/dashboard/README.md)
- [API Documentation](http://localhost:8000/docs) (when API is running)
- [Project Requirements](../.kiro/specs/carrier-selection-agent/requirements.md)

## Support

For issues or questions:

1. Check the [Troubleshooting](#troubleshooting) section above
2. Review the [Dashboard README](../src/dashboard/README.md)
3. Check the project documentation in `docs/`
4. Review the task list in `.kiro/specs/carrier-selection-agent/tasks.md`
