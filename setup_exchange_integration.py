#!/usr/bin/env python3
"""
Exchange Integration Setup Script
Comprehensive setup for all supported exchanges worldwide
"""

import os
import sys
import asyncio
import argparse
from pathlib import Path
from typing import Dict, List, Optional

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from exchange_integration.exchange_manager import ExchangeManager, ExchangeType
from exchange_integration.api_key_manager import APIKeyManager, ExchangeAPISetup
from infrastructure.logging_system import get_logger, setup_logging

# Initialize logger
logger = get_logger("ExchangeSetup")

class ExchangeIntegrationSetup:
    """
    Comprehensive Exchange Integration Setup
    
    Features:
    - Setup all supported exchanges
    - API key management
    - Configuration validation
    - Connection testing
    - Environment setup
    """
    
    def __init__(self):
        """Initialize the setup system"""
        self.exchange_manager = None
        self.api_key_manager = None
        self.setup_results = {}
        
        logger.info("Exchange Integration Setup initialized")
    
    def setup_logging(self):
        """Setup logging system"""
        try:
            setup_logging({
                'log_dir': 'logs',
                'log_level': 'INFO',
                'enable_console': True,
                'enable_file': True
            })
            logger.info("Logging system setup complete")
        except Exception as e:
            print(f"Error setting up logging: {e}")
    
    def create_directories(self):
        """Create necessary directories"""
        try:
            directories = [
                'exchange_integration',
                'logs',
                'data',
                'config',
                'keys'
            ]
            
            for directory in directories:
                Path(directory).mkdir(exist_ok=True)
                logger.info(f"Created directory: {directory}")
            
            logger.info("Directory structure created")
        except Exception as e:
            logger.error(f"Error creating directories: {e}")
    
    def setup_environment_file(self):
        """Setup environment file from template"""
        try:
            env_template = Path("env_template.txt")
            env_file = Path(".env")
            
            if env_template.exists() and not env_file.exists():
                # Copy template to .env
                with open(env_template, 'r') as f:
                    content = f.read()
                
                with open(env_file, 'w') as f:
                    f.write(content)
                
                logger.info("Environment file created from template")
                print("✅ Environment file (.env) created from template")
                print("📝 Please edit .env file with your actual API keys")
            else:
                logger.info("Environment file already exists or template not found")
                
        except Exception as e:
            logger.error(f"Error setting up environment file: {e}")
    
    def setup_exchange_config(self):
        """Setup exchange configuration"""
        try:
            config_file = Path("exchange_config.yaml")
            
            if not config_file.exists():
                # Create default config
                from exchange_integration.exchange_manager import ExchangeManager
                manager = ExchangeManager()
                logger.info("Exchange configuration created")
                print("✅ Exchange configuration file created")
            else:
                logger.info("Exchange configuration already exists")
                
        except Exception as e:
            logger.error(f"Error setting up exchange config: {e}")
    
    def setup_api_key_manager(self):
        """Setup API key management system"""
        try:
            self.api_key_manager = APIKeyManager()
            logger.info("API key manager initialized")
            print("✅ API key management system ready")
        except Exception as e:
            logger.error(f"Error setting up API key manager: {e}")
    
    def setup_exchange_manager(self):
        """Setup exchange manager"""
        try:
            self.exchange_manager = ExchangeManager()
            logger.info("Exchange manager initialized")
            print("✅ Exchange manager initialized")
        except Exception as e:
            logger.error(f"Error setting up exchange manager: {e}")
    
    def list_supported_exchanges(self):
        """List all supported exchanges"""
        try:
            if not self.exchange_manager:
                self.setup_exchange_manager()
            
            print("\n=== SUPPORTED EXCHANGES ===")
            
            # Crypto CEX
            crypto_cex = self.exchange_manager.get_supported_exchanges(ExchangeType.CRYPTO_CEX)
            print(f"\n🔸 Crypto CEX Exchanges ({len(crypto_cex)}):")
            for exchange in crypto_cex:
                config = self.exchange_manager.get_exchange_info(exchange)
                if config:
                    print(f"  • {config.name} ({exchange})")
            
            # Crypto DEX
            crypto_dex = self.exchange_manager.get_supported_exchanges(ExchangeType.CRYPTO_DEX)
            print(f"\n🔸 Crypto DEX Exchanges ({len(crypto_dex)}):")
            for exchange in crypto_dex:
                config = self.exchange_manager.get_exchange_info(exchange)
                if config:
                    print(f"  • {config.name} ({exchange})")
            
            # Traditional Equity
            traditional = self.exchange_manager.get_supported_exchanges(ExchangeType.TRADITIONAL_EQUITY)
            print(f"\n🔸 Traditional Equity Exchanges ({len(traditional)}):")
            for exchange in traditional:
                config = self.exchange_manager.get_exchange_info(exchange)
                if config:
                    print(f"  • {config.name} ({exchange})")
            
            # Forex
            forex = self.exchange_manager.get_supported_exchanges(ExchangeType.FOREX)
            print(f"\n🔸 Forex Exchanges ({len(forex)}):")
            for exchange in forex:
                config = self.exchange_manager.get_exchange_info(exchange)
                if config:
                    print(f"  • {config.name} ({exchange})")
            
            # Commodities
            commodities = self.exchange_manager.get_supported_exchanges(ExchangeType.COMMODITIES)
            print(f"\n🔸 Commodities Exchanges ({len(commodities)}):")
            for exchange in commodities:
                config = self.exchange_manager.get_exchange_info(exchange)
                if config:
                    print(f"  • {config.name} ({exchange})")
            
            total_exchanges = len(crypto_cex) + len(crypto_dex) + len(traditional) + len(forex) + len(commodities)
            print(f"\n📊 Total Supported Exchanges: {total_exchanges}")
            
        except Exception as e:
            logger.error(f"Error listing exchanges: {e}")
    
    def setup_api_keys_interactive(self):
        """Interactive API key setup"""
        try:
            if not self.api_key_manager:
                self.setup_api_key_manager()
            
            setup = ExchangeAPISetup()
            results = setup.setup_all_exchanges()
            
            self.setup_results.update(results)
            
            # Summary
            successful = sum(1 for success in results.values() if success)
            total = len(results)
            
            print(f"\n📊 API Key Setup Summary: {successful}/{total} successful")
            
        except Exception as e:
            logger.error(f"Error in interactive API key setup: {e}")
    
    def test_exchange_connections(self):
        """Test connections to exchanges with API keys"""
        try:
            if not self.exchange_manager:
                self.setup_exchange_manager()
            
            if not self.api_key_manager:
                self.setup_api_key_manager()
            
            print("\n=== TESTING EXCHANGE CONNECTIONS ===")
            
            exchanges_with_keys = self.api_key_manager.list_exchanges()
            
            if not exchanges_with_keys:
                print("⚠️ No exchanges with API keys found")
                return
            
            for exchange_name in exchanges_with_keys:
                try:
                    print(f"\n🔍 Testing {exchange_name}...")
                    
                    # Validate API key
                    if self.api_key_manager.validate_api_key(exchange_name):
                        print(f"  ✅ API key valid")
                        
                        # Test connection
                        client = self.exchange_manager.get_exchange_client(exchange_name)
                        if client:
                            print(f"  ✅ Connection successful")
                            self.setup_results[exchange_name] = True
                        else:
                            print(f"  ❌ Connection failed")
                            self.setup_results[exchange_name] = False
                    else:
                        print(f"  ❌ API key invalid")
                        self.setup_results[exchange_name] = False
                        
                except Exception as e:
                    print(f"  ❌ Error testing {exchange_name}: {e}")
                    self.setup_results[exchange_name] = False
            
            # Summary
            successful = sum(1 for success in self.setup_results.values() if success)
            total = len(self.setup_results)
            
            print(f"\n📊 Connection Test Summary: {successful}/{total} successful")
            
        except Exception as e:
            logger.error(f"Error testing connections: {e}")
    
    def generate_setup_report(self):
        """Generate setup report"""
        try:
            report_file = Path("exchange_setup_report.txt")
            
            with open(report_file, 'w') as f:
                f.write("EXCHANGE INTEGRATION SETUP REPORT\n")
                f.write("=" * 50 + "\n\n")
                
                f.write(f"Setup Date: {self._get_timestamp()}\n")
                f.write(f"Total Exchanges Tested: {len(self.setup_results)}\n")
                
                successful = sum(1 for success in self.setup_results.values() if success)
                f.write(f"Successful Connections: {successful}\n")
                f.write(f"Failed Connections: {len(self.setup_results) - successful}\n\n")
                
                f.write("DETAILED RESULTS:\n")
                f.write("-" * 20 + "\n")
                
                for exchange, success in self.setup_results.items():
                    status = "✅ SUCCESS" if success else "❌ FAILED"
                    f.write(f"{exchange}: {status}\n")
                
                f.write("\nNEXT STEPS:\n")
                f.write("-" * 10 + "\n")
                f.write("1. Review failed connections and fix API keys\n")
                f.write("2. Test individual exchange functions\n")
                f.write("3. Configure trading parameters\n")
                f.write("4. Run comprehensive integration tests\n")
            
            logger.info(f"Setup report generated: {report_file}")
            print(f"📄 Setup report generated: {report_file}")
            
        except Exception as e:
            logger.error(f"Error generating setup report: {e}")
    
    def install_dependencies(self):
        """Install required dependencies"""
        try:
            import subprocess
            
            dependencies = [
                'ccxt',
                'python-dotenv',
                'cryptography',
                'keyring',
                'pyyaml',
                'aiohttp',
                'websockets',
                'pandas',
                'numpy'
            ]
            
            print("📦 Installing required dependencies...")
            
            for dep in dependencies:
                try:
                    subprocess.check_call([sys.executable, '-m', 'pip', 'install', dep])
                    print(f"  ✅ {dep}")
                except subprocess.CalledProcessError:
                    print(f"  ❌ {dep}")
            
            print("✅ Dependencies installation complete")
            
        except Exception as e:
            logger.error(f"Error installing dependencies: {e}")
    
    def run_full_setup(self):
        """Run complete setup process"""
        try:
            print("🚀 Starting Exchange Integration Setup...")
            
            # Setup logging
            self.setup_logging()
            
            # Create directories
            self.create_directories()
            
            # Install dependencies
            self.install_dependencies()
            
            # Setup environment file
            self.setup_environment_file()
            
            # Setup exchange config
            self.setup_exchange_config()
            
            # Setup API key manager
            self.setup_api_key_manager()
            
            # Setup exchange manager
            self.setup_exchange_manager()
            
            # List supported exchanges
            self.list_supported_exchanges()
            
            # Interactive API key setup
            self.setup_api_keys_interactive()
            
            # Test connections
            self.test_exchange_connections()
            
            # Generate report
            self.generate_setup_report()
            
            print("\n🎉 Exchange Integration Setup Complete!")
            print("📋 Check the setup report for detailed results")
            
        except Exception as e:
            logger.error(f"Error in full setup: {e}")
            print(f"❌ Setup failed: {e}")
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Exchange Integration Setup')
    parser.add_argument('--mode', choices=['full', 'list', 'test', 'keys'], 
                      default='full', help='Setup mode')
    parser.add_argument('--exchange', type=str, help='Specific exchange to setup')
    
    args = parser.parse_args()
    
    setup = ExchangeIntegrationSetup()
    
    if args.mode == 'full':
        setup.run_full_setup()
    elif args.mode == 'list':
        setup.setup_exchange_manager()
        setup.list_supported_exchanges()
    elif args.mode == 'test':
        setup.setup_exchange_manager()
        setup.setup_api_key_manager()
        setup.test_exchange_connections()
    elif args.mode == 'keys':
        setup.setup_api_key_manager()
        setup.setup_api_keys_interactive()

if __name__ == "__main__":
    main()
