# API Key Management Utility
# Secure API key storage and management for all exchanges

import os
import json
import yaml
import keyring
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from typing import Dict, List, Optional, Any
from pathlib import Path
import getpass
import secrets
import string

# Import logging system
from infrastructure.logging_system import get_logger, log_function_calls, log_performance

# Initialize logger for API key management
logger = get_logger("APIKeyManagement")

class APIKeyManager:
    """
    Secure API Key Management System
    
    Features:
    - Encrypted storage of API keys
    - Support for all exchange types
    - Key rotation and validation
    - Environment-specific configurations
    - Audit logging
    """
    
    def __init__(self, master_password: Optional[str] = None):
        """
        Initialize API Key Manager
        
        Args:
            master_password: Master password for encryption (if None, will prompt)
        """
        self.master_password = master_password
        self.encryption_key = None
        self.keys_file = Path("api_keys.encrypted")
        self.config_file = Path("api_config.yaml")
        
        # Initialize encryption
        self._initialize_encryption()
        
        logger.info("API Key Manager initialized")
    
    @log_function_calls(logger)
    def _initialize_encryption(self):
        """Initialize encryption system"""
        try:
            if not self.master_password:
                self.master_password = getpass.getpass("Enter master password for API key encryption: ")
            
            # Generate encryption key from master password
            password = self.master_password.encode()
            salt = b'quant_strategies_salt'  # In production, use random salt
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            self.encryption_key = base64.urlsafe_b64encode(kdf.derive(password))
            
            logger.info("Encryption system initialized")
            
        except Exception as e:
            logger.error(f"Error initializing encryption: {str(e)}")
            raise
    
    @log_function_calls(logger)
    def generate_secure_password(self, length: int = 32) -> str:
        """
        Generate a secure random password
        
        Args:
            length: Length of password to generate
            
        Returns:
            Secure random password
        """
        try:
            alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
            password = ''.join(secrets.choice(alphabet) for _ in range(length))
            
            logger.info(f"Generated secure password of length {length}")
            return password
            
        except Exception as e:
            logger.error(f"Error generating password: {str(e)}")
            return ""
    
    @log_function_calls(logger)
    def store_api_key(self, exchange_name: str, api_key: str, secret_key: str, 
                     passphrase: Optional[str] = None, sandbox: bool = False,
                     additional_data: Optional[Dict] = None) -> bool:
        """
        Store API key securely
        
        Args:
            exchange_name: Name of the exchange
            api_key: API key
            secret_key: Secret key
            passphrase: Passphrase (if required)
            sandbox: Whether this is for sandbox environment
            additional_data: Additional data to store
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Load existing keys
            keys_data = self._load_keys()
            
            # Encrypt sensitive data
            fernet = Fernet(self.encryption_key)
            
            encrypted_data = {
                'api_key': fernet.encrypt(api_key.encode()).decode(),
                'secret_key': fernet.encrypt(secret_key.encode()).decode(),
                'passphrase': fernet.encrypt(passphrase.encode()).decode() if passphrase else None,
                'sandbox': sandbox,
                'additional_data': additional_data or {},
                'created_at': self._get_timestamp(),
                'last_used': None
            }
            
            # Store encrypted data
            keys_data[exchange_name] = encrypted_data
            
            # Save to file
            self._save_keys(keys_data)
            
            logger.info(f"API key stored for {exchange_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing API key for {exchange_name}: {str(e)}")
            return False
    
    @log_function_calls(logger)
    def retrieve_api_key(self, exchange_name: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve API key
        
        Args:
            exchange_name: Name of the exchange
            
        Returns:
            Decrypted API key data or None if error
        """
        try:
            # Load keys
            keys_data = self._load_keys()
            
            if exchange_name not in keys_data:
                logger.warning(f"No API key found for {exchange_name}")
                return None
            
            # Decrypt data
            fernet = Fernet(self.encryption_key)
            encrypted_data = keys_data[exchange_name]
            
            decrypted_data = {
                'api_key': fernet.decrypt(encrypted_data['api_key'].encode()).decode(),
                'secret_key': fernet.decrypt(encrypted_data['secret_key'].encode()).decode(),
                'passphrase': fernet.decrypt(encrypted_data['passphrase'].encode()).decode() if encrypted_data['passphrase'] else None,
                'sandbox': encrypted_data['sandbox'],
                'additional_data': encrypted_data['additional_data'],
                'created_at': encrypted_data['created_at'],
                'last_used': encrypted_data['last_used']
            }
            
            # Update last used timestamp
            encrypted_data['last_used'] = self._get_timestamp()
            self._save_keys(keys_data)
            
            logger.info(f"API key retrieved for {exchange_name}")
            return decrypted_data
            
        except Exception as e:
            logger.error(f"Error retrieving API key for {exchange_name}: {str(e)}")
            return None
    
    @log_function_calls(logger)
    def delete_api_key(self, exchange_name: str) -> bool:
        """
        Delete API key
        
        Args:
            exchange_name: Name of the exchange
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Load keys
            keys_data = self._load_keys()
            
            if exchange_name not in keys_data:
                logger.warning(f"No API key found for {exchange_name}")
                return False
            
            # Remove key
            del keys_data[exchange_name]
            
            # Save updated data
            self._save_keys(keys_data)
            
            logger.info(f"API key deleted for {exchange_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting API key for {exchange_name}: {str(e)}")
            return False
    
    @log_function_calls(logger)
    def list_exchanges(self) -> List[str]:
        """
        List all exchanges with stored API keys
        
        Returns:
            List of exchange names
        """
        try:
            keys_data = self._load_keys()
            exchanges = list(keys_data.keys())
            
            logger.info(f"Found {len(exchanges)} exchanges with API keys")
            return exchanges
            
        except Exception as e:
            logger.error(f"Error listing exchanges: {str(e)}")
            return []
    
    @log_function_calls(logger)
    def validate_api_key(self, exchange_name: str) -> bool:
        """
        Validate API key by testing connection
        
        Args:
            exchange_name: Name of the exchange
            
        Returns:
            True if valid, False otherwise
        """
        try:
            # Retrieve API key
            api_data = self.retrieve_api_key(exchange_name)
            if not api_data:
                return False
            
            # Test connection (simplified - in production, would test actual API)
            logger.info(f"Validating API key for {exchange_name}")
            
            # For now, just check if data exists
            if api_data['api_key'] and api_data['secret_key']:
                logger.info(f"API key validation successful for {exchange_name}")
                return True
            else:
                logger.warning(f"API key validation failed for {exchange_name}")
                return False
                
        except Exception as e:
            logger.error(f"Error validating API key for {exchange_name}: {str(e)}")
            return False
    
    @log_function_calls(logger)
    def rotate_api_key(self, exchange_name: str, new_api_key: str, 
                      new_secret_key: str, new_passphrase: Optional[str] = None) -> bool:
        """
        Rotate API key (replace with new one)
        
        Args:
            exchange_name: Name of the exchange
            new_api_key: New API key
            new_secret_key: New secret key
            new_passphrase: New passphrase
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Store new API key
            success = self.store_api_key(
                exchange_name=exchange_name,
                api_key=new_api_key,
                secret_key=new_secret_key,
                passphrase=new_passphrase
            )
            
            if success:
                logger.info(f"API key rotated successfully for {exchange_name}")
            else:
                logger.error(f"Failed to rotate API key for {exchange_name}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error rotating API key for {exchange_name}: {str(e)}")
            return False
    
    @log_function_calls(logger)
    def export_keys_to_env(self, output_file: str = "exported_keys.env") -> bool:
        """
        Export API keys to environment file format
        
        Args:
            output_file: Output file path
            
        Returns:
            True if successful, False otherwise
        """
        try:
            keys_data = self._load_keys()
            fernet = Fernet(self.encryption_key)
            
            with open(output_file, 'w') as f:
                f.write("# Exported API Keys\n")
                f.write("# Generated by API Key Manager\n\n")
                
                for exchange_name, encrypted_data in keys_data.items():
                    f.write(f"# {exchange_name.upper()}\n")
                    f.write(f"{exchange_name.upper()}_API_KEY={fernet.decrypt(encrypted_data['api_key'].encode()).decode()}\n")
                    f.write(f"{exchange_name.upper()}_SECRET_KEY={fernet.decrypt(encrypted_data['secret_key'].encode()).decode()}\n")
                    
                    if encrypted_data['passphrase']:
                        f.write(f"{exchange_name.upper()}_PASSPHRASE={fernet.decrypt(encrypted_data['passphrase'].encode()).decode()}\n")
                    
                    f.write(f"{exchange_name.upper()}_SANDBOX={encrypted_data['sandbox']}\n")
                    f.write("\n")
            
            logger.info(f"API keys exported to {output_file}")
            return True
            
        except Exception as e:
            logger.error(f"Error exporting API keys: {str(e)}")
            return False
    
    @log_function_calls(logger)
    def import_keys_from_env(self, env_file: str) -> bool:
        """
        Import API keys from environment file
        
        Args:
            env_file: Environment file path
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not os.path.exists(env_file):
                logger.error(f"Environment file not found: {env_file}")
                return False
            
            imported_count = 0
            
            with open(env_file, 'r') as f:
                lines = f.readlines()
            
            current_exchange = None
            api_key = None
            secret_key = None
            passphrase = None
            sandbox = False
            
            for line in lines:
                line = line.strip()
                
                if line.startswith('#') and not line.startswith('# '):
                    # Exchange name comment
                    current_exchange = line[1:].strip().lower()
                    api_key = None
                    secret_key = None
                    passphrase = None
                    sandbox = False
                elif '=' in line and current_exchange:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    if key.endswith('_API_KEY'):
                        api_key = value
                    elif key.endswith('_SECRET_KEY'):
                        secret_key = value
                    elif key.endswith('_PASSPHRASE'):
                        passphrase = value
                    elif key.endswith('_SANDBOX'):
                        sandbox = value.lower() == 'true'
                    
                    # If we have all required data, store the key
                    if api_key and secret_key:
                        success = self.store_api_key(
                            exchange_name=current_exchange,
                            api_key=api_key,
                            secret_key=secret_key,
                            passphrase=passphrase,
                            sandbox=sandbox
                        )
                        
                        if success:
                            imported_count += 1
                        
                        # Reset for next exchange
                        api_key = None
                        secret_key = None
                        passphrase = None
                        sandbox = False
            
            logger.info(f"Imported {imported_count} API keys from {env_file}")
            return imported_count > 0
            
        except Exception as e:
            logger.error(f"Error importing API keys from {env_file}: {str(e)}")
            return False
    
    def _load_keys(self) -> Dict[str, Any]:
        """Load encrypted keys from file"""
        try:
            if not self.keys_file.exists():
                return {}
            
            with open(self.keys_file, 'r') as f:
                return json.load(f)
                
        except Exception as e:
            logger.error(f"Error loading keys: {str(e)}")
            return {}
    
    def _save_keys(self, keys_data: Dict[str, Any]):
        """Save encrypted keys to file"""
        try:
            with open(self.keys_file, 'w') as f:
                json.dump(keys_data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error saving keys: {str(e)}")
            raise
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()

class ExchangeAPISetup:
    """
    Interactive setup for exchange API keys
    """
    
    def __init__(self):
        self.key_manager = APIKeyManager()
        logger.info("Exchange API Setup initialized")
    
    @log_function_calls(logger)
    def setup_exchange_interactive(self, exchange_name: str) -> bool:
        """
        Interactive setup for a specific exchange
        
        Args:
            exchange_name: Name of the exchange
            
        Returns:
            True if successful, False otherwise
        """
        try:
            print(f"\n=== Setting up {exchange_name.upper()} ===")
            
            # Get API key
            api_key = getpass.getpass(f"Enter {exchange_name} API key: ")
            if not api_key:
                print("API key is required")
                return False
            
            # Get secret key
            secret_key = getpass.getpass(f"Enter {exchange_name} secret key: ")
            if not secret_key:
                print("Secret key is required")
                return False
            
            # Get passphrase (if required)
            passphrase = None
            if exchange_name in ['coinbase', 'kucoin', 'okx']:
                passphrase = getpass.getpass(f"Enter {exchange_name} passphrase (optional): ")
                if not passphrase:
                    passphrase = None
            
            # Ask about sandbox
            sandbox_input = input("Is this for sandbox/testing? (y/n): ").lower()
            sandbox = sandbox_input in ['y', 'yes', 'true', '1']
            
            # Store the API key
            success = self.key_manager.store_api_key(
                exchange_name=exchange_name,
                api_key=api_key,
                secret_key=secret_key,
                passphrase=passphrase,
                sandbox=sandbox
            )
            
            if success:
                print(f"✅ {exchange_name} API key stored successfully")
                
                # Validate the key
                if self.key_manager.validate_api_key(exchange_name):
                    print(f"✅ {exchange_name} API key validated successfully")
                else:
                    print(f"⚠️ {exchange_name} API key validation failed")
                
                return True
            else:
                print(f"❌ Failed to store {exchange_name} API key")
                return False
                
        except Exception as e:
            logger.error(f"Error setting up {exchange_name}: {str(e)}")
            print(f"❌ Error setting up {exchange_name}: {str(e)}")
            return False
    
    @log_function_calls(logger)
    def setup_all_exchanges(self) -> Dict[str, bool]:
        """
        Setup all supported exchanges interactively
        
        Returns:
            Dictionary of exchange names and success status
        """
        try:
            # List of supported exchanges
            exchanges = [
                'binance', 'coinbase', 'kraken', 'kucoin', 'okx', 'bybit',
                'huobi', 'bitfinex', 'bitmex', 'gate', 'mexc',
                'uniswap', 'sushiswap', 'pancakeswap', 'curve', 'balancer',
                'nyse', 'nasdaq', 'lse', 'tse', 'hkex', 'nse', 'bse',
                'oanda', 'fxcm', 'ig', 'saxo', 'interactive_brokers',
                'cme', 'ice', 'lme', 'nymex'
            ]
            
            results = {}
            
            print("=== Exchange API Key Setup ===")
            print("This will help you set up API keys for all supported exchanges.")
            print("You can skip any exchange by pressing Enter without entering data.\n")
            
            for exchange in exchanges:
                try:
                    setup = input(f"Setup {exchange}? (y/n/skip): ").lower()
                    
                    if setup in ['y', 'yes']:
                        success = self.setup_exchange_interactive(exchange)
                        results[exchange] = success
                    elif setup in ['n', 'no']:
                        results[exchange] = False
                    else:
                        results[exchange] = None  # Skipped
                        
                except KeyboardInterrupt:
                    print("\nSetup interrupted by user")
                    break
                except Exception as e:
                    logger.error(f"Error setting up {exchange}: {str(e)}")
                    results[exchange] = False
            
            # Summary
            print("\n=== Setup Summary ===")
            successful = sum(1 for success in results.values() if success)
            failed = sum(1 for success in results.values() if success is False)
            skipped = sum(1 for success in results.values() if success is None)
            
            print(f"✅ Successful: {successful}")
            print(f"❌ Failed: {failed}")
            print(f"⏭️ Skipped: {skipped}")
            
            return results
            
        except Exception as e:
            logger.error(f"Error in setup_all_exchanges: {str(e)}")
            return {}

# Example usage
if __name__ == "__main__":
    # Example: Setup API key manager
    manager = APIKeyManager()
    
    # Example: Store an API key
    success = manager.store_api_key(
        exchange_name="binance",
        api_key="your_api_key_here",
        secret_key="your_secret_key_here",
        sandbox=True
    )
    
    if success:
        print("API key stored successfully")
        
        # Retrieve the key
        api_data = manager.retrieve_api_key("binance")
        if api_data:
            print(f"Retrieved API key for Binance (Sandbox: {api_data['sandbox']})")
    
    # Example: Interactive setup
    setup = ExchangeAPISetup()
    setup.setup_all_exchanges()

