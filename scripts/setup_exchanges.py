#!/usr/bin/env python3
"""
Exchange setup script for The Ultimate Algorithmic Trading Encyclopedia
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

def main():
    print("🔗 Setting up Exchange Integration")
    print("=" * 50)
    
    try:
        from exchange_integration.exchange_manager import ExchangeManager
        from exchange_integration.api_key_manager import APIKeyManager
        
        # Initialize managers
        exchange_manager = ExchangeManager()
        api_key_manager = APIKeyManager()
        
        # List supported exchanges
        print("📋 Supported Exchanges:")
        exchanges = exchange_manager.list_supported_exchanges()
        
        categories = {
            'Crypto CEX': [],
            'Crypto DEX': [],
            'Traditional Equity': [],
            'Forex': [],
            'Commodities': []
        }
        
        for exchange in exchanges:
            exchange_info = exchange_manager.get_exchange_info(exchange)
            category = exchange_info.get('exchange_type', 'Other')
            
            if 'crypto_cex' in category:
                categories['Crypto CEX'].append(exchange)
            elif 'crypto_dex' in category:
                categories['Crypto DEX'].append(exchange)
            elif 'equity' in category:
                categories['Traditional Equity'].append(exchange)
            elif 'forex' in category:
                categories['Forex'].append(exchange)
            elif 'commodity' in category:
                categories['Commodities'].append(exchange)
        
        for category, exchange_list in categories.items():
            if exchange_list:
                print(f"\n{category}:")
                for exchange in exchange_list:
                    print(f"  - {exchange}")
        
        print(f"\nTotal exchanges supported: {len(exchanges)}")
        
        # Test connections (if API keys are available)
        print("\n🔍 Testing Exchange Connections:")
        test_exchanges = ['binance', 'coinbase', 'kraken']
        
        for exchange in test_exchanges:
            try:
                client = exchange_manager.get_exchange_client(exchange)
                # Note: This will fail without API keys, which is expected
                print(f"  {exchange}: Configuration loaded ✅")
            except Exception as e:
                print(f"  {exchange}: Configuration error ❌")
        
        print("\n📝 Next Steps:")
        print("1. Copy config/env_template.txt to config/.env")
        print("2. Add your API keys to the .env file")
        print("3. Run: python scripts/test_exchanges.py")
        
        # Check if .env file exists
        env_path = Path(__file__).parent.parent / "config" / ".env"
        if env_path.exists():
            print("\n✅ .env file found!")
            print("You can now test your exchange connections.")
        else:
            print("\n⚠️  .env file not found!")
            print("Please create it from the template: config/env_template.txt")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Please ensure all dependencies are installed: pip install -r requirements.txt")
    except Exception as e:
        print(f"❌ Error setting up exchanges: {e}")
        print("Please check your configuration and try again.")

if __name__ == "__main__":
    main()
