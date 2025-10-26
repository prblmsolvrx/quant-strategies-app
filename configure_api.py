#!/usr/bin/env python3
"""
Quick API Key Configuration Script
"""

import os

def update_env_file():
    """Update .env file with your API keys"""
    print("🔧 Binance Testnet API Configuration")
    print("=" * 50)
    
    print("\n📋 Please provide your Binance Testnet API credentials:")
    print("(Get them from: https://testnet.binance.vision/)")
    
    # Get API keys from user
    api_key = input("\n🔑 Enter your Binance Testnet API Key: ").strip()
    secret_key = input("🔐 Enter your Binance Testnet Secret Key: ").strip()
    
    if not api_key or not secret_key:
        print("❌ API keys cannot be empty!")
        return False
    
    # Read current .env file
    try:
        with open('.env', 'r') as f:
            content = f.read()
    except FileNotFoundError:
        print("❌ .env file not found!")
        return False
    
    # Replace placeholder values
    content = content.replace('your_binance_testnet_api_key_here', api_key)
    content = content.replace('your_binance_testnet_secret_key_here', secret_key)
    
    # Write updated .env file
    with open('.env', 'w') as f:
        f.write(content)
    
    print("\n✅ API keys configured successfully!")
    return True

if __name__ == "__main__":
    if update_env_file():
        print("\n🚀 Ready to run live trading!")
        print("Run: python scripts/live_trading_bot.py")
    else:
        print("\n❌ Configuration failed!")
