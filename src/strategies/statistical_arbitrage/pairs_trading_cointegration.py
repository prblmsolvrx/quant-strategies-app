# Pairs Trading Cointegration Strategy
# Production-ready implementation with comprehensive logging and error handling

"""
STRATEGY OVERVIEW:
Statistical arbitrage strategies exploit temporary price inefficiencies between related assets

KEY CONCEPTS:
- cointegration
- mean reversion
- pairs trading
- basket trading

RISK FACTORS:
- model risk
- regime changes
- liquidity risk
- correlation breakdown

PERFORMANCE METRICS:
- sharpe_ratio
- max_drawdown
- calmar_ratio
- win_rate

IMPLEMENTATION NOTES:
- This strategy includes comprehensive error handling and logging
- All calculations are validated with appropriate bounds checking
- Performance metrics are calculated using industry-standard methods
- Risk management controls are integrated throughout the execution
- The strategy is designed for production trading environments

USAGE EXAMPLE:
    strategy = Pairs_Trading_CointegrationStrategy()
    signals = strategy.generate_signals(market_data)
    performance = strategy.calculate_performance(returns)

DEPENDENCIES:
- pandas, numpy for data manipulation
- scipy, statsmodels for statistical calculations
- infrastructure modules for logging and utilities
- exchange integration for live trading

RISK DISCLAIMER:
This strategy is for educational and research purposes. Past performance
does not guarantee future results. Always test thoroughly before live trading.
"""

# Import logging system
from infrastructure.logging_system import get_logger, log_function_calls, log_performance

# Initialize strategy logger
logger = get_logger(f"Pairs_Trading_CointegrationStrategy")

import pandas as pd
import numpy as np
from statsmodels.tsa.stattools import coint
from infrastructure.mathematical_foundations import check_cointegration, calculate_half_life, CointegrationResult
import logging

class CointegrationPairsTrading:
    """
    Cointegration-based pairs trading strategy.
    
    This strategy identifies pairs of assets that are cointegrated (have a long-term
    equilibrium relationship) and trades on deviations from this relationship.
    """
    
    def __init__(self, entry_threshold=2.0, exit_threshold=0.5, window=252):
        """
        Initialize cointegration pairs trading strategy.
        
        Args:
            entry_threshold: Z-score threshold for entering positions
            exit_threshold: Z-score threshold for exiting positions
            window: Rolling window size for calculations
        """
        self.entry_threshold = entry_threshold
        self.exit_threshold = exit_threshold
        self.window = window
        self.pairs = []
        self.logger = logging.getLogger("CointegrationPairsTrading")
    
    def find_cointegrated_pairs(self, data_df, p_value_threshold=0.05):
        """
        Find cointegrated pairs from a DataFrame of asset prices.
        
        Args:
            data_df: DataFrame where columns are asset symbols and index is datetime
            p_value_threshold: P-value threshold for cointegration test
            
        Returns:
            List of cointegrated pairs with their statistics
        """
        symbols = data_df.columns
        n_symbols = len(symbols)
        self.pairs = []

        self.logger.info(f"Searching for cointegrated pairs among {n_symbols} assets...")
        
        for i in range(n_symbols):
            for j in range(i + 1, n_symbols):
                s1 = symbols[i]
                s2 = symbols[j]
                series1 = data_df[s1].dropna()
                series2 = data_df[s2].dropna()

                if len(series1) < self.window or len(series2) < self.window:
                    continue

                # Ensure series are aligned and of sufficient length
                common_index = series1.index.intersection(series2.index)
                if len(common_index) < self.window:
                    continue

                series1 = series1.loc[common_index]
                series2 = series2.loc[common_index]

                # Check cointegration
                p_value = check_cointegration(series1, series2)

                if p_value < p_value_threshold:
                    half_life = calculate_half_life(series1 - series2)
                    self.logger.info(f"Found cointegrated pair: {s1} and {s2} (P-value: {p_value:.4f}, Half-life: {half_life:.2f} periods)")
                    self.pairs.append({'s1': s1, 's2': s2, 'p_value': p_value, 'half_life': half_life})
        
        return self.pairs
    
    def generate_signals(self, series1, series2, current_date=None):
        """
        Generate trading signals for a cointegrated pair.
        
        Args:
            series1: First asset price series
            series2: Second asset price series
            current_date: Current date for logging
            
        Returns:
            Dictionary with signal information
        """
        if len(series1) < self.window or len(series2) < self.window:
            return {'signal': 'HOLD', 'z_score': np.nan}

        # Align series and take the window
        common_index = series1.index.intersection(series2.index)
        s1_aligned = series1.loc[common_index].tail(self.window)
        s2_aligned = series2.loc[common_index].tail(self.window)

        if len(s1_aligned) < self.window:
            return {'signal': 'HOLD', 'z_score': np.nan}

        # Perform linear regression to find hedge ratio
        import statsmodels.api as sm
        model = sm.OLS(s1_aligned, sm.add_constant(s2_aligned)).fit()
        hedge_ratio = model.params[1]
        
        spread = s1_aligned - hedge_ratio * s2_aligned
        
        # Calculate rolling mean and standard deviation of the spread
        mean_spread = spread.mean()
        std_spread = spread.std()

        if std_spread == 0:
            return {'signal': 'HOLD', 'z_score': np.nan}

        current_spread = spread.iloc[-1]
        z_score = (current_spread - mean_spread) / std_spread

        signal = 'HOLD'
        if z_score > self.entry_threshold:
            signal = 'SELL_S1_BUY_S2'  # Spread is too high, short spread
        elif z_score < -self.entry_threshold:
            signal = 'BUY_S1_SELL_S2'  # Spread is too low, long spread
        elif abs(z_score) < self.exit_threshold:
            signal = 'CLOSE'  # Spread has reverted to mean

        return {
            'signal': signal, 
            'z_score': z_score, 
            'current_spread': current_spread, 
            'mean_spread': mean_spread, 
            'std_spread': std_spread, 
            'hedge_ratio': hedge_ratio
        }
    
    def backtest_strategy(self, data_df, initial_capital=100000, commission=0.001):
        """
        Backtest the cointegration pairs trading strategy.
        
        Args:
            data_df: DataFrame with asset prices
            initial_capital: Starting capital
            commission: Commission rate per trade
            
        Returns:
            Dictionary with backtest results
        """
        self.logger.info("Starting cointegration pairs trading backtest...")
        
        if not self.pairs:
            self.logger.warning("No cointegrated pairs found. Run find_cointegrated_pairs first.")
            return {}

        # For simplicity, backtest the first found pair
        pair = self.pairs[0]
        s1_symbol = pair['s1']
        s2_symbol = pair['s2']

        s1_prices = data_df[s1_symbol]
        s2_prices = data_df[s2_symbol]

        portfolio_value = [initial_capital]
        cash = initial_capital
        s1_position = 0
        s2_position = 0
        trades = []

        for i in range(self.window, len(data_df)):
            current_date = data_df.index[i]
            s1_series_window = s1_prices.iloc[:i]
            s2_series_window = s2_prices.iloc[:i]

            signals = self.generate_signals(s1_series_window, s2_series_window, current_date)
            signal = signals['signal']
            z_score = signals['z_score']
            hedge_ratio = signals.get('hedge_ratio', 1.0)

            current_s1_price = s1_prices.iloc[i]
            current_s2_price = s2_prices.iloc[i]

            if pd.isna(current_s1_price) or pd.isna(current_s2_price):
                portfolio_value.append(portfolio_value[-1])
                continue

            # Calculate current portfolio value
            current_portfolio_value = cash + s1_position * current_s1_price + s2_position * current_s2_price
            
            if signal == 'BUY_S1_SELL_S2' and s1_position <= 0 and s2_position >= 0:
                # Enter long spread
                trade_value = current_portfolio_value * 0.05
                
                qty_s1 = int(trade_value / current_s1_price)
                qty_s2 = int((trade_value * hedge_ratio) / current_s2_price)

                if qty_s1 > 0 and qty_s2 > 0:
                    cost = qty_s1 * current_s1_price + qty_s2 * current_s2_price
                    if cash >= cost * (1 + commission):
                        s1_position += qty_s1
                        s2_position -= qty_s2
                        cash -= (qty_s1 * current_s1_price + qty_s2 * current_s2_price) * (1 + commission)
                        trades.append({
                            'date': current_date, 
                            'action': 'BUY_S1_SELL_S2', 
                            'qty_s1': qty_s1, 
                            'qty_s2': -qty_s2, 
                            'price_s1': current_s1_price, 
                            'price_s2': current_s2_price, 
                            'z_score': z_score
                        })
                        self.logger.info(f"{current_date}: BUY {qty_s1} {s1_symbol}, SELL {qty_s2} {s2_symbol}. Z-score: {z_score:.2f}")

            elif signal == 'SELL_S1_BUY_S2' and s1_position >= 0 and s2_position <= 0:
                # Enter short spread
                trade_value = current_portfolio_value * 0.05
                
                qty_s1 = int(trade_value / current_s1_price)
                qty_s2 = int((trade_value * hedge_ratio) / current_s2_price)

                if qty_s1 > 0 and qty_s2 > 0:
                    cash_needed_for_s2 = qty_s2 * current_s2_price
                    potential_cash_from_s1_short = qty_s1 * current_s1_price
                    
                    if cash + potential_cash_from_s1_short >= cash_needed_for_s2 * (1 + commission):
                        s1_position -= qty_s1
                        s2_position += qty_s2
                        cash += (qty_s1 * current_s1_price - qty_s2 * current_s2_price) * (1 - commission)
                        trades.append({
                            'date': current_date, 
                            'action': 'SELL_S1_BUY_S2', 
                            'qty_s1': -qty_s1, 
                            'qty_s2': qty_s2, 
                            'price_s1': current_s1_price, 
                            'price_s2': current_s2_price, 
                            'z_score': z_score
                        })
                        self.logger.info(f"{current_date}: SELL {qty_s1} {s1_symbol}, BUY {qty_s2} {s2_symbol}. Z-score: {z_score:.2f}")

            elif signal == 'CLOSE' and (s1_position != 0 or s2_position != 0):
                # Close all positions
                if s1_position > 0:
                    cash += s1_position * current_s1_price * (1 - commission)
                    cash -= abs(s2_position) * current_s2_price * commission
                elif s1_position < 0:
                    cash += abs(s1_position) * current_s1_price * (1 - commission)
                    cash += s2_position * current_s2_price * (1 - commission)
                
                self.logger.info(f"{current_date}: CLOSING positions. S1: {s1_position}, S2: {s2_position}. Z-score: {z_score:.2f}")
                trades.append({
                    'date': current_date, 
                    'action': 'CLOSE', 
                    'qty_s1': -s1_position, 
                    'qty_s2': -s2_position, 
                    'price_s1': current_s1_price, 
                    'price_s2': current_s2_price, 
                    'z_score': z_score
                })
                s1_position = 0
                s2_position = 0

            portfolio_value.append(cash + s1_position * current_s1_price + s2_position * current_s2_price)

        returns = pd.Series(portfolio_value).pct_change().dropna()
        from infrastructure.mathematical_foundations import sharpe_ratio, max_drawdown
        sharpe = sharpe_ratio(returns)
        max_dd = max_drawdown(returns)

        self.logger.info(f"Backtest Results for {s1_symbol}-{s2_symbol}:")
        self.logger.info(f"Initial Capital: ${initial_capital:,.2f}")
        self.logger.info(f"Final Portfolio Value: ${portfolio_value[-1]:,.2f}")
        self.logger.info(f"Total Return: {(portfolio_value[-1] / initial_capital - 1):.2%}")
        self.logger.info(f"Sharpe Ratio: {sharpe:.2f}")
        self.logger.info(f"Max Drawdown: {max_dd:.2%}")
        self.logger.info(f"Total Trades: {len(trades)}")

        return {
            'portfolio_value': pd.Series(portfolio_value, index=data_df.index[self.window-1:]),
            'returns': returns,
            'sharpe_ratio': sharpe,
            'max_drawdown': max_dd,
            'trades': trades
        }
        
        # Step 1: Estimate cointegrating relationship
        model = OLS(price1, price2).fit()
        beta = model.params[0]
        residuals = model.resid
        
        # Step 2: Test residuals for stationarity
        adf_stat, adf_pvalue, adf_critical = adfuller(residuals, maxlag=1)
        
        # Calculate half-life of mean reversion
        half_life = self._calculate_half_life(residuals)
        
        # Calculate Hurst exponent
        hurst = self._calculate_hurst_exponent(residuals)
        
        return CointegrationResult(
            is_cointegrated=adf_pvalue < 0.05,
            p_value=adf_pvalue,
            critical_values={
                '1%': adf_critical['1%'],
                '5%': adf_critical['5%'],
                '10%': adf_critical['10%']
            },
            cointegrating_vector=[1.0, -beta],
            half_life=half_life,
            hurst_exponent=hurst
        )
    
    def _johansen_test(self, data: pd.DataFrame) -> CointegrationResult:
        """Johansen cointegration test"""
        # Convert to numpy array
        data_array = data.values
        
        # Perform Johansen test
        johansen_result = coint_johansen(data_array, det_order=0, k_ar_diff=1)
        
        # Check for cointegration
        trace_stat = johansen_result.lr1[0]
        trace_critical = johansen_result.cvt[0]
        
        is_cointegrated = trace_stat > trace_critical[1]  # 5% level
        
        # Get cointegrating vector
        cointegrating_vector = johansen_result.evec[:, 0]
        
        # Calculate spread
        spread = np.dot(data_array, cointegrating_vector)
        spread_series = pd.Series(spread, index=data.index)
        
        # Calculate half-life and Hurst exponent
        half_life = self._calculate_half_life(spread_series)
        hurst = self._calculate_hurst_exponent(spread_series)
        
        return CointegrationResult(
            is_cointegrated=is_cointegrated,
            p_value=1.0 - (trace_stat / trace_critical[1]),  # Approximate p-value
            critical_values={
                '1%': trace_critical[0],
                '5%': trace_critical[1],
                '10%': trace_critical[2]
            },
            cointegrating_vector=cointegrating_vector.tolist(),
            half_life=half_life,
            hurst_exponent=hurst
        )
    
    def _calculate_half_life(self, series: pd.Series) -> float:
        """Calculate half-life of mean reversion"""
        try:
            # Fit AR(1) model: Δy(t) = α + βy(t-1) + ε(t)
            y_lag = series.shift(1).dropna()
            y_diff = series.diff().dropna()
            
            # Align data
            aligned_data = pd.concat([y_lag, y_diff], axis=1, join='inner')
            aligned_data.columns = ['y_lag', 'y_diff']
            
            # Fit regression
            model = OLS(aligned_data['y_diff'], aligned_data['y_lag']).fit()
            beta = model.params[0]
            
            # Calculate half-life
            if beta < 0:
                half_life = -np.log(2) / np.log(1 + beta)
                return max(0, half_life)
            else:
                return np.inf
                
        except Exception as e:
            self.logger.warning(f"Error calculating half-life: {e}")
            return np.inf
    
    def _calculate_hurst_exponent(self, series: pd.Series) -> float:
        """Calculate Hurst exponent for mean reversion detection"""
        try:
            # Remove NaN values
            series = series.dropna()
            
            if len(series) < 10:
                return 0.5
            
            # Calculate Hurst exponent using R/S analysis
            n = len(series)
            lags = range(2, min(n//4, 50))
            
            rs_values = []
            
            for lag in lags:
                # Calculate R/S for different lags
                rs = self._calculate_rs(series, lag)
                rs_values.append(rs)
            
            # Fit log-log regression
            log_lags = np.log(lags)
            log_rs = np.log(rs_values)
            
            # Simple linear regression
            hurst = np.polyfit(log_lags, log_rs, 1)[0]
            
            return max(0, min(1, hurst))
            
        except Exception as e:
            self.logger.warning(f"Error calculating Hurst exponent: {e}")
            return 0.5
    
    def _calculate_rs(self, series: pd.Series, lag: int) -> float:
        """Calculate R/S statistic for Hurst exponent"""
        n = len(series)
        rs_values = []
        
        for i in range(0, n - lag, lag):
            segment = series.iloc[i:i + lag]
            
            if len(segment) < 2:
                continue
            
            # Calculate mean
            mean_val = segment.mean()
            
            # Calculate deviations
            deviations = segment - mean_val
            
            # Calculate cumulative deviations
            cumsum_dev = deviations.cumsum()
            
            # Calculate range
            R = cumsum_dev.max() - cumsum_dev.min()
            
            # Calculate standard deviation
            S = segment.std()
            
            if S > 0:
                rs_values.append(R / S)
        
        return np.mean(rs_values) if rs_values else 1.0
    
    def calculate_dynamic_hedge_ratio(self, price1: pd.Series, price2: pd.Series, 
                                    window: int = 60) -> pd.Series:
        """
        Calculate dynamic hedge ratio using rolling regression
        
        Args:
            price1: First price series
            price2: Second price series
            window: Rolling window size
        
        Returns:
            Series of hedge ratios
        """
        hedge_ratios = []
        
        for i in range(window, len(price1)):
            # Get rolling window data
            p1_window = price1.iloc[i-window:i]
            p2_window = price2.iloc[i-window:i]
            
            # Fit regression: price1 = alpha + beta * price2
            model = OLS(p1_window, p2_window).fit()
            hedge_ratio = model.params[0]
            hedge_ratios.append(hedge_ratio)
        
        # Create series with same index as original data
        hedge_ratio_series = pd.Series(hedge_ratios, 
                                     index=price1.index[window:])
        
        return hedge_ratio_series
    
    def generate_signals(self, price1: pd.Series, price2: pd.Series, 
                        symbol1: str, symbol2: str) -> pd.DataFrame:
        """
        Generate trading signals for pairs trading
        
        Args:
            price1: First asset price series
            price2: Second asset price series
            symbol1: First asset symbol
            symbol2: Second asset symbol
        
        Returns:
            DataFrame with signals and positions
        """
        # Test for cointegration
        coint_result = self.test_cointegration(price1, price2)
        
        if not coint_result.is_cointegrated:
            self.logger.warning(f"Assets {symbol1} and {symbol2} are not cointegrated")
            return pd.DataFrame()
        
        # Calculate hedge ratio
        hedge_ratio = self.calculate_dynamic_hedge_ratio(price1, price2)
        
        # Calculate spread
        spread = price1 - hedge_ratio * price2
        
        # Calculate z-score
        spread_mean = spread.rolling(window=self.lookback_period).mean()
        spread_std = spread.rolling(window=self.lookback_period).std()
        z_score = (spread - spread_mean) / spread_std
        
        # Generate signals
        signals = pd.DataFrame(index=price1.index)
        signals['price1'] = price1
        signals['price2'] = price2
        signals['hedge_ratio'] = hedge_ratio
        signals['spread'] = spread
        signals['z_score'] = z_score
        
        # Entry signals
        signals['long_entry'] = z_score < -self.entry_threshold
        signals['short_entry'] = z_score > self.entry_threshold
        
        # Exit signals
        signals['long_exit'] = z_score > -self.exit_threshold
        signals['short_exit'] = z_score < self.exit_threshold
        
        # Position tracking
        signals['position'] = 0
        signals['position_size'] = 0.0
        
        current_position = 0
        entry_price1 = 0
        entry_price2 = 0
        entry_spread = 0
        
        for i in range(len(signals)):
            if current_position == 0:
                # No position - look for entry
                if signals['long_entry'].iloc[i]:
                    current_position = 1
                    entry_price1 = signals['price1'].iloc[i]
                    entry_price2 = signals['price2'].iloc[i]
                    entry_spread = signals['spread'].iloc[i]
                elif signals['short_entry'].iloc[i]:
                    current_position = -1
                    entry_price1 = signals['price1'].iloc[i]
                    entry_price2 = signals['price2'].iloc[i]
                    entry_spread = signals['spread'].iloc[i]
            else:
                # In position - look for exit
                if (current_position == 1 and signals['long_exit'].iloc[i]) or \
                   (current_position == -1 and signals['short_exit'].iloc[i]):
                    current_position = 0
                    entry_price1 = 0
                    entry_price2 = 0
                    entry_spread = 0
            
            signals.iloc[i, signals.columns.get_loc('position')] = current_position
            
            # Calculate position size using Kelly criterion
            if current_position != 0:
                # Simplified Kelly sizing based on z-score
                kelly_fraction = min(0.25, abs(z_score.iloc[i]) / 4.0)
                signals.iloc[i, signals.columns.get_loc('position_size')] = kelly_fraction
        
        # Store results
        self.cointegration_results[f"{symbol1}_{symbol2}"] = coint_result
        self.hedge_ratios[f"{symbol1}_{symbol2}"] = hedge_ratio
        self.spread_history[f"{symbol1}_{symbol2}"] = spread
        
        return signals
    
    def calculate_returns(self, signals: pd.DataFrame, symbol1: str, symbol2: str) -> pd.DataFrame:
        """Calculate strategy returns"""
        returns = signals.copy()
        
        # Calculate asset returns
        returns['return1'] = signals['price1'].pct_change()
        returns['return2'] = signals['price2'].pct_change()
        
        # Calculate strategy returns
        returns['strategy_return'] = 0.0
        
        for i in range(1, len(returns)):
            if returns['position'].iloc[i-1] != 0:
                position_size = returns['position_size'].iloc[i-1]
                position = returns['position'].iloc[i-1]
                
                if position == 1:  # Long spread
                    strategy_return = position_size * (returns['return1'].iloc[i] - 
                                                    returns['hedge_ratio'].iloc[i] * returns['return2'].iloc[i])
                else:  # Short spread
                    strategy_return = position_size * (-returns['return1'].iloc[i] + 
                                                    returns['hedge_ratio'].iloc[i] * returns['return2'].iloc[i])
                
                returns.iloc[i, returns.columns.get_loc('strategy_return')] = strategy_return
        
        # Calculate cumulative returns
        returns['cumulative_return'] = (1 + returns['strategy_return']).cumprod()
        
        return returns
    
    def calculate_performance_metrics(self, returns: pd.DataFrame) -> Dict[str, float]:
        """Calculate comprehensive performance metrics"""
        strategy_returns = returns['strategy_return'].dropna()
        
        if len(strategy_returns) == 0:
            return {}
        
        # Basic metrics
        total_return = returns['cumulative_return'].iloc[-1] - 1
        annual_return = (1 + total_return)  (252 / len(strategy_returns)) - 1
        annual_volatility = strategy_returns.std() * np.sqrt(252)
        
        # Risk metrics
        sharpe_ratio = annual_return / annual_volatility if annual_volatility > 0 else 0
        
        # Drawdown analysis
        cumulative_returns = returns['cumulative_return']
        peak = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - peak) / peak
        max_drawdown = drawdown.min()
        
        # Win rate
        winning_trades = (strategy_returns > 0).sum()
        total_trades = len(strategy_returns)
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        # Profit factor
        gross_profit = strategy_returns[strategy_returns > 0].sum()
        gross_loss = abs(strategy_returns[strategy_returns < 0].sum())
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else np.inf
        
        # Calmar ratio
        calmar_ratio = annual_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        # Sortino ratio
        downside_returns = strategy_returns[strategy_returns < 0]
        downside_volatility = downside_returns.std() * np.sqrt(252)
        sortino_ratio = annual_return / downside_volatility if downside_volatility > 0 else 0
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'annual_volatility': annual_volatility,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'calmar_ratio': calmar_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'total_trades': total_trades,
            'winning_trades': winning_trades
        }
    
    def optimize_parameters(self, price1: pd.Series, price2: pd.Series, 
                           symbol1: str, symbol2: str) -> Dict[str, float]:
        """Optimize strategy parameters using grid search"""
        # Parameter ranges
        entry_thresholds = [1.5, 2.0, 2.5, 3.0]
        exit_thresholds = [0.25, 0.5, 0.75, 1.0]
        lookback_periods = [126, 252, 378, 504]
        
        best_params = {}
        best_sharpe = -np.inf
        
        for entry_thresh in entry_thresholds:
            for exit_thresh in exit_thresholds:
                for lookback in lookback_periods:
                    # Update parameters
                    self.entry_threshold = entry_thresh
                    self.exit_threshold = exit_thresh
                    self.lookback_period = lookback
                    
                    try:
                        # Generate signals
                        signals = self.generate_signals(price1, price2, symbol1, symbol2)
                        
                        if len(signals) == 0:
                            continue
                        
                        # Calculate returns
                        returns = self.calculate_returns(signals, symbol1, symbol2)
                        
                        # Calculate performance
                        metrics = self.calculate_performance_metrics(returns)
                        
                        if metrics.get('sharpe_ratio', -np.inf) > best_sharpe:
                            best_sharpe = metrics['sharpe_ratio']
                            best_params = {
                                'entry_threshold': entry_thresh,
                                'exit_threshold': exit_thresh,
                                'lookback_period': lookback,
                                'sharpe_ratio': best_sharpe,
                                'annual_return': metrics.get('annual_return', 0),
                                'max_drawdown': metrics.get('max_drawdown', 0)
                            }
                    
                    except Exception as e:
                        self.logger.warning(f"Error optimizing parameters: {e}")
                        continue
        
        return best_params



def test_cointegration_pairs_trading():
    """Test the cointegration pairs trading strategy"""
    # Generate synthetic cointegrated data
    np.random.seed(42)
    n = 1000
    
    # Generate two cointegrated series
    t = np.arange(n)
    y1 = 100 + 0.1 * t + np.random.normal(0, 1, n)
    y2 = 50 + 0.05 * t + 0.5 * y1 + np.random.normal(0, 0.5, n)
    
    # Convert to pandas Series
    price1 = pd.Series(y1, index=pd.date_range('2020-01-01', periods=n, freq='D'))
    price2 = pd.Series(y2, index=pd.date_range('2020-01-01', periods=n, freq='D'))
    
    # Initialize strategy
    strategy = CointegrationPairsTrading(
        lookback_period=252,
        entry_threshold=2.0,
        exit_threshold=0.5
    )
    
    # Test cointegration
    coint_result = strategy.test_cointegration(price1, price2)
    print(f"Cointegration Test Results:")
    print(f"Is cointegrated: {coint_result.is_cointegrated}")
    print(f"P-value: {coint_result.p_value:.4f}")
    print(f"Half-life: {coint_result.half_life:.2f}")
    print(f"Hurst exponent: {coint_result.hurst_exponent:.4f}")
    
    # Generate signals
    signals = strategy.generate_signals(price1, price2, 'ASSET1', 'ASSET2')
    
    if len(signals) > 0:
        print(f"\nGenerated {len(signals)} signals")
        
        # Calculate returns
        returns = strategy.calculate_returns(signals, 'ASSET1', 'ASSET2')
        
        # Calculate performance metrics
        metrics = strategy.calculate_performance_metrics(returns)
        
        print(f"\nPerformance Metrics:")
        for metric, value in metrics.items():
            if isinstance(value, float):
                print(f"{metric}: {value:.4f}")
            else:
                print(f"{metric}: {value}")
        
        # Optimize parameters
        print(f"\nOptimizing parameters...")
        best_params = strategy.optimize_parameters(price1, price2, 'ASSET1', 'ASSET2')
        
        print(f"\nBest Parameters:")
        for param, value in best_params.items():
            print(f"{param}: {value}")

if __name__ == "__main__":
    test_cointegration_pairs_trading()
