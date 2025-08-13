#!/usr/bin/env python3
"""
Test Real-time Market Data Functionality
========================================

This script tests the real-time market data functionality to ensure
it works correctly with live data from Yahoo Finance.
"""

import sys
import traceback
from market_data import MarketDataFetcher, RealTimeOptionsPricer

def test_market_data_fetcher():
    """Test the MarketDataFetcher class"""
    print("Testing MarketDataFetcher...")
    
    fetcher = MarketDataFetcher()
    
    # Test 1: Get stock price
    try:
        print("\n1. Testing stock price fetch...")
        stock_data = fetcher.get_stock_price('AAPL')
        print(f"✓ Successfully fetched {stock_data['symbol']} price: ${stock_data['price']:.2f}")
    except Exception as e:
        print(f"✗ Failed to fetch stock price: {e}")
        return False
    
    # Test 2: Get historical volatility
    try:
        print("\n2. Testing historical volatility calculation...")
        hist_vol = fetcher.get_historical_volatility('AAPL')
        print(f"✓ Successfully calculated volatility: {hist_vol*100:.1f}%")
    except Exception as e:
        print(f"✗ Failed to calculate volatility: {e}")
        return False
    
    # Test 3: Get risk-free rate
    try:
        print("\n3. Testing risk-free rate fetch...")
        rf_rate = fetcher.get_risk_free_rate()
        print(f"✓ Successfully fetched risk-free rate: {rf_rate*100:.2f}%")
    except Exception as e:
        print(f"✗ Failed to fetch risk-free rate: {e}")
        return False
    
    # Test 4: Get options chain
    try:
        print("\n4. Testing options chain fetch...")
        options_chain = fetcher.get_options_chain('AAPL')
        print(f"✓ Successfully fetched options chain for {options_chain['symbol']}")
        print(f"  Expiration: {options_chain['expiry']}")
        print(f"  Calls: {len(options_chain['calls'])}")
        print(f"  Puts: {len(options_chain['puts'])}")
    except Exception as e:
        print(f"✗ Failed to fetch options chain: {e}")
        return False
    
    # Test 5: Get comprehensive market data
    try:
        print("\n5. Testing comprehensive market data...")
        market_data = fetcher.get_market_data_summary('AAPL')
        print(f"✓ Successfully fetched comprehensive market data")
        print(f"  Current Price: ${market_data['current_price']:.2f}")
        print(f"  Historical Volatility: {market_data['historical_volatility']*100:.1f}%")
        print(f"  Risk-free Rate: {market_data['risk_free_rate']*100:.2f}%")
    except Exception as e:
        print(f"✗ Failed to fetch comprehensive market data: {e}")
        return False
    
    return True

def test_real_time_pricer():
    """Test the RealTimeOptionsPricer class"""
    print("\nTesting RealTimeOptionsPricer...")
    
    pricer = RealTimeOptionsPricer()
    
    # Test 1: Price an option with real-time data
    try:
        print("\n1. Testing real-time option pricing...")
        # Use a future date for testing
        from datetime import datetime, timedelta
        future_date = datetime.now() + timedelta(days=90)
        expiry = future_date.strftime('%Y-%m-%d')
        
        result = pricer.price_option_realtime('AAPL', 150, expiry, 'call')
        print(f"✓ Successfully priced option")
        print(f"  Symbol: {result['symbol']}")
        print(f"  Strike: ${result['strike']}")
        print(f"  Option Price: ${result['option_price']:.4f}")
        print(f"  Delta: {result['greeks']['delta']:.4f}")
    except Exception as e:
        print(f"✗ Failed to price option: {e}")
        return False
    
    # Test 2: Compare market vs model
    try:
        print("\n2. Testing market vs model comparison...")
        # Get available options first
        fetcher = MarketDataFetcher()
        options_chain = fetcher.get_options_chain('AAPL')
        
        if options_chain['calls']:
            # Use the first available call option
            market_call = options_chain['calls'][0]
            strike = market_call['strike']
            expiry = options_chain['expiry']
            
            comparison = pricer.compare_market_vs_model('AAPL', strike, expiry, 'call')
            print(f"✓ Successfully compared market vs model")
            print(f"  Market Price: ${comparison['market_price']:.4f}")
            print(f"  Model Price: ${comparison['model_price']:.4f}")
            if comparison['implied_volatility'] is not None:
                print(f"  Implied Volatility: {comparison['implied_volatility']*100:.1f}%")
        else:
            print("⚠ No call options available for comparison")
    except Exception as e:
        print(f"✗ Failed to compare market vs model: {e}")
        return False
    
    return True

def main():
    """Run all tests"""
    print("Real-time Market Data Test Suite")
    print("=" * 40)
    
    # Test market data fetcher
    if not test_market_data_fetcher():
        print("\n❌ MarketDataFetcher tests failed!")
        return False
    
    # Test real-time pricer
    if not test_real_time_pricer():
        print("\n❌ RealTimeOptionsPricer tests failed!")
        return False
    
    print("\n✅ All tests passed!")
    print("\nThe real-time market data functionality is working correctly.")
    print("You can now use the market_data module for live options pricing.")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error during testing: {e}")
        traceback.print_exc()
        sys.exit(1) 