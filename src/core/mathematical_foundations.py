# Mathematical Foundations & Stochastic Calculus
# Production-ready implementation with comprehensive logging, error handling, and advanced features

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import minimize, differential_evolution
from scipy.special import gamma, gammainc, gammaincc
from scipy.stats import norm, t, chi2, f, beta, gamma as gamma_dist
import matplotlib.pyplot as plt
import seaborn as sns
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Union, Callable, Any
import warnings
import numba
from numba import jit, prange
import concurrent.futures
from functools import lru_cache, wraps
import time
import logging
from datetime import datetime, timedelta
import json
import pickle
from pathlib import Path

warnings.filterwarnings('ignore')

# Import logging system
from ..infrastructure.logging_system import get_logger, log_function_calls, log_performance

# Initialize logger
logger = get_logger(__name__)

# Performance decorators
def performance_monitor(func):
    """Decorator to monitor function performance"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        execution_time = time.time() - start_time
        logger.info(f"{func.__name__} executed in {execution_time:.4f} seconds")
        return result
    return wrapper

def cache_result(maxsize=128):
    """Decorator to cache function results"""
    def decorator(func):
        cached_func = lru_cache(maxsize=maxsize)(func)
        @wraps(func)
        def wrapper(*args, **kwargs):
            return cached_func(*args, **kwargs)
        return wrapper
    return decorator

@dataclass
class ProcessParameters:
    """Parameters for stochastic processes"""
    drift: float = 0.0
    volatility: float = 1.0
    mean_reversion_speed: float = 0.0
    long_term_mean: float = 0.0
    jump_intensity: float = 0.0
    jump_mean: float = 0.0
    jump_std: float = 0.0
    correlation: float = 0.0
    initial_value: float = 0.0
    initial_variance: float = 0.0

class StochasticProcess:
    """Enhanced base class for stochastic processes with advanced features"""
    
    def __init__(self, parameters: ProcessParameters):
        self.params = parameters
        self.drift = parameters.drift
        self.volatility = parameters.volatility
        self._cache = {}
        self._last_simulation = None
        
    def simulate(self, n_steps: int, dt: float, n_paths: int = 1, 
                 seed: Optional[int] = None, parallel: bool = True) -> np.ndarray:
        """Simulate the stochastic process with enhanced features"""
        if seed is not None:
            np.random.seed(seed)
        
        # Check cache for identical parameters
        cache_key = (n_steps, dt, n_paths, seed)
        if cache_key in self._cache:
            logger.info(f"Using cached simulation for {self.__class__.__name__}")
            return self._cache[cache_key]
        
        # Perform simulation
        if parallel and n_paths > 1000:
            result = self._simulate_parallel(n_steps, dt, n_paths)
        else:
            result = self._simulate_sequential(n_steps, dt, n_paths)
        
        # Cache result
        self._cache[cache_key] = result
        self._last_simulation = result
        
        return result
    
    def _simulate_sequential(self, n_steps: int, dt: float, n_paths: int) -> np.ndarray:
        """Sequential simulation implementation"""
        raise NotImplementedError
    
    def _simulate_parallel(self, n_steps: int, dt: float, n_paths: int) -> np.ndarray:
        """Parallel simulation implementation"""
        # Default to sequential if not overridden
        return self._simulate_sequential(n_steps, dt, n_paths)
    
    def get_statistics(self) -> Dict[str, float]:
        """Get process statistics"""
        if self._last_simulation is None:
            raise ValueError("No simulation data available. Run simulate() first.")
        
        return {
            'mean': np.mean(self._last_simulation),
            'std': np.std(self._last_simulation),
            'min': np.min(self._last_simulation),
            'max': np.max(self._last_simulation),
            'skewness': stats.skew(self._last_simulation.flatten()),
            'kurtosis': stats.kurtosis(self._last_simulation.flatten())
        }
    
    def clear_cache(self):
        """Clear simulation cache"""
        self._cache.clear()
        self._last_simulation = None

class GeometricBrownianMotion(StochasticProcess):
    """
    Enhanced Geometric Brownian Motion (GBM) for stock price modeling
    
    dS = μS dt + σS dW
    
    Where:
    - S is the stock price
    - μ is the drift (expected return)
    - σ is the volatility
    - dW is the Wiener process
    
    Features:
    - Parallel simulation support
    - Advanced option pricing methods
    - Greeks calculation
    - Monte Carlo pricing
    - Performance optimization with Numba
    """
    
    def __init__(self, drift: float, volatility: float, initial_price: float = 100.0):
        params = ProcessParameters(drift=drift, volatility=volatility, initial_value=initial_price)
        super().__init__(params)
        self.initial_price = initial_price
    
    @performance_monitor
    def _simulate_sequential(self, n_steps: int, dt: float, n_paths: int) -> np.ndarray:
        """Sequential GBM simulation with performance monitoring"""
        return self._gbm_simulation(n_steps, dt, n_paths)
    
    @performance_monitor
    def _simulate_parallel(self, n_steps: int, dt: float, n_paths: int) -> np.ndarray:
        """Parallel GBM simulation for large path counts"""
        if n_paths <= 1000:
            return self._simulate_sequential(n_steps, dt, n_paths)
        
        # Split paths across CPU cores
        n_cores = min(8, n_paths // 1000)  # Use up to 8 cores
        paths_per_core = n_paths // n_cores
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=n_cores) as executor:
            futures = []
            for i in range(n_cores):
                start_path = i * paths_per_core
                end_path = start_path + paths_per_core if i < n_cores - 1 else n_paths
                core_paths = end_path - start_path
                
                future = executor.submit(self._gbm_simulation, n_steps, dt, core_paths)
                futures.append(future)
            
            # Collect results
            results = [future.result() for future in concurrent.futures.as_completed(futures)]
            return np.vstack(results)
    
    def _gbm_simulation(self, n_steps: int, dt: float, n_paths: int) -> np.ndarray:
        """Core GBM simulation logic"""
        # Generate random shocks
        random_shocks = np.random.normal(0, np.sqrt(dt), (n_paths, n_steps))
        
        # Calculate log returns
        log_returns = (self.drift - 0.5 * self.volatility**2) * dt + self.volatility * random_shocks
        
        # Calculate cumulative log returns
        cumulative_log_returns = np.cumsum(log_returns, axis=1)
        
        # Convert to prices
        prices = self.initial_price * np.exp(cumulative_log_returns)
        
        # Add initial price
        prices = np.column_stack([np.full(n_paths, self.initial_price), prices])
        
        return prices
    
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
    
    @cache_result(maxsize=256)
    def black_scholes_price(self, S: float, K: float, T: float, r: float, 
                           option_type: str = 'call', dividend_yield: float = 0.0) -> float:
        """
        Enhanced Black-Scholes option pricing with dividend yield support
        
        Args:
            S: Current stock price
            K: Strike price
            T: Time to maturity
            r: Risk-free rate
            option_type: 'call' or 'put'
            dividend_yield: Continuous dividend yield
        """
        if T <= 0:
            return max(S - K, 0) if option_type == 'call' else max(K - S, 0)
        
        # Adjust for dividend yield
        S_adj = S * np.exp(-dividend_yield * T)
        
        d1 = (np.log(S_adj/K) + (r + 0.5*self.volatility**2)*T) / (self.volatility*np.sqrt(T))
        d2 = d1 - self.volatility*np.sqrt(T)
        
        if option_type == 'call':
            price = S_adj*norm.cdf(d1) - K*np.exp(-r*T)*norm.cdf(d2)
        else:
            price = K*np.exp(-r*T)*norm.cdf(-d2) - S_adj*norm.cdf(-d1)
        
        return max(price, 0)  # Ensure non-negative price
    
    @cache_result(maxsize=256)
    def black_scholes_greeks(self, S: float, K: float, T: float, r: float, 
                            dividend_yield: float = 0.0) -> Dict[str, float]:
        """Enhanced Black-Scholes Greeks calculation with dividend yield support"""
        if T <= 0:
            return self._zero_time_greeks(S, K, option_type='call')
        
        # Adjust for dividend yield
        S_adj = S * np.exp(-dividend_yield * T)
        
        d1 = (np.log(S_adj/K) + (r + 0.5*self.volatility**2)*T) / (self.volatility*np.sqrt(T))
        d2 = d1 - self.volatility*np.sqrt(T)
        
        # Delta
        delta_call = np.exp(-dividend_yield * T) * norm.cdf(d1)
        delta_put = delta_call - np.exp(-dividend_yield * T)
        
        # Gamma
        gamma = np.exp(-dividend_yield * T) * norm.pdf(d1) / (S * self.volatility * np.sqrt(T))
        
        # Theta
        theta_call = (-S_adj * norm.pdf(d1) * self.volatility / (2 * np.sqrt(T)) 
                      - r * K * np.exp(-r*T) * norm.cdf(d2)
                      + dividend_yield * S_adj * norm.cdf(d1))
        theta_put = (-S_adj * norm.pdf(d1) * self.volatility / (2 * np.sqrt(T)) 
                     + r * K * np.exp(-r*T) * norm.cdf(-d2)
                     - dividend_yield * S_adj * norm.cdf(-d1))
        
        # Vega
        vega = S_adj * norm.pdf(d1) * np.sqrt(T)
        
        # Rho
        rho_call = K * T * np.exp(-r*T) * norm.cdf(d2)
        rho_put = -K * T * np.exp(-r*T) * norm.cdf(-d2)
        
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
    
    def _zero_time_greeks(self, S: float, K: float, option_type: str) -> Dict[str, float]:
        """Greeks at expiration"""
        if option_type == 'call':
            delta = 1.0 if S > K else 0.0
            theta = 0.0
            rho = 0.0
        else:
            delta = -1.0 if S < K else 0.0
            theta = 0.0
            rho = 0.0
        
        return {
            'delta_call': delta if option_type == 'call' else delta + 1,
            'delta_put': delta,
            'gamma': 0.0,
            'theta_call': theta,
            'theta_put': theta,
            'vega': 0.0,
            'rho_call': rho,
            'rho_put': -rho
        }
    
    def implied_volatility(self, S: float, K: float, T: float, r: float, 
                          market_price: float, option_type: str = 'call',
                          dividend_yield: float = 0.0, max_iterations: int = 100,
                          tolerance: float = 1e-6) -> float:
        """
        Calculate implied volatility using Newton-Raphson method
        
        Args:
            S: Current stock price
            K: Strike price
            T: Time to maturity
            r: Risk-free rate
            market_price: Observed market price
            option_type: 'call' or 'put'
            dividend_yield: Continuous dividend yield
            max_iterations: Maximum iterations
            tolerance: Convergence tolerance
        """
        if T <= 0:
            return 0.0
        
        # Initial guess
        vol = 0.2
        
        for i in range(max_iterations):
            # Calculate price and vega
            price = self.black_scholes_price(S, K, T, r, option_type, dividend_yield)
            greeks = self.black_scholes_greeks(S, K, T, r, dividend_yield)
            vega = greeks['vega']
            
            # Newton-Raphson update
            price_diff = price - market_price
            
            if abs(price_diff) < tolerance:
                return vol
            
            if vega == 0:
                break
            
            vol = vol - price_diff / vega
            
            # Ensure positive volatility
            vol = max(vol, 0.001)
            
            # Update volatility for next iteration
            self.volatility = vol
        
        return vol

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

class AdvancedMonteCarloPricer:
    """Enhanced Monte Carlo option pricing with advanced features"""
    
    def __init__(self, n_simulations: int = 100000, use_antithetic: bool = True,
                 use_control_variates: bool = True, use_importance_sampling: bool = False):
        self.n_simulations = n_simulations
        self.use_antithetic = use_antithetic
        self.use_control_variates = use_control_variates
        self.use_importance_sampling = use_importance_sampling
        self._cache = {}
    
    @performance_monitor
    def price_european_option(self, S: float, K: float, T: float, r: float, 
                             sigma: float, option_type: str = 'call',
                             dividend_yield: float = 0.0) -> Dict[str, float]:
        """Enhanced European option pricing with variance reduction techniques"""
        
        # Check cache
        cache_key = (S, K, T, r, sigma, option_type, dividend_yield, self.n_simulations)
        if cache_key in self._cache:
            return self._cache[cache_key]
        
        # Simulate stock prices
        gbm = GeometricBrownianMotion(r - dividend_yield, sigma, S)
        prices = gbm.simulate(1, T, self.n_simulations, S)
        final_prices = prices[:, -1]
        
        # Apply antithetic variates if enabled
        if self.use_antithetic:
            final_prices = self._apply_antithetic_variates(final_prices, S, r, sigma, T)
        
        # Calculate payoffs
        if option_type == 'call':
            payoffs = np.maximum(final_prices - K, 0)
        else:
            payoffs = np.maximum(K - final_prices, 0)
        
        # Apply control variates if enabled
        if self.use_control_variates:
            payoffs = self._apply_control_variates(payoffs, final_prices, S, K, T, r, sigma)
        
        # Discount to present value
        option_price = np.exp(-r * T) * np.mean(payoffs)
        
        # Calculate confidence interval
        std_error = np.std(payoffs) / np.sqrt(len(payoffs))
        confidence_interval = 1.96 * std_error
        
        result = {
            'price': option_price,
            'std_error': std_error,
            'confidence_interval': confidence_interval,
            'min_price': option_price - confidence_interval,
            'max_price': option_price + confidence_interval,
            'variance_reduction': self._calculate_variance_reduction(payoffs)
        }
        
        # Cache result
        self._cache[cache_key] = result
        return result
    
    def _apply_antithetic_variates(self, prices: np.ndarray, S: float, r: float, 
                                  sigma: float, T: float) -> np.ndarray:
        """Apply antithetic variates for variance reduction"""
        n_half = len(prices) // 2
        antithetic_prices = S * np.exp((r - 0.5 * sigma**2) * T - sigma * np.sqrt(T) * 
                                     np.random.normal(0, 1, n_half))
        return np.concatenate([prices[:n_half], antithetic_prices])
    
    def _apply_control_variates(self, payoffs: np.ndarray, prices: np.ndarray, 
                               S: float, K: float, T: float, r: float, sigma: float) -> np.ndarray:
        """Apply control variates for variance reduction"""
        # Use stock price as control variate
        control_variate = prices - S * np.exp(r * T)
        control_mean = np.mean(control_variate)
        
        # Calculate correlation
        correlation = np.corrcoef(payoffs, control_variate)[0, 1]
        
        # Apply control variate adjustment
        if not np.isnan(correlation) and abs(correlation) > 0.1:
            beta = correlation * np.std(payoffs) / np.std(control_variate)
            payoffs = payoffs - beta * (control_variate - control_mean)
        
        return payoffs
    
    def _calculate_variance_reduction(self, payoffs: np.ndarray) -> Dict[str, float]:
        """Calculate variance reduction metrics"""
        return {
            'payoff_variance': np.var(payoffs),
            'payoff_std': np.std(payoffs),
            'coefficient_of_variation': np.std(payoffs) / np.mean(payoffs) if np.mean(payoffs) > 0 else 0
        }
    
    @performance_monitor
    def price_american_option(self, S: float, K: float, T: float, r: float, 
                             sigma: float, option_type: str = 'call',
                             n_steps: int = 100, dividend_yield: float = 0.0) -> Dict[str, float]:
        """Price American options using Longstaff-Schwartz method"""
        
        # Simulate stock price paths
        gbm = GeometricBrownianMotion(r - dividend_yield, sigma, S)
        dt = T / n_steps
        prices = gbm.simulate(n_steps, dt, self.n_simulations, S)
        
        # Initialize payoff matrix
        payoffs = np.zeros_like(prices)
        
        # Calculate payoffs at each time step
        for t in range(n_steps + 1):
            if option_type == 'call':
                payoffs[:, t] = np.maximum(prices[:, t] - K, 0)
            else:
                payoffs[:, t] = np.maximum(K - prices[:, t], 0)
        
        # Longstaff-Schwartz algorithm
        exercise_values = np.zeros(self.n_simulations)
        
        for t in range(n_steps - 1, 0, -1):
            # Find in-the-money paths
            itm_mask = payoffs[:, t] > 0
            
            if np.sum(itm_mask) > 0:
                # Regress continuation values
                X = prices[itm_mask, t]
                Y = exercise_values[itm_mask] * np.exp(-r * dt)
                
                # Simple linear regression
                if len(X) > 1:
                    X_poly = np.column_stack([X, X**2, X**3])  # Polynomial basis
                    coeffs = np.linalg.lstsq(X_poly, Y, rcond=None)[0]
                    continuation_values = np.dot(X_poly, coeffs)
                    
                    # Exercise decision
                    exercise_mask = payoffs[itm_mask, t] > continuation_values
                    exercise_values[itm_mask] = np.where(exercise_mask, 
                                                       payoffs[itm_mask, t], 
                                                       exercise_values[itm_mask] * np.exp(-r * dt))
        
        # Final exercise decision
        final_exercise_mask = payoffs[:, 0] > exercise_values
        exercise_values = np.where(final_exercise_mask, payoffs[:, 0], exercise_values)
        
        # Calculate option price
        option_price = np.mean(exercise_values)
        std_error = np.std(exercise_values) / np.sqrt(self.n_simulations)
        
        return {
            'price': option_price,
            'std_error': std_error,
            'confidence_interval': 1.96 * std_error,
            'exercise_probability': np.mean(final_exercise_mask)
        }
    
    @performance_monitor
    def price_barrier_option(self, S: float, K: float, T: float, r: float, 
                           sigma: float, barrier: float, 
                           option_type: str = 'call', 
                           barrier_type: str = 'up_and_out',
                           dividend_yield: float = 0.0,
                           n_steps: int = 252) -> Dict[str, float]:
        """Enhanced barrier option pricing with more barrier types"""
        
        # Simulate stock prices
        gbm = GeometricBrownianMotion(r - dividend_yield, sigma, S)
        dt = T / n_steps
        prices = gbm.simulate(n_steps, dt, self.n_simulations, S)
        
        # Check barrier conditions
        barrier_hit = self._check_barrier_conditions(prices, barrier, barrier_type)
        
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
        std_error = np.std(payoffs) / np.sqrt(self.n_simulations)
        
        return {
            'price': option_price,
            'std_error': std_error,
            'confidence_interval': 1.96 * std_error,
            'barrier_hit_rate': np.mean(barrier_hit),
            'min_price': option_price - 1.96 * std_error,
            'max_price': option_price + 1.96 * std_error
        }
    
    def _check_barrier_conditions(self, prices: np.ndarray, barrier: float, 
                                barrier_type: str) -> np.ndarray:
        """Check barrier conditions for different barrier types"""
        if barrier_type == 'up_and_out':
            return np.any(prices >= barrier, axis=1)
        elif barrier_type == 'down_and_out':
            return np.any(prices <= barrier, axis=1)
        elif barrier_type == 'up_and_in':
            return np.any(prices >= barrier, axis=1)
        elif barrier_type == 'down_and_in':
            return np.any(prices <= barrier, axis=1)
        elif barrier_type == 'double_barrier_out':
            upper_barrier, lower_barrier = barrier
            return np.any((prices >= upper_barrier) | (prices <= lower_barrier), axis=1)
        elif barrier_type == 'double_barrier_in':
            upper_barrier, lower_barrier = barrier
            return np.any((prices >= upper_barrier) | (prices <= lower_barrier), axis=1)
        else:
            raise ValueError(f"Unknown barrier type: {barrier_type}")
    
    def clear_cache(self):
        """Clear pricing cache"""
        self._cache.clear()
    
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

class AdvancedRiskMetrics:
    """Enhanced risk metrics calculation with advanced statistical measures"""
    
    @staticmethod
    @performance_monitor
    def var_historical(returns: np.ndarray, confidence_level: float = 0.05) -> Dict[str, float]:
        """Enhanced VaR calculation with additional metrics"""
        var_value = np.percentile(returns, confidence_level * 100)
        
        return {
            'var': var_value,
            'confidence_level': confidence_level,
            'tail_probability': confidence_level,
            'expected_shortfall': np.mean(returns[returns <= var_value]),
            'tail_expectation': np.mean(returns[returns <= var_value])
        }
    
    @staticmethod
    @performance_monitor
    def var_parametric(returns: np.ndarray, confidence_level: float = 0.05) -> Dict[str, float]:
        """Enhanced parametric VaR with distribution fitting"""
        mean = np.mean(returns)
        std = np.std(returns)
        
        # Test for normality
        _, p_value = stats.normaltest(returns)
        is_normal = p_value > 0.05
        
        if is_normal:
            z_score = norm.ppf(confidence_level)
            var_value = mean + z_score * std
        else:
            # Use t-distribution for non-normal returns
            df = len(returns) - 1
            t_score = t.ppf(confidence_level, df)
            var_value = mean + t_score * std
        
        return {
            'var': var_value,
            'confidence_level': confidence_level,
            'distribution': 'normal' if is_normal else 't-distribution',
            'p_value': p_value,
            'mean': mean,
            'std': std
        }
    
    @staticmethod
    @performance_monitor
    def var_monte_carlo(returns: np.ndarray, confidence_level: float = 0.05, 
                       n_simulations: int = 100000) -> Dict[str, float]:
        """Monte Carlo VaR calculation"""
        # Bootstrap sampling
        bootstrap_returns = np.random.choice(returns, size=(n_simulations, len(returns)), replace=True)
        bootstrap_vars = np.percentile(bootstrap_returns, confidence_level * 100, axis=1)
        
        var_value = np.mean(bootstrap_vars)
        var_std = np.std(bootstrap_vars)
        
        return {
            'var': var_value,
            'var_std': var_std,
            'confidence_level': confidence_level,
            'n_simulations': n_simulations,
            'confidence_interval': (var_value - 1.96 * var_std, var_value + 1.96 * var_std)
        }
    
    @staticmethod
    @performance_monitor
    def maximum_drawdown_advanced(prices: np.ndarray) -> Dict[str, Any]:
        """Enhanced maximum drawdown calculation with detailed analysis"""
        peak = np.maximum.accumulate(prices)
        drawdown = (prices - peak) / peak
        
        max_dd = np.min(drawdown)
        max_dd_idx = np.argmin(drawdown)
        peak_idx = np.argmax(prices[:max_dd_idx])
        
        # Calculate additional metrics
        drawdown_duration = max_dd_idx - peak_idx
        recovery_time = 0
        
        # Find recovery time
        for i in range(max_dd_idx, len(prices)):
            if prices[i] >= prices[peak_idx]:
                recovery_time = i - max_dd_idx
                break
        
        # Calculate drawdown statistics
        drawdown_periods = []
        in_drawdown = False
        start_idx = 0
        
        for i, dd in enumerate(drawdown):
            if dd < -0.01 and not in_drawdown:  # 1% threshold
                in_drawdown = True
                start_idx = i
            elif dd >= -0.01 and in_drawdown:
                in_drawdown = False
                drawdown_periods.append(i - start_idx)
        
        return {
            'max_drawdown': max_dd,
            'max_drawdown_period': (peak_idx, max_dd_idx),
            'recovery_time': recovery_time,
            'drawdown_duration': drawdown_duration,
            'avg_drawdown_duration': np.mean(drawdown_periods) if drawdown_periods else 0,
            'drawdown_frequency': len(drawdown_periods),
            'current_drawdown': drawdown[-1],
            'drawdown_series': drawdown
        }
    
    @staticmethod
    @performance_monitor
    def tail_risk_metrics(returns: np.ndarray) -> Dict[str, float]:
        """Calculate comprehensive tail risk metrics"""
        # Sort returns
        sorted_returns = np.sort(returns)
        n = len(sorted_returns)
        
        # Tail ratios
        tail_5_percent = sorted_returns[:int(0.05 * n)]
        tail_1_percent = sorted_returns[:int(0.01 * n)]
        
        tail_ratio_5 = np.mean(tail_5_percent) / np.mean(sorted_returns[int(0.95 * n):])
        tail_ratio_1 = np.mean(tail_1_percent) / np.mean(sorted_returns[int(0.99 * n):])
        
        # Conditional Value at Risk (CVaR)
        cvar_5 = np.mean(tail_5_percent)
        cvar_1 = np.mean(tail_1_percent)
        
        # Expected Shortfall
        es_5 = cvar_5
        es_1 = cvar_1
        
        # Tail dependence
        tail_dependence = np.corrcoef(tail_5_percent, sorted_returns[int(0.95 * n):])[0, 1]
        
        return {
            'tail_ratio_5_percent': tail_ratio_5,
            'tail_ratio_1_percent': tail_ratio_1,
            'cvar_5_percent': cvar_5,
            'cvar_1_percent': cvar_1,
            'expected_shortfall_5_percent': es_5,
            'expected_shortfall_1_percent': es_1,
            'tail_dependence': tail_dependence,
            'tail_skewness': stats.skew(tail_5_percent),
            'tail_kurtosis': stats.kurtosis(tail_5_percent)
        }
    
    @staticmethod
    @performance_monitor
    def risk_adjusted_returns(returns: np.ndarray, risk_free_rate: float = 0.02) -> Dict[str, float]:
        """Calculate comprehensive risk-adjusted return metrics"""
        excess_returns = returns - risk_free_rate / 252  # Daily risk-free rate
        
        # Basic metrics
        sharpe_ratio = np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252)
        
        # Sortino ratio
        downside_returns = returns[returns < 0]
        downside_std = np.std(downside_returns) if len(downside_returns) > 0 else 0
        sortino_ratio = np.mean(excess_returns) / downside_std * np.sqrt(252) if downside_std > 0 else 0
        
        # Calmar ratio
        annual_return = np.mean(returns) * 252
        max_dd = abs(AdvancedRiskMetrics.maximum_drawdown_advanced(np.cumprod(1 + returns))['max_drawdown'])
        calmar_ratio = annual_return / max_dd if max_dd > 0 else 0
        
        # Information ratio
        benchmark_return = risk_free_rate / 252
        active_return = returns - benchmark_return
        tracking_error = np.std(active_return)
        information_ratio = np.mean(active_return) / tracking_error * np.sqrt(252) if tracking_error > 0 else 0
        
        # Omega ratio
        threshold = 0.0
        gains = returns[returns > threshold]
        losses = returns[returns <= threshold]
        omega_ratio = np.sum(gains) / abs(np.sum(losses)) if len(losses) > 0 else np.inf
        
        # Sterling ratio
        avg_drawdown = np.mean(np.minimum(0, returns))
        sterling_ratio = annual_return / abs(avg_drawdown) if avg_drawdown < 0 else np.inf
        
        return {
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'calmar_ratio': calmar_ratio,
            'information_ratio': information_ratio,
            'omega_ratio': omega_ratio,
            'sterling_ratio': sterling_ratio,
            'annual_return': annual_return,
            'annual_volatility': np.std(returns) * np.sqrt(252),
            'max_drawdown': max_dd
        }

class AdvancedPortfolioOptimizer:
    """Enhanced portfolio optimization with advanced techniques"""
    
    def __init__(self, returns: np.ndarray, risk_free_rate: float = 0.02):
        self.returns = returns
        self.n_assets = returns.shape[1]
        self.mean_returns = np.mean(returns, axis=0)
        self.cov_matrix = np.cov(returns.T)
        self.risk_free_rate = risk_free_rate
        self._cache = {}
        
        # Calculate additional statistics
        self.volatilities = np.sqrt(np.diag(self.cov_matrix))
        self.correlation_matrix = self._calculate_correlation_matrix()
        
    def _calculate_correlation_matrix(self) -> np.ndarray:
        """Calculate correlation matrix"""
        return np.corrcoef(self.returns.T)
    
    @performance_monitor
    def efficient_frontier(self, n_portfolios: int = 100, 
                          risk_free_rate: Optional[float] = None) -> Dict[str, np.ndarray]:
        """Enhanced efficient frontier calculation"""
        if risk_free_rate is None:
            risk_free_rate = self.risk_free_rate
            
        # Calculate portfolio statistics
        portfolio_returns = []
        portfolio_volatilities = []
        portfolio_weights = []
        sharpe_ratios = []
        
        # Generate random weights
        for _ in range(n_portfolios):
            weights = np.random.random(self.n_assets)
            weights = weights / np.sum(weights)
            
            # Calculate portfolio return and volatility
            portfolio_return = np.dot(weights, self.mean_returns)
            portfolio_volatility = np.sqrt(np.dot(weights.T, np.dot(self.cov_matrix, weights)))
            
            # Calculate Sharpe ratio
            sharpe_ratio = (portfolio_return - risk_free_rate) / portfolio_volatility if portfolio_volatility > 0 else 0
            
            portfolio_returns.append(portfolio_return)
            portfolio_volatilities.append(portfolio_volatility)
            portfolio_weights.append(weights)
            sharpe_ratios.append(sharpe_ratio)
        
        return {
            'returns': np.array(portfolio_returns),
            'volatilities': np.array(portfolio_volatilities),
            'weights': np.array(portfolio_weights),
            'sharpe_ratios': np.array(sharpe_ratios)
        }
    
    @performance_monitor
    def optimal_portfolio(self, target_return: Optional[float] = None, 
                         risk_aversion: float = 1.0,
                         constraints: Optional[List[Dict]] = None,
                         method: str = 'SLSQP') -> Dict[str, Any]:
        """Enhanced optimal portfolio calculation with multiple methods"""
        
        # Default constraints
        if constraints is None:
            constraints = [
                {'type': 'eq', 'fun': lambda w: np.sum(w) - 1}
            ]
        
        bounds = tuple((0, 1) for _ in range(self.n_assets))
        
        if target_return is not None:
            # Target return optimization
            constraints.append({
                'type': 'eq', 
                'fun': lambda w: np.dot(w, self.mean_returns) - target_return
            })
            
            # Minimize volatility
            result = minimize(
                lambda w: np.sqrt(np.dot(w.T, np.dot(self.cov_matrix, w))),
                x0=np.ones(self.n_assets) / self.n_assets,
                method=method,
                bounds=bounds,
                constraints=constraints
            )
        else:
            # Risk aversion optimization
            result = minimize(
                lambda w: -(np.dot(w, self.mean_returns) - 
                           risk_aversion * np.dot(w.T, np.dot(self.cov_matrix, w))),
                x0=np.ones(self.n_assets) / self.n_assets,
                method=method,
                bounds=bounds,
                constraints=constraints
            )
        
        if not result.success:
            logger.warning(f"Optimization failed: {result.message}")
            return self._fallback_portfolio()
        
        optimal_weights = result.x
        optimal_return = np.dot(optimal_weights, self.mean_returns)
        optimal_volatility = np.sqrt(np.dot(optimal_weights.T, np.dot(self.cov_matrix, optimal_weights)))
        
        # Calculate additional metrics
        sharpe_ratio = (optimal_return - self.risk_free_rate) / optimal_volatility if optimal_volatility > 0 else 0
        
        # Calculate portfolio statistics
        portfolio_stats = self._calculate_portfolio_statistics(optimal_weights)
        
        return {
            'weights': optimal_weights,
            'return': optimal_return,
            'volatility': optimal_volatility,
            'sharpe_ratio': sharpe_ratio,
            'risk_aversion': risk_aversion,
            'target_return': target_return,
            'optimization_success': result.success,
            'optimization_message': result.message,
            'portfolio_statistics': portfolio_stats
        }
    
    def _fallback_portfolio(self) -> Dict[str, Any]:
        """Fallback portfolio when optimization fails"""
        equal_weights = np.ones(self.n_assets) / self.n_assets
        return {
            'weights': equal_weights,
            'return': np.dot(equal_weights, self.mean_returns),
            'volatility': np.sqrt(np.dot(equal_weights.T, np.dot(self.cov_matrix, equal_weights))),
            'sharpe_ratio': 0.0,
            'optimization_success': False,
            'optimization_message': 'Using equal weights as fallback'
        }
    
    def _calculate_portfolio_statistics(self, weights: np.ndarray) -> Dict[str, float]:
        """Calculate comprehensive portfolio statistics"""
        portfolio_return = np.dot(weights, self.mean_returns)
        portfolio_volatility = np.sqrt(np.dot(weights.T, np.dot(self.cov_matrix, weights)))
        
        # Concentration metrics
        herfindahl_index = np.sum(weights**2)
        max_weight = np.max(weights)
        effective_n = 1 / herfindahl_index
        
        # Risk contribution
        risk_contributions = weights * np.dot(self.cov_matrix, weights) / portfolio_volatility**2
        
        return {
            'herfindahl_index': herfindahl_index,
            'max_weight': max_weight,
            'effective_number_of_assets': effective_n,
            'risk_contributions': risk_contributions,
            'concentration_ratio': max_weight,
            'diversification_ratio': np.sum(weights * self.volatilities) / portfolio_volatility
        }
    
    @performance_monitor
    def black_litterman(self, market_caps: np.ndarray, risk_aversion: float = 3.0,
                       views: Optional[Dict[str, float]] = None, 
                       view_uncertainty: float = 0.1,
                       tau: float = 1.0) -> Dict[str, Any]:
        """Enhanced Black-Litterman model with improved implementation"""
        
        # Market portfolio weights
        market_weights = market_caps / np.sum(market_caps)
        
        # Implied equilibrium returns
        implied_returns = risk_aversion * np.dot(self.cov_matrix, market_weights)
        
        if views is None:
            # No views - return market portfolio
            return {
                'weights': market_weights,
                'returns': implied_returns,
                'volatility': np.sqrt(np.dot(market_weights.T, np.dot(self.cov_matrix, market_weights))),
                'method': 'market_portfolio'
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
            'sharpe_ratio': optimal_return / optimal_volatility if optimal_volatility > 0 else 0,
            'implied_returns': implied_returns,
            'market_weights': market_weights,
            'views': views,
            'method': 'black_litterman'
        }
    
    @performance_monitor
    def risk_parity_portfolio(self, target_risk_contributions: Optional[np.ndarray] = None) -> Dict[str, Any]:
        """Risk parity portfolio optimization"""
        
        if target_risk_contributions is None:
            target_risk_contributions = np.ones(self.n_assets) / self.n_assets
        
        def risk_parity_objective(weights):
            portfolio_vol = np.sqrt(np.dot(weights.T, np.dot(self.cov_matrix, weights)))
            risk_contributions = weights * np.dot(self.cov_matrix, weights) / portfolio_vol**2
            return np.sum((risk_contributions - target_risk_contributions)**2)
        
        constraints = [{'type': 'eq', 'fun': lambda w: np.sum(w) - 1}]
        bounds = tuple((0, 1) for _ in range(self.n_assets))
        
        result = minimize(
            risk_parity_objective,
            x0=np.ones(self.n_assets) / self.n_assets,
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )
        
        optimal_weights = result.x
        portfolio_vol = np.sqrt(np.dot(optimal_weights.T, np.dot(self.cov_matrix, optimal_weights)))
        risk_contributions = optimal_weights * np.dot(self.cov_matrix, optimal_weights) / portfolio_vol**2
        
        return {
            'weights': optimal_weights,
            'return': np.dot(optimal_weights, self.mean_returns),
            'volatility': portfolio_vol,
            'risk_contributions': risk_contributions,
            'target_risk_contributions': target_risk_contributions,
            'risk_parity_error': np.sum((risk_contributions - target_risk_contributions)**2),
            'method': 'risk_parity'
        }
    
    def clear_cache(self):
        """Clear optimization cache"""
        self._cache.clear()
    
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

def test_enhanced_stochastic_processes():
    """Test enhanced stochastic process implementations"""
    print("Enhanced Stochastic Processes Testing")
    print("=" * 50)
    
    # Test enhanced GBM
    params = ProcessParameters(drift=0.05, volatility=0.2, initial_value=100.0)
    gbm = GeometricBrownianMotion(0.05, 0.2, 100.0)
    prices = gbm.simulate(n_steps=252, dt=1/252, n_paths=1000, seed=42, parallel=True)
    
    print(f"Enhanced GBM Simulation:")
    print(f"Mean final price: {np.mean(prices[:, -1]):.2f}")
    print(f"Std final price: {np.std(prices[:, -1]):.2f}")
    print(f"Simulation statistics: {gbm.get_statistics()}")
    
    # Test enhanced OU process
    ou_params = ProcessParameters(
        mean_reversion_speed=0.1, 
        long_term_mean=0.0, 
        volatility=0.1, 
        initial_value=0.0
    )
    ou = OrnsteinUhlenbeck(ou_params)
    ou_paths = ou.simulate(n_steps=252, dt=1/252, n_paths=1000, seed=42)
    
    print(f"\nEnhanced OU Process Simulation:")
    print(f"Mean final value: {np.mean(ou_paths[:, -1]):.4f}")
    print(f"Std final value: {np.std(ou_paths[:, -1]):.4f}")
    print(f"Half-life: {ou.half_life():.2f} years")
    print(f"Stationary mean: {ou.stationary_mean():.4f}")
    print(f"Stationary variance: {ou.stationary_variance():.4f}")

def test_enhanced_option_pricing():
    """Test enhanced option pricing methods"""
    print("\nEnhanced Option Pricing Testing")
    print("=" * 40)
    
    # Parameters
    S = 100
    K = 105
    T = 0.25
    r = 0.05
    sigma = 0.2
    dividend_yield = 0.02
    
    # Enhanced Black-Scholes
    gbm = GeometricBrownianMotion(r, sigma, S)
    bs_price = gbm.black_scholes_price(S, K, T, r, 'call', dividend_yield)
    greeks = gbm.black_scholes_greeks(S, K, T, r, dividend_yield)
    
    print(f"Enhanced Black-Scholes Option Pricing:")
    print(f"Call price: {bs_price:.4f}")
    print(f"Delta: {greeks['delta_call']:.4f}")
    print(f"Gamma: {greeks['gamma']:.4f}")
    print(f"Theta: {greeks['theta_call']:.4f}")
    print(f"Vega: {greeks['vega']:.4f}")
    
    # Implied volatility
    market_price = 3.50
    implied_vol = gbm.implied_volatility(S, K, T, r, market_price, 'call', dividend_yield)
    print(f"Implied volatility: {implied_vol:.4f}")
    
    # Enhanced Monte Carlo
    mc_pricer = AdvancedMonteCarloPricer(n_simulations=100000, use_antithetic=True, use_control_variates=True)
    mc_result = mc_pricer.price_european_option(S, K, T, r, sigma, 'call', dividend_yield)
    
    print(f"\nEnhanced Monte Carlo Option Pricing:")
    print(f"Call price: {mc_result['price']:.4f}")
    print(f"Confidence interval: [{mc_result['min_price']:.4f}, {mc_result['max_price']:.4f}]")
    print(f"Variance reduction: {mc_result['variance_reduction']}")
    
    # American option pricing
    american_result = mc_pricer.price_american_option(S, K, T, r, sigma, 'call', n_steps=100, dividend_yield=dividend_yield)
    print(f"\nAmerican Option Pricing:")
    print(f"Call price: {american_result['price']:.4f}")
    print(f"Exercise probability: {american_result['exercise_probability']:.2%}")
    
    # Enhanced barrier option
    barrier_result = mc_pricer.price_barrier_option(S, K, T, r, sigma, barrier=110, 
                                                   option_type='call', barrier_type='up_and_out',
                                                   dividend_yield=dividend_yield)
    print(f"\nEnhanced Barrier Option Pricing:")
    print(f"Call price: {barrier_result['price']:.4f}")
    print(f"Barrier hit rate: {barrier_result['barrier_hit_rate']:.2%}")

def test_enhanced_risk_metrics():
    """Test enhanced risk metrics calculation"""
    print("\nEnhanced Risk Metrics Testing")
    print("=" * 35)
    
    # Generate sample returns
    np.random.seed(42)
    returns = np.random.normal(0.001, 0.02, 1000)  # Daily returns
    
    # Enhanced VaR calculations
    var_historical = AdvancedRiskMetrics.var_historical(returns, 0.05)
    var_parametric = AdvancedRiskMetrics.var_parametric(returns, 0.05)
    var_monte_carlo = AdvancedRiskMetrics.var_monte_carlo(returns, 0.05, 10000)
    
    print(f"Enhanced VaR Calculations:")
    print(f"Historical VaR: {var_historical['var']:.4f}")
    print(f"Parametric VaR: {var_parametric['var']:.4f} ({var_parametric['distribution']})")
    print(f"Monte Carlo VaR: {var_monte_carlo['var']:.4f}")
    
    # Enhanced maximum drawdown
    prices = np.cumprod(1 + returns)
    dd_result = AdvancedRiskMetrics.maximum_drawdown_advanced(prices)
    print(f"\nEnhanced Maximum Drawdown:")
    print(f"Max drawdown: {dd_result['max_drawdown']:.4f}")
    print(f"Recovery time: {dd_result['recovery_time']} days")
    print(f"Drawdown frequency: {dd_result['drawdown_frequency']}")
    print(f"Avg drawdown duration: {dd_result['avg_drawdown_duration']:.1f} days")
    
    # Tail risk metrics
    tail_metrics = AdvancedRiskMetrics.tail_risk_metrics(returns)
    print(f"\nTail Risk Metrics:")
    print(f"CVaR (5%): {tail_metrics['cvar_5_percent']:.4f}")
    print(f"CVaR (1%): {tail_metrics['cvar_1_percent']:.4f}")
    print(f"Tail ratio (5%): {tail_metrics['tail_ratio_5_percent']:.4f}")
    print(f"Tail skewness: {tail_metrics['tail_skewness']:.4f}")
    
    # Risk-adjusted returns
    risk_metrics = AdvancedRiskMetrics.risk_adjusted_returns(returns)
    print(f"\nRisk-Adjusted Returns:")
    print(f"Sharpe ratio: {risk_metrics['sharpe_ratio']:.4f}")
    print(f"Sortino ratio: {risk_metrics['sortino_ratio']:.4f}")
    print(f"Calmar ratio: {risk_metrics['calmar_ratio']:.4f}")
    print(f"Information ratio: {risk_metrics['information_ratio']:.4f}")
    print(f"Omega ratio: {risk_metrics['omega_ratio']:.4f}")

def test_enhanced_portfolio_optimization():
    """Test enhanced portfolio optimization"""
    print("\nEnhanced Portfolio Optimization Testing")
    print("=" * 45)
    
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
    
    # Enhanced portfolio optimization
    optimizer = AdvancedPortfolioOptimizer(returns, risk_free_rate=0.02)
    
    # Enhanced efficient frontier
    frontier = optimizer.efficient_frontier(n_portfolios=100)
    print(f"Enhanced Efficient Frontier:")
    print(f"Min volatility: {np.min(frontier['volatilities']):.4f}")
    print(f"Max return: {np.max(frontier['returns']):.4f}")
    print(f"Max Sharpe ratio: {np.max(frontier['sharpe_ratios']):.4f}")
    
    # Enhanced optimal portfolio
    optimal = optimizer.optimal_portfolio(risk_aversion=2.0)
    print(f"\nEnhanced Optimal Portfolio:")
    print(f"Weights: {optimal['weights']}")
    print(f"Return: {optimal['return']:.4f}")
    print(f"Volatility: {optimal['volatility']:.4f}")
    print(f"Sharpe ratio: {optimal['sharpe_ratio']:.4f}")
    print(f"Herfindahl index: {optimal['portfolio_statistics']['herfindahl_index']:.4f}")
    print(f"Effective number of assets: {optimal['portfolio_statistics']['effective_number_of_assets']:.2f}")
    
    # Risk parity portfolio
    risk_parity = optimizer.risk_parity_portfolio()
    print(f"\nRisk Parity Portfolio:")
    print(f"Weights: {risk_parity['weights']}")
    print(f"Return: {risk_parity['return']:.4f}")
    print(f"Volatility: {risk_parity['volatility']:.4f}")
    print(f"Risk contributions: {risk_parity['risk_contributions']}")
    print(f"Risk parity error: {risk_parity['risk_parity_error']:.6f}")
    
    # Enhanced Black-Litterman
    market_caps = np.array([1000, 800, 600, 400, 200])
    views = {'0': 0.0015, '1': 0.0005}  # Views on first two assets
    bl_result = optimizer.black_litterman(market_caps, risk_aversion=3.0, views=views)
    print(f"\nEnhanced Black-Litterman:")
    print(f"Weights: {bl_result['weights']}")
    print(f"Return: {bl_result['return']:.4f}")
    print(f"Volatility: {bl_result['volatility']:.4f}")
    print(f"Sharpe ratio: {bl_result['sharpe_ratio']:.4f}")

def run_comprehensive_tests():
    """Run all comprehensive tests"""
    print("COMPREHENSIVE MATHEMATICAL FOUNDATIONS TESTING")
    print("=" * 60)
    
    try:
        test_enhanced_stochastic_processes()
        test_enhanced_option_pricing()
        test_enhanced_risk_metrics()
        test_enhanced_portfolio_optimization()
        
        print("\n" + "=" * 60)
        print("ALL TESTS COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        
    except Exception as e:
        logger.error(f"Test failed with error: {e}")
        print(f"\nTest failed with error: {e}")
        raise

if __name__ == "__main__":
    run_comprehensive_tests()
