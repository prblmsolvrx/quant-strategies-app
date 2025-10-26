#!/usr/bin/env python3
"""
Quick Start Script for The Ultimate Algorithmic Trading Encyclopedia
Get started with backtesting and deployment in minutes!
"""

import sys
import os
from pathlib import Path

def print_banner():
    """Print welcome banner"""
    print("🚀 THE ULTIMATE ALGORITHMIC TRADING ENCYCLOPEDIA")
    print("📈 Quick Start Guide - From Zero to Live Trading")
    print("=" * 60)

def check_requirements():
    """Check system requirements"""
    print("\n🔍 CHECKING SYSTEM REQUIREMENTS")
    print("-" * 40)
    
    # Check Python version
    python_version = sys.version_info
    if python_version >= (3, 8):
        print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
    else:
        print(f"❌ Python {python_version.major}.{python_version.minor}.{python_version.micro} (3.8+ required)")
        return False
    
    # Check if we're in the right directory
    if not Path('src').exists():
        print("❌ src/ directory not found. Please run from project root.")
        return False
    else:
        print("✅ Project structure found")
    
    return True

def setup_environment():
    """Setup the environment"""
    print("\n🛠️ SETTING UP ENVIRONMENT")
    print("-" * 40)
    
    # Create necessary directories
    directories = ['logs', 'data', 'backtesting/results', 'config']
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    # Check if .env file exists
    env_path = Path('config/.env')
    if not env_path.exists():
        print("⚠️ .env file not found. Creating from template...")
        template_path = Path('config/env_template.txt')
        if template_path.exists():
            import shutil
            shutil.copy(template_path, env_path)
            print("✅ Created .env file from template")
            print("📝 Please edit config/.env with your API keys")
        else:
            print("❌ env_template.txt not found")
    else:
        print("✅ .env file found")

def run_quick_test():
    """Run a quick system test"""
    print("\n🧪 RUNNING QUICK SYSTEM TEST")
    print("-" * 40)
    
    try:
        # Test imports
        sys.path.insert(0, str(Path('src')))
        
        # Test basic imports
        test_imports = [
            'numpy',
            'pandas', 
            'matplotlib',
            'yfinance'
        ]
        
        for module in test_imports:
            try:
                __import__(module)
                print(f"✅ {module}")
            except ImportError:
                print(f"❌ {module} - Run: pip install {module}")
        
        # Test our modules
        try:
            from infrastructure.logging_system import get_logger
            print("✅ Logging system")
        except ImportError as e:
            print(f"❌ Logging system: {e}")
        
        try:
            from backtesting.comprehensive_backtesting_framework import ComprehensiveBacktestingFramework
            print("✅ Backtesting framework")
        except ImportError as e:
            print(f"❌ Backtesting framework: {e}")
        
        try:
            from exchange_integration.exchange_manager import ExchangeManager
            print("✅ Exchange integration")
        except ImportError as e:
            print(f"❌ Exchange integration: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ System test failed: {e}")
        return False

def run_demo_backtest():
    """Run a demo backtest"""
    print("\n📊 RUNNING DEMO BACKTEST")
    print("-" * 40)
    
    try:
        sys.path.insert(0, str(Path('src')))
        
        # Simple demo backtest
        import numpy as np
        import pandas as pd
        from datetime import datetime, timedelta
        
        # Generate sample data
        np.random.seed(42)
        dates = pd.date_range('2020-01-01', '2023-12-31', freq='D')
        
        # Simulate AAPL and MSFT prices
        aapl_prices = 100 + np.cumsum(np.random.normal(0.001, 0.02, len(dates)))
        msft_prices = 200 + np.cumsum(np.random.normal(0.001, 0.02, len(dates)))
        
        # Create DataFrame
        data = pd.DataFrame({
            'AAPL': aapl_prices,
            'MSFT': msft_prices
        }, index=dates)
        
        # Simple pairs trading simulation
        spread = data['AAPL'] - data['MSFT'] * 0.5  # Simple hedge ratio
        spread_mean = spread.mean()
        spread_std = spread.std()
        
        # Generate signals
        signals = []
        for i, current_spread in enumerate(spread):
            z_score = (current_spread - spread_mean) / spread_std
            
            if z_score > 2.0:
                signals.append('SELL_AAPL_BUY_MSFT')
            elif z_score < -2.0:
                signals.append('BUY_AAPL_SELL_MSFT')
            else:
                signals.append('HOLD')
        
        # Calculate performance
        initial_capital = 100000
        capital = initial_capital
        
        for i, signal in enumerate(signals[1:], 1):
            if signal == 'BUY_AAPL_SELL_MSFT':
                # Simple position sizing
                position_size = capital * 0.1
                aapl_shares = position_size / data['AAPL'].iloc[i]
                msft_shares = position_size / data['MSFT'].iloc[i]
                
                # Calculate P&L (simplified)
                if i < len(signals) - 1:
                    aapl_pnl = aapl_shares * (data['AAPL'].iloc[i+1] - data['AAPL'].iloc[i])
                    msft_pnl = -msft_shares * (data['MSFT'].iloc[i+1] - data['MSFT'].iloc[i])
                    capital += aapl_pnl + msft_pnl
        
        total_return = (capital - initial_capital) / initial_capital
        
        print(f"✅ Demo backtest completed")
        print(f"📊 Initial Capital: ${initial_capital:,.2f}")
        print(f"📈 Final Capital: ${capital:,.2f}")
        print(f"💰 Total Return: {total_return:.2%}")
        print(f"📅 Period: {dates[0].strftime('%Y-%m-%d')} to {dates[-1].strftime('%Y-%m-%d')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Demo backtest failed: {e}")
        return False

def show_next_steps():
    """Show next steps for the user"""
    print("\n🎯 NEXT STEPS")
    print("-" * 40)
    
    print("1. 📝 Configure API Keys:")
    print("   - Edit config/.env with your exchange API keys")
    print("   - Start with sandbox/testnet keys")
    
    print("\n2. 🧪 Run Comprehensive Backtesting:")
    print("   - python scripts/run_backtesting.py")
    print("   - python scripts/deploy_pipeline.py")
    
    print("\n3. 📊 Test Exchange Connections:")
    print("   - python scripts/setup_exchanges.py")
    print("   - python scripts/test_system.py")
    
    print("\n4. 📚 Explore Documentation:")
    print("   - docs/README.md - Complete guide")
    print("   - docs/guides/DEPLOYMENT_GUIDE.md - Step-by-step deployment")
    print("   - docs/api/README.md - API reference")
    print("   - docs/examples/README.md - Code examples")
    
    print("\n5. 🚀 Start Trading:")
    print("   - Begin with paper trading")
    print("   - Gradually move to live trading")
    print("   - Monitor performance continuously")
    
    print("\n📞 SUPPORT")
    print("-" * 40)
    print("• GitHub Issues: Report bugs and request features")
    print("• Documentation: Check comprehensive docs")
    print("• Community: Join discussions")
    print("• Email: contact@algorithmictradingencyclopedia.com")

def main():
    """Main function"""
    print_banner()
    
    # Check requirements
    if not check_requirements():
        print("\n❌ System requirements not met. Please fix issues and retry.")
        return
    
    # Setup environment
    setup_environment()
    
    # Run quick test
    if not run_quick_test():
        print("\n⚠️ Some components failed. Please install missing dependencies.")
        print("Run: pip install -r requirements.txt")
    
    # Run demo backtest
    run_demo_backtest()
    
    # Show next steps
    show_next_steps()
    
    print("\n🎉 QUICK START COMPLETED!")
    print("=" * 60)
    print("You're now ready to start algorithmic trading!")
    print("Follow the next steps above to get started.")

if __name__ == "__main__":
    main()

