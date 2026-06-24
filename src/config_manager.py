"""
Configuration Manager Module.

Responsibility:
- Load application configuration from YAML files.
- Provide a centralized configuration object.
"""

import os
import yaml
from typing import Any, Dict


class ConfigManager:
    """
    Handles loading, parsing, and validating settings for the application.
    """

    def __init__(self, config_path: str = "config/settings.yaml"):
        """
        Initialize the Configuration Manager with a settings file path.
        
        Args:
            config_path (str): Path to the YAML config file.
        """
        self.config_path = config_path
        self.config_data: Dict[str, Any] = {}
        self.load_config()

    def load_config(self) -> Dict[str, Any]:
        """
        Load settings from the config path.
        
        Returns:
            Dict[str, Any]: A dictionary of configuration options.
        """
        if os.path.exists(self.config_path):
            with open(self.config_path, "r", encoding="utf-8") as f:
                self.config_data = yaml.safe_load(f) or {}
        else:
            self.config_data = {}
        return self.config_data

    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Retrieve a specific configuration parameter using dot notation (e.g. 'paths.incoming_pdfs').
        
        Args:
            key_path (str): Key path separated by dots.
            default (Any): The default value if path is not found.
            
        Returns:
            Any: The configured value.
        """
        keys = key_path.split(".")
        val = self.config_data
        for k in keys:
            if isinstance(val, dict) and k in val:
                val = val[k]
            else:
                return default
        return val
