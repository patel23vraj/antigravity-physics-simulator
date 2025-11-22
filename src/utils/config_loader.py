"""Configuration loading and management."""

import yaml
import os
from typing import Dict, Any, Optional
from pathlib import Path

class ConfigLoader:
    """Load and manage YAML configuration files."""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.configs = {}
    
    def load_config(self, filename: str) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        config_path = self.config_dir / filename
        
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        self.configs[filename] = config
        return config
    
    def get_config(self, filename: str) -> Dict[str, Any]:
        """Get cached config or load if not cached."""
        if filename not in self.configs:
            return self.load_config(filename)
        return self.configs[filename]
    
    def get_default_config(self) -> Dict[str, Any]:
        """Load default configuration."""
        return self.get_config("default_config.yaml")
    
    def get_scenarios(self) -> Dict[str, Any]:
        """Load scenario configurations."""
        return self.get_config("scenarios.yaml")
    
    def merge_configs(self, base_config: Dict[str, Any], 
                     override_config: Dict[str, Any]) -> Dict[str, Any]:
        """Merge two configuration dictionaries."""
        merged = base_config.copy()
        
        for key, value in override_config.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key] = self.merge_configs(merged[key], value)
            else:
                merged[key] = value
        
        return merged
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate configuration structure."""
        required_sections = ['simulation', 'physics', 'visualization']
        
        for section in required_sections:
            if section not in config:
                raise ValueError(f"Missing required config section: {section}")
        
        # Validate simulation parameters
        sim_config = config['simulation']
        if 'integrator' not in sim_config:
            raise ValueError("Missing integrator specification")
        
        if 'dt' not in sim_config or sim_config['dt'] <= 0:
            raise ValueError("Invalid timestep (dt)")
        
        return True