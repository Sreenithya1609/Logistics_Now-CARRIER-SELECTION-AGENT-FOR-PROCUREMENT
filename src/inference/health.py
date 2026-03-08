"""
Health checking utilities for the inference service.

This module provides health and readiness checks for the inference service,
including checks for Feature Store and Model Registry availability.
"""

import os
from typing import Dict, Tuple, Any

from src.common.logging import get_logger


logger = get_logger(__name__)


class HealthChecker:
    """
    Health checker for inference service dependencies.
    
    Checks the availability of:
    - Offline Feature Store (PostgreSQL)
    - Online Feature Store (Redis)
    - Model Registry
    """
    
    def __init__(self):
        """Initialize health checker."""
        self.model_registry_path = os.getenv("MODEL_REGISTRY_PATH", "models/")
    
    async def check_readiness(self) -> Tuple[bool, Dict[str, Any]]:
        """
        Check if the service is ready to handle requests.
        
        Performs checks on all critical dependencies:
        - Feature Store (offline)
        - Feature Store (online)
        - Model Registry
        
        Returns:
            Tuple of (is_ready, checks_dict) where checks_dict contains
            the status of each dependency check
        """
        checks = {}
        all_ready = True
        
        # Check offline Feature Store
        offline_ready = await self._check_offline_feature_store()
        checks["offline_feature_store"] = {
            "status": "ready" if offline_ready else "not_ready",
            "type": "postgresql",
        }
        all_ready = all_ready and offline_ready
        
        # Check online Feature Store
        online_ready = await self._check_online_feature_store()
        checks["online_feature_store"] = {
            "status": "ready" if online_ready else "not_ready",
            "type": "redis",
        }
        all_ready = all_ready and online_ready
        
        # Check Model Registry
        registry_ready = await self._check_model_registry()
        checks["model_registry"] = {
            "status": "ready" if registry_ready else "not_ready",
            "path": self.model_registry_path,
        }
        all_ready = all_ready and registry_ready
        
        return all_ready, checks
    
    async def _check_offline_feature_store(self) -> bool:
        """
        Check if offline Feature Store (PostgreSQL) is available.
        
        Returns:
            True if available, False otherwise
        """
        try:
            # Try to import and check PostgreSQL connection
            from src.feature_store.offline_store import OfflineFeatureStore
            from sqlalchemy import text
            
            # Create instance (this will test connection)
            store = OfflineFeatureStore()
            
            # Try to execute a simple query to verify connection
            with store._engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            
            logger.debug("Offline Feature Store is ready")
            return True
                
        except Exception as e:
            logger.warning(
                "Offline Feature Store check failed",
                error=str(e),
            )
            return False
    
    async def _check_online_feature_store(self) -> bool:
        """
        Check if online Feature Store (Redis) is available.
        
        Returns:
            True if available, False otherwise
        """
        try:
            # Try to import and check Redis connection
            import redis
            
            # Get Redis configuration from environment or defaults
            redis_host = os.getenv("REDIS_HOST", "localhost")
            redis_port = int(os.getenv("REDIS_PORT", "6379"))
            redis_db = int(os.getenv("REDIS_DB", "0"))
            redis_password = os.getenv("REDIS_PASSWORD")
            
            # Create Redis client
            client = redis.Redis(
                host=redis_host,
                port=redis_port,
                db=redis_db,
                password=redis_password if redis_password else None,
                socket_connect_timeout=2,
                socket_timeout=2,
            )
            
            # Try to ping Redis
            result = client.ping()
            
            if result:
                logger.debug("Online Feature Store is ready")
                return True
            else:
                logger.warning("Online Feature Store ping failed")
                return False
                
        except Exception as e:
            logger.warning(
                "Online Feature Store check failed",
                error=str(e),
            )
            return False
    
    async def _check_model_registry(self) -> bool:
        """
        Check if Model Registry is available.
        
        Returns:
            True if available, False otherwise
        """
        try:
            # Check if model registry directory exists
            if not os.path.exists(self.model_registry_path):
                logger.warning(
                    "Model Registry directory does not exist",
                    path=self.model_registry_path,
                )
                return False
            
            # Check if directory is readable
            if not os.access(self.model_registry_path, os.R_OK):
                logger.warning(
                    "Model Registry directory is not readable",
                    path=self.model_registry_path,
                )
                return False
            
            logger.debug("Model Registry is ready")
            return True
            
        except Exception as e:
            logger.warning(
                "Model Registry check failed",
                error=str(e),
            )
            return False
