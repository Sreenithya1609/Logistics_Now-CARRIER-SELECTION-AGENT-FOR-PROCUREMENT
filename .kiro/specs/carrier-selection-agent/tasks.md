# Implementation Plan: Carrier Selection Agent for Procurement

## Overview

This implementation plan breaks down the Carrier Selection Agent system into incremental, testable steps. The approach follows a bottom-up strategy: build core data models and utilities first, then data ingestion and feature engineering, followed by ML models, and finally the inference API and optimization engine. Each major component includes property-based tests to validate correctness properties from the design document.

The implementation uses Python with FastAPI for the API layer, XGBoost/LightGBM for ML models, OR-Tools for optimization, Redis for online features, PostgreSQL for offline features, and Hypothesis for property-based testing.

## Tasks

- [x] 1. Project setup and core infrastructure
  - Create project directory structure following microservices architecture
  - Set up Python virtual environment and install core dependencies (FastAPI, pandas, numpy, scikit-learn, xgboost, hypothesis, pytest)
  - Create configuration management system using YAML files for hyperparameters, feature definitions, and system settings
  - Set up logging infrastructure with structured JSON logging
  - Create base exception classes for different error categories
  - _Requirements: 16.1, 16.2, 16.3, 16.4, 13.1, 13.3_

- [ ] 2. Core data models and schemas
  - [x] 2.1 Define data models for domain entities
    - Create dataclasses for ShipmentRecord, CarrierPerformance, MarketData, DisruptionEvent
    - Create dataclasses for Carrier, Lane, Shipment
    - Create dataclasses for feature types: CarrierFeatures, LaneFeatures, CarrierLaneFeatures, ContextualFeatures
    - Create dataclasses for API request/response: CarrierRecommendationRequest, CarrierRecommendationResponse, CarrierScore
    - _Requirements: 1.1, 1.2, 1.3, 1.4_
  
  - [ ]* 2.2 Write property test for data model completeness
    - **Property 1: Data parsing completeness**
    - **Validates: Requirements 1.1, 1.2, 1.3, 1.4**
    - Generate random data records and verify all required fields are present after parsing

- [ ] 3. Data validation framework
  - [x] 3.1 Implement data validation utilities
    - Create Schema class for defining expected data structure
    - Create ValidationResult class for validation outcomes
    - Implement validate_required_fields function to check for missing/null fields
    - Implement validate_numeric_ranges function to check value bounds
    - Implement validate_categorical_values function to check allowed categories
    - _Requirements: 1.5, 17.1, 17.2, 17.3_
  
  - [ ]* 3.2 Write property test for validation rejection
    - **Property 2: Data validation rejects invalid inputs**
    - **Validates: Requirements 1.5, 17.1, 17.2, 17.3**
    - Generate invalid data (missing fields, out-of-range, invalid categories) and verify rejection
  
  - [ ]* 3.3 Write property test for invalid data isolation
    - **Property 3: Invalid data isolation**
    - **Validates: Requirements 1.6, 17.4**
    - Generate mixed valid/invalid batches and verify valid records are processed

- [ ] 4. Feature Store implementation
  - [x] 4.1 Implement offline Feature Store (PostgreSQL)
    - Set up PostgreSQL connection with connection pooling
    - Create tables for feature storage with entity_id, feature_name, feature_value, timestamp
    - Implement write_offline_features method with batch insert support
    - Implement get_offline_features method with point-in-time correctness
    - _Requirements: 1.7, 2.7, 2.8_
  
  - [ ] 4.2 Implement online Feature Store (Redis)
    - Set up Redis connection with connection pooling
    - Implement write_online_features method using Redis hashes
    - Implement get_online_features method with batch retrieval
    - Add TTL configuration for feature expiration
    - _Requirements: 1.7, 2.7, 2.8_
  
  - [ ]* 4.3 Write property test for dual storage consistency
    - **Property 4: Dual storage consistency**
    - **Validates: Requirements 1.7**
    - Write features to both stores and verify identical values
  
  - [ ]* 4.4 Write property test for feature store dual access
    - **Property 9: Feature store dual access**
    - **Validates: Requirements 2.7, 2.8**
    - Write features and verify retrieval via both offline and online interfaces

- [ ] 5. Data ingestion service
  - [ ] 5.1 Implement batch data ingestion
    - Create DataIngestionService class
    - Implement ingest_shipment_history method to read CSV/database and parse ShipmentRecord objects
    - Implement ingest_carrier_performance method to parse CarrierPerformance objects
    - Implement ingest_market_data method to parse MarketData objects
    - Integrate validation framework to validate all ingested data
    - Log validation errors and quarantine invalid records
    - _Requirements: 1.1, 1.2, 1.3, 1.5, 1.6_
  
  - [ ] 5.2 Implement streaming data ingestion
    - Implement stream_disruption_events method to process DisruptionEvent stream
    - Use queue-based pattern (simulate Kafka with Python queue)
    - Update online Feature Store within processing pipeline
    - _Requirements: 1.4, 15.1, 15.3_
  
  - [ ]* 5.3 Write unit tests for data ingestion
    - Test CSV parsing with sample files
    - Test error handling for malformed data
    - Test streaming event processing

- [ ] 6. Feature engineering service
  - [ ] 6.1 Implement carrier feature computation
    - Create FeatureEngineeringService class
    - Implement compute_carrier_features method
    - Calculate carrier_on_time_rate as percentage of on-time deliveries
    - Calculate carrier_cost_stability as inverse of cost variance
    - Calculate carrier_reliability_score as composite metric
    - _Requirements: 2.1_
  
  - [ ]* 6.2 Write property test for on-time rate calculation
    - **Property 5: On-time rate calculation**
    - **Validates: Requirements 2.1**
    - Generate random delivery data and verify on-time rate equals count(on-time)/count(total)
  
  - [ ] 6.3 Implement lane feature computation
    - Implement compute_lane_features method
    - Calculate lane_delay_trend as moving average of delays
    - Calculate lane_volume as historical shipment count
    - Calculate lane_seasonality from historical patterns
    - _Requirements: 2.2_
  
  - [ ]* 6.4 Write property test for moving average correctness
    - **Property 6: Moving average correctness**
    - **Validates: Requirements 2.2**
    - Generate random delay sequences and verify moving average calculation
  
  - [ ] 6.5 Implement carrier-lane feature computation
    - Implement compute_carrier_lane_features method
    - Calculate rolling_cost_variance over time window
    - Calculate carrier_lane_experience as shipment count
    - Calculate recent_performance_score from recent shipments
    - _Requirements: 2.3_
  
  - [ ]* 6.6 Write property test for rolling variance correctness
    - **Property 7: Rolling variance correctness**
    - **Validates: Requirements 2.3**
    - Generate random cost sequences and verify variance calculation
  
  - [ ] 6.7 Implement contextual feature computation
    - Implement compute_contextual_features method
    - Calculate fuel_cost_index as normalized fuel cost
    - Calculate seasonal_demand_index from market data
    - Calculate disruption_risk_score as normalized aggregate
    - _Requirements: 2.4, 2.5, 2.6_
  
  - [ ]* 6.8 Write property test for risk score normalization
    - **Property 8: Risk score normalization**
    - **Validates: Requirements 2.4**
    - Generate random disruption indicators and verify score is in [0,1] and monotonic
  
  - [ ] 6.9 Integrate feature engineering with Feature Store
    - Implement update_feature_store method
    - Write computed features to both offline and online stores
    - Add timestamp metadata for versioning
    - _Requirements: 2.7_

- [ ] 7. Checkpoint - Core data pipeline complete
  - Ensure all tests pass for data ingestion, validation, and feature engineering
  - Verify Feature Store can read and write features correctly
  - Ask the user if questions arise

- [ ] 8. ML model base classes and utilities
  - [ ] 8.1 Create model base classes
    - Create BaseModel abstract class with train, predict, evaluate methods
    - Create TrainingResult dataclass for training outcomes
    - Create EvaluationMetrics dataclass for model metrics
    - Create model serialization utilities (save/load with pickle or joblib)
    - _Requirements: 3.1, 4.1, 5.1_
  
  - [ ] 8.2 Create model evaluation utilities
    - Implement calculate_classification_metrics (accuracy, precision, recall, AUC-ROC)
    - Implement calculate_regression_metrics (RMSE, MAE, R-squared)
    - Implement calculate_calibration_error for probabilistic models
    - _Requirements: 3.4, 4.4, 5.4_

- [ ] 9. SLA prediction model
  - [ ] 9.1 Implement SLA prediction model
    - Create SLAPredictionModel class extending BaseModel
    - Implement train method using XGBoost classifier
    - Implement predict method returning probabilities
    - Implement evaluate method computing classification metrics
    - Configure hyperparameters (max_depth, learning_rate, n_estimators)
    - _Requirements: 3.1, 3.2, 3.4_
  
  - [ ]* 9.2 Write property test for probability output range
    - **Property 10: Probability output range**
    - **Validates: Requirements 3.1**
    - Generate random feature inputs and verify all outputs are in [0,1]
  
  - [ ]* 9.3 Write unit tests for SLA model
    - Test training with sample data
    - Test prediction with known inputs
    - Test evaluation metrics computation

- [ ] 10. Cost variance prediction model
  - [ ] 10.1 Implement cost variance model
    - Create CostVarianceModel class extending BaseModel
    - Implement train method using gradient boosting regressor
    - Implement predict method returning cost variance estimates
    - Implement evaluate method computing regression metrics
    - _Requirements: 4.1, 4.2, 4.4_
  
  - [ ]* 10.2 Write property test for cost variance output validity
    - **Property 11: Cost variance output validity**
    - **Validates: Requirements 4.1**
    - Generate random inputs and verify outputs are non-negative
  
  - [ ]* 10.3 Write unit tests for cost variance model
    - Test training and prediction
    - Test evaluation metrics

- [ ] 11. Disruption risk prediction model
  - [ ] 11.1 Implement disruption risk model
    - Create DisruptionRiskModel class extending BaseModel
    - Implement train method using Bayesian approach (PyMC or simple Bayesian classifier)
    - Implement predict method returning risk probabilities with uncertainty
    - Implement evaluate method computing classification and calibration metrics
    - _Requirements: 5.1, 5.2, 5.4_
  
  - [ ]* 11.2 Write property test for risk score range
    - **Property 10: Probability output range** (applies to risk model too)
    - **Validates: Requirements 5.1**
    - Generate random inputs and verify outputs are in [0,1]
  
  - [ ]* 11.3 Write unit tests for disruption risk model
    - Test training and prediction
    - Test uncertainty estimation

- [ ] 12. Model Registry
  - [ ] 12.1 Implement Model Registry
    - Create ModelRegistry class
    - Implement register_model method to save model with metadata (version, metrics, hyperparameters, timestamp)
    - Implement load_model method to retrieve model by version
    - Implement list_models method to get model history
    - Store models in filesystem with JSON metadata
    - _Requirements: 3.5, 4.5, 5.5, 14.4_
  
  - [ ]* 12.2 Write property test for model registration threshold enforcement
    - **Property 12: Model registration threshold enforcement**
    - **Validates: Requirements 3.5, 4.5, 5.5**
    - Create models with various metrics and verify registration only when thresholds are met
  
  - [ ]* 12.3 Write property test for model version history
    - **Property 28: Model version history**
    - **Validates: Requirements 14.4**
    - Register multiple models and verify history is maintained

- [ ] 13. Training pipeline service
  - [ ] 13.1 Implement training pipeline orchestration
    - Create TrainingPipelineService class
    - Implement run_training_pipeline method orchestrating: data fetch → feature generation → training → evaluation → registration
    - Implement hyperparameter_tuning method using GridSearchCV or RandomizedSearchCV
    - Log all hyperparameters, metrics, and artifacts
    - _Requirements: 6.1, 6.2, 6.3_
  
  - [ ]* 13.2 Write property test for training pipeline logging
    - **Property 13: Training pipeline logging completeness**
    - **Validates: Requirements 6.3**
    - Run training and verify all hyperparameters, metrics, and artifacts are logged
  
  - [ ]* 13.3 Write property test for failed model non-registration
    - **Property 14: Failed model non-registration**
    - **Validates: Requirements 6.4**
    - Create failing models and verify they are not registered and failures are logged
  
  - [ ]* 13.4 Write unit tests for training pipeline
    - Test end-to-end pipeline execution
    - Test hyperparameter tuning
    - Test error handling

- [ ] 14. Checkpoint - ML models complete
  - Ensure all three models can be trained and make predictions
  - Verify Model Registry stores and retrieves models correctly
  - Verify training pipeline orchestrates all stages
  - Ask the user if questions arise

- [ ] 15. Optimization engine
  - [ ] 15.1 Implement optimization engine
    - Create OptimizationEngine class
    - Implement compute_overall_score method using formula: w1*SLA - w2*cost - w3*risk
    - Implement validate_constraints method checking capacity, availability, time windows, contracts
    - Implement optimize_carrier_selection method using OR-Tools or simple scoring + filtering
    - Return OptimizationResult with ranked carriers
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_
  
  - [ ]* 15.2 Write property test for score calculation correctness
    - **Property 17: Score calculation correctness**
    - **Validates: Requirements 8.1**
    - Generate random scores and weights and verify formula is applied correctly
  
  - [ ]* 15.3 Write property test for weight configuration effect
    - **Property 18: Weight configuration effect**
    - **Validates: Requirements 8.2**
    - Apply different weights to same carriers and verify different scores
  
  - [ ]* 15.4 Write property test for constraint enforcement
    - **Property 19: Constraint enforcement**
    - **Validates: Requirements 8.3**
    - Generate carriers violating constraints and verify they are excluded
  
  - [ ]* 15.5 Write property test for ranking order correctness
    - **Property 20: Ranking order correctness**
    - **Validates: Requirements 8.4**
    - Generate carriers with different scores and verify descending order
  
  - [ ]* 15.6 Write unit tests for optimization engine
    - Test infeasible scenarios (no carriers satisfy constraints)
    - Test edge cases (single carrier, all carriers identical scores)

- [ ] 16. Explainability module
  - [ ] 16.1 Implement SHAP explainability
    - Create ExplainabilityModule class
    - Initialize SHAP TreeExplainer for each model type
    - Implement explain_prediction method computing SHAP values
    - Implement get_top_features method returning top K features by absolute importance
    - Implement explain_carrier_recommendation method generating comprehensive explanation
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5_
  
  - [ ]* 16.2 Write property test for top-K feature identification
    - **Property 21: Top-K feature identification**
    - **Validates: Requirements 9.2, 9.3, 9.4**
    - Generate predictions and verify exactly K=5 features are returned in descending importance order
  
  - [ ]* 16.3 Write property test for feature importance response format
    - **Property 22: Feature importance response format**
    - **Validates: Requirements 9.5**
    - Request feature importance and verify response contains feature names and numeric scores
  
  - [ ]* 16.4 Write unit tests for explainability module
    - Test SHAP value computation
    - Test top features extraction

- [ ] 17. Inference service API
  - [x] 17.1 Implement FastAPI application
    - Create FastAPI app with CORS configuration
    - Implement /health endpoint returning service status
    - Implement /ready endpoint checking dependencies (Feature Store, Model Registry)
    - Set up request logging middleware
    - Set up error handling middleware
    - _Requirements: 7.1, 20.3_
  
  - [ ] 17.2 Implement /recommend_carrier endpoint
    - Create POST endpoint accepting CarrierRecommendationRequest
    - Fetch online features for all eligible carriers from Feature Store
    - Load models from Model Registry
    - Run SLA, cost variance, and disruption risk models in parallel
    - Send predictions to Optimization Engine
    - Generate SHAP explanations for top carrier
    - Return CarrierRecommendationResponse with all required fields
    - _Requirements: 7.2, 7.3, 7.4, 7.5, 7.6, 10.1, 10.2_
  
  - [ ]* 17.3 Write property test for inference response completeness
    - **Property 15: Inference response completeness**
    - **Validates: Requirements 7.6, 10.2**
    - Generate random requests and verify all required fields are in responses
  
  - [ ]* 17.4 Write property test for inference error handling
    - **Property 16: Inference error handling**
    - **Validates: Requirements 7.7, 10.5**
    - Trigger various errors and verify appropriate HTTP codes and error messages
  
  - [ ] 17.5 Implement /carrier_scores endpoint
    - Create GET endpoint accepting carrier_id and lane_id
    - Query historical performance from offline Feature Store
    - Return historical scores
    - _Requirements: 10.3_
  
  - [ ] 17.6 Implement /feature_importance endpoint
    - Create GET endpoint accepting prediction_id
    - Retrieve cached SHAP values for the prediction
    - Return feature importance dictionary
    - _Requirements: 10.4_
  
  - [ ]* 17.7 Write unit tests for API endpoints
    - Test /recommend_carrier with valid requests
    - Test /carrier_scores with various carrier-lane combinations
    - Test /feature_importance with prediction IDs
    - Test error responses for invalid inputs

- [ ] 18. Authentication and authorization
  - [ ] 18.1 Implement JWT authentication
    - Create authentication middleware for FastAPI
    - Implement token validation
    - Return HTTP 401 for unauthenticated requests
    - _Requirements: 18.1, 18.3_
  
  - [ ] 18.2 Implement role-based access control
    - Define roles: procurement_user, data_scientist, admin
    - Create authorization decorator checking user roles
    - Return HTTP 403 for unauthorized requests
    - _Requirements: 18.2, 18.4_
  
  - [ ]* 18.3 Write property test for authentication enforcement
    - **Property 31: Authentication enforcement**
    - **Validates: Requirements 18.1, 18.3**
    - Send unauthenticated requests to all endpoints and verify HTTP 401
  
  - [ ]* 18.4 Write property test for authorization enforcement
    - **Property 32: Authorization enforcement**
    - **Validates: Requirements 18.4**
    - Send requests with insufficient roles and verify HTTP 403
  
  - [ ]* 18.5 Write unit tests for auth
    - Test token validation
    - Test role checking

- [ ] 19. Logging and monitoring
  - [ ] 19.1 Implement comprehensive logging
    - Add request logging with timestamps, parameters, response times, status codes
    - Add prediction logging with input features, output scores, model versions
    - Add error logging with stack traces and context
    - Use structured JSON logging format
    - _Requirements: 13.1, 13.2, 13.3_
  
  - [ ]* 19.2 Write property test for request logging completeness
    - **Property 23: Request logging completeness**
    - **Validates: Requirements 13.1**
    - Make API requests and verify all required information is logged
  
  - [ ]* 19.3 Write property test for prediction logging completeness
    - **Property 24: Prediction logging completeness**
    - **Validates: Requirements 13.2**
    - Make predictions and verify input features, outputs, and model versions are logged
  
  - [ ]* 19.4 Write property test for error logging completeness
    - **Property 25: Error logging completeness**
    - **Validates: Requirements 13.3**
    - Trigger errors and verify error message, stack trace, and context are logged
  
  - [ ] 19.5 Implement metrics tracking
    - Create metrics collector for request rate, error rate, prediction latency, model inference time
    - Expose metrics via /metrics endpoint (Prometheus format)
    - _Requirements: 13.6_
  
  - [ ]* 19.6 Write property test for metrics tracking
    - **Property 26: Metrics tracking**
    - **Validates: Requirements 13.6**
    - Make requests and verify all metrics are tracked and exposed

- [ ] 20. Data quality monitoring
  - [ ] 20.1 Implement data quality metrics
    - Create DataQualityMonitor class
    - Implement compute_completeness (percentage non-null)
    - Implement compute_validity (percentage passing validation)
    - Implement compute_consistency metrics
    - _Requirements: 17.5_
  
  - [ ]* 20.2 Write property test for data quality metrics computation
    - **Property 29: Data quality metrics computation**
    - **Validates: Requirements 17.5**
    - Generate datasets and verify completeness, validity, and consistency are computed
  
  - [ ] 20.3 Implement drift detection
    - Create DriftDetector class
    - Compute feature distribution statistics (mean, std, quantiles)
    - Compare current distribution to training distribution
    - Emit alert when deviation exceeds threshold
    - _Requirements: 12.4_
  
  - [ ]* 20.4 Write property test for drift detection alerting
    - **Property 30: Drift detection alerting**
    - **Validates: Requirements 12.4**
    - Generate drifted data and verify alerts are emitted

- [ ] 21. Model management and retraining
  - [ ] 21.1 Implement model promotion logic
    - Create ModelManager class
    - Implement compare_models method comparing validation metrics
    - Implement promote_model method updating production model when new model outperforms
    - _Requirements: 14.3_
  
  - [ ]* 21.2 Write property test for model promotion on improvement
    - **Property 27: Model promotion on improvement**
    - **Validates: Requirements 14.3**
    - Create better models and verify promotion occurs
  
  - [ ] 21.3 Implement automatic retraining trigger
    - Monitor for new training data availability
    - Trigger training pipeline when new data arrives
    - _Requirements: 14.2_
  
  - [ ]* 21.4 Write unit tests for model management
    - Test model comparison logic
    - Test promotion workflow
    - Test rollback capability

- [ ] 22. Checkpoint - API and monitoring complete
  - Ensure all API endpoints work correctly
  - Verify authentication and authorization
  - Verify logging and metrics collection
  - Ask the user if questions arise

- [ ] 23. Procurement dashboard (Streamlit)
  - [x] 23.1 Create Streamlit dashboard application
    - Set up Streamlit app structure
    - Create input form for lane details (origin, destination, shipment date)
    - Create weight sliders for priority configuration (cost, reliability, risk)
    - _Requirements: 11.1, 11.2, 11.5_
  
  - [x] 23.2 Implement recommendation display
    - Call /recommend_carrier API endpoint
    - Display recommended carrier with SLA, cost, and risk scores
    - Display comparison table with all evaluated carriers
    - Display feature importance visualization
    - _Requirements: 11.2, 11.3, 11.4_
  
  - [ ] 23.3 Implement historical trends display
    - Call /carrier_scores API endpoint
    - Display line charts showing carrier performance over time
    - _Requirements: 11.6_
  
  - [ ]* 23.4 Write integration tests for dashboard
    - Test API integration
    - Test data display

- [ ] 24. Data science monitoring dashboard (Streamlit)
  - [ ] 24.1 Create monitoring dashboard
    - Set up separate Streamlit app for data science team
    - Display model accuracy metrics over time (line charts)
    - Display feature importance rankings
    - Display drift detection alerts
    - Display prediction latency and throughput metrics
    - Display error rates and distributions
    - _Requirements: 12.1, 12.2, 12.3, 12.4, 12.5, 12.6_
  
  - [ ]* 24.2 Write integration tests for monitoring dashboard
    - Test metrics retrieval
    - Test visualization rendering

- [ ] 25. Docker containerization
  - [ ] 25.1 Create Dockerfiles for all services
    - Create Dockerfile for data-ingestion-service
    - Create Dockerfile for feature-engineering-service
    - Create Dockerfile for training-service
    - Create Dockerfile for inference-service
    - Create Dockerfile for dashboard-service
    - Use multi-stage builds for smaller images
    - _Requirements: 20.1_
  
  - [ ] 25.2 Create docker-compose configuration
    - Define services for all components
    - Define PostgreSQL service for offline Feature Store
    - Define Redis service for online Feature Store
    - Configure networking and volumes
    - _Requirements: 20.1_
  
  - [ ]* 25.3 Test Docker deployment
    - Build all images
    - Run docker-compose up
    - Verify all services start and communicate

- [ ] 26. Kubernetes deployment manifests
  - [ ] 26.1 Create Kubernetes manifests
    - Create Deployment manifests for all services with resource limits
    - Create Service manifests for internal and external access
    - Create ConfigMap for configuration
    - Create Secret for sensitive data
    - Create HorizontalPodAutoscaler for inference service
    - _Requirements: 20.2, 20.5_
  
  - [ ]* 26.2 Test Kubernetes deployment
    - Deploy to local Kubernetes (minikube or kind)
    - Verify all pods are running
    - Verify services are accessible

- [ ] 27. Generate synthetic test data
  - [ ] 27.1 Create data generation utilities
    - Create generate_shipment_history function producing realistic shipment records
    - Create generate_carrier_performance function producing carrier metrics
    - Create generate_market_data function producing fuel prices and demand
    - Create generate_disruption_events function producing disruption scenarios
    - Generate small (100 records), medium (10K records), and large (100K records) datasets
    - _Requirements: 1.1, 1.2, 1.3, 1.4_
  
  - [ ]* 27.2 Write unit tests for data generation
    - Verify generated data has correct schema
    - Verify generated data has realistic distributions

- [ ] 28. End-to-end integration tests
  - [ ]* 28.1 Write end-to-end workflow tests
    - Test complete workflow: ingest data → engineer features → train models → make predictions
    - Test API workflow: send request → receive recommendation → verify response format
    - Test error scenarios: invalid data → validation errors → graceful handling
  
  - [ ]* 28.2 Write performance tests
    - Test prediction latency under load
    - Test throughput with concurrent requests
    - Test batch prediction performance

- [ ] 29. Documentation
  - [ ] 29.1 Create API documentation
    - Generate OpenAPI specification from FastAPI
    - Add endpoint descriptions and examples
    - Document authentication requirements
    - _Requirements: 10.6_
  
  - [ ] 29.2 Create deployment documentation
    - Document Docker deployment steps
    - Document Kubernetes deployment steps
    - Document configuration options
    - Document monitoring and alerting setup
  
  - [ ] 29.3 Create user guides
    - Create procurement team user guide for dashboard
    - Create data science team guide for monitoring and retraining
    - Create API integration guide for developers

- [ ] 30. Final checkpoint - System complete
  - Run all tests (unit, property, integration, end-to-end)
  - Verify all correctness properties pass with 100 iterations
  - Deploy system to test environment
  - Perform manual testing of dashboards
  - Review documentation completeness
  - Ask the user if questions arise

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Property tests validate universal correctness properties from the design document
- Unit tests validate specific examples, edge cases, and integration points
- The implementation follows a bottom-up approach: data layer → ML layer → API layer → UI layer
- Checkpoints ensure incremental validation at major milestones
- All property tests should run with minimum 100 iterations as specified in the design
