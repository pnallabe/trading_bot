# ✅ Trading Bot - Setup Checklist

## Pre-Setup
- [ ] Python 3.8+ installed
- [ ] Interactive Brokers account (optional, for live trading)
- [ ] TWS/Gateway running (port 7497 for paper trading)
- [ ] Git configured (optional)

## Installation
```bash
# 1. Navigate to project directory
cd /Users/swarnabale/Documents/Pradeep_Projects/trading_bot

# 2. Create virtual environment
python3 -m venv venv

# 3. Activate virtual environment
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt
```

- [ ] Virtual environment created
- [ ] Virtual environment activated
- [ ] Dependencies installed
- [ ] No installation errors

## Configuration
```bash
# 1. Review configuration
cat config/trading_config.yaml

# 2. Create .env file (optional)
cp .env.example .env

# 3. Edit configuration
# vim config/trading_config.yaml
```

- [ ] Configuration reviewed
- [ ] Initial capital set correctly
- [ ] Symbols configured
- [ ] Strategies enabled

## Testing
```bash
# 1. Run demo (no IB needed)
python demo.py

# 2. Check demo output
# Should show portfolio, indicators, strategies, etc.
```

- [ ] Demo runs successfully
- [ ] Demo shows all features
- [ ] No errors in demo
- [ ] Logs created in logs/ directory

## Pre-Trading Setup
For live trading, complete these additional steps:

```bash
# 1. Start IB TWS or Gateway
# 2. Connect to paper trading (port 7497)
# 3. Login with your IB account
# 4. Verify account is active
```

- [ ] IB TWS/Gateway started
- [ ] Connected to paper trading (port 7497)
- [ ] Account logged in
- [ ] Account status: Active
- [ ] Market data subscriptions active

## Verification Commands
```bash
# Check Python version
python --version

# Check virtual environment
which python

# List installed packages
pip list | grep -E "pandas|numpy|ibapi"

# Test imports
python -c "from src.system import TradingSystem; print('✅ Import successful')"

# Check configuration
python -c "from src.utils import load_config; c=load_config(); print('✅ Config loaded')"
```

- [ ] Python 3.8+ confirmed
- [ ] Virtual environment active
- [ ] Key packages installed
- [ ] Imports working
- [ ] Configuration loading

## Project Structure Verification
```bash
# Check directory structure
ls -la src/
ls -la config/
ls -la logs/

# Check files exist
test -f src/system.py && echo "✅ system.py"
test -f src/utils.py && echo "✅ utils.py"
test -f config/trading_config.yaml && echo "✅ trading_config.yaml"
test -f requirements.txt && echo "✅ requirements.txt"
```

- [ ] src/ directory exists
- [ ] config/ directory exists
- [ ] logs/ directory exists
- [ ] Main files present
- [ ] Configuration file present

## Documentation Review
- [ ] Read START_HERE.md
- [ ] Reviewed README.md
- [ ] Read QUICKSTART.md
- [ ] Understood configuration options
- [ ] Reviewed risk management settings

## Configuration Review
Check these settings:

**Account Settings**
- [ ] initial_capital is correct (e.g., 100000)
- [ ] max_position_size reasonable (e.g., 0.05)
- [ ] max_portfolio_risk set (e.g., 0.02)

**Trading Parameters**
- [ ] default_trade_size appropriate
- [ ] stop_loss_percent set (e.g., 0.05)
- [ ] take_profit_percent set (e.g., 0.15)

**Strategies**
- [ ] At least one strategy enabled
- [ ] Symbols list populated
- [ ] Symbols are valid ticker symbols

**Logging**
- [ ] Log level set (INFO or DEBUG)
- [ ] Log file path valid

## First Run Preparation
- [ ] Demo tested successfully
- [ ] Configuration verified
- [ ] Documentation reviewed
- [ ] Risk settings understood
- [ ] Symbols prepared

## Starting Trading
```bash
# Option 1: Demo mode (no IB needed)
python demo.py

# Option 2: Live trading (requires IB)
python main.py
```

- [ ] Ready to start demo
- [ ] Ready to start live trading (if IB available)

## Monitoring Setup
```bash
# Watch logs in another terminal
tail -f logs/trading_bot.log

# Monitor system status
# The system prints status every 60 seconds
```

- [ ] Logs location known
- [ ] Know how to monitor logs
- [ ] Understand log levels (DEBUG, INFO, WARNING, ERROR)

## Troubleshooting Preparation
- [ ] Bookmarked QUICKSTART.md troubleshooting section
- [ ] Know how to check logs
- [ ] Know how to enable debug mode
- [ ] Know where to find help

## Post-Setup
- [ ] System running successfully
- [ ] Demo completed
- [ ] Logs being generated
- [ ] Ready for customization

## Customization Options
- [ ] Add custom strategies (optional)
- [ ] Adjust indicator parameters (optional)
- [ ] Configure risk settings (optional)
- [ ] Add additional symbols (optional)

## Maintenance
- [ ] Check logs regularly
- [ ] Monitor performance metrics
- [ ] Adjust parameters as needed
- [ ] Review trades periodically

## Final Verification
```bash
# Everything working?
python demo.py  # Should complete successfully
python main.py  # Should connect (if IB running)
tail logs/trading_bot.log  # Should show activity
```

- [ ] Demo works
- [ ] System can connect (if IB available)
- [ ] Logs show activity
- [ ] No errors

## ✅ READY TO TRADE

Congratulations! Your trading system is set up and ready to use.

### Next Steps:
1. Run demo: `python demo.py`
2. Review documentation
3. Start trading: `python main.py`

### Support:
- See START_HERE.md for complete guide
- See README.md for full documentation
- Check logs for troubleshooting
- Review DEVELOPMENT.md for customization

---

## Quick Command Reference

```bash
# Activate environment
source venv/bin/activate

# Run demo
python demo.py

# Run live trading
python main.py

# View logs
tail -f logs/trading_bot.log

# Enable debug logging
# Edit config/trading_config.yaml and set:
# logging:
#   level: "DEBUG"

# Check configuration
python -c "from src.utils import load_config; import json; print(json.dumps(load_config(), indent=2))"
```

---

**Status: Ready for Trading** ✅

*Complete all checklist items before proceeding to trading.*
