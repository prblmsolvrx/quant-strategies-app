#!/usr/bin/env python3
"""
Main launcher for The Ultimate Algorithmic Trading Encyclopedia
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

def main():
    print("🚀 The Ultimate Algorithmic Trading Encyclopedia")
    print("=" * 50)
    print("Available commands:")
    print("1. Run backtesting: python scripts/run_backtesting.py")
    print("2. Setup exchanges: python scripts/setup_exchanges.py")
    print("3. Run strategies: python scripts/run_strategies.py")
    print("4. View reports: python scripts/view_reports.py")
    print("5. Test system: python scripts/test_system.py")
    print("6. Performance monitoring: python scripts/monitor_performance.py")
    print("=" * 50)
    
    # Check if src directory exists
    src_path = Path(__file__).parent.parent / "src"
    if not src_path.exists():
        print("❌ Error: src directory not found!")
        print("Please run 'python setup.py' first to set up the system.")
        return
    
    # Check if config files exist
    config_path = Path(__file__).parent.parent / "config"
    if not config_path.exists():
        print("❌ Error: config directory not found!")
        print("Please run 'python setup.py' first to set up the system.")
        return
    
    print("✅ System ready!")
    print("\nTo get started:")
    print("1. Copy config/env_template.txt to config/.env and add your API keys")
    print("2. Run: python scripts/run_backtesting.py")
    print("3. Check docs/README.md for detailed usage instructions")

if __name__ == "__main__":
    main()
