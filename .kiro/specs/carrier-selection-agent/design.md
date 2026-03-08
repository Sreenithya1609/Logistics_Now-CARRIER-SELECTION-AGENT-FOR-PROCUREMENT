# Design Document: Carrier Selection Agent for Procurement

## Overview

The Carrier Selection Agent for Procurement is a production-ready AI system that provides intelligent, data-driven carrier recommendations for logistics procurement. The system employs a microservices architecture with distinct components for data ingestion, feature engineering, machine learning inference, multi-objective optimization, and explainability.

The core workflow is:
1. Ingest and process data from multiple sources (shipment history, carrier performance, market data, disruption risks)
2. Engineer features and store them in a dual-mode Feature Store (offline for training, online for inference)
3. Train and maintain three specialized ML models: SLA prediction, cost variance prediction, and disruption risk prediction
4. Provide real-time inference via REST API that combines model predictions with multi-objective optimization
5. Explain recommendations using SHAP-based feature importance
6. Monitor system and model performance continuously

## Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        DS1[Shipment History]
        DS2[Carrier Performance]
        DS3[Market Data]
        DS4[Disruption Risk Data]
    end
    
    subgraph "Data Pipeline"
        ETL[Batch ETL Pipeline]
        STREAM[Streaming Ingestion]
        FE[Feature Engineering]
    end
    
    subgraph "Storage Layer"
        OFFLINE[Offline Feature Store<br/>PostgreSQL]
        ONLINE[Online Feature Store<br/>Redis]
        MODELS[Model Registry]
    end
    
    subgraph "ML Training"
        TRAIN[Training Pipeline]
        SLA_T[SLA Model Training]
        COST_T[Cost Model Training]
        RISK_T[Risk Model Training]
    end
    
    subgraph "Inference Layer"
        API[FastAPI Service]
        SLA_M[SLA Model]
        COST_M[Cost Model]
        RISK_M[Risk Model]
        OPT[Optimization Engine]
        SHAP[Explainability Module]
    end
    
    subgraph "User Interfaces"
        PROC_DASH[Procurement Dashboard]
        DS_DASH[Data Science Dashboard]
    end
    
    subgraph "Monitoring"
        LOGS[Logging System]
        METRICS[Metrics & Alerts]
        DRIFT[Drift Detection]
    end
    
    DS1 --> ETL
    DS2 --> ETL
    DS3 --> ETL
    DS4 --> STREAM
    
    ETL --> FE
    STREAM --> FE
    
    FE --> OFFLINE
    FE --> ONLINE
    
    OFFLINE --> TRAIN
    TRAIN --> SLA_T
    TRAIN --> COST_T
    TRAIN --> RISK_T
    
    SLA_T --> MODELS
    COST_T --> MODELS
    RISK_T --> MODELS
    
    MODELS --> SLA_M
    MODELS --> COST_M
    MODELS --> RISK_M
    
    API --> ONLINE
    API --> SLA_M
    API --> COST_M
    API --> RISK_M
    
    SLA_M --> OPT
    COST_M --> OPT
    RISK_M --> OPT
    
    OPT --> SHAP
    SHAP --> API
    
    API --> PROC_DASH
    API --> DS_DASH
    
    API --> LOGS
    API --> METRICS
    ONLINE --> DRIFT
```

### Microservices Architecture

The system is decomposed into the following services:

1. **Data Ingestion Service**: Handles batch ETL and streaming data ingestion
2. **Feature Engineering Service**: Computes features and updates Feature Store
3. **Training Service**: Orchestrates model training pipelines
4. **Inference Service**: Provides real-time carrier recommendations via REST API
5. **Optimization Service**: Solves multi-objective optimization problems
6. **Explainability Service**: Generates SHAP-based explanations
7. **Dashboard Service**: Serves web-based user interfaces
8. **Monitoring Service**: Aggregates logs, metrics, and alerts

Each service is independently deployable, scalable, and maintainable.

## Components and Interfaces

### 1. Data Ingestion Service

**Responsibilities:**
- Ingest data from CSV files, databases, or APIs
- Validate data quality and schema compliance
- Handle both batch and streaming data patterns
- Publish validated data to downstream services

**Interfaces:**

```python
class DataIngestionService:
    def ingest_shipment_history(self, file_path: str) -> IngestionResult:
        """
        Ingest shipment history data from CSV or database.
        
        Args:
            file_path: Path to data source
            
        Returns:
            IngestionResult with success status, records processed, and errors
        """
        pass
    
    def ingest_carrier_performance(self, file_path: str) -> IngestionResult:
        """Ingest carrier performance metrics."""
        pass
    
    def ingest_market_data(self, file_path: str) -> IngestionResult:
        """Ingest market data including fuel prices and demand."""
        pass
    
    def stream_disruption_events(self, event_stream: Iterator[DisruptionEvent]) -> None:
        """
        Process streaming disruption events in real-time.
        
        Args:
            event_stream: Iterator of disruption events (weather, strikes, congestion)
        """
        pass
    
    def validate_data(self, data: DataFrame, schema: Schema) -> ValidationResult:
        """
        Validate data against expected schema and quality rules.
        
        Args:
            data: DataFrame to validate
            schema: Expected schema definition
            
        Returns:
            ValidationResult with validation status and error details
        """
        pass
```

**Data Models:**

```python
@dataclass
class ShipmentRecord:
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
    carrier_id: str
    sla_compliance_rate: float
    average_cost: float
    cancellation_rate: float
    damage_rate: float
    reliability_score: float

@dataclass
class MarketData:
    date: datetime
    fuel_price: float
    seasonal_demand_index: float
    regional_capacity: Dict[str, float]

@dataclass
class DisruptionEvent:
    event_id: str
    timestamp: datetime
    event_type: str  # 'weather', 'strike', 'congestion', 'geopolitical'
    location: str
    severity: float  # 0-1
    affected_carriers: List[str]
```

### 2. Feature Engineering Service

**Responsibilities:**
- Compute derived features from raw data
- Maintain feature definitions and transformations
- Update both offline and online Feature Stores
- Handle feature versioning

**Interfaces:**

```python
class FeatureEngineeringService:
    def compute_carrier_features(self, carrier_id: str, 
                                 historical_data: DataFrame) -> CarrierFeatures:
        """
        Compute carrier-level features.
        
        Features:
        - carrier_on_time_rate: percentage of on-time deliveries
        - carrier_cost_stability: inverse of cost variance
        - carrier_reliability_score: composite reliability metric
        """
        pass
    
    def compute_lane_features(self, lane_id: str, 
                              historical_data: DataFrame) -> LaneFeatures:
        """
        Compute lane-level features.
        
        Features:
        - lane_delay_trend: moving average of delays
        - lane_volume: historical shipment volume
        - lane_seasonality: seasonal demand pattern
        """
        pass
    
    def compute_carrier_lane_features(self, carrier_id: str, lane_id: str,
                                      historical_data: DataFrame) -> CarrierLaneFeatures:
        """
        Compute carrier-lane interaction features.
        
        Features:
        - rolling_cost_variance: cost variance over time window
        - carrier_lane_experience: number of historical shipments
        - recent_performance: performance in last N shipments
        """
        pass
    
    def compute_contextual_features(self, date: datetime,
                                    market_data: MarketData,
                                    disruption_data: List[DisruptionEvent]) -> ContextualFeatures:
        """
        Compute time-dependent contextual features.
        
        Features:
        - fuel_cost_index: normalized fuel cost
        - seasonal_demand_index: seasonal demand multiplier
        - disruption_risk_score: aggregate disruption risk
        """
        pass
    
    def update_feature_store(self, features: Features, mode: str) -> None:
        """
        Update Feature Store with computed features.
        
        Args:
            features: Computed feature values
            mode: 'offline' for training, 'online' for inference
        """
        pass
```

**Feature Definitions:**

```python
@dataclass
class CarrierFeatures:
    carrier_id: str
    carrier_on_time_rate: float
    carrier_cost_stability: float
    carrier_reliability_score: float
    carrier_cancellation_rate: float
    carrier_damage_rate: float

@dataclass
class LaneFeatures:
    lane_id: str
    lane_delay_trend: float
    lane_volume: int
    lane_seasonality: float
    lane_distance: float

@dataclass
class CarrierLaneFeatures:
    carrier_id: str
    lane_id: str
    rolling_cost_variance: float
    carrier_lane_experience: int
    recent_performance_score: float

@dataclass
class ContextualFeatures:
    date: datetime
    fuel_cost_index: float
    seasonal_demand_index: float
    disruption_risk_score: float
    regional_capacity_utilization: float
```

### 3. Feature Store

**Responsibilities:**
- Store features for offline training and online inference
- Provide low-latency feature retrieval for inference
- Maintain feature versioning and lineage
- Support point-in-time correctness for training

**Interfaces:**

```python
class FeatureStore:
    def write_offline_features(self, features: DataFrame, 
                               feature_group: str) -> None:
        """
        Write features to offline store (PostgreSQL) for training.
        
        Args:
            features: DataFrame with feature values and timestamps
            feature_group: Logical grouping of features
        """
        pass
    
    def write_online_features(self, features: Dict[str, Any],
                             entity_id: str) -> None:
        """
        Write features to online store (Redis) for real-time inference.
        
        Args:
            features: Dictionary of feature name to value
            entity_id: Unique identifier for the entity (carrier_id, lane_id, etc.)
        """
        pass
    
    def get_online_features(self, entity_ids: List[str],
                           feature_names: List[str]) -> DataFrame:
        """
        Retrieve features from online store for inference.
        
        Args:
            entity_ids: List of entity identifiers
            feature_names: List of feature names to retrieve
            
        Returns:
            DataFrame with requested features
        """
        pass
    
    def get_offline_features(self, entity_ids: List[str],
                            feature_names: List[str],
                            timestamp: datetime) -> DataFrame:
        """
        Retrieve point-in-time correct features for training.
        
        Args:
            entity_ids: List of entity identifiers
            feature_names: List of feature names to retrieve
            timestamp: Point in time for feature values
            
        Returns:
            DataFrame with historical feature values
        """
        pass
```

### 4. ML Models

#### SLA Prediction Model

**Algorithm:** XGBoost or LightGBM (gradient boosting)

**Input Features:**
- Carrier features: on_time_rate, reliability_score, cancellation_rate
- Lane features: delay_trend, volume, seasonality, distance
- Carrier-lane features: rolling_cost_variance, experience, recent_performance
- Contextual features: fuel_cost_index, seasonal_demand_index, disruption_risk_score

**Output:** SLA_score ∈ [0, 1] representing probability of on-time delivery

**Interface:**

```python
class SLAPredictionModel:
    def train(self, training_data: DataFrame, labels: Series,
              hyperparameters: Dict[str, Any]) -> TrainingResult:
        """
        Train SLA prediction model.
        
        Args:
            training_data: Feature matrix
            labels: Binary labels (1 = on-time, 0 = late)
            hyperparameters: Model hyperparameters
            
        Returns:
            TrainingResult with metrics and model artifact
        """
        pass
    
    def predict(self, features: DataFrame) -> np.ndarray:
        """
        Predict SLA probability for given features.
        
        Args:
            features: Feature matrix
            
        Returns:
            Array of SLA probabilities [0, 1]
        """
        pass
    
    def evaluate(self, test_data: DataFrame, test_labels: Series) -> EvaluationMetrics:
        """
        Evaluate model on test set.
        
        Returns:
            EvaluationMetrics with accuracy, precision, recall, AUC-ROC
        """
        pass
```

#### Cost Variance Prediction Model

**Algorithm:** Gradient Boosting Regression or Random Forest

**Input Features:** Same as SLA model plus historical cost data

**Output:** cost_variance_score representing expected cost volatility

**Interface:**

```python
class CostVarianceModel:
    def train(self, training_data: DataFrame, targets: Series,
              hyperparameters: Dict[str, Any]) -> TrainingResult:
        """Train cost variance prediction model."""
        pass
    
    def predict(self, features: DataFrame) -> np.ndarray:
        """
        Predict cost variance for given features.
        
        Returns:
            Array of cost variance predictions
        """
        pass
    
    def evaluate(self, test_data: DataFrame, test_targets: Series) -> EvaluationMetrics:
        """
        Evaluate model on test set.
        
        Returns:
            EvaluationMetrics with RMSE, MAE, R-squared
        """
        pass
```

#### Disruption Risk Prediction Model

**Algorithm:** Bayesian probabilistic model (PyMC)

**Input Features:**
- Disruption indicators: weather alerts, strike notifications, port congestion
- Carrier reliability data
- Lane characteristics
- Historical disruption events

**Output:** risk_score ∈ [0, 1] representing probability of disruption

**Interface:**

```python
class DisruptionRiskModel:
    def train(self, training_data: DataFrame, labels: Series,
              prior_parameters: Dict[str, Any]) -> TrainingResult:
        """
        Train Bayesian disruption risk model.
        
        Args:
            training_data: Feature matrix
            labels: Binary labels (1 = disrupted, 0 = not disrupted)
            prior_parameters: Prior distributions for Bayesian inference
        """
        pass
    
    def predict(self, features: DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Predict disruption risk with uncertainty.
        
        Returns:
            Tuple of (mean predictions, uncertainty estimates)
        """
        pass
    
    def evaluate(self, test_data: DataFrame, test_labels: Series) -> EvaluationMetrics:
        """
        Evaluate model on test set.
        
        Returns:
            EvaluationMetrics with accuracy, precision, recall, calibration error
        """
        pass
```

### 5. Training Pipeline Service

**Responsibilities:**
- Orchestrate end-to-end model training workflows
- Perform hyperparameter tuning
- Evaluate models and register successful models
- Support parallel training of multiple models

**Interfaces:**

```python
class TrainingPipelineService:
    def run_training_pipeline(self, model_type: str,
                             config: TrainingConfig) -> PipelineResult:
        """
        Execute complete training pipeline.
        
        Stages:
        1. Data ingestion from offline Feature Store
        2. Feature generation and preprocessing
        3. Model training with hyperparameter tuning
        4. Model evaluation on validation set
        5. Model registration if validation passes
        
        Args:
            model_type: 'sla', 'cost_variance', or 'disruption_risk'
            config: Training configuration including hyperparameters
            
        Returns:
            PipelineResult with training metrics and model version
        """
        pass
    
    def hyperparameter_tuning(self, model_type: str,
                             param_space: Dict[str, List[Any]],
                             training_data: DataFrame,
                             labels: Series) -> Dict[str, Any]:
        """
        Perform hyperparameter search using cross-validation.
        
        Args:
            model_type: Type of model to tune
            param_space: Dictionary of parameter names to value ranges
            training_data: Training feature matrix
            labels: Training labels/targets
            
        Returns:
            Best hyperparameters found
        """
        pass
    
    def register_model(self, model: Any, model_type: str,
                      metrics: EvaluationMetrics,
                      metadata: Dict[str, Any]) -> str:
        """
        Register trained model in Model Registry.
        
        Args:
            model: Trained model object
            model_type: Type of model
            metrics: Evaluation metrics
            metadata: Additional metadata (hyperparameters, training date, etc.)
            
        Returns:
            Model version identifier
        """
        pass
```

### 6. Inference Service

**Responsibilities:**
- Expose REST API for carrier recommendations
- Fetch online features in real-time
- Execute all three ML models
- Coordinate with Optimization Engine
- Return formatted recommendations

**API Endpoints:**

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class CarrierRecommendationRequest(BaseModel):
    lane_id: str
    origin: str
    destination: str
    shipment_date: datetime
    priority_weights: Optional[Dict[str, float]] = None
    constraints: Optional[Dict[str, Any]] = None

class CarrierRecommendationResponse(BaseModel):
    recommended_carrier: str
    sla_probability: float
    expected_cost: float
    risk_score: float
    overall_score: float
    feature_explanation: Dict[str, float]
    carrier_ranking: List[CarrierScore]

@app.post("/recommend_carrier")
async def recommend_carrier(request: CarrierRecommendationRequest) -> CarrierRecommendationResponse:
    """
    Get carrier recommendation for a shipment.
    
    Process:
    1. Fetch online features for all eligible carriers
    2. Run SLA prediction model
    3. Run cost variance model
    4. Run disruption risk model
    5. Send predictions to Optimization Engine
    6. Generate SHAP explanations
    7. Return formatted response
    """
    pass

@app.get("/carrier_scores")
async def get_carrier_scores(carrier_id: str, lane_id: str) -> Dict[str, Any]:
    """
    Get historical performance scores for a carrier-lane combination.
    """
    pass

@app.get("/feature_importance")
async def get_feature_importance(prediction_id: str) -> Dict[str, float]:
    """
    Get SHAP-based feature importance for a previous prediction.
    """
    pass

@app.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint for monitoring."""
    return {"status": "healthy"}
```

### 7. Optimization Engine

**Responsibilities:**
- Solve multi-objective optimization problem
- Balance cost, SLA, and risk according to user weights
- Enforce business constraints
- Rank carriers by overall score

**Algorithm:** Linear programming or constraint programming using OR-Tools

**Objective Function:**
```
maximize: Score = w1 * SLA_score - w2 * normalized_cost - w3 * risk_score

subject to:
- carrier_capacity[c] >= shipment_volume for selected carrier c
- carrier_available[c, lane] = True for selected carrier c
- shipment_date within carrier_time_windows[c]
- cumulative_volume[c] <= contract_limit[c]
```

**Interface:**

```python
class OptimizationEngine:
    def optimize_carrier_selection(self,
                                   carriers: List[str],
                                   sla_scores: Dict[str, float],
                                   costs: Dict[str, float],
                                   risk_scores: Dict[str, float],
                                   weights: Dict[str, float],
                                   constraints: Dict[str, Any]) -> OptimizationResult:
        """
        Solve multi-objective optimization for carrier selection.
        
        Args:
            carriers: List of candidate carrier IDs
            sla_scores: Dictionary mapping carrier_id to SLA probability
            costs: Dictionary mapping carrier_id to expected cost
            risk_scores: Dictionary mapping carrier_id to risk score
            weights: User-defined weights (cost_priority, reliability_priority, risk_priority)
            constraints: Business constraints (capacity, availability, contracts)
            
        Returns:
            OptimizationResult with ranked carriers and scores
        """
        pass
    
    def compute_overall_score(self, sla_score: float, cost: float,
                             risk_score: float, weights: Dict[str, float]) -> float:
        """
        Compute weighted overall score.
        
        Formula: w1 * SLA - w2 * normalized_cost - w3 * risk
        """
        pass
    
    def validate_constraints(self, carrier_id: str,
                            constraints: Dict[str, Any]) -> bool:
        """
        Check if carrier satisfies all constraints.
        """
        pass
```

### 8. Explainability Module

**Responsibilities:**
- Generate SHAP-based feature importance
- Explain individual predictions
- Identify key drivers of recommendations

**Interface:**

```python
import shap

class ExplainabilityModule:
    def __init__(self, models: Dict[str, Any]):
        """
        Initialize explainability module with trained models.
        
        Args:
            models: Dictionary of model_type to model object
        """
        self.models = models
        self.explainers = {}
        for model_type, model in models.items():
            self.explainers[model_type] = shap.TreeExplainer(model)
    
    def explain_prediction(self, model_type: str,
                          features: DataFrame) -> Dict[str, float]:
        """
        Generate SHAP values for a prediction.
        
        Args:
            model_type: 'sla', 'cost_variance', or 'disruption_risk'
            features: Feature values for the prediction
            
        Returns:
            Dictionary mapping feature names to SHAP importance values
        """
        pass
    
    def get_top_features(self, shap_values: Dict[str, float],
                        top_k: int = 5) -> List[Tuple[str, float]]:
        """
        Get top K most important features.
        
        Args:
            shap_values: Dictionary of feature to SHAP value
            top_k: Number of top features to return
            
        Returns:
            List of (feature_name, importance) tuples sorted by importance
        """
        pass
    
    def explain_carrier_recommendation(self,
                                      carrier_id: str,
                                      features: DataFrame,
                                      predictions: Dict[str, float]) -> ExplanationResult:
        """
        Generate comprehensive explanation for carrier recommendation.
        
        Returns:
            ExplanationResult with feature importance for all three models
        """
        pass
```

## Data Models

### Core Domain Models

```python
@dataclass
class Carrier:
    carrier_id: str
    name: str
    service_regions: List[str]
    capacity: float
    contract_terms: Dict[str, Any]

@dataclass
class Lane:
    lane_id: str
    origin: str
    destination: str
    distance: float
    typical_transit_time: float

@dataclass
class Shipment:
    shipment_id: str
    lane_id: str
    carrier_id: str
    shipment_date: datetime
    delivery_date: datetime
    cost: float
    on_time: bool
    disrupted: bool

@dataclass
class CarrierScore:
    carrier_id: str
    carrier_name: str
    sla_probability: float
    expected_cost: float
    risk_score: float
    overall_score: float
    rank: int

@dataclass
class OptimizationResult:
    recommended_carrier: str
    carrier_ranking: List[CarrierScore]
    constraints_satisfied: bool
    violated_constraints: List[str]

@dataclass
class ExplanationResult:
    carrier_id: str
    sla_feature_importance: Dict[str, float]
    cost_feature_importance: Dict[str, float]
    risk_feature_importance: Dict[str, float]
    top_drivers: List[str]
```

### Configuration Models

```python
@dataclass
class TrainingConfig:
    model_type: str
    hyperparameters: Dict[str, Any]
    validation_split: float
    cross_validation_folds: int
    early_stopping_rounds: int
    evaluation_metrics: List[str]

@dataclass
class FeatureConfig:
    feature_name: str
    feature_type: str  # 'numerical', 'categorical'
    aggregation_window: Optional[str]  # '7d', '30d', etc.
    transformation: Optional[str]  # 'log', 'normalize', etc.

@dataclass
class OptimizationConfig:
    default_weights: Dict[str, float]
    constraint_definitions: Dict[str, Any]
    solver_timeout: int
```



## Correctness Properties

A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.

### Property Reflection

After analyzing all acceptance criteria, I identified several areas of redundancy:

1. **Data parsing properties (1.1-1.4)** can be combined into a single comprehensive property about parsing and storing all data types
2. **Feature computation properties (2.1-2.6)** each test specific calculations but can be grouped by validation pattern
3. **Model output range properties (3.1, 5.1)** both validate [0,1] range and can be combined
4. **Model registration properties (3.5, 4.5, 5.5)** all test the same conditional registration logic
5. **Top-K feature properties (9.2-9.4)** all test the same behavior for different models
6. **Validation properties (17.1-17.3)** can be combined into comprehensive validation property
7. **Authentication error properties (18.3, 18.4)** test similar error handling patterns

The following properties represent the unique, non-redundant correctness guarantees:

### Data Ingestion Properties

**Property 1: Data parsing completeness**
*For any* valid data record (shipment, carrier, market, or disruption), when parsed by the Data_Pipeline, all required fields SHALL be present in the stored record with correct data types.
**Validates: Requirements 1.1, 1.2, 1.3, 1.4**

**Property 2: Data validation rejects invalid inputs**
*For any* data record with missing required fields, out-of-range numeric values, or invalid categorical values, the Data_Pipeline SHALL reject the record and log validation errors.
**Validates: Requirements 1.5, 17.1, 17.2, 17.3**

**Property 3: Invalid data isolation**
*For any* batch of data containing both valid and invalid records, the Data_Pipeline SHALL process all valid records successfully while quarantining invalid records.
**Validates: Requirements 1.6, 17.4**

**Property 4: Dual storage consistency**
*For any* processed data record, the record SHALL be stored in both offline storage (for training) and online storage (for inference) with identical values.
**Validates: Requirements 1.7**

### Feature Engineering Properties

**Property 5: On-time rate calculation**
*For any* carrier with historical delivery data, the computed carrier_on_time_rate SHALL equal the count of on-time deliveries divided by total deliveries.
**Validates: Requirements 2.1**

**Property 6: Moving average correctness**
*For any* lane with shipment history and time window W, the lane_delay_trend SHALL equal the arithmetic mean of delays within the most recent W time period.
**Validates: Requirements 2.2**

**Property 7: Rolling variance correctness**
*For any* carrier-lane combination with cost history and time window W, the rolling_cost_variance SHALL equal the statistical variance of costs within the most recent W time period.
**Validates: Requirements 2.3**

**Property 8: Risk score normalization**
*For any* set of disruption indicators, the computed disruption_risk_score SHALL be in the range [0, 1] and SHALL increase monotonically with the severity of disruption indicators.
**Validates: Requirements 2.4**

**Property 9: Feature store dual access**
*For any* computed feature, the feature SHALL be retrievable via both offline access (for training) and online access (for inference) with identical values.
**Validates: Requirements 2.7, 2.8**

### Model Prediction Properties

**Property 10: Probability output range**
*For any* input features to the SLA prediction model or disruption risk model, the output score SHALL be in the range [0, 1].
**Validates: Requirements 3.1, 5.1**

**Property 11: Cost variance output validity**
*For any* input features to the cost variance model, the output cost_variance_score SHALL be a non-negative real number.
**Validates: Requirements 4.1**

**Property 12: Model registration threshold enforcement**
*For any* trained model with validation performance metrics, the model SHALL be registered in the Model_Registry if and only if all metrics exceed their configured thresholds.
**Validates: Requirements 3.5, 4.5, 5.5**

### Training Pipeline Properties

**Property 13: Training pipeline logging completeness**
*For any* completed training run, the system SHALL log all hyperparameters, all evaluation metrics, and all model artifacts.
**Validates: Requirements 6.3**

**Property 14: Failed model non-registration**
*For any* model that fails validation criteria, the system SHALL NOT register the model in the Model_Registry AND SHALL log the specific failure reason.
**Validates: Requirements 6.4**

### Inference Service Properties

**Property 15: Inference response completeness**
*For any* valid prediction request to /recommend_carrier, the response SHALL contain all required fields: recommended_carrier, SLA_probability, expected_cost, risk_score, feature_explanation, and carrier_ranking_list.
**Validates: Requirements 7.6, 10.2**

**Property 16: Inference error handling**
*For any* prediction request that encounters an error (invalid input, model failure, etc.), the Inference_Service SHALL return an appropriate HTTP error code (400, 500, etc.) with a descriptive error message.
**Validates: Requirements 7.7, 10.5**

### Optimization Engine Properties

**Property 17: Score calculation correctness**
*For any* carrier with SLA_score S, cost C, risk_score R, and weights (w1, w2, w3), the computed overall score SHALL equal exactly: w1 * S - w2 * C - w3 * R.
**Validates: Requirements 8.1**

**Property 18: Weight configuration effect**
*For any* two different weight configurations W1 and W2, if W1 ≠ W2, then applying the optimization with W1 and W2 to the same carrier set SHALL produce different overall scores (unless all carriers have identical metrics).
**Validates: Requirements 8.2**

**Property 19: Constraint enforcement**
*For any* carrier that violates at least one constraint (capacity, availability, time window, or contract limit), the Optimization_Engine SHALL NOT include that carrier in the final ranking.
**Validates: Requirements 8.3**

**Property 20: Ranking order correctness**
*For any* set of carriers that all satisfy constraints, the carrier_ranking list SHALL be sorted in descending order by overall_score.
**Validates: Requirements 8.4**

### Explainability Properties

**Property 21: Top-K feature identification**
*For any* model prediction (SLA, cost variance, or disruption risk), the Explainability_Module SHALL return exactly K features (where K=5) ranked by absolute SHAP importance value in descending order.
**Validates: Requirements 9.2, 9.3, 9.4**

**Property 22: Feature importance response format**
*For any* feature importance request, the response SHALL contain feature names as strings and their corresponding importance scores as numeric values.
**Validates: Requirements 9.5**

### Monitoring and Logging Properties

**Property 23: Request logging completeness**
*For any* API request, the system SHALL log timestamp, request parameters, response time, and status code.
**Validates: Requirements 13.1**

**Property 24: Prediction logging completeness**
*For any* model prediction, the system SHALL log input features, output scores, and model version identifier.
**Validates: Requirements 13.2**

**Property 25: Error logging completeness**
*For any* error that occurs, the system SHALL log the error message, stack trace, and contextual information (request ID, user ID, etc.).
**Validates: Requirements 13.3**

**Property 26: Metrics tracking**
*For any* time window, the system SHALL track and expose metrics for request rate, error rate, prediction latency, and model inference time.
**Validates: Requirements 13.6**

### Model Management Properties

**Property 27: Model promotion on improvement**
*For any* newly trained model that outperforms the current production model on validation metrics, the system SHALL promote the new model to production after validation passes.
**Validates: Requirements 14.3**

**Property 28: Model version history**
*For any* trained model, the system SHALL maintain a history record containing model version, training date, hyperparameters, and performance metrics.
**Validates: Requirements 14.4**

### Data Quality Properties

**Property 29: Data quality metrics computation**
*For any* ingested dataset, the system SHALL compute completeness (percentage of non-null values), validity (percentage passing validation), and consistency metrics.
**Validates: Requirements 17.5**

**Property 30: Drift detection alerting**
*For any* feature where the current distribution deviates from the training distribution by more than a configured threshold, the system SHALL emit a drift alert.
**Validates: Requirements 12.4**

### Security Properties

**Property 31: Authentication enforcement**
*For any* API endpoint, an unauthenticated request SHALL be rejected with HTTP 401 status code.
**Validates: Requirements 18.1, 18.3**

**Property 32: Authorization enforcement**
*For any* API endpoint with role restrictions, a request from a user without the required role SHALL be rejected with HTTP 403 status code.
**Validates: Requirements 18.4**

## Error Handling

### Error Categories

1. **Data Validation Errors**
   - Missing required fields
   - Invalid data types
   - Out-of-range values
   - Invalid categorical values
   
   **Handling:** Log detailed validation errors, quarantine invalid records, continue processing valid records

2. **Model Inference Errors**
   - Feature retrieval failures
   - Model loading failures
   - Prediction computation errors
   
   **Handling:** Return HTTP 500 with error details, log full stack trace, alert on-call team if error rate exceeds threshold

3. **Optimization Errors**
   - Infeasible constraint sets
   - No carriers satisfy constraints
   - Solver timeout
   
   **Handling:** Return HTTP 200 with empty carrier list and explanation of violated constraints

4. **Authentication/Authorization Errors**
   - Missing credentials
   - Invalid credentials
   - Insufficient permissions
   
   **Handling:** Return HTTP 401/403 with generic error message (avoid leaking security details), log attempt

5. **External Service Errors**
   - Feature Store unavailable
   - Model Registry unavailable
   - Database connection failures
   
   **Handling:** Implement retry logic with exponential backoff, circuit breaker pattern, fallback to cached data if available

### Error Response Format

All API errors follow a consistent JSON format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error description",
    "details": {
      "field": "specific_field_name",
      "reason": "detailed reason"
    },
    "request_id": "unique-request-identifier"
  }
}
```

### Retry and Resilience Patterns

1. **Exponential Backoff:** For transient failures (network, database), retry with exponentially increasing delays
2. **Circuit Breaker:** After N consecutive failures, stop attempting requests for a cooldown period
3. **Graceful Degradation:** If Feature Store is unavailable, use cached features with staleness warning
4. **Timeout Handling:** All external calls have configurable timeouts to prevent cascading failures

## Testing Strategy

### Dual Testing Approach

The system employs both unit testing and property-based testing as complementary strategies:

- **Unit tests** verify specific examples, edge cases, and integration points
- **Property tests** verify universal properties across randomized inputs
- Together they provide comprehensive coverage: unit tests catch concrete bugs, property tests verify general correctness

### Property-Based Testing Configuration

**Library Selection:**
- Python: Hypothesis
- Configuration: Minimum 100 iterations per property test

**Test Tagging:**
Each property test MUST include a comment tag referencing the design property:
```python
# Feature: carrier-selection-agent, Property 1: Data parsing completeness
@given(st.data_records())
def test_data_parsing_completeness(record):
    ...
```

**Property Test Implementation:**
- Each correctness property listed above MUST be implemented as a SINGLE property-based test
- Tests generate random inputs using Hypothesis strategies
- Tests verify the property holds for all generated inputs

### Unit Testing Focus Areas

Unit tests should focus on:

1. **Specific Examples:**
   - Known carrier-lane combinations with expected outcomes
   - Historical scenarios that caused issues
   - Boundary conditions (empty lists, single items, maximum sizes)

2. **Integration Points:**
   - API endpoint contracts
   - Feature Store read/write operations
   - Model Registry interactions
   - Optimization Engine integration

3. **Edge Cases:**
   - Empty datasets
   - Single-record datasets
   - All carriers violate constraints
   - Identical scores for multiple carriers
   - Missing optional fields

4. **Error Conditions:**
   - Invalid authentication tokens
   - Malformed request payloads
   - Database connection failures
   - Model loading failures

### Test Data Strategy

**Synthetic Data Generation:**
- Generate realistic shipment histories with configurable patterns
- Generate carrier performance data with controlled variance
- Generate disruption events with varying severity
- Ensure data covers full range of scenarios (best case, worst case, average case)

**Test Fixtures:**
- Small datasets for fast unit tests (10-100 records)
- Medium datasets for integration tests (1000-10000 records)
- Large datasets for performance tests (100000+ records)

### Continuous Testing

- All tests run on every commit
- Property tests run with 100 iterations in CI/CD
- Extended property test runs (1000+ iterations) on nightly builds
- Performance tests run weekly

### Test Coverage Goals

- Line coverage: >80%
- Branch coverage: >75%
- Property coverage: 100% of correctness properties implemented as tests
- Integration coverage: All API endpoints, all service interactions

## Deployment Architecture

### Container Structure

Each service is packaged as a Docker container:

```
carrier-selection-ai/
├── data-ingestion-service/
│   ├── Dockerfile
│   └── requirements.txt
├── feature-engineering-service/
│   ├── Dockerfile
│   └── requirements.txt
├── training-service/
│   ├── Dockerfile
│   └── requirements.txt
├── inference-service/
│   ├── Dockerfile
│   └── requirements.txt
├── optimization-service/
│   ├── Dockerfile
│   └── requirements.txt
├── explainability-service/
│   ├── Dockerfile
│   └── requirements.txt
├── dashboard-service/
│   ├── Dockerfile
│   └── requirements.txt
└── monitoring-service/
    ├── Dockerfile
    └── requirements.txt
```

### Kubernetes Deployment

**Service Deployment Pattern:**
- Each service has a Deployment with configurable replicas
- Services expose ClusterIP for internal communication
- Inference Service exposes LoadBalancer for external access
- ConfigMaps for configuration
- Secrets for sensitive data (API keys, database credentials)

**Resource Requirements:**
- Inference Service: 2 CPU, 4GB RAM (horizontally scalable)
- Training Service: 4 CPU, 8GB RAM (batch jobs)
- Feature Engineering: 2 CPU, 4GB RAM
- Other services: 1 CPU, 2GB RAM

**Health Checks:**
- Liveness probe: /health endpoint (checks service is running)
- Readiness probe: /ready endpoint (checks service can handle traffic)

### Scaling Strategy

**Horizontal Scaling:**
- Inference Service: Auto-scale based on request rate (target: 100 RPS per pod)
- Feature Engineering: Scale based on queue depth
- Training Service: Fixed replicas (batch processing)

**Vertical Scaling:**
- Training Service may require GPU resources for large models
- Feature Store (Redis) may require memory scaling

### Monitoring and Observability

**Metrics Collection:**
- Prometheus for metrics scraping
- Grafana for visualization
- Custom dashboards for each service

**Logging:**
- Centralized logging with ELK stack (Elasticsearch, Logstash, Kibana)
- Structured JSON logs
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL

**Tracing:**
- Distributed tracing with OpenTelemetry
- Trace requests across service boundaries
- Identify performance bottlenecks

**Alerting:**
- Alert on error rate > 5%
- Alert on latency p95 > 2 seconds
- Alert on model accuracy degradation > 10%
- Alert on data drift detection
- Alert on service health check failures

## Performance Considerations

### Latency Optimization

1. **Feature Caching:** Cache frequently accessed features in Redis with TTL
2. **Model Caching:** Keep models loaded in memory, avoid repeated loading
3. **Connection Pooling:** Reuse database connections
4. **Batch Processing:** Process multiple predictions in parallel when possible

### Throughput Optimization

1. **Async Processing:** Use async/await for I/O-bound operations
2. **Parallel Inference:** Run three models in parallel, not sequentially
3. **Load Balancing:** Distribute requests across multiple inference pods

### Storage Optimization

1. **Feature Store Partitioning:** Partition by carrier_id and lane_id for faster lookups
2. **Data Retention:** Archive old training data, keep recent data in hot storage
3. **Index Optimization:** Create indexes on frequently queried fields

## Security Considerations

### Authentication and Authorization

- JWT-based authentication for API access
- Role-based access control (RBAC) with three roles:
  - `procurement_user`: Can request recommendations, view dashboards
  - `data_scientist`: Can access monitoring, trigger retraining
  - `admin`: Full system access

### Data Protection

- Encrypt sensitive data at rest (AES-256)
- Encrypt data in transit (TLS 1.3)
- Mask PII in logs
- Implement data retention policies

### API Security

- Rate limiting: 100 requests per minute per user
- Input validation and sanitization
- CORS configuration for web dashboard
- API key rotation policy

### Audit Logging

- Log all authentication attempts
- Log all authorization failures
- Log all data access (who accessed what, when)
- Retain audit logs for compliance (90 days minimum)
