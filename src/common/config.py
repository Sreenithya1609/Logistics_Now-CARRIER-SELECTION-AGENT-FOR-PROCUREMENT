"""Configuration management system using YAML files."""

import os
from pathlib import Path
from typing import Any, Dict

import yaml

from .exceptions import ConfigurationError


class ConfigManager:
    """Manages configuration loading from YAML files."""
    
    def __init__(self, config_dir: str = "config"):
        """
        Initialize configuration manager.
        
        Args:
            config_dir: Directory containing configuration files
        """
        self.config_dir = Path(config_dir)
        self._configs: Dict[str, Dict[str, Any]] = {}
        
    def load_config(self, config_name: str) -> Dict[str, Any]:
        """
        Load configuration from YAML file.
        
        Args:
            config_name: Name of configuration file (without .yaml extension)
            
        Returns:
            Dictionary containing configuration
            
        Raises:
            ConfigurationError: If configuration file not found or invalid
        """
        if config_name in self._configs:
            return self._configs[config_name]
            
        config_path = self.config_dir / f"{config_name}.yaml"
        
        if not config_path.exists():
            raise ConfigurationError(f"Configuration file not found: {config_path}")
            
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
                
            if config is None:
                raise ConfigurationError(f"Empty configuration file: {config_path}")
                
            self._configs[config_name] = config
            return config
            
        except yaml.YAMLError as e:
            raise ConfigurationError(f"Invalid YAML in {config_path}: {e}")
        except Exception as e:
            raise ConfigurationError(f"Error loading configuration {config_path}: {e}")
    
    def get(self, config_name: str, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key.
        
        Args:
            config_name: Name of configuration file
            key: Configuration key (supports dot notation for nested keys)
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        config = self.load_config(config_name)
        
        # Support dot notation for nested keys
        keys = key.split('.')
        value = config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
                
        return value
    
    def reload(self, config_name: str) -> Dict[str, Any]:
        """
        Reload configuration from file.
        
        Args:
            config_name: Name of configuration file
            
        Returns:
            Reloaded configuration dictionary
        """
        if config_name in self._configs:
            del self._configs[config_name]
        return self.load_config(config_name)


# Global configuration manager instance
config_manager = ConfigManager()


def get_config(config_name: str = "system") -> Dict[str, Any]:
    """
    Get configuration dictionary.
    
    Args:
        config_name: Name of configuration file (default: "system")
        
    Returns:
        Configuration dictionary
    """
    return config_manager.load_config(config_name)
