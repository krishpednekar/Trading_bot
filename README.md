# 🤖 Binance Futures Testnet Trading Bot

A production-quality CLI trading bot for **Binance USDT-M Futures Testnet**.  
Supports **MARKET**, **LIMIT**, and **STOP_MARKET** orders with clean architecture, structured logging, and full input validation.

---

## 📁 Project Structure

```
trading_bot/
│
├── bot/
│   ├── __init__.py          # Package marker
│   ├── client.py            # Binance Futures client wrapper
│   ├── orders.py            # Order placement logic
│   ├── validators.py        # CLI input validation
│   └── logging_config.py   # Structured logging setup
│
├── cli.py                   # CLI entry point
├── requirements.txt
├── .env.example             # Template for API credentials
├── .gitignore
├── README.md
└── logs/                    # Auto-created; stores bot.log
```

---

## ⚙️ Setup Instructions

### 1. Clone / download the project

```bash
git clone https://github.com/your-username/trading-bot.git
cd trading-bot
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate.bat       # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API credentials

```bash
cp .env.example .env
```

Open `.env` and fill in your testnet keys (see next section).

---

## 🔑 How to Generate Binance Futures Testnet API Keys

1. Visit **[https://testnet.binancefuture.com](https://testnet.binancefuture.com)**
2. Click **"Log In"** — authenticate with your **GitHub** account (no email needed)
3. Navigate to **"API Management"** in the top-right user menu
4. Click **"Generate Key"** — the key and secret are displayed once; copy them immediately
5. Paste them into your `.env` file:

```dotenv
BINANCE_API_KEY=abc123...
BINANCE_API_SECRET=xyz789...
```

> ⚠️ **Never commit `.env` to version control.** It is listed in `.gitignore`.

---

## 🚀 Running the Bot

### MARKET BUY order

```bash
python cli.py \
  --symbol BTCUSDT \
  --side   BUY \
  --type   MARKET \
  --quantity 0.001
```

### MARKET SELL order

```bash
python cli.py \
  --symbol   BTCUSDT \
  --side     SELL \
  --type     MARKET \
  --quantity 0.001
```

### LIMIT BUY order

```bash
python cli.py \
  --symbol   BTCUSDT \
  --side     BUY \
  --type     LIMIT \
  --quantity 0.001 \
  --price    50000
```

### LIMIT SELL order

```bash
python cli.py \
  --symbol   BTCUSDT \
  --side     SELL \
  --type     LIMIT \
  --quantity 0.001 \
  --price    70000
```

### STOP_MARKET SELL order *(bonus)*

Places a market sell order that triggers when price hits the stop level.

```bash
python cli.py \
  --symbol   BTCUSDT \
  --side     SELL \
  --type     STOP_MARKET \
  --quantity 0.001 \
  --price    60000
```

---

## 📋 Sample Output

```
=== ORDER REQUEST SUMMARY ===
  Symbol   : BTCUSDT
  Side     : BUY
  Type     : MARKET
  Quantity : 0.001

=== ORDER RESPONSE ===
  Order ID     : 3847291038
  Status       : FILLED
  Executed Qty : 0.001
  Avg Price    : 65432.10

✓  Order placed successfully! (ID: 3847291038)
```

On failure:

```
✗  Order placement failed: Binance API error [400] — code=-1111, message=Precision is over the maximum defined for this asset.
```

---

## 📄 Logs

All activity is written to `logs/bot.log` in structured format:

```
2024-05-10 14:22:01 | INFO     | bot.client | Binance Futures Testnet client initialised.
2024-05-10 14:22:01 | INFO     | bot.orders | Placing order — symbol=BTCUSDT side=BUY type=MARKET qty=0.001 price=None
2024-05-10 14:22:02 | INFO     | bot.orders | MARKET order response: {'orderId': 3847291038, ...}
```

The `logs/` directory is created automatically if it does not exist.

---

## 🧩 Architecture Overview

| Module | Responsibility |
|---|---|
| `cli.py` | Argument parsing, user I/O, orchestration |
| `bot/validators.py` | Pure input validation; raises `ValidationError` |
| `bot/client.py` | Creates authenticated python-binance `Client` |
| `bot/orders.py` | Dispatches typed orders to the Binance API |
| `bot/logging_config.py` | Configures file + console logging |

---

## ✅ Supported Order Types

| Type | `--price` required? | Description |
|---|---|---|
| `MARKET` | No | Executes immediately at best market price |
| `LIMIT` | Yes | Rests in the order book at the specified price |
| `STOP_MARKET` | Yes | Triggers a market order at the specified stop price |

---

## 🔒 Assumptions

- Operates exclusively on **Binance USDT-M Futures Testnet** — no real funds are ever used.
- `quantity` maps directly to **contract quantity** (not notional USD value). Ensure your quantity meets the symbol's minimum lot size.
- LIMIT orders use **GTC** (Good Till Cancelled) time-in-force by default.
- The bot does **not** manage positions, leverage, or margin settings — set these in the testnet UI if needed.
- Python **3.9+** is recommended.

---

## 🛠 Troubleshooting

| Error | Fix |
|---|---|
| `EnvironmentError: BINANCE_API_KEY … must be set` | Copy `.env.example` → `.env` and fill in real testnet keys |
| `Binance API error [400] code=-1111` | Quantity precision too high — reduce decimal places |
| `Binance API error [400] code=-2019` | Insufficient margin — add USDT to your testnet wallet |
| `Ping failed` | Check internet connectivity or testnet status |

---

## 📜 License

MIT — free to use, modify, and distribute.