import json
import os
from pathlib import Path
from typing import Any

class Config:
    def __init__(self, config_path: Path):
        self.config = self._load_config(config_path)
        self._load_env_variables()
    
    def _load_config(self, path: Path) -> dict:
        """Load configuration from JSON file"""
        with open(path, 'r') as f:
            return json.load(f)
    
    def _load_env_variables(self):
        """Override config with environment variables"""
        for key in self.config:
            env_value = os.getenv(key.upper())
            if env_value:
                self.config[key] = env_value
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        return self.config.get(key, default)