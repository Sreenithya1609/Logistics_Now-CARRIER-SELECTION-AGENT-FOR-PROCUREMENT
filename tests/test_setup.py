"""Test basic project setup and imports."""

import pytest


def test_imports():
    """Test that core modules can be imported."""
    from src.common import config, exceptions, logging
    
    assert config is not None
    assert exceptions is not None
    assert logging is not None


def test_exception_hierarchy():
    """Test that exception classes are properly defined."""
    from src.common.exceptions import (
        CarrierSelectionError,
        DataValidationError,
        ModelError,
        ModelTrainingError,
    )
    
    # Test inheritance
    assert issubclass(DataValidationError, CarrierSelectionError)
    assert issubclass(ModelError, CarrierSelectionError)
    assert issubclass(ModelTrainingError, ModelError)
    
    # Test instantiation
    error = DataValidationError("Test error")
    assert str(error) == "Test error"
    assert isinstance(error, CarrierSelectionError)


def test_config_manager():
    """Test configuration manager initialization."""
    from src.common.config import ConfigManager
    
    config_manager = ConfigManager(config_dir="config")
    assert config_manager is not None
    assert config_manager.config_dir.name == "config"


def test_logging_setup():
    """Test logging setup function."""
    from src.common.logging import setup_logging, get_logger
    
    setup_logging(log_level="INFO", json_logs=False)
    logger = get_logger(__name__)
    
    assert logger is not None
    logger.info("test_message", test_key="test_value")
