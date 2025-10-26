# Mathematical Foundations & Stochastic Calculus
# Production-ready implementation with comprehensive logging and error handling

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import minimize
import matplotlib.pyplot as plt
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

# Import logging system
from .logging_system import get_logger, log_function_calls, log_performance

# Initialize logger
logger = get_logger(__name__)

class StochasticProcess:
    """Base class for stochastic processes"""
    
    def __init__(self, drift: float = 0.0, volatility: float = 1.0):
        self.drift = drift
        self.volatility = volatility
    
    def simulate(self, n_steps: int, dt: float, n_paths: int = 1) -> np.ndarray:
        """Simulate the stochastic process"""
        raise NotImplementedError

class GeometricBrownianMotion(StochasticProcess):
    """
    Geometric Brownian Motion (GBM) for stock price modeling
    
    dS = μS dt + σS dW
    
    Where:
    - S is the stock price
    - μ is the drift (expected return)
    - σ is the volatility
    - dW is the Wiener process
    """
    
    def __init__(self, drift: float, volatility: float):
        super().__init__(drift, volatility)
    
    def simulate(self, n_steps: int, dt: float, n_paths: int = 1, 
                 initial_price: float = 100.0) -> np.ndarray:
        """
        Simulate GBM paths
        
        Args:
            n_steps: Number of time steps
            dt: Time step size
            n_paths: Number of simulation paths
            initial_price: Initial stock price
        
        Returns:
            Array of shape (n_paths, n_steps + 1) with simulated prices
        """
        # Generate random shocks
        random_shocks = np.random.normal(0, np.sqrt(dt), (n_paths, n_steps))
        
        # Calculate log returns
        log_returns = (self.drift - 0.5 * self.volatility**2) * dt + self.volatility * random_shocks
        
        # Calculate cumulative log returns
        cumulative_log_returns = np.cumsum(log_returns, axis=1)
        
        # Convert to prices
        prices = initial_price * np.exp(cumulative_log_returns)
        
        # Add initial price
        prices = np.column_stack([np.full(n_paths, initial_price), prices])
        
        return prices
    
    def black_scholes_price(self, S: float, K: float, T: float, r: float, 
                           option_type: str = 'call') -> float:
        """
        Calculate Black-Scholes option price
        
        Args:
            S: Current stock price
            K: Strike price
            T: Time to maturity
            r: Risk-free rate
            option_type: 'call' or 'put'
        """
        d1 = (np.log(S/K) + (r + 0.5*self.volatility**2)*T) / (self.volatility*np.sqrt(T))
        d2 = d1 - self.volatility*np.sqrt(T)
        
        if option_type == 'call':
            price = S*stats.norm.cdf(d1) - K*np.exp(-r*T)*stats.norm.cdf(d2)
        else:
            price = K*np.exp(-r*T)*stats.norm.cdf(-d2) - S*stats.norm.cdf(-d1)
        
        return price
    
    def black_scholes_greeks(self, S: float, K: float, T: float, r: float) -> Dict[str, float]:
        """Calculate Black-Scholes Greeks"""
        d1 = (np.log(S/K) + (r + 0.5*self.volatility**2)*T) / (self.volatility*np.sqrt(T))
        d2 = d1 - self.volatility*np.sqrt(T)
        
        # Delta
        delta_call = stats.norm.cdf(d1)
        delta_put = delta_call - 1
        
        # Gamma
        gamma = stats.norm.pdf(d1) / (S * self.volatility * np.sqrt(T))
        
        # Theta
        theta_call = (-S * stats.norm.pdf(d1) * self.volatility / (2 * np.sqrt(T)) 
                      - r * K * np.exp(-r*T) * stats.norm.cdf(d2))
        theta_put = (-S * stats.norm.pdf(d1) * self.volatility / (2 * np.sqrt(T)) 
                     + r * K * np.exp(-r*T) * stats.norm.cdf(-d2))
        
        # Vega
        vega = S * stats.norm.pdf(d1) * np.sqrt(T)
        
        # Rho
        rho_call = K * T * np.exp(-r*T) * stats.norm.cdf(d2)
        rho_put = -K * T * np.exp(-r*T) * stats.norm.cdf(-d2)
        
        return {
            'delta_call': delta_call,
            'delta_put': delta_put,
            'gamma': gamma,
            'theta_call': theta_call,
            'theta_put': theta_put,
            'vega': vega,
            'rho_call': rho_call,
            'rho_put': rho_put
        }

class OrnsteinUhlenbeck(StochasticProcess):
    """
    Ornstein-Uhlenbeck process for mean-reverting processes
    
    dX = κ(θ - X) dt + σ dW
    
    Where:
    - κ is the mean reversion speed
    - θ is the long-term mean
    - σ is the volatility
    """
    
    def __init__(self, kappa: float, theta: float, volatility: float):
        super().__init__(0, volatility)
        self.kappa = kappa
        self.theta = theta
    
    def simulate(self, n_steps: int, dt: float, n_paths: int = 1, 
                 initial_value: float = 0.0) -> np.ndarray:
        """Simulate OU process paths"""
        # Initialize paths
        paths = np.zeros((n_paths, n_steps + 1))
        paths[:, 0] = initial_value
        
        # Generate random shocks
        random_shocks = np.random.normal(0, np.sqrt(dt), (n_paths, n_steps))
        
        # Simulate each step
        for t in range(n_steps):
            # OU process: dX = κ(θ - X) dt + σ dW
            drift_term = self.kappa * (self.theta - paths[:, t]) * dt
            diffusion_term = self.volatility * random_shocks[:, t]
            paths[:, t + 1] = paths[:, t] + drift_term + diffusion_term
        
        return paths
    
    def stationary_mean(self) -> float:
        """Long-term mean of the process"""
        return self.theta
    
    def stationary_variance(self) -> float:
        """Long-term variance of the process"""
        return self.volatility**2 / (2 * self.kappa)
    
    def half_life(self) -> float:
        """Half-life of mean reversion"""
        return np.log(2) / self.kappa

class HestonModel(StochasticProcess):
    """
    Heston stochastic volatility model
    
    dS = μS dt + √V S dW₁
    dV = κ(θ - V) dt + σ√V dW₂
    
    Where:
    - S is the stock price
    - V is the variance
    - κ is the mean reversion speed of variance
    - θ is the long-term variance
    - σ is the volatility of variance
    - ρ is the correlation between price and variance
    """
    
    def __init__(self, drift: float, kappa: float, theta: float, 
                 sigma: float, rho: float, initial_variance: float):
        super().__init__(drift, 0)  # Volatility will be stochastic
        self.kappa = kappa
        self.theta = theta
        self.sigma = sigma
        self.rho = rho
        self.initial_variance = initial_variance
    
    def simulate(self, n_steps: int, dt: float, n_paths: int = 1, 
                 initial_price: float = 100.0) -> Tuple[np.ndarray, np.ndarray]:
        """Simulate Heston model paths"""
        # Initialize arrays
        prices = np.zeros((n_paths, n_steps + 1))
        variances = np.zeros((n_paths, n_steps + 1))
        
        prices[:, 0] = initial_price
        variances[:, 0] = self.initial_variance
        
        # Generate correlated random shocks
        for t in range(n_steps):
            # Generate correlated random numbers
            Z1 = np.random.normal(0, 1, n_paths)
            Z2 = np.random.normal(0, 1, n_paths)
            W1 = Z1 * np.sqrt(dt)
            W2 = (self.rho * Z1 + np.sqrt(1 - self.rho**2) * Z2) * np.sqrt(dt)
            
            # Update variance (with Feller condition check)
            variance_drift = self.kappa * (self.theta - variances[:, t]) * dt
            variance_diffusion = self.sigma * np.sqrt(np.maximum(variances[:, t], 0)) * W2
            variances[:, t + 1] = np.maximum(variances[:, t] + variance_drift + variance_diffusion, 0)
            
            # Update price
            price_drift = self.drift * prices[:, t] * dt
            price_diffusion = np.sqrt(variances[:, t]) * prices[:, t] * W1
            prices[:, t + 1] = prices[:, t] + price_drift + price_diffusion
        
        return prices, variances

class JumpDiffusion(StochasticProcess):
    """
    Merton's Jump-Diffusion model
    
    dS = μS dt + σS dW + S dJ
    
    Where:
    - J is a compound Poisson process
    - Jumps follow log-normal distribution
    """
    
    def __init__(self, drift: float, volatility: float, jump_intensity: float, 
                 jump_mean: float, jump_std: float):
        super().__init__(drift, volatility)
        self.jump_intensity = jump_intensity
        self.jump_mean = jump_mean
        self.jump_std = jump_std
    
    def simulate(self, n_steps: int, dt: float, n_paths: int = 1, 
                 initial_price: float = 100.0) -> np.ndarray:
        """Simulate jump-diffusion paths"""
        # Initialize prices
        prices = np.zeros((n_paths, n_steps + 1))
        prices[:, 0] = initial_price
        
        # Generate random shocks
        random_shocks = np.random.normal(0, np.sqrt(dt), (n_paths, n_steps))
        
        # Generate jump times and sizes
        jump_times = np.random.poisson(self.jump_intensity * dt, (n_paths, n_steps))
        jump_sizes = np.random.lognormal(self.jump_mean, self.jump_std, (n_paths, n_steps))
        
        # Simulate each step
        for t in range(n_steps):
            # Diffusion component
            diffusion_term = (self.drift - 0.5 * self.volatility**2) * dt + self.volatility * random_shocks[:, t]
            
            # Jump component
            jump_term = jump_times[:, t] * (jump_sizes[:, t] - 1)
            
            # Update price
            prices[:, t + 1] = prices[:, t] * np.exp(diffusion_term + jump_term)
        
        return prices

class MonteCarloPricer:
    """Monte Carlo option pricing"""
    
    def __init__(self, n_simulations: int = 100000):
        self.n_simulations = n_simulations
    
    def price_european_option(self, S: float, K: float, T: float, r: float, 
                             sigma: float, option_type: str = 'call') -> Dict[str, float]:
        """Price European option using Monte Carlo"""
        # Simulate stock prices
        gbm = GeometricBrownianMotion(r, sigma)
        prices = gbm.simulate(1, T, self.n_simulations, S)
        final_prices = prices[:, -1]
        
        # Calculate payoffs
        if option_type == 'call':
            payoffs = np.maximum(final_prices - K, 0)
        else:
            payoffs = np.maximum(K - final_prices, 0)
        
        # Discount to present value
        option_price = np.exp(-r * T) * np.mean(payoffs)
        
        # Calculate confidence interval
        std_error = np.std(payoffs) / np.sqrt(self.n_simulations)
        confidence_interval = 1.96 * std_error
        
        return {
            'price': option_price,
            'std_error': std_error,
            'confidence_interval': confidence_interval,
            'min_price': option_price - confidence_interval,
            'max_price': option_price + confidence_interval
        }
    
    def price_asian_option(self, S: float, K: float, T: float, r: float, 
                          sigma: float, n_monitoring: int = 252, 
                          option_type: str = 'call') -> Dict[str, float]:
        """Price Asian option using Monte Carlo"""
        # Simulate stock prices
        gbm = GeometricBrownianMotion(r, sigma)
        dt = T / n_monitoring
        prices = gbm.simulate(n_monitoring, dt, self.n_simulations, S)
        
        # Calculate average prices
        average_prices = np.mean(prices, axis=1)
        
        # Calculate payoffs
        if option_type == 'call':
            payoffs = np.maximum(average_prices - K, 0)
        else:
            payoffs = np.maximum(K - average_prices, 0)
        
        # Discount to present value
        option_price = np.exp(-r * T) * np.mean(payoffs)
        
        # Calculate confidence interval
        std_error = np.std(payoffs) / np.sqrt(self.n_simulations)
        confidence_interval = 1.96 * std_error
        
        return {
            'price': option_price,
            'std_error': std_error,
            'confidence_interval': confidence_interval,
            'min_price': option_price - confidence_interval,
            'max_price': option_price + confidence_interval
        }
    
    def price_barrier_option(self, S: float, K: float, T: float, r: float, 
                           sigma: float, barrier: float, 
                           option_type: str = 'call', 
                           barrier_type: str = 'up_and_out') -> Dict[str, float]:
        """Price barrier option using Monte Carlo"""
        # Simulate stock prices
        gbm = GeometricBrownianMotion(r, sigma)
        n_steps = int(T * 252)  # Daily steps
        dt = T / n_steps
        prices = gbm.simulate(n_steps, dt, self.n_simulations, S)
        
        # Check barrier conditions
        if barrier_type == 'up_and_out':
            barrier_hit = np.any(prices >= barrier, axis=1)
        elif barrier_type == 'down_and_out':
            barrier_hit = np.any(prices <= barrier, axis=1)
        elif barrier_type == 'up_and_in':
            barrier_hit = np.any(prices >= barrier, axis=1)
        elif barrier_type == 'down_and_in':
            barrier_hit = np.any(prices <= barrier, axis=1)
        
        # Calculate payoffs
        final_prices = prices[:, -1]
        
        if option_type == 'call':
            payoffs = np.maximum(final_prices - K, 0)
        else:
            payoffs = np.maximum(K - final_prices, 0)
        
        # Apply barrier logic
        if barrier_type in ['up_and_out', 'down_and_out']:
            payoffs[barrier_hit] = 0
        else:  # knock-in options
            payoffs[~barrier_hit] = 0
        
        # Discount to present value
        option_price = np.exp(-r * T) * np.mean(payoffs)
        
        # Calculate confidence interval
        std_error = np.std(payoffs) / np.sqrt(self.n_simulations)
        confidence_interval = 1.96 * std_error
        
        return {
            'price': option_price,
            'std_error': std_error,
            'confidence_interval': confidence_interval,
            'min_price': option_price - confidence_interval,
            'max_price': option_price + confidence_interval,
            'barrier_hit_rate': np.mean(barrier_hit)
        }

class RiskMetrics:
    """Advanced risk metrics calculation"""
    
    @staticmethod
    def var_historical(returns: np.ndarray, confidence_level: float = 0.05) -> float:
        """Calculate Value at Risk using historical simulation"""
        return np.percentile(returns, confidence_level * 100)
    
    @staticmethod
    def var_parametric(returns: np.ndarray, confidence_level: float = 0.05) -> float:
        """Calculate Value at Risk using parametric method"""
        mean = np.mean(returns)
        std = np.std(returns)
        z_score = stats.norm.ppf(confidence_level)
        return mean + z_score * std
    
    @staticmethod
    def cvar_historical(returns: np.ndarray, confidence_level: float = 0.05) -> float:
        """Calculate Conditional Value at Risk (Expected Shortfall)"""
        var = RiskMetrics.var_historical(returns, confidence_level)
        return np.mean(returns[returns <= var])
    
    @staticmethod
    def maximum_drawdown(prices: np.ndarray) -> Dict[str, float]:
        """Calculate maximum drawdown"""
        peak = np.maximum.accumulate(prices)
        drawdown = (prices - peak) / peak
        max_dd = np.min(drawdown)
        max_dd_idx = np.argmin(drawdown)
        peak_idx = np.argmax(prices[:max_dd_idx])
        
        return {
            'max_drawdown': max_dd,
            'max_drawdown_period': (peak_idx, max_dd_idx),
            'recovery_time': max_dd_idx - peak_idx
        }
    
    @staticmethod
    def sharpe_ratio(returns: np.ndarray, risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe ratio"""
        excess_returns = returns - risk_free_rate / 252  # Daily risk-free rate
        return np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252)
    
    @staticmethod
    def sortino_ratio(returns: np.ndarray, risk_free_rate: float = 0.02) -> float:
        """Calculate Sortino ratio"""
        excess_returns = returns - risk_free_rate / 252
        downside_returns = returns[returns < 0]
        downside_std = np.std(downside_returns)
        return np.mean(excess_returns) / downside_std * np.sqrt(252)
    
    @staticmethod
    def calmar_ratio(returns: np.ndarray) -> float:
        """Calculate Calmar ratio"""
        annual_return = np.mean(returns) * 252
        max_dd = abs(RiskMetrics.maximum_drawdown(np.cumprod(1 + returns))['max_drawdown'])
        return annual_return / max_dd if max_dd > 0 else 0

class PortfolioOptimizer:
    """Modern Portfolio Theory optimization"""
    
    def __init__(self, returns: np.ndarray):
        self.returns = returns
        self.n_assets = returns.shape[1]
        self.mean_returns = np.mean(returns, axis=0)
        self.cov_matrix = np.cov(returns.T)
    
    def efficient_frontier(self, n_portfolios: int = 100) -> Dict[str, np.ndarray]:
        """Calculate efficient frontier"""
        # Calculate portfolio statistics
        portfolio_returns = []
        portfolio_volatilities = []
        portfolio_weights = []
        
        for _ in range(n_portfolios):
            # Generate random weights
            weights = np.random.random(self.n_assets)
            weights = weights / np.sum(weights)
            
            # Calculate portfolio return and volatility
            portfolio_return = np.dot(weights, self.mean_returns)
            portfolio_volatility = np.sqrt(np.dot(weights.T, np.dot(self.cov_matrix, weights)))
            
            portfolio_returns.append(portfolio_return)
            portfolio_volatilities.append(portfolio_volatility)
            portfolio_weights.append(weights)
        
        return {
            'returns': np.array(portfolio_returns),
            'volatilities': np.array(portfolio_volatilities),
            'weights': np.array(portfolio_weights)
        }
    
    def optimal_portfolio(self, target_return: float = None, 
                         risk_aversion: float = 1.0) -> Dict[str, float]:
        """Find optimal portfolio"""
        if target_return is not None:
            # Target return optimization
            constraints = [
                {'type': 'eq', 'fun': lambda w: np.sum(w) - 1},
                {'type': 'eq', 'fun': lambda w: np.dot(w, self.mean_returns) - target_return}
            ]
        else:
            # Risk aversion optimization
            constraints = [{'type': 'eq', 'fun': lambda w: np.sum(w) - 1}]
        
        bounds = tuple((0, 1) for _ in range(self.n_assets))
        
        if target_return is not None:
            # Minimize volatility
            result = minimize(
                lambda w: np.sqrt(np.dot(w.T, np.dot(self.cov_matrix, w))),
                x0=np.ones(self.n_assets) / self.n_assets,
                method='SLSQP',
                bounds=bounds,
                constraints=constraints
            )
        else:
            # Maximize utility (return - risk_aversion * variance)
            result = minimize(
                lambda w: -(np.dot(w, self.mean_returns) - 
                           risk_aversion * np.dot(w.T, np.dot(self.cov_matrix, w))),
                x0=np.ones(self.n_assets) / self.n_assets,
                method='SLSQP',
                bounds=bounds,
                constraints=constraints
            )
        
        optimal_weights = result.x
        optimal_return = np.dot(optimal_weights, self.mean_returns)
        optimal_volatility = np.sqrt(np.dot(optimal_weights.T, np.dot(self.cov_matrix, optimal_weights)))
        
        return {
            'weights': optimal_weights,
            'return': optimal_return,
            'volatility': optimal_volatility,
            'sharpe_ratio': optimal_return / optimal_volatility if optimal_volatility > 0 else 0
        }
    
    def black_litterman(self, market_caps: np.ndarray, risk_aversion: float = 3.0,
                       views: Dict[str, float] = None, 
                       view_uncertainty: float = 0.1) -> Dict[str, float]:
        """Black-Litterman model for portfolio optimization"""
        # Market portfolio weights
        market_weights = market_caps / np.sum(market_caps)
        
        # Implied equilibrium returns
        implied_returns = risk_aversion * np.dot(self.cov_matrix, market_weights)
        
        if views is None:
            # No views - return market portfolio
            return {
                'weights': market_weights,
                'returns': implied_returns,
                'volatility': np.sqrt(np.dot(market_weights.T, np.dot(self.cov_matrix, market_weights)))
            }
        
        # Black-Litterman with views
        n_views = len(views)
        P = np.zeros((n_views, self.n_assets))
        Q = np.zeros(n_views)
        Omega = np.eye(n_views) * view_uncertainty
        
        # Set up views
        for i, (asset, view_return) in enumerate(views.items()):
            asset_idx = int(asset)  # Assuming asset names are indices
            P[i, asset_idx] = 1
            Q[i] = view_return
        
        # Black-Litterman formula
        tau = 1.0  # Scaling factor
        M1 = np.linalg.inv(tau * self.cov_matrix)
        M2 = np.dot(P.T, np.dot(np.linalg.inv(Omega), P))
        M3 = np.dot(np.linalg.inv(tau * self.cov_matrix), implied_returns)
        M4 = np.dot(P.T, np.dot(np.linalg.inv(Omega), Q))
        
        bl_returns = np.dot(np.linalg.inv(M1 + M2), M3 + M4)
        
        # Optimize portfolio with BL returns
        constraints = [{'type': 'eq', 'fun': lambda w: np.sum(w) - 1}]
        bounds = tuple((0, 1) for _ in range(self.n_assets))
        
        result = minimize(
            lambda w: -(np.dot(w, bl_returns) - 
                       risk_aversion * np.dot(w.T, np.dot(self.cov_matrix, w))),
            x0=np.ones(self.n_assets) / self.n_assets,
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )
        
        optimal_weights = result.x
        optimal_return = np.dot(optimal_weights, bl_returns)
        optimal_volatility = np.sqrt(np.dot(optimal_weights.T, np.dot(self.cov_matrix, optimal_weights)))
        
        return {
            'weights': optimal_weights,
            'returns': bl_returns,
            'return': optimal_return,
            'volatility': optimal_volatility,
            'sharpe_ratio': optimal_return / optimal_volatility if optimal_volatility > 0 else 0
        }

# Example Usage and Testing

def test_stochastic_processes():
    """Test stochastic process implementations"""
    # Test GBM
    gbm = GeometricBrownianMotion(drift=0.05, volatility=0.2)
    prices = gbm.simulate(n_steps=252, dt=1/252, n_paths=1000, initial_price=100)
    
    print(f"GBM Simulation:")
    print(f"Mean final price: {np.mean(prices[:, -1]):.2f}")
    print(f"Std final price: {np.std(prices[:, -1]):.2f}")
    
    # Test OU process
    ou = OrnsteinUhlenbeck(kappa=0.1, theta=0.0, volatility=0.1)
    ou_paths = ou.simulate(n_steps=252, dt=1/252, n_paths=1000, initial_value=0)
    
    print(f"\nOU Process Simulation:")
    print(f"Mean final value: {np.mean(ou_paths[:, -1]):.4f}")
    print(f"Std final value: {np.std(ou_paths[:, -1]):.4f}")
    print(f"Half-life: {ou.half_life():.2f} years")
    
    # Test Heston model
    heston = HestonModel(drift=0.05, kappa=2.0, theta=0.04, sigma=0.3, rho=-0.7, initial_variance=0.04)
    heston_prices, heston_variances = heston.simulate(n_steps=252, dt=1/252, n_paths=1000, initial_price=100)
    
    print(f"\nHeston Model Simulation:")
    print(f"Mean final price: {np.mean(heston_prices[:, -1]):.2f}")
    print(f"Mean final variance: {np.mean(heston_variances[:, -1]):.4f}")

def test_option_pricing():
    """Test option pricing methods"""
    # Parameters
    S = 100
    K = 105
    T = 0.25
    r = 0.05
    sigma = 0.2
    
    # Black-Scholes
    gbm = GeometricBrownianMotion(r, sigma)
    bs_price = gbm.black_scholes_price(S, K, T, r, 'call')
    greeks = gbm.black_scholes_greeks(S, K, T, r)
    
    print(f"\nBlack-Scholes Option Pricing:")
    print(f"Call price: {bs_price:.4f}")
    print(f"Delta: {greeks['delta_call']:.4f}")
    print(f"Gamma: {greeks['gamma']:.4f}")
    print(f"Theta: {greeks['theta_call']:.4f}")
    print(f"Vega: {greeks['vega']:.4f}")
    
    # Monte Carlo
    mc_pricer = MonteCarloPricer(n_simulations=100000)
    mc_result = mc_pricer.price_european_option(S, K, T, r, sigma, 'call')
    
    print(f"\nMonte Carlo Option Pricing:")
    print(f"Call price: {mc_result['price']:.4f}")
    print(f"Confidence interval: [{mc_result['min_price']:.4f}, {mc_result['max_price']:.4f}]")
    
    # Asian option
    asian_result = mc_pricer.price_asian_option(S, K, T, r, sigma, n_monitoring=63, option_type='call')
    print(f"\nAsian Option Pricing:")
    print(f"Call price: {asian_result['price']:.4f}")
    
    # Barrier option
    barrier_result = mc_pricer.price_barrier_option(S, K, T, r, sigma, barrier=110, 
                                                   option_type='call', barrier_type='up_and_out')
    print(f"\nBarrier Option Pricing:")
    print(f"Call price: {barrier_result['price']:.4f}")
    print(f"Barrier hit rate: {barrier_result['barrier_hit_rate']:.2%}")

def test_risk_metrics():
    """Test risk metrics calculation"""
    # Generate sample returns
    np.random.seed(42)
    returns = np.random.normal(0.001, 0.02, 1000)  # Daily returns
    
    print(f"\nRisk Metrics:")
    print(f"VaR (5%): {RiskMetrics.var_historical(returns, 0.05):.4f}")
    print(f"CVaR (5%): {RiskMetrics.cvar_historical(returns, 0.05):.4f}")
    print(f"Sharpe ratio: {RiskMetrics.sharpe_ratio(returns):.4f}")
    print(f"Sortino ratio: {RiskMetrics.sortino_ratio(returns):.4f}")
    
    # Calculate maximum drawdown
    prices = np.cumprod(1 + returns)
    dd_result = RiskMetrics.maximum_drawdown(prices)
    print(f"Maximum drawdown: {dd_result['max_drawdown']:.4f}")

def test_portfolio_optimization():
    """Test portfolio optimization"""
    # Generate sample returns for 5 assets
    np.random.seed(42)
    n_assets = 5
    n_periods = 1000
    returns = np.random.multivariate_normal(
        mean=[0.001, 0.0015, 0.0008, 0.0012, 0.0009],
        cov=np.array([
            [0.0004, 0.0002, 0.0001, 0.00015, 0.00012],
            [0.0002, 0.0006, 0.00015, 0.0002, 0.00018],
            [0.0001, 0.00015, 0.0003, 0.0001, 0.00008],
            [0.00015, 0.0002, 0.0001, 0.0005, 0.0002],
            [0.00012, 0.00018, 0.00008, 0.0002, 0.0004]
        ]),
        size=n_periods
    )
    
    # Portfolio optimization
    optimizer = PortfolioOptimizer(returns)
    
    # Efficient frontier
    frontier = optimizer.efficient_frontier(n_portfolios=100)
    print(f"\nPortfolio Optimization:")
    print(f"Efficient frontier - Min volatility: {np.min(frontier['volatilities']):.4f}")
    print(f"Efficient frontier - Max return: {np.max(frontier['returns']):.4f}")
    
    # Optimal portfolio
    optimal = optimizer.optimal_portfolio(risk_aversion=2.0)
    print(f"Optimal portfolio weights: {optimal['weights']}")
    print(f"Optimal portfolio return: {optimal['return']:.4f}")
    print(f"Optimal portfolio volatility: {optimal['volatility']:.4f}")
    print(f"Optimal portfolio Sharpe ratio: {optimal['sharpe_ratio']:.4f}")
    
    # Black-Litterman
    market_caps = np.array([1000, 800, 600, 400, 200])
    views = {'0': 0.0015, '1': 0.0005}  # Views on first two assets
    bl_result = optimizer.black_litterman(market_caps, risk_aversion=3.0, views=views)
    print(f"\nBlack-Litterman weights: {bl_result['weights']}")
    print(f"Black-Litterman return: {bl_result['return']:.4f}")
    print(f"Black-Litterman volatility: {bl_result['volatility']:.4f}")

if __name__ == "__main__":
    test_stochastic_processes()
    test_option_pricing()
    test_risk_metrics()
    test_portfolio_optimization()

@log_function_calls
def sharpe_ratio(returns: np.ndarray, risk_free_rate: float = 0.02) -> float:
    """Calculate Sharpe ratio"""
    if len(returns) == 0 or np.std(returns) == 0:
        return 0.0
    
    excess_returns = returns - risk_free_rate / 252
    sharpe = np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252)
    
    logger.info(f"Sharpe ratio calculated: {sharpe:.4f}")
    return sharpe

@log_function_calls
def calculate_hurst_exponent(series: np.ndarray) -> float:
    """Calculate Hurst exponent for mean reversion detection"""
    try:
        if len(series) < 10:
            return 0.5
        
        # Remove NaN values
        series = series[~np.isnan(series)]
        
        if len(series) < 10:
            return 0.5
        
        # Calculate Hurst exponent using R/S analysis
        n = len(series)
        lags = range(2, min(n//4, 50))
        rs_values = []
        
        for lag in lags:
            rs_val = _calculate_rs_statistic(series, lag)
            if rs_val > 0:
                rs_values.append(rs_val)
        
        if len(rs_values) < 2:
            return 0.5
        
        # Simple linear regression
        log_lags = np.log(lags[:len(rs_values)])
        log_rs = np.log(rs_values)
        
        hurst = np.polyfit(log_lags, log_rs, 1)[0]
        hurst = max(0, min(1, hurst))  # Clamp between 0 and 1
        
        logger.info(f"Hurst exponent calculated: {hurst:.4f}")
        return hurst
        
    except Exception as e:
        logger.warning(f"Error calculating Hurst exponent: {e}")
        return 0.5

@log_function_calls
def check_cointegration(series1: np.ndarray, series2: np.ndarray, significance_level: float = 0.05) -> Dict:
    """Check cointegration between two series"""
    try:
        from statsmodels.tsa.stattools import coint
        
        if len(series1) != len(series2) or len(series1) < 10:
            return {"is_cointegrated": False, "p_value": 1.0, "statistic": 0.0}
        
        # Remove NaN values
        mask = ~(np.isnan(series1) | np.isnan(series2))
        series1_clean = series1[mask]
        series2_clean = series2[mask]
        
        if len(series1_clean) < 10:
            return {"is_cointegrated": False, "p_value": 1.0, "statistic": 0.0}
        
        # Perform cointegration test
        statistic, p_value, critical_values = coint(series1_clean, series2_clean)
        
        is_cointegrated = p_value < significance_level
        
        result = {
            "is_cointegrated": is_cointegrated,
            "p_value": p_value,
            "statistic": statistic,
            "critical_values": critical_values
        }
        
        logger.info(f"Cointegration test: p_value={p_value:.4f}, is_cointegrated={is_cointegrated}")
        return result
        
    except Exception as e:
        logger.warning(f"Error checking cointegration: {e}")
        return {"is_cointegrated": False, "p_value": 1.0, "statistic": 0.0}

def _calculate_rs_statistic(series: np.ndarray, lag: int) -> float:
    """Calculate R/S statistic for Hurst exponent"""
    n = len(series)
    rs_values = []
    
    for i in range(0, n - lag, lag):
        segment = series[i:i + lag]
        if len(segment) < 2:
            continue
        
        # Calculate mean
        mean_val = np.mean(segment)
        
        # Calculate cumulative deviations
        deviations = segment - mean_val
        cumulative_deviations = np.cumsum(deviations)
        
        # Calculate range
        R = np.max(cumulative_deviations) - np.min(cumulative_deviations)
        
        # Calculate standard deviation
        S = np.std(segment)
        
        if S > 0:
            rs_values.append(R / S)
    
    return np.mean(rs_values) if rs_values else 1.0

@log_function_calls
def max_drawdown(returns: np.ndarray) -> float:
    """Calculate maximum drawdown"""
    if len(returns) == 0:
        return 0.0
    
    cumulative = np.cumprod(1 + returns)
    running_max = np.maximum.accumulate(cumulative)
    drawdown = (cumulative - running_max) / running_max
    
    max_dd = np.min(drawdown)
    logger.info(f"Maximum drawdown calculated: {max_dd:.4f}")
    return max_dd

@log_function_calls
def calculate_half_life(series: np.ndarray) -> float:
    """Calculate half-life of mean reversion"""
    try:
        if len(series) < 10:
            return 0.0
        
        # Remove NaN values
        series = series[~np.isnan(series)]
        
        if len(series) < 10:
            return 0.0
        
        # Calculate first differences
        diff = np.diff(series)
        
        # Calculate lagged series
        lagged = series[:-1]
        
        # Perform regression: diff = alpha + beta * lagged
        if len(diff) != len(lagged):
            return 0.0
        
        # Simple linear regression
        beta = np.corrcoef(diff, lagged)[0, 1] * np.std(diff) / np.std(lagged)
        
        # Calculate half-life
        if beta >= 0:
            return 0.0
        
        half_life = -np.log(2) / np.log(1 + beta)
        half_life = max(0, half_life)  # Ensure non-negative
        
        logger.info(f"Half-life calculated: {half_life:.2f}")
        return half_life
        
    except Exception as e:
        logger.warning(f"Error calculating half-life: {e}")
        return 0.0

@log_function_calls
def calculate_var_cvar(returns: np.ndarray, confidence_level: float = 0.05) -> Tuple[float, float]:
    """Calculate VaR and CVaR"""
    if len(returns) == 0:
        return 0.0, 0.0
    
    var = np.percentile(returns, confidence_level * 100)
    cvar = returns[returns <= var].mean()
    
    logger.info(f"VaR: {var:.4f}, CVaR: {cvar:.4f}")
    return var, cvar

@dataclass
class CointegrationResult:
    """Result of cointegration test"""
    is_cointegrated: bool
    p_value: float
    statistic: float
    critical_values: Dict[str, float]
    half_life: float = 0.0
    hurst_exponent: float = 0.5

@log_function_calls
def kelly_criterion(win_rate: float, avg_win: float, avg_loss: float) -> float:
    """Calculate Kelly criterion for position sizing"""
    if avg_loss == 0 or win_rate <= 0 or win_rate >= 1:
        return 0.0
    
    kelly = (win_rate * avg_win - (1 - win_rate) * avg_loss) / avg_loss
    kelly = max(0, min(1, kelly))  # Clamp between 0 and 1
    
    logger.info(f"Kelly criterion calculated: {kelly:.4f}")
    return kelly
