# Project Setup Documentation

## Overview

This document describes the project structure and setup for the Carrier Selection Agent for Procurement.

## Project Structure

```
carrier-selection-agent/
├── config/                      # Configuration files
│   ├── hyperparameters.yaml    # Model hyperparameters
│   ├── features.yaml           # Feature definitions
│   └── system.yaml             # System settings
│
├── src/                        # Source code
│   ├── common/                 # Shared utilities
│   │   ├── config.py          # Configuration management
│   │   ├── exceptions.py      # Exception classes
│   │   └── logging.py         # Structured logging
│   │
│   ├── data_ingestion/        # Data ingestion service
│   ├── feature_engineering/   # Feature engineering service
│   ├── models/                # ML models
│   ├── training/              # Training pipeline
│   ├── inference/             # Inference API
│   ├── optimization/          # Optimization engine
│   ├── explainability/        # SHAP explainability
│   └── monitoring/            # Monitoring and metrics
│
├── tests/                     # Test suite
│   ├── test_setup.py         # Setup tests
│   └── test_config.py        # Configuration tests
│
├── docs/                      # Documentation
│
├── requirements.txt           # Python dependencies
├── setup.py                   # Package setup
├── pytest.ini                 # Pytest configuration
├── Makefile                   # Common commands
├── .env.example              # Environment variables template
├── .gitignore                # Git ignore rules
└── README.md                 # Project README
```

## Core Infrastructure Components

### 1. Configuration Management

**File:** `src/common/config.py`

The `ConfigManager` class provides centralized configuration management:
- Loads YAML configuration files from the `config/` directory
- Supports nested key access with dot notation
- Caches configurations for performance
- Supports configuration reloading

**Usage:**
```python
from src.common.config import config_manager

# Load entire config
config = config_manager.load_config("system")

# Get specific value with dot notation
max_depth = config_manager.get("hyperparameters", "sla_model.max_depth")

# Get with default value
value = config_manager.get("system", "some.key", default="default")
```

### 2. Exception Hierarchy

**File:** `src/common/exceptions.py`

Defines exception classes for different error categories:
- `CarrierSelectionError`: Base exception
- `DataValidationError`: Data validation failures
- `DataIngestionError`: Data ingestion failures
- `FeatureEngineeringError`: Feature computation failures
- `ModelError`: Base for model-related errors
  - `ModelTrainingError`: Training failures
  - `ModelInferenceError`: Inference failures
  - `ModelRegistrationError`: Registration failures
- `OptimizationError`: Optimization failures
- `FeatureStoreError`: Feature Store operation failures
- `AuthenticationError`: Authentication failures
- `AuthorizationError`: Authorization failures
- `ConfigurationError`: Configuration issues

### 3. Structured Logging

**File:** `src/common/logging.py`

Provides structured JSON logging using `structlog`:
- Configurable log levels and formats
- Specialized logging functions for requests, predictions, and errors
- Automatic context injection (timestamps, log levels, etc.)

**Usage:**
```python
from src.common.logging import setup_logging, get_logger

# Setup logging (typically in main)
setup_logging(log_level="INFO", json_logs=True)

# Get logger
logger = get_logger(__name__)

# Log messages
logger.info("processing_request", request_id="123", user_id="user1")
logger.error("error_occurred", error="Something went wrong", exc_info=True)
```

## Configuration Files

### hyperparameters.yaml

Defines model hyperparameters for:
- SLA prediction model (XGBoost)
- Cost variance model (XGBoost)
- Disruption risk model (Bayesian)
- Training configuration
- Hyperparameter tuning settings

### features.yaml

Defines feature engineering specifications:
- Carrier features (on-time rate, reliability, etc.)
- Lane features (delay trend, volume, etc.)
- Carrier-lane features (cost variance, experience, etc.)
- Contextual features (fuel cost, demand, disruption risk, etc.)
- Feature engineering parameters

### system.yaml

Defines system-wide settings:
- Logging configuration
- API service settings
- Feature Store configuration (PostgreSQL, Redis)
- Model Registry settings
- Optimization engine configuration
- Monitoring and alerting thresholds
- Data quality settings
- Authentication and authorization
- Rate limiting
- Performance tuning

## Environment Variables

Copy `.env.example` to `.env` and configure:
- Database connections (PostgreSQL, Redis)
- API settings
- Authentication secrets
- Logging preferences

## Testing

The project uses pytest with support for:
- Unit tests (marked with `@pytest.mark.unit`)
- Property-based tests (marked with `@pytest.mark.property`)
- Integration tests (marked with `@pytest.mark.integration`)

**Run tests:**
```bash
# All tests
pytest tests/ -v

# Unit tests only
pytest tests/ -v -m unit

# Property tests only
pytest tests/ -v -m property
```

## Next Steps

After completing this setup task, the next tasks will implement:
1. Core data models and schemas
2. Data validation framework
3. Feature Store (PostgreSQL + Redis)
4. Data ingestion service
5. Feature engineering service
6. ML models (SLA, cost variance, disruption risk)
7. Training pipeline
8. Inference API
9. Optimization engine
10. Explainability module

## Requirements Validated

This setup task validates the following requirements:
- **16.1**: Configuration of model hyperparameters via configuration files
- **16.2**: Configuration of optimization weights and constraints via configuration files
- **16.3**: Configuration of feature engineering parameters via configuration files
- **16.4**: Configuration of monitoring thresholds and alert rules via configuration files
- **13.1**: Structured logging with JSON format
- **13.3**: Error logging with stack traces and contextual information
