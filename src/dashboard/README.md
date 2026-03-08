# Carrier Selection Agent - Procurement Dashboard

This directory contains the Streamlit-based web dashboard for the Carrier Selection Agent procurement team.

## Overview

The procurement dashboard provides an intuitive interface for logistics procurement teams to:

- Enter lane details (origin, destination, shipment date)
- Configure priority weights for cost, reliability, and risk
- View AI-powered carrier recommendations
- Compare multiple carriers side-by-side
- Understand feature importance and decision explanations

## Requirements

This dashboard implements the following requirements:
- **Requirement 11.1**: Web-based dashboard accessible via browser
- **Requirement 11.2**: Display carrier recommendations with SLA predictions, cost estimates, and risk scores
- **Requirement 11.5**: Allow users to adjust priority weights interactively

## Running the Dashboard

### Prerequisites

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure API endpoint (optional):
```bash
# Copy the example secrets file
cp .streamlit/secrets.toml.example .streamlit/secrets.toml

# Edit .streamlit/secrets.toml to set your API_BASE_URL
```

### Start the Dashboard

Option 1: Using the run script
```bash
python run_dashboard.py
```

Option 2: Using Streamlit directly
```bash
streamlit run src/dashboard/procurement_app.py
```

The dashboard will be available at: http://localhost:8501

## Usage

### 1. Enter Shipment Details

In the sidebar, enter:
- **Origin**: Starting location for the shipment
- **Destination**: Ending location for the shipment
- **Shipment Date**: Planned date for the shipment

### 2. Configure Priorities

Use the sliders to set your priorities:
- **Cost Priority**: How important is minimizing cost? (0-100%)
- **Reliability Priority**: How important is on-time delivery? (0-100%)
- **Risk Priority**: How important is avoiding disruptions? (0-100%)

The weights are automatically normalized to sum to 100%.

### 3. Get Recommendations

Click the "Get Carrier Recommendation" button to:
1. Send your requirements to the AI backend
2. Receive carrier recommendations with detailed scores
3. View comparison tables and explanations

## Features

### Input Form
- Clean, intuitive interface for entering lane details
- Date picker for shipment date selection
- Auto-generated lane IDs from origin/destination

### Priority Configuration
- Interactive sliders for weight adjustment
- Real-time weight normalization
- Visual feedback on normalized weights
- Example configurations for common scenarios

### Recommendations Display (Coming Soon)
- Top recommended carrier with detailed scores
- Comparison table of all evaluated carriers
- Feature importance visualization
- Historical performance trends

## Integration with FastAPI Backend

The dashboard communicates with the FastAPI inference service via REST API:

- **Endpoint**: `POST /recommend_carrier`
- **Request**: Lane details and priority weights
- **Response**: Carrier recommendations with scores and explanations

### API Configuration

The API base URL can be configured in `.streamlit/secrets.toml`:

```toml
API_BASE_URL = "http://localhost:8000"
```

For production deployments, update this to your production API URL.

## Architecture

```
src/dashboard/
├── __init__.py              # Package initialization
├── procurement_app.py       # Main Streamlit application
└── README.md               # This file

.streamlit/
├── config.toml             # Streamlit configuration
└── secrets.toml.example    # Example secrets file
```

## Development

### Adding New Features

To add new features to the dashboard:

1. Edit `src/dashboard/procurement_app.py`
2. Add new UI components using Streamlit widgets
3. Update API calls as needed
4. Test locally before deploying

### Styling

The dashboard uses Streamlit's theming system. To customize:

1. Edit `.streamlit/config.toml`
2. Modify the `[theme]` section
3. Restart the dashboard to see changes

## Troubleshooting

### Dashboard won't start
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check that port 8501 is not already in use
- Verify Python version is 3.8 or higher

### API connection errors
- Ensure the FastAPI backend is running on the configured URL
- Check `.streamlit/secrets.toml` for correct API_BASE_URL
- Verify network connectivity to the API server

### Display issues
- Clear browser cache
- Try a different browser
- Check browser console for JavaScript errors

## Future Enhancements

Planned features for future releases:

- [ ] Display carrier comparison table (Task 23.2)
- [ ] Feature importance visualization (Task 23.2)
- [ ] Historical performance trends (Task 23.3)
- [ ] Export recommendations to CSV/PDF
- [ ] Save favorite configurations
- [ ] Multi-lane batch recommendations
- [ ] Real-time updates via WebSocket

## Related Documentation

- [API Documentation](../../docs/API.md)
- [Project Setup](../../docs/PROJECT_SETUP.md)
- [Requirements Document](../../.kiro/specs/carrier-selection-agent/requirements.md)
- [Design Document](../../.kiro/specs/carrier-selection-agent/design.md)
