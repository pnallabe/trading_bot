# API Limitations & Alternative Solutions

## 🚫 Interactive Brokers API Limitation

### The Issue
**API support is not available for accounts that support commission-free trading** on Interactive Brokers.

If you have a commission-free trading account with IB, you will receive this error:
```
Error 502: Couldn't connect to TWS. Confirm that "Enable ActiveX and Socket EClients" 
is enabled and connection port is the same as "Socket Port" on the TWS "Edit->Global 
Configuration...->API->Settings" menu.
```

This is a **limitation imposed by Interactive Brokers**, not a bug in the code.

### Why This Happens
Interactive Brokers offers commission-free trading through specific partnerships (e.g., with certain brokerage firms). However, API access requires a **Professional/Pro Account** that pays commissions.

---

## ✅ Solution 1: Upgrade to IB Pro Account (Direct Path)

### Requirements:
- Maintain minimum account balance (typically $25,000+)
- Pay commissions on trades (~$1-2 per trade)
- Full API access enabled
- All trading tools and data available

### Steps:
1. Contact **Interactive Brokers Support**
2. Request upgrade from Commission-Free to Pro Account
3. Once approved, enable Socket API:
   - Open TWS
   - Edit → Global Configuration → API → Settings
   - Enable "ActiveX and Socket EClients"
   - Set Socket Port to **7497** (paper) or **7496** (live)
   - Restart TWS

### Cost-Benefit:
- **Cost**: ~$1-2 per trade
- **Benefit**: Full API access, complete trading automation, all indicators/data

---

## ✅ Solution 2: Switch to Alpaca (Recommended for Beginners)

### Why Alpaca?
- ✅ Free commission trading
- ✅ Excellent API (REST + WebSocket)
- ✅ Paper trading built-in
- ✅ Crypto and stocks trading
- ✅ Free real-time data
- ✅ No account minimums

### Integration Steps

#### 1. Create Alpaca Account
- Go to: https://alpaca.markets
- Sign up (free)
- Get API keys from Dashboard

#### 2. Install Alpaca SDK
```bash
pip install alpaca-trade-api
```

#### 3. Create Alpaca Connection Module
```python
# src/alpaca_connection/connection.py
import logging
from typing import Dict, List, Optional
from alpaca_trade_api import REST, Stream
from alpaca_trade_api.entity import Asset

class AlpacaConnection:
    """Alpaca API Connection Manager"""
    
    def __init__(self, api_key: str, api_secret: str, base_url: str = None):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url or 'https://paper-api.alpaca.markets'
        
        self.api = REST(
            api_key=api_key,
            secret_key=api_secret,
            base_url=self.base_url
        )
        
        self.logger = logging.getLogger("TradingBot.AlpacaConnection")
        self.is_connected = False
        
    def connect(self) -> bool:
        """Test connection to Alpaca"""
        try:
            account = self.api.get_account()
            self.is_connected = True
            self.logger.info(f"Connected to Alpaca. Account: {account.account_number}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to connect: {e}")
            return False
    
    def place_order(self, symbol: str, qty: int, side: str, order_type: str = 'market', limit_price: float = None) -> Dict:
        """Place an order"""
        try:
            order = self.api.submit_order(
                symbol=symbol,
                qty=qty,
                side=side,
                type=order_type,
                time_in_force='day',
                limit_price=limit_price if order_type == 'limit' else None
            )
            self.logger.info(f"Order placed: {side} {qty} {symbol} @ {order.created_at}")
            return order._raw
        except Exception as e:
            self.logger.error(f"Order placement failed: {e}")
            raise
    
    def get_positions(self) -> List[Dict]:
        """Get all open positions"""
        try:
            positions = self.api.list_positions()
            return [pos._raw for pos in positions]
        except Exception as e:
            self.logger.error(f"Failed to get positions: {e}")
            return []
    
    def get_bars(self, symbol: str, timeframe: str = '5Min', limit: int = 100) -> List[Dict]:
        """Get historical bars"""
        try:
            barset = self.api.get_barset(symbol, timeframe, limit=limit)
            return barset[symbol]._raw if barset else []
        except Exception as e:
            self.logger.error(f"Failed to get bars: {e}")
            return []
```

#### 4. Update Configuration
```yaml
# config/trading_config.yaml
broker: "alpaca"

alpaca:
  api_key: "${ALPACA_API_KEY}"
  api_secret: "${ALPACA_API_SECRET}"
  base_url: "https://paper-api.alpaca.markets"  # paper trading
  
# Create .env file with:
ALPACA_API_KEY=your_key_here
ALPACA_API_SECRET=your_secret_here
```

#### 5. Update Main System
```python
# Update src/system.py to support both brokers
from src.ib_connection.connection import IBConnection
from src.alpaca_connection.connection import AlpacaConnection

class TradingSystem:
    def __init__(self, config: Dict, broker: str = "ib"):
        self.broker = broker
        
        if broker == "ib":
            self.connection = IBConnection(
                host=config['ib_connection']['host'],
                port=config['ib_connection']['port']
            )
        elif broker == "alpaca":
            self.connection = AlpacaConnection(
                api_key=config['alpaca']['api_key'],
                api_secret=config['alpaca']['api_secret']
            )
```

### Alpaca Cost:
- **Cost**: FREE
- **Benefit**: Immediate API access, no minimum balance

---

## ✅ Solution 3: TD Ameritrade / Schwab

### Why TD Ameritrade?
- ✅ Paper trading account
- ✅ Good API (schwab-py library)
- ✅ Real-time data
- ✅ No minimum account balance

### Integration:
```bash
pip install schwab-py
```

Similar integration process to Alpaca - create adapter module for `src/td_connection/`

---

## ✅ Solution 4: Keep Demo Mode & Backtesting

### No API Required:
1. **Run Demo**: Full strategy testing without live connections
   ```bash
   python demo.py
   ```

2. **Run Backtests**: Historical data testing
   ```bash
   python -m backtrader
   ```

3. **Test Strategies**: Validate logic before deployment

### Benefits:
- ✅ No account limitations
- ✅ Test all strategies
- ✅ Validate signals
- ✅ Zero cost

---

## 🎯 Recommended Path

### For Immediate Testing:
```bash
python demo.py
```

### For Live Trading on Budget:
1. Create Alpaca account (free)
2. Update configuration to use Alpaca
3. Run trading system

### For Maximum Features:
1. Contact IB Support for Pro Account upgrade
2. Enable Socket API
3. Run system unchanged

---

## 📊 Comparison Table

| Feature | IB Pro | Alpaca | TD Ameritrade | Demo |
|---------|--------|--------|---------------|------|
| **Cost** | $1-2/trade | FREE | FREE | FREE |
| **Setup Time** | 1-2 weeks | 5 minutes | 1 day | Immediate |
| **API Quality** | Excellent | Good | Good | N/A |
| **Minimum Balance** | $25K+ | $0 | $0 | N/A |
| **Real-Time Data** | Yes | Yes | Yes | Simulated |
| **Live Trading** | Yes | Yes | Yes | No |
| **Demo/Paper** | Yes | Yes | Yes | Yes |

---

## 🚀 Next Steps

### Choose Your Path:

**Option A - Demo/Backtesting (No Code Changes)**
```bash
python demo.py
```

**Option B - Alpaca (Recommended, 30 min setup)**
- Create account at alpaca.markets
- Get API keys
- Create `src/alpaca_connection/connection.py`
- Update config
- Run trading bot

**Option C - IB Pro (Best features, longer setup)**
- Contact IB Support
- Upgrade account
- Enable API
- Run trading bot unchanged

**Option D - TD Ameritrade/Schwab**
- Create account
- Create adapter module
- Update config
- Run trading bot

---

## 💡 Architecture Flexibility

Your trading system is **broker-agnostic**:

```
┌─────────────────────────────────┐
│   Strategy & Portfolio Logic    │
│  (Fully Broker-Independent)     │
└────────────────┬────────────────┘
                 │
        ┌────────┴────────┐
        │                 │
    ┌───▼────┐       ┌───▼────┐
    │   IB   │       │ Alpaca │
    │Connection  │       │Connection  │
    └────────┘       └────────┘
        │                 │
    IB Servers        Alpaca Servers
```

All strategies, indicators, and portfolio management work identically regardless of broker!

---

## 📞 Support Resources

- **Alpaca Docs**: https://docs.alpaca.markets
- **TD Ameritrade Docs**: https://developer.schwab.com
- **IB API Guide**: https://www.interactivebrokers.com/en/trading/tws.php
- **Project Demo**: `python demo.py`

---

## ✅ Summary

- ❌ **Can't use**: IB Commission-Free Account API
- ✅ **Can use immediately**: Demo mode for testing
- ✅ **Can use today**: Alpaca (free, 5 min setup)
- ✅ **Can use**: TD Ameritrade, Schwab
- ✅ **Can upgrade**: IB Pro Account (1-2 weeks)

**Start with `python demo.py` - everything works!** 🚀
