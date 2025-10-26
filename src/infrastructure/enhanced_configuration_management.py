# Enhanced Configuration Management Framework
# Comprehensive configuration system with validation, encryption, and dynamic updates

import json
import yaml
import toml
import configparser
import os
import sys
from abc import ABC, abstractmethod
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any, Union, Tuple, Callable, Type
import logging
import time
import threading
from datetime import datetime, timedelta
from enum import Enum
import pickle
from pathlib import Path
import warnings
import asyncio
from concurrent.futures import ThreadPoolExecutor
import queue
from collections import defaultdict, deque
import hashlib
import hmac
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import jsonschema
from jsonschema import validate, ValidationError
import watchdog
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Import enhanced logging system
from ..infrastructure.logging_system import get_logger, log_function_calls, log_performance, LogLevel, AlertType, Alert

warnings.filterwarnings('ignore')

class ConfigFormat(Enum):
    """Configuration formats"""
    JSON = "JSON"
    YAML = "YAML"
    TOML = "TOML"
    INI = "INI"
    ENV = "ENV"
    PYTHON = "PYTHON"

class ConfigSource(Enum):
    """Configuration sources"""
    FILE = "FILE"
    DATABASE = "DATABASE"
    API = "API"
    ENVIRONMENT = "ENVIRONMENT"
    MEMORY = "MEMORY"

class ConfigSecurity(Enum):
    """Configuration security levels"""
    NONE = "NONE"
    BASIC = "BASIC"
    ENCRYPTED = "ENCRYPTED"
    SIGNED = "SIGNED"
    ENCRYPTED_SIGNED = "ENCRYPTED_SIGNED"

@dataclass
class ConfigSchema:
    """Configuration schema definition"""
    name: str
    version: str
    description: str = ""
    properties: Dict[str, Any] = field(default_factory=dict)
    required: List[str] = field(default_factory=list)
    dependencies: Dict[str, List[str]] = field(default_factory=dict)
    validators: Dict[str, Callable] = field(default_factory=dict)
    defaults: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ConfigValue:
    """Configuration value with metadata"""
    value: Any
    source: ConfigSource
    timestamp: datetime = field(default_factory=datetime.now)
    encrypted: bool = False
    signed: bool = False
    checksum: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ConfigSection:
    """Configuration section"""
    name: str
    values: Dict[str, ConfigValue] = field(default_factory=dict)
    schema: Optional[ConfigSchema] = None
    locked: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)

class ConfigError(Exception):
    """Base configuration error"""
    pass

class ConfigValidationError(ConfigError):
    """Configuration validation error"""
    pass

class ConfigSecurityError(ConfigError):
    """Configuration security error"""
    pass

class ConfigFileError(ConfigError):
    """Configuration file error"""
    pass

class BaseConfigManager(ABC):
    """Base configuration manager"""
    
    def __init__(self, name: str, schema: Optional[ConfigSchema] = None):
        self.name = name
        self.schema = schema
        
        # Initialize logging
        self.logger = get_logger(f"ConfigManager_{name}")
        
        # Configuration storage
        self.sections = {}
        self.values = {}
        
        # Security
        self.security_level = ConfigSecurity.NONE
        self.encryption_key = None
        self.signing_key = None
        
        # Validation
        self.validators = {}
        self.validation_enabled = True
        
        # Change tracking
        self.change_history = deque(maxlen=1000)
        self.change_callbacks = []
        
        # File watching
        self.file_watcher = None
        self.watch_active = False
        
        # Thread safety
        self.lock = threading.RLock()
        
        self.logger.info(f"Configuration manager {name} initialized")
    
    @abstractmethod
    def load_config(self, source: str, format: ConfigFormat) -> bool:
        """Load configuration from source"""
        pass
    
    @abstractmethod
    def save_config(self, destination: str, format: ConfigFormat) -> bool:
        """Save configuration to destination"""
        pass
    
    def get_value(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        try:
            with self.lock:
                if key in self.values:
                    return self.values[key].value
                return default
        except Exception as e:
            self.logger.error(f"Error getting value for key {key}: {e}")
            return default
    
    def set_value(self, key: str, value: Any, source: ConfigSource = ConfigSource.MEMORY) -> bool:
        """Set configuration value"""
        try:
            with self.lock:
                # Validate value if schema exists
                if self.schema and self.validation_enabled:
                    if not self._validate_value(key, value):
                        raise ConfigValidationError(f"Validation failed for key {key}")
                
                # Create config value
                config_value = ConfigValue(
                    value=value,
                    source=source,
                    timestamp=datetime.now()
                )
                
                # Encrypt if needed
                if self.security_level in [ConfigSecurity.ENCRYPTED, ConfigSecurity.ENCRYPTED_SIGNED]:
                    config_value.value = self._encrypt_value(value)
                    config_value.encrypted = True
                
                # Sign if needed
                if self.security_level in [ConfigSecurity.SIGNED, ConfigSecurity.ENCRYPTED_SIGNED]:
                    config_value.checksum = self._sign_value(value)
                    config_value.signed = True
                
                # Store value
                self.values[key] = config_value
                
                # Track change
                self._track_change(key, value, source)
                
                # Notify callbacks
                self._notify_change_callbacks(key, value)
                
                self.logger.info(f"Value set for key {key}")
                return True
                
        except Exception as e:
            self.logger.error(f"Error setting value for key {key}: {e}")
            return False
    
    def delete_value(self, key: str) -> bool:
        """Delete configuration value"""
        try:
            with self.lock:
                if key in self.values:
                    del self.values[key]
                    self._track_change(key, None, ConfigSource.MEMORY)
                    self.logger.info(f"Value deleted for key {key}")
                    return True
                return False
        except Exception as e:
            self.logger.error(f"Error deleting value for key {key}: {e}")
            return False
    
    def get_section(self, name: str) -> Optional[ConfigSection]:
        """Get configuration section"""
        return self.sections.get(name)
    
    def set_section(self, name: str, values: Dict[str, Any], locked: bool = False) -> bool:
        """Set configuration section"""
        try:
            with self.lock:
                section = ConfigSection(
                    name=name,
                    locked=locked
                )
                
                # Add values to section
                for key, value in values.items():
                    config_value = ConfigValue(
                        value=value,
                        source=ConfigSource.MEMORY,
                        timestamp=datetime.now()
                    )
                    section.values[key] = config_value
                
                self.sections[name] = section
                self.logger.info(f"Section {name} set")
                return True
                
        except Exception as e:
            self.logger.error(f"Error setting section {name}: {e}")
            return False
    
    def delete_section(self, name: str) -> bool:
        """Delete configuration section"""
        try:
            with self.lock:
                if name in self.sections:
                    del self.sections[name]
                    self.logger.info(f"Section {name} deleted")
                    return True
                return False
        except Exception as e:
            self.logger.error(f"Error deleting section {name}: {e}")
            return False
    
    def set_security(self, level: ConfigSecurity, encryption_key: str = None, signing_key: str = None):
        """Set security level and keys"""
        try:
            self.security_level = level
            
            if encryption_key:
                self.encryption_key = encryption_key.encode()
            
            if signing_key:
                self.signing_key = signing_key.encode()
            
            self.logger.info(f"Security level set to {level}")
            
        except Exception as e:
            self.logger.error(f"Error setting security: {e}")
    
    def add_validator(self, key: str, validator: Callable):
        """Add value validator"""
        try:
            self.validators[key] = validator
            self.logger.info(f"Validator added for key {key}")
        except Exception as e:
            self.logger.error(f"Error adding validator: {e}")
    
    def add_change_callback(self, callback: Callable):
        """Add change callback"""
        try:
            self.change_callbacks.append(callback)
            self.logger.info("Change callback added")
        except Exception as e:
            self.logger.error(f"Error adding change callback: {e}")
    
    def start_file_watching(self, file_path: str):
        """Start watching configuration file for changes"""
        try:
            if self.watch_active:
                return
            
            self.file_watcher = Observer()
            event_handler = ConfigFileHandler(self)
            self.file_watcher.schedule(event_handler, str(Path(file_path).parent), recursive=False)
            self.file_watcher.start()
            
            self.watch_active = True
            self.logger.info(f"File watching started for {file_path}")
            
        except Exception as e:
            self.logger.error(f"Error starting file watching: {e}")
    
    def stop_file_watching(self):
        """Stop watching configuration file"""
        try:
            if self.file_watcher:
                self.file_watcher.stop()
                self.file_watcher.join()
                self.file_watcher = None
            
            self.watch_active = False
            self.logger.info("File watching stopped")
            
        except Exception as e:
            self.logger.error(f"Error stopping file watching: {e}")
    
    def _validate_value(self, key: str, value: Any) -> bool:
        """Validate configuration value"""
        try:
            # Check if key is required
            if self.schema and key in self.schema.required:
                if value is None:
                    return False
            
            # Check validator
            if key in self.validators:
                return self.validators[key](value)
            
            # Check schema validation
            if self.schema and key in self.schema.properties:
                try:
                    validate(instance={key: value}, schema=self.schema.properties[key])
                except ValidationError:
                    return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error validating value: {e}")
            return False
    
    def _encrypt_value(self, value: Any) -> str:
        """Encrypt configuration value"""
        try:
            if not self.encryption_key:
                raise ConfigSecurityError("Encryption key not set")
            
            # Convert value to string
            value_str = json.dumps(value)
            
            # Create Fernet cipher
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=b'salt',
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(self.encryption_key))
            cipher = Fernet(key)
            
            # Encrypt value
            encrypted_value = cipher.encrypt(value_str.encode())
            return base64.urlsafe_b64encode(encrypted_value).decode()
            
        except Exception as e:
            self.logger.error(f"Error encrypting value: {e}")
            raise ConfigSecurityError(f"Encryption failed: {e}")
    
    def _decrypt_value(self, encrypted_value: str) -> Any:
        """Decrypt configuration value"""
        try:
            if not self.encryption_key:
                raise ConfigSecurityError("Encryption key not set")
            
            # Create Fernet cipher
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=b'salt',
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(self.encryption_key))
            cipher = Fernet(key)
            
            # Decrypt value
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_value.encode())
            decrypted_bytes = cipher.decrypt(encrypted_bytes)
            decrypted_str = decrypted_bytes.decode()
            
            return json.loads(decrypted_str)
            
        except Exception as e:
            self.logger.error(f"Error decrypting value: {e}")
            raise ConfigSecurityError(f"Decryption failed: {e}")
    
    def _sign_value(self, value: Any) -> str:
        """Sign configuration value"""
        try:
            if not self.signing_key:
                raise ConfigSecurityError("Signing key not set")
            
            # Convert value to string
            value_str = json.dumps(value)
            
            # Create signature
            signature = hmac.new(
                self.signing_key,
                value_str.encode(),
                hashlib.sha256
            ).hexdigest()
            
            return signature
            
        except Exception as e:
            self.logger.error(f"Error signing value: {e}")
            raise ConfigSecurityError(f"Signing failed: {e}")
    
    def _verify_signature(self, value: Any, signature: str) -> bool:
        """Verify configuration value signature"""
        try:
            if not self.signing_key:
                return False
            
            # Convert value to string
            value_str = json.dumps(value)
            
            # Create expected signature
            expected_signature = hmac.new(
                self.signing_key,
                value_str.encode(),
                hashlib.sha256
            ).hexdigest()
            
            return hmac.compare_digest(signature, expected_signature)
            
        except Exception as e:
            self.logger.error(f"Error verifying signature: {e}")
            return False
    
    def _track_change(self, key: str, value: Any, source: ConfigSource):
        """Track configuration change"""
        try:
            change = {
                'key': key,
                'value': value,
                'source': source.value,
                'timestamp': datetime.now()
            }
            
            self.change_history.append(change)
            
        except Exception as e:
            self.logger.error(f"Error tracking change: {e}")
    
    def _notify_change_callbacks(self, key: str, value: Any):
        """Notify change callbacks"""
        try:
            for callback in self.change_callbacks:
                try:
                    callback(key, value)
                except Exception as e:
                    self.logger.error(f"Error in change callback: {e}")
                    
        except Exception as e:
            self.logger.error(f"Error notifying change callbacks: {e}")
    
    def get_change_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get configuration change history"""
        return list(self.change_history)[-limit:]
    
    def export_config(self, format: ConfigFormat) -> str:
        """Export configuration to string"""
        try:
            config_data = {}
            
            # Add values
            for key, config_value in self.values.items():
                if config_value.encrypted:
                    config_data[key] = self._decrypt_value(config_value.value)
                else:
                    config_data[key] = config_value.value
            
            # Add sections
            for section_name, section in self.sections.items():
                config_data[section_name] = {}
                for key, config_value in section.values.items():
                    if config_value.encrypted:
                        config_data[section_name][key] = self._decrypt_value(config_value.value)
                    else:
                        config_data[section_name][key] = config_value.value
            
            # Convert to requested format
            if format == ConfigFormat.JSON:
                return json.dumps(config_data, indent=2, default=str)
            elif format == ConfigFormat.YAML:
                return yaml.dump(config_data, default_flow_style=False)
            elif format == ConfigFormat.TOML:
                return toml.dumps(config_data)
            else:
                raise ValueError(f"Unsupported export format: {format}")
                
        except Exception as e:
            self.logger.error(f"Error exporting configuration: {e}")
            return ""

class FileConfigManager(BaseConfigManager):
    """File-based configuration manager"""
    
    def __init__(self, name: str, schema: Optional[ConfigSchema] = None):
        super().__init__(name, schema)
        self.file_path = None
        self.file_format = ConfigFormat.JSON
    
    def load_config(self, source: str, format: ConfigFormat) -> bool:
        """Load configuration from file"""
        try:
            self.file_path = source
            self.file_format = format
            
            if not Path(source).exists():
                self.logger.warning(f"Configuration file {source} does not exist")
                return False
            
            # Load file content
            with open(source, 'r') as f:
                if format == ConfigFormat.JSON:
                    config_data = json.load(f)
                elif format == ConfigFormat.YAML:
                    config_data = yaml.safe_load(f)
                elif format == ConfigFormat.TOML:
                    config_data = toml.load(f)
                elif format == ConfigFormat.INI:
                    config = configparser.ConfigParser()
                    config.read(source)
                    config_data = {section: dict(config[section]) for section in config.sections()}
                else:
                    raise ValueError(f"Unsupported format: {format}")
            
            # Load configuration data
            self._load_config_data(config_data)
            
            self.logger.info(f"Configuration loaded from {source}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error loading configuration from {source}: {e}")
            return False
    
    def save_config(self, destination: str, format: ConfigFormat) -> bool:
        """Save configuration to file"""
        try:
            # Export configuration
            config_str = self.export_config(format)
            
            # Save to file
            with open(destination, 'w') as f:
                f.write(config_str)
            
            self.logger.info(f"Configuration saved to {destination}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving configuration to {destination}: {e}")
            return False
    
    def _load_config_data(self, config_data: Dict[str, Any]):
        """Load configuration data into manager"""
        try:
            for key, value in config_data.items():
                if isinstance(value, dict):
                    # Create section
                    self.set_section(key, value)
                else:
                    # Set value
                    self.set_value(key, value, ConfigSource.FILE)
                    
        except Exception as e:
            self.logger.error(f"Error loading configuration data: {e}")

class DatabaseConfigManager(BaseConfigManager):
    """Database-based configuration manager"""
    
    def __init__(self, name: str, schema: Optional[ConfigSchema] = None):
        super().__init__(name, schema)
        self.connection = None
        self.table_name = "config"
    
    def load_config(self, source: str, format: ConfigFormat) -> bool:
        """Load configuration from database"""
        try:
            # This would implement database loading
            # For now, return False as placeholder
            self.logger.info("Database configuration loading not implemented yet")
            return False
            
        except Exception as e:
            self.logger.error(f"Error loading configuration from database: {e}")
            return False
    
    def save_config(self, destination: str, format: ConfigFormat) -> bool:
        """Save configuration to database"""
        try:
            # This would implement database saving
            # For now, return False as placeholder
            self.logger.info("Database configuration saving not implemented yet")
            return False
            
        except Exception as e:
            self.logger.error(f"Error saving configuration to database: {e}")
            return False

class APIConfigManager(BaseConfigManager):
    """API-based configuration manager"""
    
    def __init__(self, name: str, schema: Optional[ConfigSchema] = None):
        super().__init__(name, schema)
        self.api_url = None
        self.api_key = None
    
    def load_config(self, source: str, format: ConfigFormat) -> bool:
        """Load configuration from API"""
        try:
            # This would implement API loading
            # For now, return False as placeholder
            self.logger.info("API configuration loading not implemented yet")
            return False
            
        except Exception as e:
            self.logger.error(f"Error loading configuration from API: {e}")
            return False
    
    def save_config(self, destination: str, format: ConfigFormat) -> bool:
        """Save configuration to API"""
        try:
            # This would implement API saving
            # For now, return False as placeholder
            self.logger.info("API configuration saving not implemented yet")
            return False
            
        except Exception as e:
            self.logger.error(f"Error saving configuration to API: {e}")
            return False

class EnvironmentConfigManager(BaseConfigManager):
    """Environment variable-based configuration manager"""
    
    def __init__(self, name: str, schema: Optional[ConfigSchema] = None):
        super().__init__(name, schema)
        self.prefix = ""
    
    def load_config(self, source: str, format: ConfigFormat) -> bool:
        """Load configuration from environment variables"""
        try:
            self.prefix = source
            
            # Load environment variables
            for key, value in os.environ.items():
                if key.startswith(self.prefix):
                    config_key = key[len(self.prefix):].lower()
                    self.set_value(config_key, value, ConfigSource.ENVIRONMENT)
            
            self.logger.info(f"Configuration loaded from environment variables with prefix {self.prefix}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error loading configuration from environment: {e}")
            return False
    
    def save_config(self, destination: str, format: ConfigFormat) -> bool:
        """Save configuration to environment variables"""
        try:
            # This would implement environment variable saving
            # For now, return False as placeholder
            self.logger.info("Environment variable configuration saving not implemented yet")
            return False
            
        except Exception as e:
            self.logger.error(f"Error saving configuration to environment: {e}")
            return False

class ConfigFileHandler(FileSystemEventHandler):
    """File system event handler for configuration files"""
    
    def __init__(self, config_manager: BaseConfigManager):
        self.config_manager = config_manager
        self.logger = get_logger("ConfigFileHandler")
    
    def on_modified(self, event):
        """Handle file modification events"""
        try:
            if not event.is_directory:
                self.logger.info(f"Configuration file modified: {event.src_path}")
                # Reload configuration
                self.config_manager.load_config(event.src_path, self.config_manager.file_format)
        except Exception as e:
            self.logger.error(f"Error handling file modification: {e}")

class ConfigManagerFactory:
    """Factory for creating configuration managers"""
    
    @staticmethod
    def create_manager(source_type: ConfigSource, name: str, schema: Optional[ConfigSchema] = None) -> BaseConfigManager:
        """Create configuration manager based on source type"""
        if source_type == ConfigSource.FILE:
            return FileConfigManager(name, schema)
        elif source_type == ConfigSource.DATABASE:
            return DatabaseConfigManager(name, schema)
        elif source_type == ConfigSource.API:
            return APIConfigManager(name, schema)
        elif source_type == ConfigSource.ENVIRONMENT:
            return EnvironmentConfigManager(name, schema)
        else:
            raise ValueError(f"Unsupported source type: {source_type}")

# Export main classes
__all__ = [
    'BaseConfigManager',
    'FileConfigManager',
    'DatabaseConfigManager',
    'APIConfigManager',
    'EnvironmentConfigManager',
    'ConfigManagerFactory',
    'ConfigSchema',
    'ConfigValue',
    'ConfigSection',
    'ConfigFormat',
    'ConfigSource',
    'ConfigSecurity',
    'ConfigError',
    'ConfigValidationError',
    'ConfigSecurityError',
    'ConfigFileError',
    'ConfigFileHandler'
]
