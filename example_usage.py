
"""
Example Usage of Options Pricing Model
======================================

This script demonstrates how to use the options pricing model
with practical examples for European options.
"""

from options_pricing import BlackScholes, BinomialModel, MonteCarloPricing, OptionsAnalyzer
import numpy as np

def main():
    print("Options Pricing Model - Example Usage")
    print("=" * 50)
    
    # Initialize models
    bs = BlackScholes()
    binomial = BinomialModel()
    mc = MonteCarloPricing()
    analyzer = OptionsAnalyzer()
    
    # Example 1: Basic Call Option Pricing
    print("\n1. BASIC CALL OPTION PRICING")
    print("-" * 30)
    
    S = 100.0      # Current stock price
    K = 100.0      # Strike price (at-the-money)
    T = 0.25       # Time to expiration (3 months)
    r = 0.05       # Risk-free rate (5%)
    sigma = 0.20   # Volatility (20%)
    
    # Price using different models
    bs_call = bs.call_price(S, K, T, r, sigma)
    bin_call = binomial.call_price(S, K, T, r, sigma)
    mc_call = mc.call_price(S, K, T, r, sigma, n_paths=5000)
    
    print(f"Stock Price: ${S:.2f}")
    print(f"Strike Price: ${K:.2f}")
    print(f"Time to Expiration: {T:.2f} years ({T*365:.0f} days)")
    print(f"Risk-free Rate: {r*100:.1f}%")
    print(f"Volatility: {sigma*100:.1f}%")
    print()
    print("Call Option Prices:")
    print(f"  Black-Scholes: ${bs_call:.4f}")
    print(f"  Binomial:      ${bin_call:.4f}")
    print(f"  Monte Carlo:   ${mc_call:.4f}")
    
    # Example 2: Greeks Analysis
    print("\n\n2. GREEKS ANALYSIS")
    print("-" * 30)
    
    call_delta = bs.call_delta(S, K, T, r, sigma)
    put_delta = bs.put_delta(S, K, T, r, sigma)
    gamma = bs.gamma(S, K, T, r, sigma)
    call_theta = bs.theta(S, K, T, r, sigma, 'call')
    put_theta = bs.theta(S, K, T, r, sigma, 'put')
    vega = bs.vega(S, K, T, r, sigma)
    call_rho = bs.rho(S, K, T, r, sigma, 'call')
    put_rho = bs.rho(S, K, T, r, sigma, 'put')
    
    print("Risk Metrics (Greeks):")
    print(f"  Call Delta: {call_delta:.4f}")
    print(f"  Put Delta:  {put_delta:.4f}")
    print(f"  Gamma:      {gamma:.4f}")
    print(f"  Call Theta: {call_theta:.4f}")
    print(f"  Put Theta:  {put_theta:.4f}")
    print(f"  Vega:       {vega:.4f}")
    print(f"  Call Rho:   {call_rho:.4f}")
    print(f"  Put Rho:    {put_rho:.4f}")
    
    # Example 3: Different Strike Prices
    print("\n\n3. OPTION PRICES ACROSS STRIKES")
    print("-" * 30)
    
    strikes = [80, 90, 100, 110, 120]
    print("Strike | Call Price | Put Price | Call Delta | Put Delta")
    print("-" * 55)
    
    for strike in strikes:
        call_price = bs.call_price(S, strike, T, r, sigma)
        put_price = bs.put_price(S, strike, T, r, sigma)
        call_delta = bs.call_delta(S, strike, T, r, sigma)
        put_delta = bs.put_delta(S, strike, T, r, sigma)
        
        print(f"{strike:6.0f} | {call_price:10.4f} | {put_price:9.4f} | {call_delta:10.4f} | {put_delta:9.4f}")
    
    # Example 4: Time Decay Analysis
    print("\n\n4. TIME DECAY ANALYSIS")
    print("-" * 30)
    
    times = [0.5, 0.25, 0.1, 0.05, 0.01]  # Years to expiration
    print("Time (years) | Call Price | Put Price | Call Theta | Put Theta")
    print("-" * 60)
    
    for t in times:
        call_price = bs.call_price(S, K, t, r, sigma)
        put_price = bs.put_price(S, K, t, r, sigma)
        call_theta = bs.theta(S, K, t, r, sigma, 'call')
        put_theta = bs.theta(S, K, t, r, sigma, 'put')
        
        print(f"{t:12.2f} | {call_price:10.4f} | {put_price:9.4f} | {call_theta:10.4f} | {put_theta:9.4f}")
    
    # Example 5: Volatility Impact
    print("\n\n5. VOLATILITY IMPACT")
    print("-" * 30)
    
    volatilities = [0.10, 0.15, 0.20, 0.25, 0.30]
    print("Volatility | Call Price | Put Price | Vega")
    print("-" * 45)
    
    for vol in volatilities:
        call_price = bs.call_price(S, K, T, r, vol)
        put_price = bs.put_price(S, K, T, r, vol)
        vega = bs.vega(S, K, T, r, vol)
        
        print(f"{vol*100:9.0f}% | {call_price:10.4f} | {put_price:9.4f} | {vega:6.4f}")
    
    # Example 6: Model Comparison
    print("\n\n6. MODEL COMPARISON")
    print("-" * 30)
    
    results = analyzer.compare_models(S, K, T, r, sigma)
    
    # Example 7: Risk Analysis
    print("\n\n7. RISK ANALYSIS")
    print("-" * 30)
    
    # Calculate portfolio risk for a simple spread
    long_call = {
        'strike': 95,
        'quantity': 1,
        'type': 'call'
    }
    
    short_call = {
        'strike': 105,
        'quantity': 1,
        'type': 'call'
    }
    
    # Calculate individual option Greeks
    long_call_price = bs.call_price(S, long_call['strike'], T, r, sigma)
    long_call_delta = bs.call_delta(S, long_call['strike'], T, r, sigma)
    long_call_gamma = bs.gamma(S, long_call['strike'], T, r, sigma)
    
    short_call_price = bs.call_price(S, short_call['strike'], T, r, sigma)
    short_call_delta = bs.call_delta(S, short_call['strike'], T, r, sigma)
    short_call_gamma = bs.gamma(S, short_call['strike'], T, r, sigma)
    
    # Portfolio Greeks
    portfolio_delta = long_call['quantity'] * long_call_delta + short_call['quantity'] * short_call_delta
    portfolio_gamma = long_call['quantity'] * long_call_gamma + short_call['quantity'] * short_call_gamma
    portfolio_value = long_call['quantity'] * long_call_price + short_call['quantity'] * short_call_price
    
    print("Bull Call Spread Analysis:")
    print(f"  Long Call (K={long_call['strike']}): ${long_call_price:.4f}")
    print(f"  Short Call (K={short_call['strike']}): ${short_call_price:.4f}")
    print(f"  Net Cost: ${portfolio_value:.4f}")
    print(f"  Portfolio Delta: {portfolio_delta:.4f}")
    print(f"  Portfolio Gamma: {portfolio_gamma:.4f}")
    
    print("\n" + "=" * 50)
    print("Example usage completed!")
    print("Run 'python options_pricing.py' for interactive plots and analysis.")

if __name__ == "__main__":
    main() 