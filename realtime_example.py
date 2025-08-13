#!/usr/bin/env python3
"""
Real-time Options Pricing Example
=================================

This script demonstrates how to use the real-time options pricing
model with live market data from Yahoo Finance.
"""

from market_data import MarketDataFetcher, RealTimeOptionsPricer
from datetime import datetime, timedelta
import pandas as pd

def main():
    print("Real-time Options Pricing Example")
    print("=" * 50)
    
    # Initialize the real-time pricer
    pricer = RealTimeOptionsPricer()
    data_fetcher = MarketDataFetcher()
    
    # Example 1: Get current market data for a stock
    print("\n1. CURRENT MARKET DATA")
    print("-" * 30)
    
    symbol = "AAPL"  # Apple Inc.
    
    try:
        # Get stock price
        stock_data = data_fetcher.get_stock_price(symbol)
        print(f"Symbol: {stock_data['symbol']}")
        print(f"Current Price: ${stock_data['price']:.2f}")
        print(f"Currency: {stock_data['currency']}")
        print(f"Market Cap: ${stock_data['market_cap']:,.0f}" if stock_data['market_cap'] else "Market Cap: N/A")
        print(f"Volume: {stock_data['volume']:,}" if stock_data['volume'] else "Volume: N/A")
        print(f"Timestamp: {stock_data['timestamp']}")
        
        # Get historical volatility
        hist_vol = data_fetcher.get_historical_volatility(symbol)
        print(f"Historical Volatility: {hist_vol*100:.1f}%")
        
        # Get risk-free rate
        rf_rate = data_fetcher.get_risk_free_rate()
        print(f"Risk-free Rate: {rf_rate*100:.2f}%")
        
    except Exception as e:
        print(f"Error fetching market data: {e}")
        return
    
    # Example 2: Get options chain
    print("\n\n2. OPTIONS CHAIN")
    print("-" * 30)
    
    try:
        options_chain = data_fetcher.get_options_chain(symbol)
        print(f"Symbol: {options_chain['symbol']}")
        print(f"Expiration: {options_chain['expiry']}")
        print(f"Number of Calls: {len(options_chain['calls'])}")
        print(f"Number of Puts: {len(options_chain['puts'])}")
        
        # Show a few sample options
        if options_chain['calls']:
            print("\nSample Call Options:")
            print("Strike | Last Price | Bid | Ask | Volume | IV")
            print("-" * 50)
            for call in options_chain['calls'][:5]:  # Show first 5
                print(f"{call['strike']:6.0f} | {call.get('lastPrice', 'N/A'):10.2f} | "
                      f"{call.get('bid', 'N/A'):4.2f} | {call.get('ask', 'N/A'):4.2f} | "
                      f"{call.get('volume', 'N/A'):6.0f} | {call.get('impliedVolatility', 'N/A'):.3f}")
        
        if options_chain['puts']:
            print("\nSample Put Options:")
            print("Strike | Last Price | Bid | Ask | Volume | IV")
            print("-" * 50)
            for put in options_chain['puts'][:5]:  # Show first 5
                print(f"{put['strike']:6.0f} | {put.get('lastPrice', 'N/A'):10.2f} | "
                      f"{put.get('bid', 'N/A'):4.2f} | {put.get('ask', 'N/A'):4.2f} | "
                      f"{put.get('volume', 'N/A'):6.0f} | {put.get('impliedVolatility', 'N/A'):.3f}")
        
    except Exception as e:
        print(f"Error fetching options chain: {e}")
    
    # Example 3: Real-time option pricing
    print("\n\n3. REAL-TIME OPTION PRICING")
    print("-" * 30)
    
    # Calculate a future expiration date (3 months from now)
    future_date = datetime.now() + timedelta(days=90)
    expiry = future_date.strftime('%Y-%m-%d')
    
    # Use current stock price to set reasonable strikes
    current_price = stock_data['price']
    strikes = [current_price * 0.9, current_price, current_price * 1.1]  # 10% OTM, ATM, 10% ITM
    
    try:
        for strike in strikes:
            print(f"\nPricing {symbol} Call Option:")
            print(f"Strike: ${strike:.2f}, Expiry: {expiry}")
            
            result = pricer.price_option_realtime(symbol, strike, expiry, 'call')
            
            print(f"Current Stock Price: ${result['current_price']:.2f}")
            print(f"Option Price: ${result['option_price']:.4f}")
            print(f"Time to Expiry: {result['parameters']['time_to_expiry']:.3f} years")
            print(f"Volatility: {result['parameters']['volatility']*100:.1f}%")
            print(f"Risk-free Rate: {result['parameters']['risk_free_rate']*100:.2f}%")
            print("Greeks:")
            print(f"  Delta: {result['greeks']['delta']:.4f}")
            print(f"  Gamma: {result['greeks']['gamma']:.4f}")
            print(f"  Theta: {result['greeks']['theta']:.4f}")
            print(f"  Vega: {result['greeks']['vega']:.4f}")
            print(f"  Rho: {result['greeks']['rho']:.4f}")
            
    except Exception as e:
        print(f"Error pricing options: {e}")
    
    # Example 4: Market vs Model comparison
    print("\n\n4. MARKET VS MODEL COMPARISON")
    print("-" * 30)
    
    try:
        # Find an option that exists in the market
        if options_chain['calls']:
            # Use the first available call option
            market_call = options_chain['calls'][0]
            strike = market_call['strike']
            expiry = options_chain['expiry']
            
            print(f"Comparing {symbol} Call Option:")
            print(f"Strike: ${strike}, Expiry: {expiry}")
            
            comparison = pricer.compare_market_vs_model(symbol, strike, expiry, 'call')
            
            print(f"Market Price: ${comparison['market_price']:.4f}")
            print(f"Model Price: ${comparison['model_price']:.4f}")
            if comparison['price_difference'] is not None:
                print(f"Difference: ${comparison['price_difference']:.4f}")
            print(f"Historical Volatility: {comparison['historical_volatility']*100:.1f}%")
            if comparison['implied_volatility'] is not None:
                print(f"Implied Volatility: {comparison['implied_volatility']*100:.1f}%")
            
            print("Model Greeks:")
            for greek, value in comparison['greeks'].items():
                print(f"  {greek.capitalize()}: {value:.4f}")
        
    except Exception as e:
        print(f"Error comparing market vs model: {e}")
    
    # Example 5: Portfolio analysis with real data
    print("\n\n5. PORTFOLIO ANALYSIS")
    print("-" * 30)
    
    try:
        # Create a simple bull call spread
        current_price = stock_data['price']
        lower_strike = current_price * 0.95  # 5% below current price
        upper_strike = current_price * 1.05  # 5% above current price
        
        print(f"Bull Call Spread Analysis for {symbol}:")
        print(f"Long Call: Strike ${lower_strike:.2f}")
        print(f"Short Call: Strike ${upper_strike:.2f}")
        
        # Price both options
        long_call = pricer.price_option_realtime(symbol, lower_strike, expiry, 'call')
        short_call = pricer.price_option_realtime(symbol, upper_strike, expiry, 'call')
        
        # Calculate spread metrics
        net_cost = long_call['option_price'] - short_call['option_price']
        max_profit = upper_strike - lower_strike - net_cost
        max_loss = net_cost
        
        print(f"\nSpread Analysis:")
        print(f"Net Cost: ${net_cost:.4f}")
        print(f"Maximum Profit: ${max_profit:.4f}")
        print(f"Maximum Loss: ${max_loss:.4f}")
        print(f"Breakeven: ${lower_strike + net_cost:.2f}")
        
        # Portfolio Greeks
        portfolio_delta = long_call['greeks']['delta'] - short_call['greeks']['delta']
        portfolio_gamma = long_call['greeks']['gamma'] - short_call['greeks']['gamma']
        portfolio_theta = long_call['greeks']['theta'] - short_call['greeks']['theta']
        portfolio_vega = long_call['greeks']['vega'] - short_call['greeks']['vega']
        
        print(f"\nPortfolio Greeks:")
        print(f"Delta: {portfolio_delta:.4f}")
        print(f"Gamma: {portfolio_gamma:.4f}")
        print(f"Theta: {portfolio_theta:.4f}")
        print(f"Vega: {portfolio_vega:.4f}")
        
    except Exception as e:
        print(f"Error in portfolio analysis: {e}")
    
    print("\n" + "=" * 50)
    print("Real-time options pricing example completed!")
    print("Note: All data is fetched from Yahoo Finance in real-time.")

if __name__ == "__main__":
    main() 