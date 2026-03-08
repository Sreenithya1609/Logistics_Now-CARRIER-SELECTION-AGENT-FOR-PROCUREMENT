"""
Integration tests for Offline Feature Store.

These tests demonstrate the expected behavior with a real database.
They are marked as integration tests and can be skipped in CI if no database is available.
"""

import pytest
import pandas as pd
from datetime import datetime, timedelta

from src.feature_store.offline_store import OfflineFeatureStore
from src.common.exceptions import FeatureStoreError


@pytest.mark.integration
@pytest.mark.skip(reason="Requires PostgreSQL database to be running")
class TestOfflineFeatureStoreIntegration:
    """Integration tests for OfflineFeatureStore with real database."""
    
    @pytest.fixture
    def store(self):
        """Create a feature store instance connected to test database."""
        config = {
            "feature_store": {
                "offline": {
                    "type": "postgresql",
                    "host": "localhost",
                    "port": 5432,
                    "database": "carrier_selection_test",
                    "user": "postgres",
                    "password": "postgres",
                    "pool_size": 5,
                    "max_overflow": 10
                }
            }
        }
        store = OfflineFeatureStore(config=config)
        yield store
        store.close()
    
    def test_write_and_read_features(self, store):
        """Test writing features and reading them back."""
        now = datetime.utcnow()
        
        # Create sample features
        features = pd.DataFrame({
            'entity_id': ['carrier_1', 'carrier_1', 'carrier_2'],
            'feature_name': ['on_time_rate', 'cost_stability', 'on_time_rate'],
            'feature_value': [0.95, 0.87, 0.92],
            'timestamp': [now, now, now]
        })
        
        # Write features
        records_written = store.write_offline_features(
            features,
            feature_group='carrier_features'
        )
        
        assert records_written == 3
        
        # Read features back
        result = store.get_offline_features(
            entity_ids=['carrier_1', 'carrier_2'],
            feature_names=['on_time_rate', 'cost_stability'],
            timestamp=None
        )
        
        assert len(result) == 3
        assert set(result['entity_id'].unique()) == {'carrier_1', 'carrier_2'}
        assert set(result['feature_name'].unique()) == {'on_time_rate', 'cost_stability'}
    
    def test_point_in_time_correctness(self, store):
        """Test that point-in-time queries return correct historical values."""
        base_time = datetime.utcnow()
        
        # Write features at different times
        features_t1 = pd.DataFrame({
            'entity_id': ['carrier_1'],
            'feature_name': ['on_time_rate'],
            'feature_value': [0.90],
            'timestamp': [base_time - timedelta(days=2)]
        })
        
        features_t2 = pd.DataFrame({
            'entity_id': ['carrier_1'],
            'feature_name': ['on_time_rate'],
            'feature_value': [0.95],
            'timestamp': [base_time - timedelta(days=1)]
        })
        
        features_t3 = pd.DataFrame({
            'entity_id': ['carrier_1'],
            'feature_name': ['on_time_rate'],
            'feature_value': [0.92],
            'timestamp': [base_time]
        })
        
        store.write_offline_features(features_t1)
        store.write_offline_features(features_t2)
        store.write_offline_features(features_t3)
        
        # Query at different points in time
        result_t1 = store.get_offline_features(
            entity_ids=['carrier_1'],
            feature_names=['on_time_rate'],
            timestamp=base_time - timedelta(days=2)
        )
        assert result_t1.iloc[0]['feature_value'] == 0.90
        
        result_t2 = store.get_offline_features(
            entity_ids=['carrier_1'],
            feature_names=['on_time_rate'],
            timestamp=base_time - timedelta(days=1)
        )
        assert result_t2.iloc[0]['feature_value'] == 0.95
        
        result_t3 = store.get_offline_features(
            entity_ids=['carrier_1'],
            feature_names=['on_time_rate'],
            timestamp=base_time
        )
        assert result_t3.iloc[0]['feature_value'] == 0.92
    
    def test_batch_insert_performance(self, store):
        """Test that batch inserts handle large datasets efficiently."""
        now = datetime.utcnow()
        
        # Create a large dataset
        num_records = 10000
        features = pd.DataFrame({
            'entity_id': [f'carrier_{i % 100}' for i in range(num_records)],
            'feature_name': [f'feature_{i % 10}' for i in range(num_records)],
            'feature_value': [0.5 + (i % 100) / 200 for i in range(num_records)],
            'timestamp': [now] * num_records
        })
        
        # Write features
        records_written = store.write_offline_features(
            features,
            feature_group='performance_test'
        )
        
        assert records_written == num_records
    
    def test_feature_history(self, store):
        """Test retrieving feature history over time."""
        base_time = datetime.utcnow()
        
        # Write feature values over time
        for i in range(5):
            features = pd.DataFrame({
                'entity_id': ['carrier_1'],
                'feature_name': ['on_time_rate'],
                'feature_value': [0.90 + i * 0.01],
                'timestamp': [base_time - timedelta(days=4-i)]
            })
            store.write_offline_features(features)
        
        # Get feature history
        history = store.get_feature_history(
            entity_id='carrier_1',
            feature_name='on_time_rate',
            start_time=base_time - timedelta(days=5),
            end_time=base_time
        )
        
        assert len(history) == 5
        assert history['feature_value'].tolist() == [0.90, 0.91, 0.92, 0.93, 0.94]
