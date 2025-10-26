#!/usr/bin/env python3
"""
Quick Setup Script for Binance Testnet API Keys
Helps you configure your .env file with Binance testnet credentials
"""

import os
import sys

def setup_binance_testnet():
    """Setup Binance testnet API keys"""
    print("🚀 Binance Testnet Setup")
    print("=" * 50)
    
    # Check if .env exists
    if not os.path.exists('.env'):
        print("📝 Creating .env file from template...")
        os.system('cp config/env_template.txt .env')
    
    print("\n🔑 Please enter your Binance Testnet API credentials:")
    print("(You can get these from: https://testnet.binance.vision/)")
    
    api_key = input("\n📋 Enter your Binance Testnet API Key: ").strip()
    secret_key = input("🔐 Enter your Binance Testnet Secret Key: ").strip()
    
    if not api_key or not secret_key:
        print("❌ API keys cannot be empty!")
        return False
    
    # Read current .env file
    with open('.env', 'r') as f:
        content = f.read()
    
    # Replace the placeholder values
    content = content.replace('your_binance_testnet_api_key_here', api_key)
    content = content.replace('your_binance_testnet_secret_key_here', secret_key)
    
    # Write updated .env file
    with open('.env', 'w') as f:
        f.write(content)
    
    print("\n✅ API keys configured successfully!")
    print("📁 Your .env file has been updated")
    
    # Test the configuration
    print("\n🧪 Testing configuration...")
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        test_api_key = os.getenv('BINANCE_TESTNET_API_KEY')
        test_secret_key = os.getenv('BINANCE_TESTNET_SECRET_KEY')
        
        if test_api_key == api_key and test_secret_key == secret_key:
            print("✅ Configuration test passed!")
            return True
        else:
            print("❌ Configuration test failed!")
            return False
            
    except ImportError:
        print("⚠️  python-dotenv not installed. Installing...")
        os.system('pip install python-dotenv')
        print("✅ Please run this script again")
        return False

def main():
    """Main setup function"""
    print("🎯 The Ultimate Algorithmic Trading Encyclopedia")
    print("🔧 Binance Testnet Setup")
    print("=" * 60)
    
    if setup_binance_testnet():
        print("\n🎉 Setup Complete!")
        print("\n📋 Next Steps:")
        print("1. Run: python scripts/live_trading_bot.py")
        print("2. The bot will connect to Binance testnet")
        print("3. It will run momentum and mean reversion strategies")
        print("4. All trades will be on TESTNET (no real money)")
        
        print("\n⚠️  Important Notes:")
        print("- This uses Binance TESTNET (fake money)")
        print("- Your real funds are safe")
        print("- You can test strategies risk-free")
        print("- Check logs/live_trading.log for detailed logs")
        
        print("\n🚀 Ready to start trading!")
    else:
        print("\n❌ Setup failed. Please check your API keys and try again.")

if __name__ == "__main__":
    main()
