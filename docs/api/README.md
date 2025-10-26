# API Documentation

## The Ultimate Algorithmic Trading Encyclopedia API Reference

This document provides comprehensive API documentation for all modules and functions in the Ultimate Algorithmic Trading Encyclopedia.

---

## 📚 **Table of Contents**

1. [Core Modules](#core-modules)
2. [Strategy Modules](#strategy-modules)
3. [Backtesting Framework](#backtesting-framework)
4. [Exchange Integration](#exchange-integration)
5. [Infrastructure](#infrastructure)
6. [Visualization](#visualization)
7. [Case Studies](#case-studies)

---

## 🏗️ **Core Modules**

### **Mathematical Foundations**

#### `calculate_hurst_exponent(series)`
Calculates the Hurst Exponent for a time series.

**Parameters:**
- `series` (array-like): Time series data

**Returns:**
- `float`: Hurst exponent value

**Example:**
```python
from src.infrastructure.mathematical_foundations import calculate_hurst_exponent
import pandas as pd

# Calculate Hurst exponent
series = pd.Series([1, 2, 3, 4, 5, 4, 3, 2, 1, 2, 3, 4, 5])
hurst = calculate_hurst_exponent(series)
print(f"Hurst Exponent: {hurst}")
```

#### `check_cointegration(series1, series2)`
Performs an Engle-Granger two-step cointegration test.

**Parameters:**
- `series1` (array-like): First time series
- `series2` (array-like): Second time series

**Returns:**
- `float`: P-value of the cointegration test

**Example:**
```python
from src.infrastructure.mathematical_foundations import check_cointegration

# Check cointegration between two series
p_value = check_cointegration(series1, series2)
if p_value < 0.05:
    print("Series are cointegrated")
```

#### `calculate_half_life(series)`
Calculates the half-life of mean reversion for a time series.

**Parameters:**
- `series` (array-like): Time series data

**Returns:**
- `float`: Half-life in periods

**Example:**
```python
from src.infrastructure.mathematical_foundations import calculate_half_life

# Calculate half-life
half_life = calculate_half_life(series)
print(f"Half-life: {half_life} periods")
```

#### `sharpe_ratio(returns, risk_free_rate=0.0)`
Calculates the Sharpe Ratio.

**Parameters:**
- `returns` (array-like): Return series
- `risk_free_rate` (float): Risk-free rate (default: 0.0)

**Returns:**
- `float`: Sharpe ratio

**Example:**
```python
from src.infrastructure.mathematical_foundations import sharpe_ratio

# Calculate Sharpe ratio
sharpe = sharpe_ratio(returns, risk_free_rate=0.02)
print(f"Sharpe Ratio: {sharpe}")
```

#### `max_drawdown(returns)`
Calculates the maximum drawdown.

**Parameters:**
- `returns` (array-like): Return series

**Returns:**
- `float`: Maximum drawdown

**Example:**
```python
from src.infrastructure.mathematical_foundations import max_drawdown

# Calculate maximum drawdown
max_dd = max_drawdown(returns)
print(f"Maximum Drawdown: {max_dd:.2%}")
```

### **Data Management**

#### `DataManager`
Comprehensive data management system for trading data.

**Methods:**
- `fetch_data(symbols, start_date, end_date)`: Fetch market data
- `preprocess_data(data)`: Preprocess raw data
- `store_data(data, table_name)`: Store data in database
- `retrieve_data(table_name, filters)`: Retrieve stored data

**Example:**
```python
from src.infrastructure.data_management import DataManager

# Initialize data manager
dm = DataManager()

# Fetch data
data = dm.fetch_data(['AAPL', 'MSFT'], '2020-01-01', '2023-12-31')

# Preprocess data
processed_data = dm.preprocess_data(data)

# Store data
dm.store_data(processed_data, 'stock_prices')
```

### **Order Management**

#### `OrderManager`
Comprehensive order management system.

**Methods:**
- `place_order(symbol, side, quantity, order_type)`: Place new order
- `cancel_order(order_id)`: Cancel existing order
- `modify_order(order_id, new_params)`: Modify existing order
- `get_order_status(order_id)`: Get order status
- `get_positions()`: Get current positions

**Example:**
```python
from src.infrastructure.order_management import OrderManager

# Initialize order manager
om = OrderManager()

# Place order
order_id = om.place_order(
    symbol='AAPL',
    side='buy',
    quantity=100,
    order_type='limit',
    price=150.0
)

# Check order status
status = om.get_order_status(order_id)
print(f"Order Status: {status}")
```

---

## 📈 **Strategy Modules**

### **Statistical Arbitrage**

#### `CointegrationPairsTrading`
Cointegration-based pairs trading strategy.

**Parameters:**
- `entry_threshold` (float): Z-score threshold for entry (default: 2.0)
- `exit_threshold` (float): Z-score threshold for exit (default: 0.5)
- `window` (int): Rolling window size (default: 252)

**Methods:**
- `find_cointegrated_pairs(data_df, p_value_threshold)`: Find cointegrated pairs
- `generate_signals(series1, series2)`: Generate trading signals
- `backtest_strategy(data_df, initial_capital)`: Backtest strategy

**Example:**
```python
from src.strategies.statistical_arbitrage.pairs_trading_cointegration import CointegrationPairsTrading

# Initialize strategy
strategy = CointegrationPairsTrading(entry_threshold=2.0, exit_threshold=0.5)

# Find cointegrated pairs
pairs = strategy.find_cointegrated_pairs(data_df, p_value_threshold=0.05)

# Generate signals
signals = strategy.generate_signals(series1, series2)

# Backtest strategy
results = strategy.backtest_strategy(data_df, initial_capital=100000)
```

#### `DistancePairsTrading`
Distance-based pairs trading strategy.

**Parameters:**
- `entry_percentile` (float): Entry percentile threshold (default: 0.95)
- `exit_percentile` (float): Exit percentile threshold (default: 0.50)
- `window` (int): Rolling window size (default: 252)

**Methods:**
- `find_pairs_by_distance(data_df, num_pairs)`: Find pairs by distance
- `generate_signals(series1, series2)`: Generate trading signals
- `backtest_strategy(data_df, initial_capital)`: Backtest strategy

**Example:**
```python
from src.strategies.statistical_arbitrage.pairs_trading_distance import DistancePairsTrading

# Initialize strategy
strategy = DistancePairsTrading(entry_percentile=0.95, exit_percentile=0.50)

# Find pairs by distance
pairs = strategy.find_pairs_by_distance(data_df, num_pairs=5)

# Generate signals
signals = strategy.generate_signals(series1, series2)

# Backtest strategy
results = strategy.backtest_strategy(data_df, initial_capital=100000)
```

### **Momentum Strategies**

#### `MomentumStrategy`
Generic momentum trading strategy.

**Parameters:**
- `lookback_period` (int): Lookback period for momentum calculation
- `threshold` (float): Momentum threshold for signal generation
- `rebalance_frequency` (str): Rebalancing frequency

**Methods:**
- `calculate_momentum(data)`: Calculate momentum indicators
- `generate_signals(momentum_data)`: Generate trading signals
- `backtest_strategy(data, initial_capital)`: Backtest strategy

**Example:**
```python
from src.strategies.momentum.momentum_strategy import MomentumStrategy

# Initialize strategy
strategy = MomentumStrategy(lookback_period=20, threshold=0.02)

# Calculate momentum
momentum = strategy.calculate_momentum(data)

# Generate signals
signals = strategy.generate_signals(momentum)

# Backtest strategy
results = strategy.backtest_strategy(data, initial_capital=100000)
```

### **Mean Reversion Strategies**

#### `MeanReversionStrategy`
Generic mean reversion trading strategy.

**Parameters:**
- `lookback_period` (int): Lookback period for mean calculation
- `entry_threshold` (float): Entry threshold (default: 2.0)
- `exit_threshold` (float): Exit threshold (default: 0.5)

**Methods:**
- `calculate_mean_reversion_signals(data)`: Calculate mean reversion signals
- `generate_signals(data)`: Generate trading signals
- `backtest_strategy(data, initial_capital)`: Backtest strategy

**Example:**
```python
from src.strategies.mean_reversion.mean_reversion_strategy import MeanReversionStrategy

# Initialize strategy
strategy = MeanReversionStrategy(lookback_period=20, entry_threshold=2.0)

# Calculate signals
signals = strategy.calculate_mean_reversion_signals(data)

# Generate trading signals
trading_signals = strategy.generate_signals(data)

# Backtest strategy
results = strategy.backtest_strategy(data, initial_capital=100000)
```

---

## 🧪 **Backtesting Framework**

### **ComprehensiveBacktestingFramework**

Main backtesting framework for all strategies.

**Parameters:**
- `initial_cash` (float): Initial capital (default: 100000)
- `commission` (float): Commission rate (default: 0.001)
- `slippage` (float): Slippage rate (default: 0.0005)

**Methods:**
- `run_strategy_backtest(strategy_name, strategy_type, symbols)`: Run single strategy backtest
- `run_all_strategies_backtest(strategy_configs)`: Run multiple strategy backtests
- `generate_comprehensive_report(results)`: Generate comprehensive report

**Example:**
```python
from src.backtesting.comprehensive_backtesting_framework import ComprehensiveBacktestingFramework
from src.backtesting.core.strategy_adapters import StrategyConfig

# Initialize framework
framework = ComprehensiveBacktestingFramework(
    initial_cash=100000,
    commission=0.001,
    slippage=0.0005
)

# Strategy configurations
strategy_configs = [
    StrategyConfig("Pairs Trading AAPL-MSFT", "statistical_arbitrage", ["AAPL", "MSFT"]),
    StrategyConfig("Momentum SPY", "momentum", ["SPY"]),
    StrategyConfig("Mean Reversion QQQ", "mean_reversion", ["QQQ"])
]

# Run backtests
results = framework.run_all_strategies_backtest(strategy_configs)

# Generate report
report = framework.generate_comprehensive_report(results)
```

### **QuantitativeMetricsCalculator**

Comprehensive quantitative metrics calculator.

**Parameters:**
- `risk_free_rate` (float): Risk-free rate (default: 0.02)
- `benchmark_returns` (pd.Series): Benchmark returns (optional)

**Methods:**
- `calculate_all_metrics(returns, benchmark_returns, prices)`: Calculate all metrics
- `calculate_basic_metrics(returns)`: Calculate basic performance metrics
- `calculate_risk_metrics(returns)`: Calculate risk metrics
- `calculate_advanced_metrics(returns)`: Calculate advanced metrics

**Example:**
```python
from src.backtesting.metrics.comprehensive_metrics import QuantitativeMetricsCalculator

# Initialize calculator
calculator = QuantitativeMetricsCalculator(risk_free_rate=0.02)

# Calculate all metrics
metrics = calculator.calculate_all_metrics(returns, benchmark_returns, prices)

# Access specific metrics
print(f"Sharpe Ratio: {metrics.sharpe_ratio}")
print(f"Max Drawdown: {metrics.max_drawdown}")
print(f"VaR 95%: {metrics.var_95}")
```

### **AutomatedBacktestingPipeline**

Automated backtesting pipeline for scheduled execution.

**Parameters:**
- `pipeline_name` (str): Name of the pipeline
- `strategies_config_file` (str): Path to strategies configuration file
- `output_directory` (str): Output directory for results
- `schedule_frequency` (str): Schedule frequency (daily, weekly, monthly)

**Methods:**
- `run_full_pipeline()`: Run the complete pipeline
- `schedule_pipeline()`: Schedule the pipeline for automatic execution
- `validate_strategies()`: Validate strategy configurations

**Example:**
```python
from src.backtesting.automated_pipeline import AutomatedBacktestingPipeline, PipelineConfig

# Pipeline configuration
config = PipelineConfig(
    pipeline_name="Daily Backtesting",
    strategies_config_file="config/strategies.yaml",
    output_directory="backtesting/results",
    schedule_frequency="daily"
)

# Initialize pipeline
pipeline = AutomatedBacktestingPipeline(config)

# Run pipeline
results = pipeline.run_full_pipeline()

# Schedule for automatic execution
pipeline.schedule_pipeline()
```

---

## 🔗 **Exchange Integration**

### **ExchangeManager**

Main exchange management system.

**Methods:**
- `get_exchange_client(exchange_name)`: Get exchange client
- `list_supported_exchanges()`: List all supported exchanges
- `get_exchange_info(exchange_name)`: Get exchange information
- `test_connection(exchange_name)`: Test exchange connection

**Example:**
```python
from src.exchange_integration.exchange_manager import ExchangeManager

# Initialize exchange manager
manager = ExchangeManager()

# Get exchange client
binance_client = manager.get_exchange_client('binance')

# List supported exchanges
exchanges = manager.list_supported_exchanges()
print(f"Supported exchanges: {exchanges}")

# Test connection
connection_status = manager.test_connection('binance')
print(f"Connection status: {connection_status}")
```

### **APIKeyManager**

Secure API key management system.

**Methods:**
- `store_api_key(exchange, api_key, secret_key)`: Store API keys securely
- `get_api_key(exchange)`: Retrieve API keys
- `delete_api_key(exchange)`: Delete stored API keys
- `list_stored_keys()`: List all stored API keys

**Example:**
```python
from src.exchange_integration.api_key_manager import APIKeyManager

# Initialize API key manager
akm = APIKeyManager()

# Store API keys
akm.store_api_key('binance', 'your_api_key', 'your_secret_key')

# Retrieve API keys
api_key, secret_key = akm.get_api_key('binance')

# List stored keys
stored_keys = akm.list_stored_keys()
print(f"Stored keys: {stored_keys}")
```

---

## 🎨 **Visualization**

### **TradingVisualization**

Comprehensive trading visualization tools.

**Methods:**
- `plot_performance(returns, benchmark_returns)`: Plot performance charts
- `plot_drawdown(returns)`: Plot drawdown analysis
- `plot_risk_return_scatter(strategies_data)`: Plot risk-return scatter
- `plot_correlation_heatmap(correlation_matrix)`: Plot correlation heatmap

**Example:**
```python
from src.visualization.trading_visualization import TradingVisualization

# Initialize visualization
viz = TradingVisualization()

# Plot performance
viz.plot_performance(returns, benchmark_returns)

# Plot drawdown
viz.plot_drawdown(returns)

# Plot risk-return scatter
viz.plot_risk_return_scatter(strategies_data)
```

---

## 📊 **Case Studies**

### **RenaissanceAnalysis**

Analysis of Renaissance Technologies strategies.

**Methods:**
- `analyze_medallion_fund()`: Analyze Medallion Fund performance
- `analyze_strategy_components()`: Analyze strategy components
- `compare_with_benchmarks()`: Compare with market benchmarks

**Example:**
```python
from src.case_studies.renaissance_analysis import RenaissanceAnalysis

# Initialize analysis
analysis = RenaissanceAnalysis()

# Analyze Medallion Fund
medallion_analysis = analysis.analyze_medallion_fund()

# Analyze strategy components
components = analysis.analyze_strategy_components()

# Compare with benchmarks
comparison = analysis.compare_with_benchmarks()
```

---

## 🔧 **Configuration**

### **Exchange Configuration**

Exchange configuration is managed through YAML files.

**Example Configuration:**
```yaml
exchanges:
  binance:
    name: "Binance"
    exchange_type: "crypto_cex"
    base_url: "https://api.binance.com"
    api_version: "v3"
    rate_limit: 1200
    supported_markets: ["spot", "futures", "options"]
    supported_order_types: ["market", "limit", "stop", "stop_limit"]
    min_order_size: 0.001
    max_order_size: 9000000.0
    tick_size: 0.0001
    maker_fee: 0.001
    taker_fee: 0.001
    withdrawal_fee: 0.0005
    deposit_enabled: true
    withdrawal_enabled: true
    trading_enabled: true
    sandbox_available: true
    websocket_support: true
    futures_support: true
    margin_support: true
    staking_support: true
    countries: ["global"]
    currencies: ["BTC", "ETH", "USDT", "BNB", "ADA", "DOT", "LINK", "LTC", "BCH", "XLM"]
```

### **Environment Variables**

Environment variables are managed through `.env` files.

**Example Environment File:**
```bash
# Binance API Keys
BINANCE_API_KEY=your_binance_api_key_here
BINANCE_SECRET_KEY=your_binance_secret_key_here
BINANCE_SANDBOX=false

# Coinbase Pro API Keys
COINBASE_API_KEY=your_coinbase_api_key_here
COINBASE_SECRET_KEY=your_coinbase_secret_key_here
COINBASE_PASSPHRASE=your_coinbase_passphrase_here
COINBASE_SANDBOX=false

# Risk Management
MAX_POSITION_SIZE=0.1
MAX_LEVERAGE=2.0
RISK_FREE_RATE=0.02

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/trading_system.log
```

---

## 🚀 **Getting Started**

### **Quick Start Example**

```python
# Import required modules
from src.backtesting.comprehensive_backtesting_framework import ComprehensiveBacktestingFramework
from src.backtesting.core.strategy_adapters import StrategyConfig
from src.exchange_integration.exchange_manager import ExchangeManager

# Initialize components
framework = ComprehensiveBacktestingFramework()
exchange_manager = ExchangeManager()

# Configure strategies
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

# Run comprehensive backtesting
results = framework.run_all_strategies_backtest(strategy_configs)

# Generate comprehensive report
report = framework.generate_comprehensive_report(results)

# Print summary
print(f"Total strategies tested: {report['summary']['total_strategies']}")
print(f"Success rate: {report['summary']['success_rate']:.2%}")
print(f"Average Sharpe ratio: {report['summary']['average_sharpe_ratio']:.3f}")
print(f"Best strategy: {report['summary']['best_performing_strategy']}")
```

---

## 📝 **Error Handling**

All modules include comprehensive error handling and logging.

**Example Error Handling:**
```python
try:
    # Run strategy
    results = strategy.run_backtest(data)
except ValueError as e:
    logger.error(f"Value error in strategy: {e}")
except Exception as e:
    logger.error(f"Unexpected error in strategy: {e}")
```

---

## 🔍 **Debugging**

Enable debug logging for detailed information.

```python
import logging

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

# Or configure specific logger
logger = logging.getLogger("TradingSystem")
logger.setLevel(logging.DEBUG)
```

---

## 📚 **Additional Resources**

- **User Guides**: Check `docs/guides/` for detailed tutorials
- **Code Examples**: Check `docs/examples/` for practical examples
- **Mathematical Theory**: Check `docs/mathematical_theory/` for deep mathematical foundations
- **Case Studies**: Check `docs/case_studies/` for real-world applications
- **Best Practices**: Check `docs/best_practices/` for production guidelines

---

## 🤝 **Support**

For API-related questions and issues:
- **GitHub Issues**: Report bugs and request features
- **Documentation**: Check comprehensive documentation
- **Community**: Join our Discord community
- **Email**: contact@algorithmictradingencyclopedia.com

---

© 2025 | The Ultimate Algorithmic Trading Encyclopedia  
**API Documentation Version: 1.0.0**
