"""
Offline Feature Store implementation using PostgreSQL.

This module provides persistent storage for features used in model training,
with support for point-in-time correctness and batch operations.
"""

from datetime import datetime
from typing import List, Dict, Any, Optional
import pandas as pd
from sqlalchemy import (
    create_engine,
    Column,
    String,
    Float,
    DateTime,
    Integer,
    Index,
    MetaData,
    Table,
    text
)
from sqlalchemy.pool import QueuePool
from sqlalchemy.orm import sessionmaker
import structlog

from src.common.config import get_config
from src.common.exceptions import FeatureStoreError

logger = structlog.get_logger(__name__)


class OfflineFeatureStore:
    """
    Offline Feature Store using PostgreSQL for training data storage.
    
    Provides:
    - Batch feature writes with efficient bulk inserts
    - Point-in-time correct feature retrieval for training
    - Feature versioning with timestamps
    - Connection pooling for performance
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the Offline Feature Store.
        
        Args:
            config: Optional configuration dictionary. If None, loads from system config.
        """
        if config is None:
            config = get_config()
        
        self.config = config.get("feature_store", {}).get("offline", {})
        self._engine = None
        self._session_factory = None
        self._metadata = MetaData()
        self._features_table = None
        
        self._initialize_connection()
        self._create_tables()
        
        logger.info(
            "offline_feature_store_initialized",
            host=self.config.get("host"),
            database=self.config.get("database")
        )
    
    def _initialize_connection(self):
        """Initialize database connection with connection pooling."""
        try:
            connection_string = (
                f"postgresql://{self.config['user']}:{self.config['password']}"
                f"@{self.config['host']}:{self.config['port']}/{self.config['database']}"
            )
            
            self._engine = create_engine(
                connection_string,
                poolclass=QueuePool,
                pool_size=self.config.get("pool_size", 10),
                max_overflow=self.config.get("max_overflow", 20),
                pool_pre_ping=True,  # Verify connections before using
                echo=False
            )
            
            self._session_factory = sessionmaker(bind=self._engine)
            
            logger.info("database_connection_established")
            
        except Exception as e:
            logger.error("database_connection_failed", error=str(e))
            raise FeatureStoreError(f"Failed to connect to PostgreSQL: {e}")
    
    def _create_tables(self):
        """Create feature storage tables if they don't exist."""
        try:
            # Define features table schema
            self._features_table = Table(
                'features',
                self._metadata,
                Column('id', Integer, primary_key=True, autoincrement=True),
                Column('entity_id', String(255), nullable=False),
                Column('feature_name', String(255), nullable=False),
                Column('feature_value', Float, nullable=False),
                Column('timestamp', DateTime, nullable=False),
                Column('feature_group', String(255), nullable=True),
                Column('created_at', DateTime, default=datetime.utcnow),
                
                # Indexes for efficient queries
                Index('idx_entity_feature_time', 'entity_id', 'feature_name', 'timestamp'),
                Index('idx_feature_group', 'feature_group'),
                Index('idx_timestamp', 'timestamp'),
            )
            
            # Create tables
            self._metadata.create_all(self._engine)
            
            logger.info("feature_tables_created")
            
        except Exception as e:
            logger.error("table_creation_failed", error=str(e))
            raise FeatureStoreError(f"Failed to create tables: {e}")
    
    def write_offline_features(
        self,
        features: pd.DataFrame,
        feature_group: Optional[str] = None
    ) -> int:
        """
        Write features to offline store with batch insert support.
        
        Args:
            features: DataFrame with columns: entity_id, feature_name, feature_value, timestamp
            feature_group: Optional logical grouping for features (e.g., 'carrier_features')
        
        Returns:
            Number of records inserted
            
        Raises:
            FeatureStoreError: If write operation fails
        """
        try:
            # Validate required columns
            required_columns = ['entity_id', 'feature_name', 'feature_value', 'timestamp']
            missing_columns = set(required_columns) - set(features.columns)
            if missing_columns:
                raise FeatureStoreError(
                    f"Missing required columns: {missing_columns}"
                )
            
            # Add feature_group if provided
            if feature_group:
                features = features.copy()
                features['feature_group'] = feature_group
            
            # Add created_at timestamp
            features['created_at'] = datetime.utcnow()
            
            # Batch insert using pandas to_sql for efficiency
            records_inserted = features.to_sql(
                name='features',
                con=self._engine,
                if_exists='append',
                index=False,
                method='multi',
                chunksize=1000
            )
            
            logger.info(
                "features_written",
                records=len(features),
                feature_group=feature_group
            )
            
            return len(features)
            
        except Exception as e:
            logger.error(
                "feature_write_failed",
                error=str(e),
                feature_group=feature_group
            )
            raise FeatureStoreError(f"Failed to write features: {e}")
    
    def get_offline_features(
        self,
        entity_ids: List[str],
        feature_names: List[str],
        timestamp: Optional[datetime] = None
    ) -> pd.DataFrame:
        """
        Retrieve point-in-time correct features for training.
        
        This method ensures temporal consistency by retrieving feature values
        as they existed at a specific point in time, which is critical for
        preventing data leakage in model training.
        
        Args:
            entity_ids: List of entity identifiers (e.g., carrier IDs, lane IDs)
            feature_names: List of feature names to retrieve
            timestamp: Point in time for feature values. If None, uses latest values.
        
        Returns:
            DataFrame with columns: entity_id, feature_name, feature_value, timestamp
            
        Raises:
            FeatureStoreError: If retrieval operation fails
        """
        try:
            if not entity_ids or not feature_names:
                return pd.DataFrame(
                    columns=['entity_id', 'feature_name', 'feature_value', 'timestamp']
                )
            
            # Build query for point-in-time correctness
            if timestamp:
                # Get the most recent feature value before or at the specified timestamp
                query = text("""
                    SELECT DISTINCT ON (entity_id, feature_name)
                        entity_id,
                        feature_name,
                        feature_value,
                        timestamp
                    FROM features
                    WHERE entity_id = ANY(:entity_ids)
                        AND feature_name = ANY(:feature_names)
                        AND timestamp <= :timestamp
                    ORDER BY entity_id, feature_name, timestamp DESC
                """)
                
                params = {
                    'entity_ids': entity_ids,
                    'feature_names': feature_names,
                    'timestamp': timestamp
                }
            else:
                # Get the latest feature values
                query = text("""
                    SELECT DISTINCT ON (entity_id, feature_name)
                        entity_id,
                        feature_name,
                        feature_value,
                        timestamp
                    FROM features
                    WHERE entity_id = ANY(:entity_ids)
                        AND feature_name = ANY(:feature_names)
                    ORDER BY entity_id, feature_name, timestamp DESC
                """)
                
                params = {
                    'entity_ids': entity_ids,
                    'feature_names': feature_names
                }
            
            # Execute query and return as DataFrame
            with self._engine.connect() as conn:
                result = pd.read_sql(query, conn, params=params)
            
            logger.info(
                "features_retrieved",
                entities=len(entity_ids),
                features=len(feature_names),
                records=len(result),
                point_in_time=timestamp is not None
            )
            
            return result
            
        except Exception as e:
            logger.error(
                "feature_retrieval_failed",
                error=str(e),
                entities=len(entity_ids),
                features=len(feature_names)
            )
            raise FeatureStoreError(f"Failed to retrieve features: {e}")
    
    def get_feature_history(
        self,
        entity_id: str,
        feature_name: str,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> pd.DataFrame:
        """
        Retrieve historical values for a specific feature.
        
        Args:
            entity_id: Entity identifier
            feature_name: Feature name
            start_time: Optional start of time range
            end_time: Optional end of time range
        
        Returns:
            DataFrame with feature history ordered by timestamp
        """
        try:
            query_parts = [
                "SELECT entity_id, feature_name, feature_value, timestamp",
                "FROM features",
                "WHERE entity_id = :entity_id AND feature_name = :feature_name"
            ]
            
            params = {
                'entity_id': entity_id,
                'feature_name': feature_name
            }
            
            if start_time:
                query_parts.append("AND timestamp >= :start_time")
                params['start_time'] = start_time
            
            if end_time:
                query_parts.append("AND timestamp <= :end_time")
                params['end_time'] = end_time
            
            query_parts.append("ORDER BY timestamp ASC")
            
            query = text(" ".join(query_parts))
            
            with self._engine.connect() as conn:
                result = pd.read_sql(query, conn, params=params)
            
            logger.info(
                "feature_history_retrieved",
                entity_id=entity_id,
                feature_name=feature_name,
                records=len(result)
            )
            
            return result
            
        except Exception as e:
            logger.error(
                "feature_history_retrieval_failed",
                error=str(e),
                entity_id=entity_id,
                feature_name=feature_name
            )
            raise FeatureStoreError(f"Failed to retrieve feature history: {e}")
    
    def close(self):
        """Close database connections and cleanup resources."""
        if self._engine:
            self._engine.dispose()
            logger.info("offline_feature_store_closed")
