# Trading Bot Development Guide

This guide provides detailed information on developing, extending, and maintaining the trading bot system.

## Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────────────┐
│                    Main System Controller                        │
│                    (src/system.py)                              │
└────┬────────────────┬──────────────┬──────────────┬─────────────┘
     │                │              │              │
     ▼                ▼              ▼              ▼
┌──────────┐  ┌────────────┐  ┌────────────┐  ┌──────────┐
│IB Conn   │  │Strategies  │  │Portfolio   │  │ Data     │
│Manager   │  │Engine      │  │Manager     │  │Processor │
└──────────┘  └────────────┘  └────────────┘  └──────────┘
     │              │              │              │
     ▼              ▼              ▼              ▼
 ┌─────────────────────────────────────────────────────┐
 │         Utility Modules & Infrastructure             │
 │    (Logging, Config, Indicators, Data Cache)        │
 └─────────────────────────────────────────────────────┘
```

### Data Flow

```
Market Data (IB)
    │
    ▼
Data Processor ──► Cache & Aggregation
    │
    ▼
Strategy Analysis
    │
    ├─► Signal Generation
    │
    ▼
Risk Check (Portfolio Manager)
    │
    ├─► Can Execute?
    │   ├─ Yes: Execute Trade
    │   └─ No: Reject
    │
    ▼
Trade Executor
    │
    ▼
Portfolio Update
    │
    ▼
Performance Tracking
```

## Adding a New Strategy

### Step 1: Create Strategy Class

Create a new file in `src/strategies/`:

```python
from src.strategies.strategies import BaseStrategy, Signal, SignalType
from src.indicators.indicators import TechnicalIndicators, IndicatorAnalyzer


class MyCustomStrategy(BaseStrategy):
    """My Custom Trading Strategy."""
    
    def __init__(self, symbols: List[str], param1: float = 0.1):
        """
        Initialize strategy.
        
        Args:
            symbols: List of symbols to trade
            param1: Custom parameter
        """
        super().__init__("MyCustomStrategy", symbols)
        self.param1 = param1
        self.price_history = {symbol: [] for symbol in symbols}
    
    def analyze(self, symbol: str, price_data: Dict) -> Optional[Signal]:
        """
        Analyze and generate trading signal.
        
        Args:
            symbol: Stock symbol
            price_data: Dictionary with 'close', 'high', 'low' keys
            
        Returns:
            Signal object or None if no signal
        """
        close_price = price_data.get('close', 0)
        
        if close_price <= 0:
            return None
        
        # Update history
        self.price_history[symbol].append(close_price)
        if len(self.price_history[symbol]) > 100:
            self.price_history[symbol].pop(0)
        
        # Check minimum data
        if len(self.price_history[symbol]) < 20:
            return None
        
        prices = self.price_history[symbol]
        
        # Implement your analysis logic
        # ...
        
        # Generate signal
        signal_strength = 0.0
        signal_type = SignalType.HOLD
        reason = ""
        
        if signal_type != SignalType.HOLD:
            return Signal(
                symbol=symbol,
                signal_type=signal_type,
                strength=signal_strength,
                timestamp=datetime.now(),
                indicators={},
                reason=reason
            )
        
        return None
```

### Step 2: Register Strategy

Update `src/system.py` in the `_init_strategies()` method:

```python
elif name == 'my_custom_strategy':
    strategies[name] = MyCustomStrategy(
        symbols,
        param1=indicators_cfg.get('param1', 0.1)
    )
```

### Step 3: Add Configuration

Update `config/trading_config.yaml`:

```yaml
strategies:
  - name: "my_custom_strategy"
    enabled: true
    symbols: ["AAPL", "MSFT"]

indicators:
  param1: 0.15
```

### Step 4: Test Strategy

Create a test in `tests/test_strategies.py`:

```python
def test_my_custom_strategy():
    symbols = ["AAPL"]
    strategy = MyCustomStrategy(symbols)
    
    price_data = {'close': 100, 'high': 101, 'low': 99}
    signal = strategy.analyze("AAPL", price_data)
    
    assert signal is None or isinstance(signal, Signal)
```

## Adding a New Technical Indicator

### Step 1: Implement Indicator

Add to `src/indicators/indicators.py`:

```python
@staticmethod
def my_indicator(prices: List[float], period: int = 20) -> float:
    """
    Calculate my custom indicator.
    
    Args:
        prices: List of prices
        period: Calculation period
        
    Returns:
        Indicator value
    """
    if len(prices) < period:
        return 0.0
    
    prices = np.array(prices[-period:])
    
    # Implement calculation
    result = np.mean(prices)  # Example
    
    return float(result)
```

### Step 2: Create Signal Generator (Optional)

Add to `IndicatorAnalyzer`:

```python
@staticmethod
def my_indicator_signal(indicator_value: float, threshold: float = 50.0) -> int:
    """Generate signal from indicator."""
    if indicator_value > threshold:
        return 1  # BUY
    elif indicator_value < -threshold:
        return -1  # SELL
    return 0  # HOLD
```

### Step 3: Use in Strategy

```python
# In your strategy
my_ind = TechnicalIndicators.my_indicator(prices, 20)
signal = IndicatorAnalyzer.my_indicator_signal(my_ind)
```

## Modifying Configuration

### Configuration Hierarchy

1. **Default** - Hardcoded in code
2. **Config File** - `config/trading_config.yaml` (overrides defaults)
3. **Environment** - `.env` file (overrides both)

### Adding New Config Parameter

1. Add to `config/trading_config.yaml`:
```yaml
my_section:
  my_param: 0.5
```

2. Access in code:
```python
config = load_config()
value = config.get('my_section', {}).get('my_param', 0.5)
```

## Error Handling Best Practices

### Always Use Try-Except

```python
try:
    result = self.ib.request_market_data(contract)
except Exception as e:
    self.logger.error(f"Error requesting market data: {e}")
    return None
```

### Log at Appropriate Levels

```python
self.logger.debug("Detailed diagnostic info")
self.logger.info("General informational messages")
self.logger.warning("Warning - system continues but issue detected")
self.logger.error("Error - system may be impaired")
self.logger.critical("Critical - system may fail")
```

## Performance Optimization

### 1. Data Caching

Use `DataCache` to avoid redundant calculations:

```python
# Good
cached_bars = self.cache.get_bars("AAPL", 100)
rsi = TechnicalIndicators.rsi(cached_bars)

# Bad - recalculates every time
bars = fetch_from_api("AAPL")  # Slow
rsi = TechnicalIndicators.rsi(bars)
```

### 2. Reduce Calculation Frequency

```python
# Only analyze once per minute
if (datetime.now() - last_analysis).seconds >= 60:
    signal = strategy.analyze(symbol, price_data)
    last_analysis = datetime.now()
```

### 3. Use Numpy Operations

```python
# Vectorized operations are faster
import numpy as np

prices = np.array(prices)
returns = np.diff(np.log(prices))  # Vectorized
volatility = np.std(returns)
```

## Testing Strategy

### Unit Tests

Create `tests/test_indicators.py`:

```python
import pytest
from src.indicators.indicators import TechnicalIndicators


def test_ema_calculation():
    prices = [100, 101, 102, 103, 104]
    ema = TechnicalIndicators.calculate_ema(prices, 3)
    assert ema > 0
    assert isinstance(ema, float)


def test_rsi_bounds():
    prices = [100] * 100
    rsi = TechnicalIndicators.rsi(prices, 14)
    assert 0 <= rsi <= 100
```

### Integration Tests

```python
def test_strategy_signal_generation():
    strategy = MACDRSICrossoverStrategy(["AAPL"])
    
    # Simulate price data
    prices = generate_test_prices(100)
    
    signal = strategy.analyze("AAPL", {'close': prices[-1]})
    # Assert signal properties
```

## Debugging Tips

### Enable Debug Logging

In `config/trading_config.yaml`:
```yaml
logging:
  level: "DEBUG"
```

Or in code:
```python
logger = setup_logging("DEBUG")
```

### Add Debug Points

```python
self.logger.debug(f"Symbol: {symbol}, Price: {price}, Signal: {signal}")
```

### Print Intermediate Values

```python
print(f"Debug - EMA12: {ema12}, EMA26: {ema26}, MACD: {macd}")
```

### Use Python Debugger

```python
import pdb
pdb.set_trace()  # Breakpoint
```

## Common Issues and Solutions

### Issue: "Module not found"
**Solution:** Ensure proper import paths and PYTHONPATH:
```bash
export PYTHONPATH="${PYTHONPATH}:/path/to/trading_bot"
```

### Issue: "Insufficient cash"
**Solution:** Check position sizing:
```python
# Reduce trade size
default_trade_size = 5000  # Instead of 10000
```

### Issue: "No signals generated"
**Solution:** Check data is flowing:
```python
# Add debug logging
logger.debug(f"Price history length: {len(prices)}")
logger.debug(f"Latest price: {prices[-1]}")
```

### Issue: "High latency"
**Solution:** Optimize calculations:
```python
# Use numpy instead of loops
# Cache results
# Reduce indicator recalculation frequency
```

## Code Style Guidelines

### Naming Conventions

```python
# Classes: PascalCase
class PortfolioManager:
    pass

# Functions/Methods: snake_case
def calculate_volatility():
    pass

# Constants: UPPER_CASE
MAX_POSITIONS = 10
DEFAULT_RSI_PERIOD = 14

# Private methods: _leading_underscore
def _calculate_signal():
    pass
```

### Documentation

```python
def method(param1: str, param2: int) -> Dict[str, float]:
    """
    Short description.
    
    Long description with details about what this does,
    any important side effects, etc.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Dictionary with 'key1' and 'key2' values
        
    Raises:
        ValueError: When param2 is negative
        
    Example:
        >>> result = method("test", 5)
        >>> print(result['key1'])
    """
    pass
```

### Type Hints

```python
from typing import Dict, List, Optional, Tuple

def analyze(self, symbol: str, price_data: Dict[str, float]) -> Optional[Signal]:
    """Method with type hints."""
    positions: Dict[str, Position] = {}
    prices: List[float] = []
    result: Tuple[int, str] = (1, "BUY")
    return None
```

## Version Control

### Commit Messages

```
[FEATURE] Add new strategy
- Implement EMA crossover strategy
- Add configuration options
- Update documentation

[BUGFIX] Fix portfolio update timing
- Ensure equity updated after trades
- Add synchronization lock

[REFACTOR] Simplify signal generation
- Extract common logic
- Reduce code duplication

[DOCS] Update README with examples
```

### Branch Strategy

- `main` - Production-ready code
- `develop` - Development branch
- `feature/xxx` - Feature branches
- `bugfix/xxx` - Bug fix branches

## Deployment Checklist

- [ ] All tests pass
- [ ] Code reviewed
- [ ] Configuration updated
- [ ] Documentation updated
- [ ] Logging enabled
- [ ] Error handling complete
- [ ] Performance acceptable
- [ ] Paper trading tested
- [ ] No hardcoded values
- [ ] Proper exception handling

## Resources

- [Interactive Brokers API Documentation](https://interactivebrokers.com/api)
- [Technical Analysis Guide](https://www.investopedia.com/terms/t/technicalanalysis.asp)
- [Python Best Practices](https://pep8.org/)
- [Numpy Documentation](https://numpy.org/doc/)

## Support and Questions

For questions or issues:
1. Check existing code examples
2. Review docstrings
3. Check logs for error messages
4. Test in demo mode first
5. Enable debug logging
