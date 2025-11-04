# Quick Start Guide

Get the trading bot up and running in 5 minutes.

## Prerequisites

- Python 3.8+
- Interactive Brokers account (for live trading)
- macOS, Linux, or Windows

## Installation

### 1. Setup Python Environment

```bash
# Navigate to project
cd /Users/swarnabale/Documents/Pradeep_Projects/trading_bot

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # macOS/Linux
# or on Windows:
# venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

## Run Demo (No IB Connection Needed)

Perfect for testing without Interactive Brokers:

```bash
python demo.py
```

**Output includes:**
- Portfolio management demonstration
- Technical indicator calculations
- Strategy signal generation
- Trade execution simulation
- Performance metrics calculation
- Position summary
- Final portfolio summary

**Expected output:** ✓ Successful demo execution

## Run Live Trading System

**Prerequisites:**
1. Start Interactive Brokers TWS or Gateway
2. Connect to paper trading port 7497
3. Ensure account is active

### Step 1: Configure System

Edit `config/trading_config.yaml`:

```yaml
account:
  initial_capital: 100000  # Your account size

trading:
  default_trade_size: 10000  # Size per trade

strategies:
  - name: "macd_rsi_crossover"
    enabled: true
    symbols: ["AAPL", "MSFT", "GOOGL"]  # Your symbols
```

### Step 2: Start Trading

```bash
python main.py
```

**Output:**
- System initialization
- IB connection status
- Portfolio summary
- Trading started message

To stop: Press **Ctrl+C**

## Configuration Quick Reference

### Account Settings

```yaml
account:
  initial_capital: 100000        # Starting capital
  max_position_size: 0.05        # 5% max per position
  max_portfolio_risk: 0.02       # 2% max risk per trade
```

### Risk Management

```yaml
trading:
  stop_loss_percent: 0.05        # 5% stop loss
  take_profit_percent: 0.15      # 15% profit target
  max_concurrent_positions: 10   # Max open positions
```

### Indicator Parameters

```yaml
indicators:
  ema_fast: 12                   # Fast EMA period
  ema_slow: 26                   # Slow EMA period
  rsi_period: 14                 # RSI period
  bollinger_period: 20           # Bollinger period
```

### Strategies

```yaml
strategies:
  # MACD-RSI Crossover
  - name: "macd_rsi_crossover"
    enabled: true
    symbols: ["AAPL", "MSFT", "GOOG", "TSLA", "NVDA"]
  
  # Bollinger Bands Breakout
  - name: "bollinger_bands_breakout"
    enabled: true
    symbols: ["QQQ", "IWM"]
  
  # EMA Momentum
  - name: "ema_momentum"
    enabled: true
    symbols: ["SPY", "QQQ", "DIA"]
```

## Understanding the System

### How It Works

```
1. Connect to Interactive Brokers
2. Subscribe to market data for configured symbols
3. For each price update:
   - Process market data
   - Calculate technical indicators
   - Run trading strategies
   - Generate signals
   - Execute trades
   - Update portfolio
   - Track performance
4. Display status and metrics
```

### Key Components

| Component | Purpose |
|-----------|---------|
| **IB Connection** | Communicates with Interactive Brokers |
| **Strategies** | Generate trading signals |
| **Indicators** | Calculate technical analysis |
| **Portfolio Manager** | Tracks positions and risk |
| **Data Processor** | Processes market data |
| **Executor** | Executes trades |

## Example Workflows

### Workflow 1: Paper Trading Test

```bash
# 1. Start IB TWS/Gateway on port 7497
# 2. Edit config with your symbols
vim config/trading_config.yaml

# 3. Start the system
python main.py

# 4. Monitor in another terminal
tail -f logs/trading_bot.log

# 5. Stop with Ctrl+C
```

### Workflow 2: Strategy Development

```bash
# 1. Create new strategy in src/strategies/
vim src/strategies/strategies.py

# 2. Add to system initialization in src/system.py
# 3. Update config
# 4. Test in demo first
python demo.py

# 5. Run live if demo successful
python main.py
```

### Workflow 3: Backtesting Strategy

Coming soon! Backtesting module will enable:
- Historical performance evaluation
- Parameter optimization
- Risk analysis

## Troubleshooting

### "Failed to connect to IB"

**Check:**
1. TWS/Gateway is running
2. Port is 7497 (not 7496 for live)
3. Firewall allows connections
4. Account is active

```bash
# Verify port is listening
lsof -i :7497  # macOS/Linux
```

### "No market data received"

**Check:**
1. Symbols are correct (e.g., "AAPL" not "apple")
2. Market is open (9:30 AM - 4:00 PM ET)
3. Subscription is active
4. Account has market data permission

### "Insufficient cash" error

**Solutions:**
1. Reduce `default_trade_size` in config
2. Reduce `max_position_size`
3. Increase `initial_capital`
4. Check existing positions

### View Logs

```bash
# View current log
tail -f logs/trading_bot.log

# View all logs
cat logs/trading_bot.log

# Filter by level
grep "ERROR" logs/trading_bot.log
grep "WARNING" logs/trading_bot.log
```

## What's Included

### Strategies
- ✅ MACD-RSI Crossover - Trend following
- ✅ Bollinger Bands Breakout - Mean reversion
- ✅ EMA Momentum - Momentum-based

### Technical Indicators
- ✅ EMA (Exponential Moving Average)
- ✅ MACD (Moving Average Convergence Divergence)
- ✅ RSI (Relative Strength Index)
- ✅ Bollinger Bands
- ✅ ATR (Average True Range)
- ✅ Stochastic

### Features
- ✅ Real-time market data
- ✅ Automatic trade execution
- ✅ Risk management
- ✅ Performance tracking
- ✅ Position monitoring
- ✅ Comprehensive logging

### Coming Soon
- 📋 Real-time dashboard
- 📋 Historical backtesting
- 📋 Options trading
- 📋 Machine learning signals

## Performance Metrics

The system tracks:

- **Win Rate** - % of profitable trades
- **Sharpe Ratio** - Risk-adjusted returns
- **Max Drawdown** - Largest peak-to-trough loss
- **Profit Factor** - Total gains / Total losses
- **Total P&L** - Profit and loss
- **Return %** - Percentage return

## Next Steps

1. **Run Demo**: `python demo.py`
2. **Understand Config**: Read `config/trading_config.yaml`
3. **Start Trading**: `python main.py`
4. **Monitor**: `tail -f logs/trading_bot.log`
5. **Customize**: Add your own strategies
6. **Backtest**: Use backtesting (coming soon)

## Important Notes

⚠️ **Paper Trading Only** - This system is configured for paper trading

⚠️ **Test First** - Always test in demo mode first

⚠️ **Monitor System** - Don't leave unattended for long periods

⚠️ **Review Trades** - Monitor all trades carefully

⚠️ **Adjust Parameters** - Fine-tune based on your preferences

## Support Resources

- **README.md** - Full documentation
- **DEVELOPMENT.md** - Development guide
- **logs/trading_bot.log** - System logs
- Code docstrings - Inline documentation

## Quick Commands Reference

```bash
# Setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run
python demo.py          # Demo mode
python main.py          # Live trading
tail -f logs/trading_bot.log  # View logs

# Config
vim config/trading_config.yaml
vim .env

# Development
python -m pytest tests/
python -m pylint src/
```

## Good Luck! 🚀

You now have a full algorithmic trading system. Start with the demo, understand the configuration, then run live trading.

Remember: **Always test thoroughly before deploying real capital.**
