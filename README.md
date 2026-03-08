# Carrier Selection Agent for Procurement

An AI-driven logistics procurement engine that dynamically selects the optimal carrier for each shipping lane.

## 🚀 Quick Start Demo

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the FastAPI Backend

```bash
python run_api.py
```

The API will be available at: **http://localhost:8000**

### 3. Start the Streamlit Dashboard

Open a new terminal:

```bash
python run_dashboard.py
```

The dashboard will be available at: **http://localhost:8501**

### 4. Use the System

1. Enter origin and destination in the dashboard
2. Adjust priority weights (cost, reliability, risk)
3. Click "Get Carrier Recommendation"
4. View results with carrier rankings and feature importance

📖 **See [DEMO_GUIDE.md](DEMO_GUIDE.md) for detailed instructions**

## Features

### ✅ Implemented

- **FastAPI Backend** - REST API with health checks, logging, and error handling
- **Streamlit Dashboard** - Interactive UI for carrier selection
- **Mock Service** - Demonstrates end-to-end integration
- **Data Models** - Complete domain entity definitions
- **Data Validation** - Schema validation and quality checks
- **Offline Feature Store** - PostgreSQL-based feature storage
- **Configuration Management** - YAML-based configuration system
- **Structured Logging** - JSON logging with request tracking
- **Exception Handling** - Comprehensive error handling
- **Testing** - 51+ unit tests with full coverage

### 🚧 In Progress

- ML Models (SLA, cost variance, disruption risk prediction)
- Feature Engineering Service
- Optimization Engine
- Explainability Module (SHAP)
- Authentication & Authorization
- Monitoring & Metrics
- Production Deployment

## Setup

### Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

## Project Structure

```
carrier-selection-agent/
├── src/
│   ├── common/           # Shared utilities, config, logging, exceptions
│   ├── data_ingestion/   # Data ingestion service
│   ├── feature_engineering/  # Feature engineering service
│   ├── feature_store/    # Feature store (offline and online)
│   ├── models/           # ML models (SLA, cost variance, disruption risk)
│   ├── training/         # Training pipeline service
│   ├── inference/        # Inference API service
│   ├── optimization/     # Optimization engine
│   ├── explainability/   # SHAP-based explainability
│   ├── dashboard/        # Streamlit procurement dashboard
│   └── monitoring/       # Monitoring and metrics
├── tests/                # Unit and property-based tests
├── config/               # Configuration files
├── data/                 # Sample and test data
└── docs/                 # Documentation
```

## Configuration

Configuration files are located in the `config/` directory:
- `hyperparameters.yaml`: Model hyperparameters
- `features.yaml`: Feature definitions
- `system.yaml`: System settings

## Running Tests

```bash
pytest tests/
```

## Running Services

### FastAPI Inference Service

```bash
python run_api.py
```

The API will be available at: http://localhost:8000
API documentation: http://localhost:8000/docs

### Streamlit Procurement Dashboard

```bash
python run_dashboard.py
```

The dashboard will be available at: http://localhost:8501

See individual service documentation in `docs/` and `src/dashboard/README.md`.
