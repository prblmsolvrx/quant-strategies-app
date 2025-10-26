#!/usr/bin/env python3
"""
System test script for The Ultimate Algorithmic Trading Encyclopedia
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

def test_imports():
    """Test all major imports"""
    print("🧪 Testing System Imports...")
    
    tests = [
        ("Core Infrastructure", [
            "infrastructure.mathematical_foundations",
            "infrastructure.data_management", 
            "infrastructure.order_management",
            "infrastructure.logging_system"
        ]),
        ("Backtesting Framework", [
            "backtesting.comprehensive_backtesting_framework",
            "backtesting.metrics.comprehensive_metrics",
            "backtesting.reporting.comprehensive_reports"
        ]),
        ("Exchange Integration", [
            "exchange_integration.exchange_manager",
            "exchange_integration.api_key_manager"
        ]),
        ("Strategy Modules", [
            "strategies.statistical_arbitrage.pairs_trading_cointegration",
            "strategies.momentum.momentum_strategy",
            "strategies.mean_reversion.mean_reversion_strategy"
        ])
    ]
    
    all_passed = True
    
    for category, modules in tests:
        print(f"\n{category}:")
        for module in modules:
            try:
                __import__(module)
                print(f"  ✅ {module}")
            except ImportError as e:
                print(f"  ❌ {module}: {e}")
                all_passed = False
    
    return all_passed

def test_configuration():
    """Test configuration files"""
    print("\n📋 Testing Configuration Files...")
    
    config_path = Path(__file__).parent.parent / "config"
    required_files = [
        "exchange_config.yaml",
        "strategies.yaml", 
        "logging.conf",
        "env_template.txt"
    ]
    
    all_exist = True
    
    for file in required_files:
        file_path = config_path / file
        if file_path.exists():
            print(f"  ✅ {file}")
        else:
            print(f"  ❌ {file}: Not found")
            all_exist = False
    
    return all_exist

def test_directories():
    """Test directory structure"""
    print("\n📁 Testing Directory Structure...")
    
    base_path = Path(__file__).parent.parent
    required_dirs = [
        "src",
        "src/core",
        "src/strategies", 
        "src/backtesting",
        "src/exchange_integration",
        "src/infrastructure",
        "config",
        "docs",
        "scripts",
        "tests",
        "logs"
    ]
    
    all_exist = True
    
    for dir_path in required_dirs:
        full_path = base_path / dir_path
        if full_path.exists():
            print(f"  ✅ {dir_path}")
        else:
            print(f"  ❌ {dir_path}: Not found")
            all_exist = False
    
    return all_exist

def test_mathematical_functions():
    """Test mathematical functions"""
    print("\n🔢 Testing Mathematical Functions...")
    
    try:
        from infrastructure.mathematical_foundations import (
            calculate_hurst_exponent, 
            check_cointegration,
            sharpe_ratio,
            max_drawdown
        )
        
        import numpy as np
        import pandas as pd
        
        # Test data
        np.random.seed(42)
        test_data = pd.Series(np.random.normal(0, 1, 100))
        
        # Test functions
        hurst = calculate_hurst_exponent(test_data)
        print(f"  ✅ Hurst Exponent: {hurst:.4f}")
        
        sharpe = sharpe_ratio(test_data)
        print(f"  ✅ Sharpe Ratio: {sharpe:.4f}")
        
        max_dd = max_drawdown(test_data)
        print(f"  ✅ Max Drawdown: {max_dd:.4f}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Mathematical functions error: {e}")
        return False

def test_logging():
    """Test logging system"""
    print("\n📝 Testing Logging System...")
    
    try:
        from infrastructure.logging_system import get_logger
        
        logger = get_logger("TestLogger")
        logger.info("Test log message")
        
        print("  ✅ Logging system working")
        return True
        
    except Exception as e:
        print(f"  ❌ Logging error: {e}")
        return False

def main():
    print("🔍 The Ultimate Algorithmic Trading Encyclopedia - System Test")
    print("=" * 70)
    
    tests = [
        ("Directory Structure", test_directories),
        ("Configuration Files", test_configuration),
        ("System Imports", test_imports),
        ("Mathematical Functions", test_mathematical_functions),
        ("Logging System", test_logging)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with error: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 TEST SUMMARY")
    print("=" * 70)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready to use.")
        print("\nNext steps:")
        print("1. Copy config/env_template.txt to config/.env")
        print("2. Add your API keys to the .env file")
        print("3. Run: python scripts/run_backtesting.py")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        print("Try running: python setup.py")

if __name__ == "__main__":
    main()
