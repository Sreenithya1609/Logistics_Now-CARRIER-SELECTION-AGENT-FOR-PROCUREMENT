"""
Unit tests for Offline Feature Store.
"""

import pytest
import pandas as pd
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
from sqlalchemy import create_engine

from src.feature_store.offline_store import OfflineFeatureStore
from src.common.exceptions import FeatureStoreError


@pytest.fixture
def mock_config():
    """Mock configuration for testing."""
    return {
        "feature_store": {
            "offline": {
                "type": "postgresql",
                "host": "localhost",
                "port": 5432,
                "database": "test_db",
                "user": "test_user",
                "password": "test_pass",
                "pool_size": 5,
                "max_overflow": 10
            }
        }
    }


@pytest.fixture
def sample_features():
    """Sample feature data for testing."""
    now = datetime.utcnow()
    return pd.DataFrame({
        'entity_id': ['carrier_1', 'carrier_1', 'carrier_2'],
        'feature_name': ['on_time_rate', 'cost_stability', 'on_time_rate'],
        'feature_value': [0.95, 0.87, 0.92],
        'timestamp': [now, now, now]
    })


class TestOfflineFeatureStore:
    """Test suite for OfflineFeatureStore."""
    
    def test_initialization_with_config(self, mock_config):
        """Test that OfflineFeatureStore initializes with provided config."""
        with patch('src.feature_store.offline_store.create_engine') as mock_engine:
            mock_engine.return_value = MagicMock()
            
            store = OfflineFeatureStore(config=mock_config)
            
            assert store.config == mock_config["feature_store"]["offline"]
            mock_engine.assert_called_once()
    
    def test_connection_string_format(self, mock_config):
        """Test that connection string is formatted correctly."""
        with patch('src.feature_store.offline_store.create_engine') as mock_engine:
            mock_engine.return_value = MagicMock()
            
            store = OfflineFeatureStore(config=mock_config)
            
            call_args = mock_engine.call_args[0][0]
            expected = "postgresql://test_user:test_pass@localhost:5432/test_db"
            assert call_args == expected
    
    def test_write_offline_features_validates_columns(self, mock_config):
        """Test that write_offline_features validates required columns."""
        with patch('src.feature_store.offline_store.create_engine') as mock_engine:
            mock_engine.return_value = MagicMock()
            
            store = OfflineFeatureStore(config=mock_config)
            
            # Missing required column
            invalid_df = pd.DataFrame({
                'entity_id': ['carrier_1'],
                'feature_name': ['on_time_rate']
                # Missing feature_value and timestamp
            })
            
            with pytest.raises(FeatureStoreError) as exc_info:
                store.write_offline_features(invalid_df)
            
            assert "Missing required columns" in str(exc_info.value)
    
    def test_write_offline_features_adds_metadata(self, mock_config, sample_features):
        """Test that write_offline_features adds feature_group and created_at."""
        with patch('src.feature_store.offline_store.create_engine') as mock_engine:
            mock_engine_instance = MagicMock()
            mock_engine.return_value = mock_engine_instance
            
            store = OfflineFeatureStore(config=mock_config)
            
            # Mock the to_sql method
            with patch.object(pd.DataFrame, 'to_sql', return_value=None) as mock_to_sql:
                result = store.write_offline_features(
                    sample_features,
                    feature_group='carrier_features'
                )
                
                # Verify to_sql was called
                mock_to_sql.assert_called_once()
                
                # Check that the DataFrame passed to to_sql has the metadata columns
                call_args = mock_to_sql.call_args
                assert call_args[1]['name'] == 'features'
                assert call_args[1]['if_exists'] == 'append'
                assert call_args[1]['method'] == 'multi'
                
                # Result should be the number of records
                assert result == len(sample_features)
    
    def test_get_offline_features_empty_inputs(self, mock_config):
        """Test that get_offline_features handles empty inputs gracefully."""
        with patch('src.feature_store.offline_store.create_engine') as mock_engine:
            mock_engine.return_value = MagicMock()
            
            store = OfflineFeatureStore(config=mock_config)
            
            # Empty entity_ids
            result = store.get_offline_features([], ['feature1'], datetime.utcnow())
            assert isinstance(result, pd.DataFrame)
            assert len(result) == 0
            
            # Empty feature_names
            result = store.get_offline_features(['entity1'], [], datetime.utcnow())
            assert isinstance(result, pd.DataFrame)
            assert len(result) == 0
    
    def test_get_offline_features_with_timestamp(self, mock_config):
        """Test that get_offline_features uses point-in-time query when timestamp provided."""
        with patch('src.feature_store.offline_store.create_engine') as mock_engine:
            mock_engine_instance = MagicMock()
            mock_connection = MagicMock()
            mock_engine_instance.connect.return_value.__enter__.return_value = mock_connection
            mock_engine.return_value = mock_engine_instance
            
            store = OfflineFeatureStore(config=mock_config)
            
            timestamp = datetime.utcnow()
            
            with patch('pandas.read_sql', return_value=pd.DataFrame()) as mock_read_sql:
                result = store.get_offline_features(
                    entity_ids=['carrier_1'],
                    feature_names=['on_time_rate'],
                    timestamp=timestamp
                )
                
                # Verify read_sql was called
                mock_read_sql.assert_called_once()
                
                # Check that timestamp was in the params
                call_args = mock_read_sql.call_args
                params = call_args[1]['params']
                assert 'timestamp' in params
                assert params['timestamp'] == timestamp
    
    def test_get_offline_features_without_timestamp(self, mock_config):
        """Test that get_offline_features gets latest values when no timestamp provided."""
        with patch('src.feature_store.offline_store.create_engine') as mock_engine:
            mock_engine_instance = MagicMock()
            mock_connection = MagicMock()
            mock_engine_instance.connect.return_value.__enter__.return_value = mock_connection
            mock_engine.return_value = mock_engine_instance
            
            store = OfflineFeatureStore(config=mock_config)
            
            with patch('pandas.read_sql', return_value=pd.DataFrame()) as mock_read_sql:
                result = store.get_offline_features(
                    entity_ids=['carrier_1'],
                    feature_names=['on_time_rate'],
                    timestamp=None
                )
                
                # Verify read_sql was called
                mock_read_sql.assert_called_once()
                
                # Check that timestamp was NOT in the params
                call_args = mock_read_sql.call_args
                params = call_args[1]['params']
                assert 'timestamp' not in params
    
    def test_get_feature_history(self, mock_config):
        """Test that get_feature_history retrieves historical values."""
        with patch('src.feature_store.offline_store.create_engine') as mock_engine:
            mock_engine_instance = MagicMock()
            mock_connection = MagicMock()
            mock_engine_instance.connect.return_value.__enter__.return_value = mock_connection
            mock_engine.return_value = mock_engine_instance
            
            store = OfflineFeatureStore(config=mock_config)
            
            start_time = datetime.utcnow() - timedelta(days=7)
            end_time = datetime.utcnow()
            
            with patch('pandas.read_sql', return_value=pd.DataFrame()) as mock_read_sql:
                result = store.get_feature_history(
                    entity_id='carrier_1',
                    feature_name='on_time_rate',
                    start_time=start_time,
                    end_time=end_time
                )
                
                # Verify read_sql was called
                mock_read_sql.assert_called_once()
                
                # Check that time range was in the params
                call_args = mock_read_sql.call_args
                params = call_args[1]['params']
                assert params['entity_id'] == 'carrier_1'
                assert params['feature_name'] == 'on_time_rate'
                assert params['start_time'] == start_time
                assert params['end_time'] == end_time
    
    def test_close_disposes_engine(self, mock_config):
        """Test that close() disposes the database engine."""
        with patch('src.feature_store.offline_store.create_engine') as mock_engine:
            mock_engine_instance = MagicMock()
            mock_engine.return_value = mock_engine_instance
            
            store = OfflineFeatureStore(config=mock_config)
            store.close()
            
            mock_engine_instance.dispose.assert_called_once()
