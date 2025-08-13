"""
Real-time Market Data Module
============================

This module provides functionality to fetch real-time market data
for options pricing calculations.
"""

import yfinance as yf
import pandas as pd
import numpy as np
import requests
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class MarketDataFetcher:
    """Fetch real-time market data for options pricing"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get_stock_price(self, symbol):
        """
        Get current stock price for a given symbol
        
        Args:
            symbol (str): Stock symbol (e.g., 'AAPL', 'MSFT', 'GOOGL')
            
        Returns:
            dict: Dictionary containing price and metadata
        """
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # Get current price
            current_price = info.get('regularMarketPrice', None)
            if current_price is None:
                # Fallback to last close price
                hist = ticker.history(period='1d')
                if not hist.empty:
                    current_price = hist['Close'].iloc[-1]
                else:
                    raise ValueError(f"Could not fetch price for {symbol}")
            
            return {
                'symbol': symbol,
                'price': current_price,
                'currency': info.get('currency', 'USD'),
                'market_cap': info.get('marketCap'),
                'volume': info.get('volume'),
                'timestamp': datetime.now(),
                'source': 'Yahoo Finance'
            }
        except Exception as e:
            raise ValueError(f"Error fetching data for {symbol}: {str(e)}")
    
    def get_historical_volatility(self, symbol, period='1y'):
        """
        Calculate historical volatility from price data
        
        Args:
            symbol (str): Stock symbol
            period (str): Time period for calculation ('1m', '3m', '6m', '1y', '2y', '5y')
            
        Returns:
            float: Annualized volatility
        """
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period)
            
            if hist.empty:
                raise ValueError(f"No historical data available for {symbol}")
            
            # Calculate daily returns
            returns = hist['Close'].pct_change().dropna()
            
            # Calculate annualized volatility
            daily_vol = returns.std()
            annual_vol = daily_vol * np.sqrt(252)  # 252 trading days per year
            
            return annual_vol
            
        except Exception as e:
            raise ValueError(f"Error calculating volatility for {symbol}: {str(e)}")
    
    def get_implied_volatility_surface(self, symbol):
        """
        Get implied volatility surface from options chain
        
        Args:
            symbol (str): Stock symbol
            
        Returns:
            dict: Implied volatility data by strike and expiration
        """
        try:
            ticker = yf.Ticker(symbol)
            options = ticker.options
            
            if not options:
                raise ValueError(f"No options data available for {symbol}")
            
            iv_data = {}
            
            for expiry in options[:5]:  # Limit to 5 nearest expirations
                try:
                    opt = ticker.option_chain(expiry)
                    
                    # Process calls
                    if opt.calls is not None and not opt.calls.empty:
                        calls_iv = opt.calls[['strike', 'impliedVolatility']].dropna()
                        iv_data[f'calls_{expiry}'] = calls_iv.to_dict('records')
                    
                    # Process puts
                    if opt.puts is not None and not opt.puts.empty:
                        puts_iv = opt.puts[['strike', 'impliedVolatility']].dropna()
                        iv_data[f'puts_{expiry}'] = puts_iv.to_dict('records')
                        
                except Exception as e:
                    print(f"Warning: Could not fetch options data for {expiry}: {e}")
                    continue
            
            return iv_data
            
        except Exception as e:
            raise ValueError(f"Error fetching implied volatility for {symbol}: {str(e)}")
    
    def get_risk_free_rate(self):
        """
        Get current risk-free rate (US Treasury yield)
        
        Returns:
            float: Risk-free rate as decimal
        """
        try:
            # Fetch 3-month Treasury yield as proxy for risk-free rate
            treasury = yf.Ticker('^IRX')  # 13-week Treasury yield
            hist = treasury.history(period='1d')
            
            if not hist.empty:
                rate = hist['Close'].iloc[-1] / 100  # Convert percentage to decimal
                return rate
            else:
                # Fallback to a reasonable default
                return 0.05  # 5% as default
                
        except Exception as e:
            print(f"Warning: Could not fetch risk-free rate: {e}")
            return 0.05  # 5% as default
    
    def get_options_chain(self, symbol, expiry=None):
        """
        Get options chain for a given symbol
        
        Args:
            symbol (str): Stock symbol
            expiry (str): Expiration date (optional, uses nearest if not specified)
            
        Returns:
            dict: Options chain data
        """
        try:
            ticker = yf.Ticker(symbol)
            options = ticker.options
            
            if not options:
                raise ValueError(f"No options data available for {symbol}")
            
            if expiry is None:
                expiry = options[0]  # Use nearest expiration
            
            if expiry not in options:
                raise ValueError(f"Expiration {expiry} not available. Available: {options[:5]}")
            
            opt = ticker.option_chain(expiry)
            
            return {
                'symbol': symbol,
                'expiry': expiry,
                'calls': opt.calls.to_dict('records') if opt.calls is not None else [],
                'puts': opt.puts.to_dict('records') if opt.puts is not None else [],
                'timestamp': datetime.now()
            }
            
        except Exception as e:
            raise ValueError(f"Error fetching options chain for {symbol}: {str(e)}")
    
    def get_market_data_summary(self, symbol):
        """
        Get comprehensive market data summary for options pricing
        
        Args:
            symbol (str): Stock symbol
            
        Returns:
            dict: Complete market data summary
        """
        try:
            # Get current stock price
            stock_data = self.get_stock_price(symbol)
            
            # Get historical volatility
            hist_vol = self.get_historical_volatility(symbol)
            
            # Get risk-free rate
            rf_rate = self.get_risk_free_rate()
            
            # Get options chain
            options_chain = self.get_options_chain(symbol)
            
            return {
                'symbol': symbol,
                'current_price': stock_data['price'],
                'currency': stock_data['currency'],
                'historical_volatility': hist_vol,
                'risk_free_rate': rf_rate,
                'options_chain': options_chain,
                'timestamp': datetime.now()
            }
            
        except Exception as e:
            raise ValueError(f"Error fetching market data for {symbol}: {str(e)}")

class RealTimeOptionsPricer:
    """Real-time options pricing using live market data"""
    
    def __init__(self):
        self.data_fetcher = MarketDataFetcher()
        from options_pricing import BlackScholes, ImpliedVolatility
        self.bs = BlackScholes()
        self.iv_calculator = ImpliedVolatility()
    
    def price_option_realtime(self, symbol, strike, expiry, option_type='call'):
        """
        Price an option using real-time market data
        
        Args:
            symbol (str): Stock symbol
            strike (float): Strike price
            expiry (str): Expiration date (YYYY-MM-DD)
            option_type (str): 'call' or 'put'
            
        Returns:
            dict: Option pricing results
        """
        try:
            # Get market data
            market_data = self.data_fetcher.get_market_data_summary(symbol)
            
            # Calculate time to expiration
            expiry_date = datetime.strptime(expiry, '%Y-%m-%d')
            time_to_expiry = (expiry_date - datetime.now()).days / 365.0
            
            if time_to_expiry <= 0:
                raise ValueError("Option has already expired")
            
            # Get parameters
            S = market_data['current_price']
            K = strike
            T = time_to_expiry
            r = market_data['risk_free_rate']
            sigma = market_data['historical_volatility']
            
            # Price the option
            if option_type.lower() == 'call':
                price = self.bs.call_price(S, K, T, r, sigma)
                delta = self.bs.call_delta(S, K, T, r, sigma)
            else:
                price = self.bs.put_price(S, K, T, r, sigma)
                delta = self.bs.put_delta(S, K, T, r, sigma)
            
            gamma = self.bs.gamma(S, K, T, r, sigma)
            theta = self.bs.theta(S, K, T, r, sigma, option_type)
            vega = self.bs.vega(S, K, T, r, sigma)
            rho = self.bs.rho(S, K, T, r, sigma, option_type)
            
            return {
                'symbol': symbol,
                'strike': strike,
                'expiry': expiry,
                'option_type': option_type,
                'current_price': S,
                'option_price': price,
                'greeks': {
                    'delta': delta,
                    'gamma': gamma,
                    'theta': theta,
                    'vega': vega,
                    'rho': rho
                },
                'parameters': {
                    'time_to_expiry': T,
                    'risk_free_rate': r,
                    'volatility': sigma
                },
                'timestamp': datetime.now()
            }
            
        except Exception as e:
            raise ValueError(f"Error pricing option: {str(e)}")
    
    def compare_market_vs_model(self, symbol, strike, expiry, option_type='call'):
        """
        Compare market price vs model price for an option
        
        Args:
            symbol (str): Stock symbol
            strike (float): Strike price
            expiry (str): Expiration date
            option_type (str): 'call' or 'put'
            
        Returns:
            dict: Comparison results
        """
        try:
            # Get market data
            market_data = self.data_fetcher.get_market_data_summary(symbol)
            
            # Find market price for this option
            options_chain = market_data['options_chain']
            market_price = None
            
            if option_type.lower() == 'call':
                for call in options_chain['calls']:
                    if abs(call['strike'] - strike) < 0.01:  # Within 1 cent
                        market_price = call['lastPrice']
                        break
            else:
                for put in options_chain['puts']:
                    if abs(put['strike'] - strike) < 0.01:  # Within 1 cent
                        market_price = put['lastPrice']
                        break
            
            # Calculate model price
            model_result = self.price_option_realtime(symbol, strike, expiry, option_type)
            
            # Calculate implied volatility from market price
            if market_price is not None:
                expiry_date = datetime.strptime(expiry, '%Y-%m-%d')
                time_to_expiry = (expiry_date - datetime.now()).days / 365.0
                
                if option_type.lower() == 'call':
                    implied_vol = self.iv_calculator.call_implied_volatility(
                        market_data['current_price'], strike, time_to_expiry, 
                        market_data['risk_free_rate'], market_price
                    )
                else:
                    implied_vol = self.iv_calculator.put_implied_volatility(
                        market_data['current_price'], strike, time_to_expiry, 
                        market_data['risk_free_rate'], market_price
                    )
            else:
                implied_vol = None
            
            return {
                'symbol': symbol,
                'strike': strike,
                'expiry': expiry,
                'option_type': option_type,
                'market_price': market_price,
                'model_price': model_result['option_price'],
                'price_difference': model_result['option_price'] - market_price if market_price else None,
                'implied_volatility': implied_vol,
                'historical_volatility': market_data['historical_volatility'],
                'greeks': model_result['greeks'],
                'timestamp': datetime.now()
            }
            
        except Exception as e:
            raise ValueError(f"Error comparing market vs model: {str(e)}")

# Example usage
if __name__ == "__main__":
    # Initialize the real-time pricer
    pricer = RealTimeOptionsPricer()
    
    # Example: Price an AAPL call option
    try:
        result = pricer.price_option_realtime('AAPL', 150, '2024-03-15', 'call')
        print("Real-time Option Pricing Result:")
        print(f"Symbol: {result['symbol']}")
        print(f"Strike: ${result['strike']}")
        print(f"Option Price: ${result['option_price']:.4f}")
        print(f"Delta: {result['greeks']['delta']:.4f}")
        print(f"Gamma: {result['greeks']['gamma']:.4f}")
        print(f"Theta: {result['greeks']['theta']:.4f}")
        print(f"Vega: {result['greeks']['vega']:.4f}")
        print(f"Rho: {result['greeks']['rho']:.4f}")
        
    except Exception as e:
        print(f"Error: {e}") 