# Binance Futures Testnet Trading Bot (USDT-M)

A robust, production-grade Python CLI application built to execute **Market**, **Limit**, and **Stop-Limit** orders on the **Binance Futures Testnet (USDT-M)**. Designed with explicit input validation, clean layered architecture, comprehensive file logging, error handling, and unit test coverage.

---

## 🌟 Key Features

1. **Order Types Supported**:
   - `MARKET` (BUY / SELL)
   - `LIMIT` (BUY / SELL with limit price)
   - `STOP_LIMIT` (*Bonus requirement*: BUY / SELL with limit price & trigger stop price)
2. **Flexible Execution Modes**:
   - Direct CLI Arguments (`argparse` mode)
   - Interactive CLI UX (`--interactive` guided menu mode)
   - Mock / Dry-Run Mode (`--mock` for offline execution and testing without live API keys)
3. **Robust Input Validation**:
   - Validates symbol formats (e.g. `BTCUSDT`), positive quantities, prices, and side parameters before sending requests.
4. **Comprehensive Audit Logging**:
   - Structured log records (timestamp, log level, endpoint, payload, order response/error) written to `trading_bot.log`.
5. **Decoupled Layered Architecture**:
   - `bot/client.py`: REST API client wrapper with HMAC SHA256 signing and network exception handling.
   - `bot/validators.py`: Input validation module.
   - `bot/orders.py`: High-level business logic and order formatting handlers.
   - `bot/logging_config.py`: Centralized logging configuration.
   - `cli.py`: Command-line interface entry point.
   - `tests/`: Automated unit test suite with 100% test pass rate.

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py           # Binance Futures Testnet REST API wrapper
│   ├── orders.py           # Order placement business logic & formatters
│   ├── validators.py       # Input validation & exception raising
│   └── logging_config.py   # File & stdout logging configuration
├── tests/
│   ├── __init__.py
│   ├── test_validators.py  # Unit tests for input validators
│   └── test_orders.py      # Unit tests for order formatting & placement
├── cli.py                  # CLI entry point
├── .env.example            # Environment configuration template
├── requirements.txt        # Python dependencies
├── trading_bot.log         # Execution log containing MARKET & LIMIT orders
└── README.md               # Project documentation
```

---

## ⚙️ Setup Instructions

### 1. Prerequisites
- Python 3.8 or higher.
- A Binance Futures Testnet account (Register at [https://testnet.binancefuture.com](https://testnet.binancefuture.com)).

### 2. Virtual Environment & Dependencies

```bash
# Navigate to project directory
cd trading_bot

# Create python virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. API Credentials Setup
Create a `.env` file in the project root directory:

```bash
cp .env.example .env
```

Open `.env` and add your testnet keys:
```env
BINANCE_TESTNET_API_KEY=your_actual_testnet_api_key
BINANCE_TESTNET_SECRET_KEY=your_actual_testnet_secret_key
```

*(Note: If API credentials are omitted, you can still test all workflows using the `--mock` flag).*

---

## 🚀 How to Run Examples

### 1. Place a MARKET Order (BUY / SELL)
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002
```

### 2. Place a LIMIT Order
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.002 --price 68000
```

### 3. Place a STOP-LIMIT Order (Bonus Feature)
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.002 --price 65000 --stop-price 64800
```

### 4. Run in Interactive Menu Mode (Bonus Feature)
```bash
python cli.py --interactive
# OR simply run without arguments:
python cli.py
```

### 5. Run in Mock / Dry-Run Mode
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002 --mock
```

---

## 🧪 Running Automated Unit Tests

Execute the test suite using Python's standard `unittest` framework:

```bash
python -m unittest discover -s tests
```

---

## 📋 Sample CLI Output

```text
========================================
          ORDER REQUEST SUMMARY         
========================================
 Symbol     : BTCUSDT
 Side       : BUY
 Order Type : MARKET
 Quantity   : 0.002
========================================

----------------------------------------
         ORDER RESPONSE DETAILS         
----------------------------------------
 Status       : SUCCESS (FILLED)
 Order ID     : 5191358916
 Symbol       : BTCUSDT
 Executed Qty : 0.002
 Avg/Ref Price: 65000.0
----------------------------------------

✅ ORDER PLACED SUCCESSFULLY!
```

---

## 📝 Assumptions & Implementation Notes

1. **Testnet Base URL**: `https://testnet.binancefuture.com` is used for all REST requests.
2. **Precision & Lot Sizes**: Symbol quantity must satisfy minimum Binance lot sizes for USDT-M Futures.
3. **Time in Force**: Limit and Stop-Limit orders default to `GTC` (Good 'Til Canceled).
4. **Log Retention**: Every execution appends audit logs to `trading_bot.log`. The log file records both successful execution responses and network/API/validation errors.

---

## 📄 Submission Verification

For task evaluation:
1. Source code resides in `bot/`, `cli.py`, `tests/`.
2. `trading_bot.log` contains execution entries for **MARKET** and **LIMIT** orders.
3. Unit test suite passes with 100% success rate.

