"""Tests for configuration management system."""

import pytest
from pathlib import Path

from src.common.config import ConfigManager
from src.common.exceptions import ConfigurationError


class TestConfigManager:
    """Test configuration manager functionality."""
    
    def test_load_hyperparameters_config(self):
        """Test loading hyperparameters configuration."""
        config_manager = ConfigManager(config_dir="config")
        config = config_manager.load_config("hyperparameters")
        
        assert config is not None
        assert "sla_model" in config
        assert "cost_variance_model" in config
        assert "disruption_risk_model" in config
        
        # Check SLA model config
        sla_config = config["sla_model"]
        assert sla_config["algorithm"] == "xgboost"
        assert sla_config["max_depth"] == 6
        assert "validation_threshold" in sla_config
    
    def test_load_features_config(self):
        """Test loading features configuration."""
        config_manager = ConfigManager(config_dir="config")
        config = config_manager.load_config("features")
        
        assert config is not None
        assert "carrier_features" in config
        assert "lane_features" in config
        assert "carrier_lane_features" in config
        assert "contextual_features" in config
        
        # Check carrier features
        carrier_features = config["carrier_features"]
        assert len(carrier_features) > 0
        assert carrier_features[0]["name"] == "carrier_on_time_rate"
    
    def test_load_system_config(self):
        """Test loading system configuration."""
        config_manager = ConfigManager(config_dir="config")
        config = config_manager.load_config("system")
        
        assert config is not None
        assert "logging" in config
        assert "api" in config
        assert "feature_store" in config
        assert "optimization" in config
    
    def test_get_nested_config_value(self):
        """Test getting nested configuration values with dot notation."""
        config_manager = ConfigManager(config_dir="config")
        
        # Test nested access
        max_depth = config_manager.get("hyperparameters", "sla_model.max_depth")
        assert max_depth == 6
        
        # Test deeper nesting
        auc_threshold = config_manager.get(
            "hyperparameters", 
            "sla_model.validation_threshold.auc_roc"
        )
        assert auc_threshold == 0.85
    
    def test_get_with_default(self):
        """Test getting configuration with default value."""
        config_manager = ConfigManager(config_dir="config")
        
        # Non-existent key should return default
        value = config_manager.get("system", "nonexistent.key", default="default_value")
        assert value == "default_value"
    
    def test_config_caching(self):
        """Test that configurations are cached after first load."""
        config_manager = ConfigManager(config_dir="config")
        
        # Load config twice
        config1 = config_manager.load_config("system")
        config2 = config_manager.load_config("system")
        
        # Should return the same cached object
        assert config1 is config2
    
    def test_config_reload(self):
        """Test configuration reload functionality."""
        config_manager = ConfigManager(config_dir="config")
        
        # Load and reload
        config1 = config_manager.load_config("system")
        config2 = config_manager.reload("system")
        
        # Should be equal but not the same object
        assert config1 == config2
        assert config1 is not config2
    
    def test_missing_config_file(self):
        """Test error handling for missing configuration file."""
        config_manager = ConfigManager(config_dir="config")
        
        with pytest.raises(ConfigurationError) as exc_info:
            config_manager.load_config("nonexistent")
        
        assert "not found" in str(exc_info.value).lower()
    
    def test_invalid_config_directory(self):
        """Test error handling for invalid configuration directory."""
        config_manager = ConfigManager(config_dir="nonexistent_dir")
        
        with pytest.raises(ConfigurationError):
            config_manager.load_config("system")
