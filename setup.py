#!/usr/bin/env python3
"""
Setup script for The Ultimate Algorithmic Trading Encyclopedia

This script sets up the complete trading system including:
- Installing dependencies
- Setting up configuration files
- Initializing exchange integrations
- Running tests
- Setting up logging
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_command(command, description=""):
    """Run a shell command and handle errors"""
    logger.info(f"Running: {description or command}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        logger.info(f"Success: {description or command}")
        return result
    except subprocess.CalledProcessError as e:
        logger.error(f"Error running '{command}': {e.stderr}")
        return None

def check_python_version():
    """Check if Python version is compatible"""
    logger.info("Checking Python version...")
    if sys.version_info < (3, 8):
        logger.error("Python 3.8 or higher is required")
        sys.exit(1)
    logger.info(f"Python {sys.version} is compatible")

def install_dependencies():
    """Install required dependencies"""
    logger.info("Installing dependencies...")
    
    # Install base requirements
    if not run_command("pip install -r requirements.txt", "Installing base requirements"):
        logger.error("Failed to install base requirements")
        return False
    
    # Install development dependencies if requested
    if "--dev" in sys.argv:
        if not run_command("pip install -e .[dev]", "Installing development dependencies"):
            logger.error("Failed to install development dependencies")
            return False
    
    logger.info("Dependencies installed successfully")
    return True

def setup_directories():
    """Create necessary directories"""
    logger.info("Setting up directories...")
    
    directories = [
        "logs",
        "data",
        "config",
        "output",
        "backtesting/results",
        "exchange_integration/keys",
        "tests/fixtures"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        logger.info(f"Created directory: {directory}")

def setup_configuration():
    """Setup configuration files"""
    logger.info("Setting up configuration files...")
    
    # Copy exchange config if it doesn't exist
    if not Path("config/exchange_config.yaml").exists():
        if Path("exchange_config.yaml").exists():
            shutil.copy("exchange_config.yaml", "config/exchange_config.yaml")
            logger.info("Copied exchange configuration")
    
    # Create .env template if it doesn't exist
    env_template = Path("config/.env.template")
    if not env_template.exists():
        env_content = """# The Ultimate Algorithmic Trading Encyclopedia - Environment Variables
# Copy this file to .env and fill in your API keys

# =============================================================================
# CRYPTO CEX EXCHANGES
# =============================================================================

# Binance
BINANCE_API_KEY=your_binance_api_key_here
BINANCE_SECRET_KEY=your_binance_secret_key_here
BINANCE_SANDBOX=false

# Coinbase Pro
COINBASE_API_KEY=your_coinbase_api_key_here
COINBASE_SECRET_KEY=your_coinbase_secret_key_here
COINBASE_PASSPHRASE=your_coinbase_passphrase_here
COINBASE_SANDBOX=false

# Kraken
KRAKEN_API_KEY=your_kraken_api_key_here
KRAKEN_SECRET_KEY=your_kraken_secret_key_here
KRAKEN_SANDBOX=false

# =============================================================================
# SOLANA ECOSYSTEM CEX EXCHANGES
# =============================================================================

# Backpack Exchange
BACKPACK_API_KEY=your_backpack_api_key_here
BACKPACK_SECRET_KEY=your_backpack_secret_key_here
BACKPACK_SANDBOX=false

# =============================================================================
# TRADITIONAL EQUITY EXCHANGES
# =============================================================================

# Interactive Brokers
IB_API_KEY=your_ib_api_key_here
IB_SECRET_KEY=your_ib_secret_key_here
IB_SANDBOX=false

# =============================================================================
# GENERAL SETTINGS
# =============================================================================

# Risk Management
MAX_POSITION_SIZE=0.1
MAX_LEVERAGE=2.0
RISK_FREE_RATE=0.02

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/trading_system.log

# Database
DATABASE_URL=sqlite:///data/trading.db
"""
        env_template.write_text(env_content)
        logger.info("Created .env template")

def setup_logging():
    """Setup logging configuration"""
    logger.info("Setting up logging...")
    
    # Create logs directory
    Path("logs").mkdir(exist_ok=True)
    
    # Setup logging configuration
    logging_config = """# Logging configuration for The Ultimate Algorithmic Trading Encyclopedia

[loggers]
keys=root,TradingSystem,ExchangeIntegration,Backtesting,Strategies

[handlers]
keys=consoleHandler,fileHandler,errorHandler

[formatters]
keys=simpleFormatter,detailedFormatter

[logger_root]
level=INFO
handlers=consoleHandler,fileHandler

[logger_TradingSystem]
level=INFO
handlers=consoleHandler,fileHandler
qualname=TradingSystem
propagate=0

[logger_ExchangeIntegration]
level=INFO
handlers=consoleHandler,fileHandler
qualname=ExchangeIntegration
propagate=0

[logger_Backtesting]
level=INFO
handlers=consoleHandler,fileHandler
qualname=Backtesting
propagate=0

[logger_Strategies]
level=INFO
handlers=consoleHandler,fileHandler
qualname=Strategies
propagate=0

[handler_consoleHandler]
class=StreamHandler
level=INFO
formatter=simpleFormatter
args=(sys.stdout,)

[handler_fileHandler]
class=FileHandler
level=INFO
formatter=detailedFormatter
args=('logs/trading_system.log',)

[handler_errorHandler]
class=FileHandler
level=ERROR
formatter=detailedFormatter
args=('logs/errors.log',)

[formatter_simpleFormatter]
format=%(asctime)s - %(name)s - %(levelname)s - %(message)s
datefmt=%Y-%m-%d %H:%M:%S

[formatter_detailedFormatter]
format=%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(funcName)s - %(message)s
datefmt=%Y-%m-%d %H:%M:%S
"""
    
    config_file = Path("config/logging.conf")
    config_file.write_text(logging_config)
    logger.info("Created logging configuration")

def run_tests():
    """Run tests to verify installation"""
    if "--no-tests" in sys.argv:
        logger.info("Skipping tests as requested")
        return True
    
    logger.info("Running tests...")
    
    # Run unit tests
    if not run_command("python -m pytest tests/unit/ -v", "Running unit tests"):
        logger.warning("Some unit tests failed")
    
    # Run integration tests
    if not run_command("python -m pytest tests/integration/ -v", "Running integration tests"):
        logger.warning("Some integration tests failed")
    
    logger.info("Tests completed")
    return True

def create_launch_scripts():
    """Create launch scripts for different components"""
    logger.info("Creating launch scripts...")
    
    # Main trading system launcher
    launcher_content = """#!/usr/bin/env python3
\"\"\"
Main launcher for The Ultimate Algorithmic Trading Encyclopedia
\"\"\"

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def main():
    print("🚀 The Ultimate Algorithmic Trading Encyclopedia")
    print("=" * 50)
    print("Available commands:")
    print("1. Run backtesting: python scripts/run_backtesting.py")
    print("2. Setup exchanges: python scripts/setup_exchanges.py")
    print("3. Run strategies: python scripts/run_strategies.py")
    print("4. View reports: python scripts/view_reports.py")
    print("=" * 50)

if __name__ == "__main__":
    main()
"""
    
    Path("scripts/launch.py").write_text(launcher_content)
    Path("scripts/launch.py").chmod(0o755)
    
    # Backtesting launcher
    backtesting_launcher = """#!/usr/bin/env python3
\"\"\"
Backtesting launcher for The Ultimate Algorithmic Trading Encyclopedia
\"\"\"

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from backtesting.comprehensive_backtesting_framework import ComprehensiveBacktestingFramework
from backtesting.core.strategy_adapters import StrategyConfig

def main():
    print("🧪 Running Comprehensive Backtesting Framework")
    print("=" * 50)
    
    # Example strategy configurations
    strategy_configs = [
        StrategyConfig(
            strategy_name="Pairs Trading AAPL-MSFT",
            strategy_type="statistical_arbitrage",
            symbols=["AAPL", "MSFT"],
            parameters={'window': 20, 'entry_threshold': 2.0, 'exit_threshold': 0.5}
        ),
        StrategyConfig(
            strategy_name="Momentum SPY",
            strategy_type="momentum", 
            symbols=["SPY"],
            parameters={'lookback': 20, 'threshold': 0.02}
        )
    ]
    
    # Initialize and run backtesting
    framework = ComprehensiveBacktestingFramework()
    results = framework.run_all_strategies_backtest(strategy_configs)
    
    # Generate report
    report = framework.generate_comprehensive_report(results)
    
    print(f"✅ Backtesting completed for {len(results)} strategies")
    print(f"📊 Average Sharpe ratio: {report['summary']['average_sharpe_ratio']:.3f}")
    print(f"📈 Best strategy: {report['summary']['best_performing_strategy']}")

if __name__ == "__main__":
    main()
"""
    
    Path("scripts/run_backtesting.py").write_text(backtesting_launcher)
    Path("scripts/run_backtesting.py").chmod(0o755)
    
    logger.info("Created launch scripts")

def main():
    """Main setup function"""
    print("🚀 Setting up The Ultimate Algorithmic Trading Encyclopedia")
    print("=" * 60)
    
    # Check Python version
    check_python_version()
    
    # Setup directories
    setup_directories()
    
    # Install dependencies
    if not install_dependencies():
        logger.error("Setup failed during dependency installation")
        sys.exit(1)
    
    # Setup configuration
    setup_configuration()
    setup_logging()
    
    # Create launch scripts
    create_launch_scripts()
    
    # Run tests
    run_tests()
    
    print("\n✅ Setup completed successfully!")
    print("=" * 60)
    print("Next steps:")
    print("1. Copy config/.env.template to config/.env and add your API keys")
    print("2. Run: python scripts/launch.py")
    print("3. Run: python scripts/run_backtesting.py")
    print("4. Check docs/README.md for detailed usage instructions")
    print("=" * 60)

if __name__ == "__main__":
    main()
