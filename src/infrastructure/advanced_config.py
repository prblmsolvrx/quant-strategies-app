# Advanced Configuration Management System
# Production-ready configuration with validation, hot-reloading, and environment-specific settings

import os
import json
import yaml
import toml
from typing import Any, Dict, List, Optional, Union, Type, Callable
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
import logging
from datetime import datetime
import threading
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import jsonschema
from cryptography.fernet import Fernet
import base64

class ConfigFormat(Enum):
    """Configuration format enumeration"""
    JSON = "json"
    YAML = "yaml"
    TOML = "toml"
    ENV = "env"

class ConfigSource(Enum):
    """Configuration source enumeration"""
    FILE = "file"
    ENVIRONMENT = "environment"
    DATABASE = "database"
    API = "api"
    DEFAULT = "default"

@dataclass
class ConfigValidationRule:
    """Configuration validation rule"""
    field_path: str
    validator: Callable[[Any], bool]
    error_message: str
    required: bool = True

@dataclass
class ConfigItem:
    """Configuration item"""
    key: str
    value: Any
    source: ConfigSource
    last_updated: datetime
    encrypted: bool = False
    description: str = ""

class ConfigValidator:
    """Configuration validator"""
    
    def __init__(self):
        self.rules: List[ConfigValidationRule] = []
        self.schema: Optional[Dict] = None
    
    def add_rule(self, rule: ConfigValidationRule):
        """Add validation rule"""
        self.rules.append(rule)
    
    def set_schema(self, schema: Dict):
        """Set JSON schema for validation"""
        self.schema = schema
    
    def validate(self, config: Dict[str, Any]) -> List[str]:
        """Validate configuration"""
        errors = []
        
        # JSON Schema validation
        if self.schema:
            try:
                jsonschema.validate(config, self.schema)
            except jsonschema.ValidationError as e:
                errors.append(f"Schema validation error: {e.message}")
        
        # Custom rules validation
        for rule in self.rules:
            try:
                value = self._get_nested_value(config, rule.field_path)
                
                if rule.required and value is None:
                    errors.append(f"Required field '{rule.field_path}' is missing")
                    continue
                
                if value is not None and not rule.validator(value):
                    errors.append(f"Validation error for '{rule.field_path}': {rule.error_message}")
            
            except KeyError:
                if rule.required:
                    errors.append(f"Required field '{rule.field_path}' is missing")
        
        return errors
    
    def _get_nested_value(self, config: Dict, path: str) -> Any:
        """Get nested value from configuration"""
        keys = path.split('.')
        value = config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                raise KeyError(f"Key '{key}' not found in path '{path}'")
        
        return value

class ConfigEncryption:
    """Configuration encryption utilities"""
    
    def __init__(self, key: Optional[str] = None):
        if key:
            self.key = key.encode()
        else:
            # Generate or load encryption key
            key_file = Path("config.key")
            if key_file.exists():
                with open(key_file, 'rb') as f:
                    self.key = f.read()
            else:
                self.key = Fernet.generate_key()
                with open(key_file, 'wb') as f:
                    f.write(self.key)
        
        self.cipher = Fernet(self.key)
    
    def encrypt(self, data: str) -> str:
        """Encrypt string data"""
        encrypted = self.cipher.encrypt(data.encode())
        return base64.b64encode(encrypted).decode()
    
    def decrypt(self, encrypted_data: str) -> str:
        """Decrypt string data"""
        encrypted = base64.b64decode(encrypted_data.encode())
        decrypted = self.cipher.decrypt(encrypted)
        return decrypted.decode()

class ConfigFileHandler(FileSystemEventHandler):
    """File system event handler for configuration files"""
    
    def __init__(self, config_manager):
        self.config_manager = config_manager
        self.logger = logging.getLogger("ConfigFileHandler")
    
    def on_modified(self, event):
        """Handle file modification events"""
        if not event.is_directory and event.src_path.endswith(('.json', '.yaml', '.yml', '.toml')):
            self.logger.info(f"Configuration file modified: {event.src_path}")
            self.config_manager.reload_config()

class AdvancedConfigManager:
    """Advanced configuration management system"""
    
    def __init__(self, config_dir: str = "config", environment: str = "development"):
        self.config_dir = Path(config_dir)
        self.environment = environment
        self.logger = logging.getLogger("ConfigManager")
        
        # Configuration storage
        self.config: Dict[str, Any] = {}
        self.config_items: Dict[str, ConfigItem] = {}
        
        # Validation and encryption
        self.validator = ConfigValidator()
        self.encryption = ConfigEncryption()
        
        # Hot reloading
        self.observer = Observer()
        self.file_handler = ConfigFileHandler(self)
        self.reload_callbacks: List[Callable] = []
        
        # Thread safety
        self.lock = threading.RLock()
        
        # Load initial configuration
        self._load_configuration()
        self._start_file_watcher()
    
    def _load_configuration(self):
        """Load configuration from all sources"""
        with self.lock:
            # Load from files
            self._load_from_files()
            
            # Load from environment
            self._load_from_environment()
            
            # Apply environment-specific overrides
            self._apply_environment_overrides()
            
            self.logger.info(f"Configuration loaded for environment: {self.environment}")
    
    def _load_from_files(self):
        """Load configuration from files"""
        config_files = [
            "config.json",
            "config.yaml",
            "config.yml",
            "config.toml",
            f"config_{self.environment}.json",
            f"config_{self.environment}.yaml",
            f"config_{self.environment}.yml",
            f"config_{self.environment}.toml"
        ]
        
        for filename in config_files:
            file_path = self.config_dir / filename
            if file_path.exists():
                self._load_file(file_path)
    
    def _load_file(self, file_path: Path):
        """Load configuration from a single file"""
        try:
            with open(file_path, 'r') as f:
                if file_path.suffix == '.json':
                    data = json.load(f)
                elif file_path.suffix in ['.yaml', '.yml']:
                    data = yaml.safe_load(f)
                elif file_path.suffix == '.toml':
                    data = toml.load(f)
                else:
                    self.logger.warning(f"Unsupported file format: {file_path.suffix}")
                    return
                
                # Merge with existing config
                self._merge_config(data, ConfigSource.FILE)
                
                self.logger.info(f"Loaded configuration from {file_path}")
        
        except Exception as e:
            self.logger.error(f"Error loading configuration from {file_path}: {e}")
    
    def _load_from_environment(self):
        """Load configuration from environment variables"""
        env_config = {}
        
        for key, value in os.environ.items():
            if key.startswith('TRADING_'):
                # Convert environment variable name to config key
                config_key = key[8:].lower().replace('_', '.')
                
                # Try to parse as JSON, otherwise use as string
                try:
                    parsed_value = json.loads(value)
                except (json.JSONDecodeError, ValueError):
                    parsed_value = value
                
                env_config[config_key] = parsed_value
        
        if env_config:
            self._merge_config(env_config, ConfigSource.ENVIRONMENT)
            self.logger.info(f"Loaded {len(env_config)} configuration items from environment")
    
    def _apply_environment_overrides(self):
        """Apply environment-specific configuration overrides"""
        env_overrides = self.config.get('environments', {}).get(self.environment, {})
        
        if env_overrides:
            self._merge_config(env_overrides, ConfigSource.DEFAULT)
            self.logger.info(f"Applied {len(env_overrides)} environment-specific overrides")
    
    def _merge_config(self, new_config: Dict[str, Any], source: ConfigSource):
        """Merge new configuration with existing"""
        def deep_merge(base: Dict, update: Dict):
            for key, value in update.items():
                if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                    deep_merge(base[key], value)
                else:
                    base[key] = value
        
        deep_merge(self.config, new_config)
        
        # Update config items
        self._update_config_items(new_config, source)
    
    def _update_config_items(self, config: Dict[str, Any], source: ConfigSource, prefix: str = ""):
        """Update configuration items"""
        for key, value in config.items():
            full_key = f"{prefix}.{key}" if prefix else key
            
            if isinstance(value, dict):
                self._update_config_items(value, source, full_key)
            else:
                self.config_items[full_key] = ConfigItem(
                    key=full_key,
                    value=value,
                    source=source,
                    last_updated=datetime.now()
                )
    
    def _start_file_watcher(self):
        """Start file system watcher for hot reloading"""
        if self.config_dir.exists():
            self.observer.schedule(self.file_handler, str(self.config_dir), recursive=True)
            self.observer.start()
            self.logger.info("Configuration file watcher started")
    
    def reload_config(self):
        """Reload configuration"""
        self.logger.info("Reloading configuration...")
        
        # Backup current config
        old_config = self.config.copy()
        
        # Reload
        self._load_configuration()
        
        # Validate new configuration
        errors = self.validator.validate(self.config)
        if errors:
            self.logger.error(f"Configuration validation errors: {errors}")
            # Restore old config
            self.config = old_config
            return False
        
        # Notify callbacks
        for callback in self.reload_callbacks:
            try:
                callback(self.config)
            except Exception as e:
                self.logger.error(f"Error in reload callback: {e}")
        
        self.logger.info("Configuration reloaded successfully")
        return True
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        with self.lock:
            keys = key.split('.')
            value = self.config
            
            for k in keys:
                if isinstance(value, dict) and k in value:
                    value = value[k]
                else:
                    return default
            
            return value
    
    def set(self, key: str, value: Any, source: ConfigSource = ConfigSource.DEFAULT):
        """Set configuration value"""
        with self.lock:
            keys = key.split('.')
            config = self.config
            
            # Navigate to parent
            for k in keys[:-1]:
                if k not in config:
                    config[k] = {}
                config = config[k]
            
            # Set value
            config[keys[-1]] = value
            
            # Update config item
            self.config_items[key] = ConfigItem(
                key=key,
                value=value,
                source=source,
                last_updated=datetime.now()
            )
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """Get entire configuration section"""
        return self.get(section, {})
    
    def add_reload_callback(self, callback: Callable[[Dict], None]):
        """Add callback for configuration reload events"""
        self.reload_callbacks.append(callback)
    
    def validate_config(self) -> List[str]:
        """Validate current configuration"""
        return self.validator.validate(self.config)
    
    def export_config(self, format: ConfigFormat = ConfigFormat.JSON) -> str:
        """Export configuration to string"""
        if format == ConfigFormat.JSON:
            return json.dumps(self.config, indent=2)
        elif format == ConfigFormat.YAML:
            return yaml.dump(self.config, default_flow_style=False)
        elif format == ConfigFormat.TOML:
            return toml.dumps(self.config)
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    def save_config(self, file_path: Path, format: ConfigFormat = ConfigFormat.JSON):
        """Save configuration to file"""
        content = self.export_config(format)
        
        with open(file_path, 'w') as f:
            f.write(content)
        
        self.logger.info(f"Configuration saved to {file_path}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get configuration statistics"""
        return {
            'total_items': len(self.config_items),
            'environment': self.environment,
            'sources': {
                source.value: len([item for item in self.config_items.values() if item.source == source])
                for source in ConfigSource
            },
            'last_reload': max(item.last_updated for item in self.config_items.values()) if self.config_items else None
        }
    
    def __del__(self):
        """Cleanup on destruction"""
        if hasattr(self, 'observer'):
            self.observer.stop()
            self.observer.join()

# Global configuration manager
config_manager = AdvancedConfigManager()

def get_config(key: str, default: Any = None) -> Any:
    """Get configuration value"""
    return config_manager.get(key, default)

def set_config(key: str, value: Any):
    """Set configuration value"""
    config_manager.set(key, value)

def get_config_manager() -> AdvancedConfigManager:
    """Get global configuration manager"""
    return config_manager

