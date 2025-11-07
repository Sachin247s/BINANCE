# 🤖 Binance Futures Trading Bot

A professional-grade CLI-based trading bot for Binance USDT-M Futures with support for multiple order types and advanced trading strategies.

## ✨ Features

### ✅ Core Functionality
- **Market Orders**: Instant execution at market price
- **Limit Orders**: Execute at specified price with full validation
- Real-time order tracking and status management
- Comprehensive input validation and error handling
- Position management awareness

### 🚀 Advanced Trading Strategies (Bonus)
- **Stop-Limit Orders**: Trigger limit orders at specific price levels
- **OCO (One-Cancels-Other)**: Simultaneous take-profit and stop-loss orders
- **TWAP (Time-Weighted Average Price)**: Split large orders into smaller chunks
- **Grid Trading**: Automated buy-low/sell-high within price ranges

### 🛡️ Safety Features
- Testnet mode for risk-free testing
- Dry-run simulation mode
- Order size and value limits
- API key management via environment variables
- Structured logging with detailed audit trail

## 📋 Prerequisites

- Python 3.8+
- Binance Futures account (testnet recommended for initial testing)
- API keys from Binance (https://www.binance.com/en/account/api-management)

## 🚀 Installation

### 1. Clone or Extract Project
```bash
unzip siddharth786s1_binance_bot.zip
cd siddharth786s1-binance-bot
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
```bash
cp .env.example .env
# Edit .env with your API keys and settings
```

## 🔑 API Key Setup

1. Go to https://www.binance.com/en/account/api-management
2. Create a new API key
3. Enable "Futures Trading" permission
4. Set IP whitelist (recommended: use your IP only)
5. Copy the API key and Secret to `.env` file

### For Testnet (Recommended First):
1. Visit https://testnet.binancefuture.com
2. Create testnet account
3. Generate testnet API keys
4. Set `TESTNET_MODE=True` in `.env`

## 💻 Usage

### Market Orders
```bash
python src/market_orders.py BTCUSDT BUY 0.01
python src/market_orders.py ETHUSDT SELL 0.5
```

### Limit Orders
```bash
python src/limit_orders.py ETHUSDT SELL 0.5 2500.00
python src/limit_orders.py BTCUSDT BUY 0.01 40000.00
```

### Stop-Limit Orders
```bash
python src/advanced/stop_limit.py BTCUSDT BUY 0.01 40000 40500
python src/advanced/stop_limit.py ETHUSDT SELL 1.0 2000 1950
```

### OCO (One-Cancels-Other)
```bash
python src/advanced/oco.py BTCUSDT BUY 0.01 45000 35000
# Entry: Market buy 0.01 BTC
# Take-Profit: Sell at 45,000 (or higher)
# Stop-Loss: Sell at 35,000 (or lower)
```

### TWAP Strategy
```bash
python src/advanced/twap.py BTCUSDT BUY 1.0 3600 12
# Buy 1 BTC total over 1 hour in 12 slices (5 min each)
```

### Grid Trading
```bash
python src/advanced/grid.py BTCUSDT 40000 50000 10 0.01
# Create grid between 40k-50k with 10 levels, 0.01 BTC per level
```

## ⚙️ Configuration

Edit `.env` file to configure:

```env
# API Credentials
BINANCE_API_KEY=your_key_here
BINANCE_API_SECRET=your_secret_here

# Trading Mode
TESTNET_MODE=True              # Use testnet (recommended)
DRY_RUN=False                  # Simulate without executing

# Safety Limits
MAX_ORDER_VALUE=1000           # Maximum order value in USDT
MAX_POSITION_SIZE=10           # Maximum position size

# Logging
LOG_FILE=bot.log               # Log file location
```

## 📝 Logging

All actions are logged to `bot.log` with timestamps, status, and error details:

```
2025-11-07 14:23:45 | INFO | BTCUSDT | MARKET BUY | Qty: 0.01 | Status: FILLED | OrderID: 12345
2025-11-07 14:24:12 | INFO | ETHUSDT | LIMIT SELL | Qty: 0.5 | Price: 2500.0 | Status: NEW | OrderID: 67890
2025-11-07 14:25:00 | ERROR | BTCUSDT | Insufficient balance
```

## 🔍 Error Handling

The bot handles common errors gracefully:

- **Invalid symbol**: Must be valid Binance futures pair (e.g., BTCUSDT)
- **Insufficient balance**: Bot checks available funds
- **Invalid quantity**: Must meet minimum notional and lot size
- **Price validation**: Limit prices must be within ±10% of market price
- **API errors**: Automatic retry with exponential backoff
- **Rate limiting**: Respects Binance API rate limits

## 📁 Architecture

```
src/
├── config.py          # Configuration management
├── utils.py           # Validation and logging utilities
├── market_orders.py   # Market order implementation
├── limit_orders.py    # Limit order implementation
└── advanced/
    ├── stop_limit.py  # Stop-limit orders
    ├── oco.py         # OCO strategy
    ├── twap.py        # TWAP splitting strategy
    └── grid.py        # Grid trading strategy
```

## ⚠️ Safety Warnings

**CRITICAL**:
- Always test on **TESTNET** first
- Start with **DRY_RUN=True** to simulate orders
- Never use live API keys in version control
- Set appropriate `MAX_ORDER_VALUE` and `MAX_POSITION_SIZE` limits
- Monitor bot.log for errors and unusual activity
- Understand the risks of automated trading

## 🆘 Troubleshooting

**"API credentials not configured"**
- Check `.env` file exists
- Verify `BINANCE_API_KEY` and `BINANCE_API_SECRET` are set

**"Invalid symbol"**
- Verify symbol format: BTCUSDT, ETHUSDT, etc.
- Check symbol is available on Binance Futures

**"Insufficient balance"**
- Ensure account has sufficient USDT
- Check testnet account is funded

**"Price outside acceptable range"**
- For limit orders, price must be within ±10% of current price
- Check current market price and adjust accordingly

**Orders not executing on testnet**
- Verify `TESTNET_MODE=True` in `.env`
- Confirm testnet account is funded
- Check API keys are from testnet

## 📊 Performance Considerations

- **Market orders**: Execute immediately but may have slippage
- **Limit orders**: Precise execution but may not fill
- **TWAP**: Minimizes market impact for large orders
- **Grid trading**: Automated but requires monitoring

## 🎯 Edge Cases Handled

- Network disconnection (retry logic)
- Partial order fills
- Order cancellation on error
- Position size limits
- API rate limiting (429 errors)
- Maintenance windows

## 📄 License

MIT License - See LICENSE file

## 📞 Support

For issues or questions, open an issue on GitHub or check the logs in `bot.log`.

---

**Happy Trading! 🚀**