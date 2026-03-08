# Feature Store

The Feature Store module provides persistent storage for machine learning features, supporting both offline (training) and online (inference) access patterns.

## Offline Feature Store

The Offline Feature Store uses PostgreSQL for persistent storage of features used in model training.

### Key Features

- **Point-in-time correctness**: Retrieve feature values as they existed at a specific point in time, preventing data leakage in training
- **Batch operations**: Efficient bulk inserts for large datasets
- **Connection pooling**: Optimized database connections for performance
- **Feature versioning**: Track feature values over time with timestamps
- **Feature grouping**: Organize features into logical groups

### Usage

```python
from src.feature_store import OfflineFeatureStore
import pandas as pd
from datetime import datetime

# Initialize the store
store = OfflineFeatureStore()

# Write features
features = pd.DataFrame({
    'entity_id': ['carrier_1', 'carrier_2'],
    'feature_name': ['on_time_rate', 'on_time_rate'],
    'feature_value': [0.95, 0.92],
    'timestamp': [datetime.utcnow(), datetime.utcnow()]
})

store.write_offline_features(features, feature_group='carrier_features')

# Read features with point-in-time correctness
result = store.get_offline_features(
    entity_ids=['carrier_1', 'carrier_2'],
    feature_names=['on_time_rate'],
    timestamp=datetime.utcnow()
)

# Get feature history
history = store.get_feature_history(
    entity_id='carrier_1',
    feature_name='on_time_rate',
    start_time=datetime.utcnow() - timedelta(days=7),
    end_time=datetime.utcnow()
)

# Close the store
store.close()
```

### Database Schema

The Offline Feature Store creates a `features` table with the following schema:

```sql
CREATE TABLE features (
    id SERIAL PRIMARY KEY,
    entity_id VARCHAR(255) NOT NULL,
    feature_name VARCHAR(255) NOT NULL,
    feature_value FLOAT NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    feature_group VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_entity_feature_time ON features (entity_id, feature_name, timestamp);
CREATE INDEX idx_feature_group ON features (feature_group);
CREATE INDEX idx_timestamp ON features (timestamp);
```

### Configuration

The Offline Feature Store is configured via `config/system.yaml`:

```yaml
feature_store:
  offline:
    type: postgresql
    host: localhost
    port: 5432
    database: carrier_selection
    user: postgres
    password: postgres
    pool_size: 10
    max_overflow: 20
```

Environment variables can override these settings:
- `POSTGRES_HOST`
- `POSTGRES_PORT`
- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`

### Point-in-Time Correctness

Point-in-time correctness ensures that when training a model, you only use feature values that would have been available at the time of the prediction. This prevents data leakage and ensures model performance estimates are accurate.

Example:
```python
# Training data from January 1, 2024
training_timestamp = datetime(2024, 1, 1)

# Get features as they existed on January 1
features = store.get_offline_features(
    entity_ids=['carrier_1'],
    feature_names=['on_time_rate'],
    timestamp=training_timestamp
)
# This will return the most recent feature value BEFORE or AT January 1
```

### Performance Considerations

- **Batch inserts**: Use `write_offline_features` with DataFrames containing multiple records for better performance
- **Connection pooling**: The store maintains a connection pool to reduce connection overhead
- **Indexes**: The table is indexed on `(entity_id, feature_name, timestamp)` for fast point-in-time queries
- **Chunking**: Large writes are automatically chunked into batches of 1000 records

### Error Handling

All methods raise `FeatureStoreError` on failure. Common error scenarios:

- Missing required columns in DataFrame
- Database connection failures
- Invalid SQL queries
- Permission errors

Example:
```python
from src.common.exceptions import FeatureStoreError

try:
    store.write_offline_features(features)
except FeatureStoreError as e:
    logger.error(f"Failed to write features: {e}")
```

## Online Feature Store

The Online Feature Store (Redis-based) will be implemented in task 4.2 for low-latency feature retrieval during inference.
