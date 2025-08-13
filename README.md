# Options Pricing Model for European Markets

A comprehensive Python implementation of various options pricing models commonly used in European financial markets. This project provides tools for pricing options, calculating risk metrics (Greeks), and analyzing option strategies with real-time market data capabilities.

## Features

### Pricing Models
- **Black-Scholes Model**: The standard model for European-style options
- **Binomial Model**: Discrete-time model for European options
- **Monte Carlo Simulation**: Numerical method for complex option structures

### Risk Metrics (Greeks)
- **Delta**: Sensitivity to underlying asset price changes
- **Gamma**: Sensitivity of delta to underlying asset price changes
- **Theta**: Sensitivity to time decay
- **Vega**: Sensitivity to volatility changes
- **Rho**: Sensitivity to interest rate changes

### Analysis Tools
- **Implied Volatility**: Calculate volatility from market prices
- **Volatility Smile**: Visualize implied volatility patterns
- **Model Comparison**: Compare different pricing methodologies
- **Greeks Visualization**: Plot risk metrics across different scenarios

### Real-time Market Data
- **Live Stock Prices**: Fetch current market prices from Yahoo Finance
- **Historical Volatility**: Calculate volatility from real market data
- **Options Chains**: Get live options data with bid/ask prices
- **Risk-free Rates**: Fetch current Treasury yields
- **Market vs Model Comparison**: Compare theoretical vs market prices

## Installation

1. Clone or download this repository
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Quick Start

### Basic Usage

```python
from options_pricing import BlackScholes, OptionsAnalyzer

# Initialize the Black-Scholes model
bs = BlackScholes()

# Price a call option
S = 100.0      # Current stock price
K = 100.0      # Strike price
T = 0.25       # Time to expiration (3 months)
r = 0.05       # Risk-free rate (5%)
sigma = 0.20   # Volatility (20%)

call_price = bs.call_price(S, K, T, r, sigma)
print(f"Call Option Price: ${call_price:.4f}")

# Calculate Greeks
delta = bs.call_delta(S, K, T, r, sigma)
gamma = bs.gamma(S, K, T, r, sigma)
theta = bs.theta(S, K, T, r, sigma, 'call')
vega = bs.vega(S, K, T, r, sigma)
rho = bs.rho(S, K, T, r, sigma, 'call')

print(f"Delta: {delta:.4f}")
print(f"Gamma: {gamma:.4f}")
print(f"Theta: {theta:.4f}")
print(f"Vega: {vega:.4f}")
print(f"Rho: {rho:.4f}")
```

### Real-time Market Data Usage

```python
from market_data import RealTimeOptionsPricer

# Initialize the real-time pricer
pricer = RealTimeOptionsPricer()

# Price an option using live market data
result = pricer.price_option_realtime('AAPL', 150, '2024-03-15', 'call')

print(f"Symbol: {result['symbol']}")
print(f"Current Stock Price: ${result['current_price']:.2f}")
print(f"Option Price: ${result['option_price']:.4f}")
print(f"Delta: {result['greeks']['delta']:.4f}")

# Compare market vs model prices
comparison = pricer.compare_market_vs_model('AAPL', 150, '2024-03-15', 'call')
print(f"Market Price: ${comparison['market_price']:.4f}")
print(f"Model Price: ${comparison['model_price']:.4f}")
print(f"Implied Volatility: {comparison['implied_volatility']*100:.1f}%")
```

### Comprehensive Analysis

```python
# Initialize the analyzer
analyzer = OptionsAnalyzer()

# Compare different pricing models
results = analyzer.compare_models(S, K, T, r, sigma)

# Plot Greeks and option prices
analyzer.plot_greeks(S, K, T, r, sigma)

# Calculate implied volatility from market prices
market_prices = [5.0, 3.5, 2.0, 1.0, 0.5, 0.2]
strikes, vols = analyzer.plot_volatility_smile(S, K, T, r, market_prices, 'call')
```

## Real-time Market Data Features

### Live Data Sources
- **Yahoo Finance**: Stock prices, options chains, and market data
- **US Treasury**: Risk-free rates from Treasury yields
- **Historical Data**: Volatility calculations from price history

### Available Functions
- `get_stock_price(symbol)`: Get current stock price and metadata
- `get_historical_volatility(symbol)`: Calculate volatility from price data
- `get_options_chain(symbol)`: Fetch live options data
- `get_risk_free_rate()`: Get current Treasury yield
- `price_option_realtime(symbol, strike, expiry, option_type)`: Price options with live data
- `compare_market_vs_model(symbol, strike, expiry, option_type)`: Compare theoretical vs market prices

### Example Real-time Analysis

```python
from market_data import MarketDataFetcher

# Initialize data fetcher
fetcher = MarketDataFetcher()

# Get comprehensive market data
market_data = fetcher.get_market_data_summary('AAPL')

print(f"Current Price: ${market_data['current_price']:.2f}")
print(f"Historical Volatility: {market_data['historical_volatility']*100:.1f}%")
print(f"Risk-free Rate: {market_data['risk_free_rate']*100:.2f}%")
print(f"Available Options: {len(market_data['options_chain']['calls'])} calls, {len(market_data['options_chain']['puts'])} puts")
```

## Model Details

### Black-Scholes Model
The Black-Scholes model assumes:
- Constant volatility
- No transaction costs
- Continuous trading
- Lognormal distribution of returns
- Risk-free interest rate

**Formula for Call Options:**
```
C = S * N(d1) - K * e^(-rT) * N(d2)
```

**Formula for Put Options:**
```
P = K * e^(-rT) * N(-d2) - S * N(-d1)
```

Where:
- d1 = [ln(S/K) + (r + σ²/2)T] / (σ√T)
- d2 = d1 - σ√T

### Binomial Model
The binomial model uses a discrete-time approach:
- Divides time into small intervals
- Assumes stock can move up or down by specific factors
- Uses risk-neutral probability for pricing

### Monte Carlo Simulation
Monte Carlo simulation:
- Generates multiple price paths
- Calculates option payoffs for each path
- Averages discounted payoffs for final price

## Greeks Explanation

### Delta (Δ)
- Measures sensitivity to underlying asset price
- Call options: 0 ≤ Δ ≤ 1
- Put options: -1 ≤ Δ ≤ 0
- At-the-money options: |Δ| ≈ 0.5

### Gamma (Γ)
- Measures rate of change of delta
- Highest for at-the-money options
- Approaches zero for deep in/out-of-the-money options

### Theta (Θ)
- Measures time decay
- Always negative for long positions
- Accelerates as expiration approaches

### Vega (ν)
- Measures sensitivity to volatility changes
- Highest for at-the-money options
- Same for calls and puts

### Rho (ρ)
- Measures sensitivity to interest rate changes
- Positive for calls, negative for puts
- Higher for longer-term options

## Example Scenarios

### Scenario 1: At-the-Money Call Option
```python
S = 100, K = 100, T = 0.25, r = 0.05, sigma = 0.20
# Expected: Call price ≈ $4.00, Delta ≈ 0.52
```

### Scenario 2: Out-of-the-Money Put Option
```python
S = 100, K = 90, T = 0.25, r = 0.05, sigma = 0.20
# Expected: Put price ≈ $1.50, Delta ≈ -0.25
```

### Scenario 3: Deep In-the-Money Call Option
```python
S = 100, K = 80, T = 0.25, r = 0.05, sigma = 0.20
# Expected: Call price ≈ $22.00, Delta ≈ 0.85
```

## Risk Management

### Delta Hedging
- Adjust position size to maintain delta-neutral portfolio
- Requires frequent rebalancing as underlying price changes

### Gamma Hedging
- Use additional options to reduce gamma exposure
- Important for large positions or high volatility

### Vega Hedging
- Use options with different maturities or strikes
- Consider volatility derivatives for precise hedging

## Limitations

1. **Black-Scholes Assumptions**: Real markets don't perfectly match model assumptions
2. **Volatility Smile**: Implied volatility varies by strike and maturity
3. **European Options**: Model assumes European-style options (no early exercise)
4. **Dividends**: Model assumes no dividends (can be adjusted)
5. **Transaction Costs**: Real trading involves bid-ask spreads and commissions
6. **Data Availability**: Real-time data depends on market hours and API availability

## Advanced Features

### Implied Volatility Calculation
```python
from options_pricing import ImpliedVolatility

iv_calculator = ImpliedVolatility()
market_price = 4.50
implied_vol = iv_calculator.call_implied_volatility(S, K, T, r, market_price)
print(f"Implied Volatility: {implied_vol*100:.1f}%")
```

### Portfolio Analysis
```python
# Calculate portfolio Greeks
portfolio_delta = sum([position['quantity'] * position['delta'] for position in portfolio])
portfolio_gamma = sum([position['quantity'] * position['gamma'] for position in portfolio])
```

### Real-time Portfolio Monitoring
```python
from market_data import RealTimeOptionsPricer

pricer = RealTimeOptionsPricer()

# Monitor portfolio in real-time
portfolio = [
    {'symbol': 'AAPL', 'strike': 150, 'expiry': '2024-03-15', 'type': 'call', 'quantity': 1},
    {'symbol': 'MSFT', 'strike': 300, 'expiry': '2024-03-15', 'type': 'put', 'quantity': -1}
]

for position in portfolio:
    result = pricer.price_option_realtime(
        position['symbol'], position['strike'], 
        position['expiry'], position['type']
    )
    print(f"{position['symbol']} {position['type']}: ${result['option_price']:.4f}")
```

## Contributing

Feel free to contribute by:
- Adding new pricing models
- Improving documentation
- Adding unit tests
- Enhancing visualization features
- Adding support for additional data sources

## License

This project is open source and available under the MIT License.

## Disclaimer

This software is for educational and research purposes only. It should not be used for actual trading without proper validation and risk management. The authors are not responsible for any financial losses incurred from using this software. Real-time data is provided by third-party sources and may have delays or inaccuracies. 