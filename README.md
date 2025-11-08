# Algorithmic Trading System - Interactive Brokers API

A comprehensive Python-based algorithmic trading system for paper trading with Interactive Brokers API. Designed for small-cap growth stocks and index ETFs with multiple technical indicator-based strategies.

## Features

### Core Functionality
- ✅ **IB API Integration** - Real-time connection to Interactive Brokers for paper trading
- ✅ **Multiple Strategies** - MACD-RSI, Bollinger Bands, EMA Momentum
- ✅ **Technical Indicators** - MACD, RSI, Bollinger Bands, EMAs, ATR, Stochastic
- ✅ **Portfolio Management** - Position tracking, risk management, performance metrics
- ✅ **Real-time Trading** - Live market data processing and order execution
- ✅ **Performance Analytics** - Sharpe ratio, drawdown, win rate tracking
- ✅ **Risk Management** - Position sizing, stop-loss, maximum drawdown controls

### Under Development
- 📋 **Dashboard** - Real-time monitoring and visualization (Dash/Plotly)
- 📋 **Backtesting** - Strategy evaluation on historical data
- 📋 **Advanced Alerts** - SMS/Email notifications for important events

## Project Structure

```
trading_bot/
├── src/
│   ├── __init__.py
│   ├── system.py                    # Main system controller
│   ├── utils.py                     # Logging, config, utilities
│   ├── ib_connection/
│   │   ├── __init__.py
│   │   └── connection.py            # IB API wrapper
│   ├── indicators/
│   │   ├── __init__.py
│   │   └── indicators.py            # Technical indicator calculations
│   ├── strategies/
│   │   ├── __init__.py
│   │   └── strategies.py            # Trading strategies
│   ├── portfolio/
│   │   ├── __init__.py
│   │   └── portfolio.py             # Portfolio management
│   ├── data_processing/
│   │   ├── __init__.py
│   │   └── processor.py             # Market data processing
│   ├── visualization/               # Dashboard components
│   └── backtesting/                 # Backtesting engine
├── config/
│   └── trading_config.yaml          # Configuration file
├── tests/                           # Unit tests
├── logs/                            # Log files
├── requirements.txt                 # Python dependencies
├── demo.py                          # Proof of concept demo
├── README.md                        # This file
└── main.py                          # Main entry point
```

## Installation

### Prerequisites
- Python 3.8+
- Interactive Brokers account with TWS/Gateway running on port 7497 (paper trading)
- macOS, Linux, or Windows

### Setup

1. **Clone and navigate to directory:**
```bash
cd /Users/swarnabale/Documents/Pradeep_Projects/trading_bot
```

2. **Create virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your IB connection settings
```

5. **Update configuration:**
Edit `config/trading_config.yaml` with your preferred settings:
- Initial capital
- Position size limits
- Risk parameters
- Indicator settings
- Symbols to trade

## Quick Start

### Run Demo (No IB Connection Required)
```bash
python demo.py
```

This demonstrates:
- Portfolio management
- Technical indicator calculations
- Strategy signal generation
- Performance tracking
- Trade execution simulation

### Run Live Trading System
```bash
python main.py
```

**Requirements:**
1. Start Interactive Brokers TWS or Gateway
2. Connect to paper trading port 7497
3. Ensure account is active

## Configuration Guide

### Trading Configuration (`config/trading_config.yaml`)

**Account Settings:**
```yaml
account:
  initial_capital: 100000
  max_position_size: 0.05        # 5% per position
  max_portfolio_risk: 0.02       # 2% risk per trade
  enable_paper_trading: true
```

**Trading Parameters:**
```yaml
trading:
  default_trade_size: 10000       # $10,000 per trade
  max_concurrent_positions: 10
  stop_loss_percent: 0.05         # 5% stop loss
  take_profit_percent: 0.15       # 15% take profit
  use_trailing_stop: true
```

**Technical Indicators:**
```yaml
indicators:
  ema_fast: 12
  ema_slow: 26
  macd_signal: 9
  rsi_period: 14
  bollinger_period: 20
```

**Strategies:**
```yaml
strategies:
  - name: "macd_rsi_crossover"
    enabled: true
    symbols: ["AAPL", "MSFT", "GOOG", "TSLA"]
  
  - name: "bollinger_bands_breakout"
    enabled: true
    symbols: ["QQQ", "IWM"]
```

## Modules Reference

### IB Connection (`src/ib_connection/connection.py`)

**IBConnection Class:**
```python
connection = IBConnection(
    host="127.0.0.1",
    port=7497,  # Paper trading
    client_id=1,
    timeout=30
)

connection.connect()
req_id = connection.request_market_data(contract)
order_id = connection.place_order(contract, order)
```

**ContractBuilder:**
```python
from src.ib_connection.connection import ContractBuilder

contract = ContractBuilder.stock_contract("AAPL")
contract = ContractBuilder.etf_contract("QQQ")
```

### Technical Indicators (`src/indicators/indicators.py`)

```python
from src.indicators.indicators import TechnicalIndicators, IndicatorAnalyzer

# Calculate indicators
prices = [100, 101, 102, 103, ...]

ema12 = TechnicalIndicators.calculate_ema(prices, 12)
ema26 = TechnicalIndicators.calculate_ema(prices, 26)

macd, signal, histogram = TechnicalIndicators.macd(prices)

rsi = TechnicalIndicators.rsi(prices, 14)

upper_bb, middle_bb, lower_bb = TechnicalIndicators.bollinger_bands(prices, 20, 2.0)

# Generate signals
macd_signal = IndicatorAnalyzer.macd_signal(macd, signal, prev_macd, prev_signal)
rsi_signal = IndicatorAnalyzer.rsi_signal(rsi, 70, 30)
```

### Portfolio Management (`src/portfolio/portfolio.py`)

```python
from src.portfolio.portfolio import PortfolioManager

portfolio = PortfolioManager(
    initial_capital=100000,
    max_position_size=0.05,
    max_portfolio_risk=0.02,
    max_drawdown=0.10
)

# Add position
portfolio.add_position("AAPL", 100, 150.00)

# Update price
portfolio.update_price("AAPL", 152.50)

# Close position
trade = portfolio.close_position("AAPL", 155.00)
print(f"P&L: ${trade.pnl:.2f}")

# Check if can open position
can_open, reason = portfolio.can_open_position("MSFT", 50, 300)

# Get metrics
metrics = portfolio.calculate_metrics()
print(f"Win Rate: {metrics['win_rate']:.1%}")
print(f"Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")
```

### Strategies (`src/strategies/strategies.py`)

**Base Strategy:**
```python
from src.strategies.strategies import BaseStrategy

class CustomStrategy(BaseStrategy):
    def __init__(self, symbols):
        super().__init__("CustomStrategy", symbols)
    
    def analyze(self, symbol, price_data):
        # Implement signal logic
        return Signal(...)
```

**Built-in Strategies:**

1. **MACD-RSI Crossover**
   - Triggers on MACD crossover
   - Confirms with RSI (not overbought/oversold)
   - Optimal for trending markets

2. **Bollinger Bands Breakout**
   - Triggers when price breaks bands
   - RSI confirmation
   - Optimal for mean reversion

3. **EMA Momentum**
   - Tracks EMA crossovers
   - Momentum confirmation
   - Optimal for breakout trading

### Data Processing (`src/data_processing/processor.py`)

```python
from src.data_processing.processor import MarketDataAggregator, DataProcessor

aggregator = MarketDataAggregator()

# Process bar data
bar = aggregator.process_bar("AAPL", bar_data)

# Get candle data
candles = aggregator.get_candle_data("AAPL", bars=100)

# Calculate metrics
volatility = DataProcessor.calculate_volatility(bars, period=20)
atr = DataProcessor.calculate_atr(bars, period=14)
vwap = DataProcessor.calculate_vwap(bars)
trend = DataProcessor.detect_trend(bars)
```

### Main System (`src/system.py`)

```python
from src.system import TradingSystem

system = TradingSystem()

# Connect to IB
if system.connect():
    # Start trading
    system.start()
    
    # Check status
    status = system.get_status()
    system.print_status()
    
    # Stop trading
    system.stop()
    
    # Disconnect
    system.disconnect()
```

## Performance Metrics

The system tracks the following performance metrics:

- **Win Rate**: Percentage of profitable trades
- **Sharpe Ratio**: Risk-adjusted return (target: > 1.5)
- **Max Drawdown**: Maximum peak-to-trough decline
- **Profit Factor**: Gross profit / Gross loss
- **Average Win/Loss**: Mean profit and loss per trade
- **Return**: Total percentage return

## Risk Management

### Position Sizing
- Maximum position size: 5% of portfolio (configurable)
- Risk-based sizing: Based on volatility and account risk
- Concurrent position limit: 10 open positions

### Risk Controls
- Stop-loss: 5% default (configurable)
- Take-profit: 15% default (configurable)
- Maximum drawdown: 10% portfolio limit
- Signal throttling: Minimum 60 seconds between signals per symbol

## Logging

Logs are written to `logs/trading_bot.log` with:
- Console and file output
- Rotating file handler (10 MB max, 5 backups)
- Timestamp, level, and message
- Access via logger instances throughout the system

Example:
```python
from src.utils import setup_logging

logger = setup_logging("INFO", "logs/trading_bot.log")
logger.info("Trading started")
logger.warning("Position exceeds size limit")
logger.error("Connection failed")
```

## Troubleshooting

### API Not Available
⚠️ **"API support is not available for accounts that support commission-free trading"**

This is a **limitation with Interactive Brokers**, not a bug. If you have a commission-free account, API access is not supported.

**Solutions:**
1. **Upgrade to IB Pro Account** - Contact IB Support (requires minimum balance)
2. **Switch to Alpaca** - FREE, easy integration, get started in 5 minutes
3. **Use TD Ameritrade/Schwab** - Good alternative with free API access
4. **Use Demo Mode** - Test strategies without any account requirements

👉 **Full Documentation**: See [API_LIMITATIONS.md](docs/API_LIMITATIONS.md)

### Connection Issues
1. **"Failed to connect to IB within X seconds"**
   - Ensure TWS/Gateway is running
   - Check port 7497 (7496 for live)
   - Verify firewall settings
   - Check `config/trading_config.yaml` for correct host/port
   - Enable Socket API in TWS: Edit → Global Configuration → API → Settings

2. **"Order ID not yet received from IB"**
   - Wait longer on startup
   - Check for error messages from IB

### Data Issues
1. **"No market data received"**
   - Verify subscription to market data
   - Check symbol names are correct
   - Ensure IB account has market data subscription

2. **"Insufficient cash"**
   - Check initial_capital setting
   - Reduce trade size or max_position_size
   - Ensure positions are closed

### Strategy Issues
1. **No signals generated**
   - Check if prices are being received
   - Verify indicators have enough history (typically 50+ bars)
   - Check strategy is enabled in config

2. **Too many signals**
   - Increase signal_throttle_seconds (default 60)
   - Adjust indicator parameters
   - Add additional confirmation conditions

## Next Steps

### Immediate Enhancements
1. **Dashboard** - Dash-based real-time monitoring
2. **Backtesting** - Historical strategy evaluation
3. **Advanced Alerts** - SMS/Email notifications
4. **More Strategies** - Add custom strategies

### Future Enhancements
1. **Machine Learning** - ML-based signal generation
2. **Options Trading** - Support for options strategies
3. **Multi-Account** - Multiple account management
4. **Portfolio Optimization** - Genetic algorithms for parameter tuning

## Testing

Run the demo to test without IB connection:
```bash
python demo.py
```

For unit tests (to be added):
```bash
pytest tests/
```

## API Documentation

Detailed API documentation is available in docstrings throughout the code:

```python
from src.module import ClassName
help(ClassName.method_name)
```

## Contributing

When adding new features:
1. Follow existing code style
2. Add comprehensive docstrings
3. Include error handling
4. Update configuration if needed
5. Add unit tests
6. Update documentation

## License

Proprietary - For Personal Use Only

## Support

For issues or questions:
1. Check logs in `logs/trading_bot.log`
2. Review configuration settings
3. Run demo to isolate issues
4. Enable debug logging for troubleshooting

## Important Disclaimers

⚠️ **Paper Trading Only** - This system is configured for paper trading only

⚠️ **No Guarantees** - Past performance does not guarantee future results

⚠️ **Risk Acknowledgment** - Trading involves significant risk of loss

⚠️ **Testing Required** - Thoroughly test any modifications before use

⚠️ **Monitoring Recommended** - Always monitor system during operation
