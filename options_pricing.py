"""
Options Pricing Model for European Markets
====================================

This module implements various options pricing models commonly used in European markets:
- Black-Scholes Model
- Binomial Model  
- Monte Carlo Simulation
- Greeks (Delta, Gamma, Theta, Vega, Rho)
- Implied Volatility
- Risk Metrics

Author: Options Pricing Model
Date: 2024
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import norm
from scipy.optimize import minimize
import warnings
warnings.filterwarnings('ignore')

# Set style for better plots
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class BlackScholes:
    """Black-Scholes options pricing model"""
    
    def __init__(self):
        pass
    
    def d1_d2(self, S, K, T, r, sigma):
        """Calculate d1 and d2 parameters for Black-Scholes"""
        d1 = (np.log(S/K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
        d2 = d1 - sigma * np.sqrt(T)
        return d1, d2
    
    def call_price(self, S, K, T, r, sigma):
        """Calculate call option price"""
        if T <= 0:
            return max(S - K, 0)
        
        d1, d2 = self.d1_d2(S, K, T, r, sigma)
        call_price = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
        return call_price
    
    def put_price(self, S, K, T, r, sigma):
        """Calculate put option price"""
        if T <= 0:
            return max(K - S, 0)
        
        d1, d2 = self.d1_d2(S, K, T, r, sigma)
        put_price = K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
        return put_price
    
    def call_delta(self, S, K, T, r, sigma):
        """Calculate call option delta"""
        if T <= 0:
            return 1.0 if S > K else 0.0
        
        d1, _ = self.d1_d2(S, K, T, r, sigma)
        return norm.cdf(d1)
    
    def put_delta(self, S, K, T, r, sigma):
        """Calculate put option delta"""
        if T <= 0:
            return -1.0 if S < K else 0.0
        
        d1, _ = self.d1_d2(S, K, T, r, sigma)
        return norm.cdf(d1) - 1
    
    def gamma(self, S, K, T, r, sigma):
        """Calculate option gamma (same for calls and puts)"""
        if T <= 0:
            return 0.0
        
        d1, _ = self.d1_d2(S, K, T, r, sigma)
        return norm.pdf(d1) / (S * sigma * np.sqrt(T))
    
    def theta(self, S, K, T, r, sigma, option_type='call'):
        """Calculate option theta"""
        if T <= 0:
            return 0.0
        
        d1, d2 = self.d1_d2(S, K, T, r, sigma)
        
        if option_type.lower() == 'call':
            theta = (-S * norm.pdf(d1) * sigma / (2 * np.sqrt(T)) - 
                    r * K * np.exp(-r * T) * norm.cdf(d2))
        else:  # put
            theta = (-S * norm.pdf(d1) * sigma / (2 * np.sqrt(T)) + 
                    r * K * np.exp(-r * T) * norm.cdf(-d2))
        
        return theta
    
    def vega(self, S, K, T, r, sigma):
        """Calculate option vega (same for calls and puts)"""
        if T <= 0:
            return 0.0
        
        d1, _ = self.d1_d2(S, K, T, r, sigma)
        return S * np.sqrt(T) * norm.pdf(d1) / 100  # Divided by 100 for percentage change
    
    def rho(self, S, K, T, r, sigma, option_type='call'):
        """Calculate option rho"""
        if T <= 0:
            return 0.0
        
        d1, d2 = self.d1_d2(S, K, T, r, sigma)
        
        if option_type.lower() == 'call':
            rho = K * T * np.exp(-r * T) * norm.cdf(d2) / 100
        else:  # put
            rho = -K * T * np.exp(-r * T) * norm.cdf(-d2) / 100
        
        return rho

class BinomialModel:
    """Binomial options pricing model"""
    
    def __init__(self):
        pass
    
    def calculate_parameters(self, S, K, T, r, sigma, n_steps):
        """Calculate binomial tree parameters"""
        dt = T / n_steps
        u = np.exp(sigma * np.sqrt(dt))
        d = 1 / u
        p = (np.exp(r * dt) - d) / (u - d)
        return dt, u, d, p
    
    def call_price(self, S, K, T, r, sigma, n_steps=100):
        """Calculate call option price using binomial model"""
        dt, u, d, p = self.calculate_parameters(S, K, T, r, sigma, n_steps)
        
        # Create stock price tree
        stock_prices = np.zeros((n_steps + 1, n_steps + 1))
        for i in range(n_steps + 1):
            for j in range(i + 1):
                stock_prices[i, j] = S * (u ** (i - j)) * (d ** j)
        
        # Calculate option values at expiration
        option_values = np.zeros((n_steps + 1, n_steps + 1))
        for j in range(n_steps + 1):
            option_values[n_steps, j] = max(stock_prices[n_steps, j] - K, 0)
        
        # Backward induction
        for i in range(n_steps - 1, -1, -1):
            for j in range(i + 1):
                option_values[i, j] = (p * option_values[i + 1, j] + 
                                     (1 - p) * option_values[i + 1, j + 1]) * np.exp(-r * dt)
        
        return option_values[0, 0]
    
    def put_price(self, S, K, T, r, sigma, n_steps=100):
        """Calculate put option price using binomial model"""
        dt, u, d, p = self.calculate_parameters(S, K, T, r, sigma, n_steps)
        
        # Create stock price tree
        stock_prices = np.zeros((n_steps + 1, n_steps + 1))
        for i in range(n_steps + 1):
            for j in range(i + 1):
                stock_prices[i, j] = S * (u ** (i - j)) * (d ** j)
        
        # Calculate option values at expiration
        option_values = np.zeros((n_steps + 1, n_steps + 1))
        for j in range(n_steps + 1):
            option_values[n_steps, j] = max(K - stock_prices[n_steps, j], 0)
        
        # Backward induction
        for i in range(n_steps - 1, -1, -1):
            for j in range(i + 1):
                option_values[i, j] = (p * option_values[i + 1, j] + 
                                     (1 - p) * option_values[i + 1, j + 1]) * np.exp(-r * dt)
        
        return option_values[0, 0]

class MonteCarloPricing:
    """Monte Carlo options pricing model"""
    
    def __init__(self):
        pass
    
    def simulate_paths(self, S, T, r, sigma, n_paths, n_steps):
        """Simulate stock price paths"""
        dt = T / n_steps
        paths = np.zeros((n_paths, n_steps + 1))
        paths[:, 0] = S
        
        for i in range(n_steps):
            z = np.random.standard_normal(n_paths)
            paths[:, i + 1] = paths[:, i] * np.exp((r - 0.5 * sigma**2) * dt + 
                                                  sigma * np.sqrt(dt) * z)
        
        return paths
    
    def call_price(self, S, K, T, r, sigma, n_paths=10000, n_steps=252):
        """Calculate call option price using Monte Carlo"""
        paths = self.simulate_paths(S, T, r, sigma, n_paths, n_steps)
        payoffs = np.maximum(paths[:, -1] - K, 0)
        call_price = np.exp(-r * T) * np.mean(payoffs)
        return call_price
    
    def put_price(self, S, K, T, r, sigma, n_paths=10000, n_steps=252):
        """Calculate put option price using Monte Carlo"""
        paths = self.simulate_paths(S, T, r, sigma, n_paths, n_steps)
        payoffs = np.maximum(K - paths[:, -1], 0)
        put_price = np.exp(-r * T) * np.mean(payoffs)
        return put_price

class ImpliedVolatility:
    """Calculate implied volatility from option prices"""
    
    def __init__(self):
        self.bs = BlackScholes()
    
    def call_implied_volatility(self, S, K, T, r, call_price, tolerance=1e-5, max_iter=100):
        """Calculate implied volatility for call option"""
        def objective(sigma):
            return self.bs.call_price(S, K, T, r, sigma) - call_price
        
        # Initial guess
        sigma = 0.3
        
        for i in range(max_iter):
            price_diff = objective(sigma)
            if abs(price_diff) < tolerance:
                return sigma
            
            # Calculate vega for Newton-Raphson
            vega = self.bs.vega(S, K, T, r, sigma) * 100  # Convert back to decimal
            if abs(vega) < 1e-10:
                break
            
            sigma = sigma - price_diff / vega
            sigma = max(0.001, sigma)  # Ensure positive volatility
        
        return sigma
    
    def put_implied_volatility(self, S, K, T, r, put_price, tolerance=1e-5, max_iter=100):
        """Calculate implied volatility for put option"""
        def objective(sigma):
            return self.bs.put_price(S, K, T, r, sigma) - put_price
        
        # Initial guess
        sigma = 0.3
        
        for i in range(max_iter):
            price_diff = objective(sigma)
            if abs(price_diff) < tolerance:
                return sigma
            
            # Calculate vega for Newton-Raphson
            vega = self.bs.vega(S, K, T, r, sigma) * 100  # Convert back to decimal
            if abs(vega) < 1e-10:
                break
            
            sigma = sigma - price_diff / vega
            sigma = max(0.001, sigma)  # Ensure positive volatility
        
        return sigma

class OptionsAnalyzer:
    """Comprehensive options analysis and visualization"""
    
    def __init__(self):
        self.bs = BlackScholes()
        self.binomial = BinomialModel()
        self.mc = MonteCarloPricing()
        self.iv = ImpliedVolatility()
    
    def compare_models(self, S, K, T, r, sigma):
        """Compare different pricing models"""
        print("=== Options Pricing Model Comparison ===")
        print(f"Stock Price: ${S:.2f}")
        print(f"Strike Price: ${K:.2f}")
        print(f"Time to Expiration: {T:.2f} years")
        print(f"Risk-free Rate: {r*100:.1f}%")
        print(f"Volatility: {sigma*100:.1f}%")
        print()
        
        # Black-Scholes
        bs_call = self.bs.call_price(S, K, T, r, sigma)
        bs_put = self.bs.put_price(S, K, T, r, sigma)
        
        # Binomial
        bin_call = self.binomial.call_price(S, K, T, r, sigma)
        bin_put = self.binomial.put_price(S, K, T, r, sigma)
        
        # Monte Carlo
        mc_call = self.mc.call_price(S, K, T, r, sigma)
        mc_put = self.mc.put_price(S, K, T, r, sigma)
        
        results = pd.DataFrame({
            'Model': ['Black-Scholes', 'Binomial', 'Monte Carlo'],
            'Call Price': [bs_call, bin_call, mc_call],
            'Put Price': [bs_put, bin_put, mc_put]
        })
        
        print(results.to_string(index=False))
        return results
    
    def plot_greeks(self, S, K, T, r, sigma):
        """Plot option Greeks vs stock price"""
        stock_prices = np.linspace(S * 0.5, S * 1.5, 100)
        
        # Calculate Greeks
        call_deltas = [self.bs.call_delta(s, K, T, r, sigma) for s in stock_prices]
        put_deltas = [self.bs.put_delta(s, K, T, r, sigma) for s in stock_prices]
        gammas = [self.bs.gamma(s, K, T, r, sigma) for s in stock_prices]
        vegas = [self.bs.vega(s, K, T, r, sigma) for s in stock_prices]
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Delta
        axes[0, 0].plot(stock_prices, call_deltas, label='Call Delta', linewidth=2)
        axes[0, 0].plot(stock_prices, put_deltas, label='Put Delta', linewidth=2)
        axes[0, 0].set_xlabel('Stock Price')
        axes[0, 0].set_ylabel('Delta')
        axes[0, 0].set_title('Option Delta vs Stock Price')
        axes[0, 0].legend()
        axes[0, 0].grid(True)
        
        # Gamma
        axes[0, 1].plot(stock_prices, gammas, label='Gamma', linewidth=2, color='green')
        axes[0, 1].set_xlabel('Stock Price')
        axes[0, 1].set_ylabel('Gamma')
        axes[0, 1].set_title('Option Gamma vs Stock Price')
        axes[0, 1].legend()
        axes[0, 1].grid(True)
        
        # Vega
        axes[1, 0].plot(stock_prices, vegas, label='Vega', linewidth=2, color='red')
        axes[1, 0].set_xlabel('Stock Price')
        axes[1, 0].set_ylabel('Vega')
        axes[1, 0].set_title('Option Vega vs Stock Price')
        axes[1, 0].legend()
        axes[1, 0].grid(True)
        
        # Option Prices
        call_prices = [self.bs.call_price(s, K, T, r, sigma) for s in stock_prices]
        put_prices = [self.bs.put_price(s, K, T, r, sigma) for s in stock_prices]
        
        axes[1, 1].plot(stock_prices, call_prices, label='Call Price', linewidth=2)
        axes[1, 1].plot(stock_prices, put_prices, label='Put Price', linewidth=2)
        axes[1, 1].set_xlabel('Stock Price')
        axes[1, 1].set_ylabel('Option Price')
        axes[1, 1].set_title('Option Prices vs Stock Price')
        axes[1, 1].legend()
        axes[1, 1].grid(True)
        
        plt.tight_layout()
        plt.show()
    
    def plot_volatility_smile(self, S, K, T, r, market_prices, option_type='call'):
        """Plot volatility smile from market prices"""
        strikes = np.linspace(K * 0.8, K * 1.2, len(market_prices))
        implied_vols = []
        
        for i, price in enumerate(market_prices):
            if option_type.lower() == 'call':
                iv = self.iv.call_implied_volatility(S, strikes[i], T, r, price)
            else:
                iv = self.iv.put_implied_volatility(S, strikes[i], T, r, price)
            implied_vols.append(iv)
        
        plt.figure(figsize=(10, 6))
        plt.plot(strikes, implied_vols, 'o-', linewidth=2, markersize=8)
        plt.xlabel('Strike Price')
        plt.ylabel('Implied Volatility')
        plt.title(f'Volatility Smile - {option_type.title()} Options')
        plt.grid(True)
        plt.show()
        
        return strikes, implied_vols

# Example usage and demonstration
if __name__ == "__main__":
    print("Options Pricing Model for European Markets")
    print("=" * 50)
    
    # Initialize models
    analyzer = OptionsAnalyzer()
    
    # Example parameters (typical US market)
    S = 100.0      # Current stock price
    K = 100.0      # Strike price (at-the-money)
    T = 0.25       # Time to expiration (3 months)
    r = 0.05       # Risk-free rate (5%)
    sigma = 0.20   # Volatility (20%)
    
    # Compare different pricing models
    results = analyzer.compare_models(S, K, T, r, sigma)
    
    # Calculate and display Greeks
    print("\n=== GREEKS ANALYSIS ===")
    call_delta = analyzer.bs.call_delta(S, K, T, r, sigma)
    put_delta = analyzer.bs.put_delta(S, K, T, r, sigma)
    gamma = analyzer.bs.gamma(S, K, T, r, sigma)
    call_theta = analyzer.bs.theta(S, K, T, r, sigma, 'call')
    put_theta = analyzer.bs.theta(S, K, T, r, sigma, 'put')
    vega = analyzer.bs.vega(S, K, T, r, sigma)
    call_rho = analyzer.bs.rho(S, K, T, r, sigma, 'call')
    put_rho = analyzer.bs.rho(S, K, T, r, sigma, 'put')
    
    print(f"Call Delta: {call_delta:.4f}")
    print(f"Put Delta: {put_delta:.4f}")
    print(f"Gamma: {gamma:.4f}")
    print(f"Call Theta: {call_theta:.4f}")
    print(f"Put Theta: {put_theta:.4f}")
    print(f"Vega: {vega:.4f}")
    print(f"Call Rho: {call_rho:.4f}")
    print(f"Put Rho: {put_rho:.4f}")
    
    # Plot Greeks
    print("\nGenerating Greeks plots...")
    analyzer.plot_greeks(S, K, T, r, sigma)
    
    # Example volatility smile
    print("\nGenerating volatility smile example...")
    market_prices = [5.0, 3.5, 2.0, 1.0, 0.5, 0.2]  # Example market prices
    strikes, vols = analyzer.plot_volatility_smile(S, K, T, r, market_prices, 'call')
    
    print("\nOptions pricing model demonstration completed!") 