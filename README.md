# 🤖 Binance Futures Testnet Trading Bot

A clean, well-structured Python CLI application that places **MARKET**, **LIMIT**, and **STOP_MARKET** orders on the Binance Futures USDT-M Testnet.

---

## Features

- ✅ Place **Market**, **Limit**, and **Stop-Market** orders
- ✅ Supports **BUY** and **SELL** sides
- ✅ Non-interactive **CLI** (`argparse`) for scripting/automation
- ✅ **Interactive guided menu** with inline validation feedback
- ✅ Structured logging to a dated log file (`logs/trading_bot_YYYYMMDD.log`)
- ✅ Clean layered architecture: `client → orders → cli`
- ✅ Exception handling for API errors, network failures, and invalid input

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package version
│   ├── client.py            # Binance REST API client (low-level)
│   ├── orders.py            # Order placement logic (mid-layer)
│   ├── validators.py        # Input validation helpers
│   ├── logging_config.py    # Structured logging setup
│   └── cli.py               # CLI entry point (argparse)
├── logs/                    # Auto-created; stores dated log files
├── README.md
└── requirements.txt
```

---

## Setup

### 1. Prerequisites

- Python 3.8+

### 2. Clone / download the project

```bash
git clone <repo-url>
cd trading_bot
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Register on Binance Futures Testnet

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Sign up / log in
3. Navigate to **API Management** → Generate a new API key
4. Copy your **API Key** and **Secret Key**

### 5. Set environment variables

**Linux / macOS:**
```bash
export BINANCE_TESTNET_API_KEY="your_api_key_here"
export BINANCE_TESTNET_API_SECRET="your_api_secret_here"
```

**Windows (Command Prompt):**
```cmd
set BINANCE_TESTNET_API_KEY=your_api_key_here
set BINANCE_TESTNET_API_SECRET=your_api_secret_here
```

**Windows (PowerShell):**
```powershell
$env:BINANCE_TESTNET_API_KEY="your_api_key_here"
$env:BINANCE_TESTNET_API_SECRET="your_api_secret_here"
```

> **Tip:** Add these to a `.env` file and load with `source .env` (or use `python-dotenv`) to avoid re-entering each session.

---

## How to Run

All commands are run from inside the `trading_bot/` directory.

### View Help

```bash
python -m bot.cli --help
python -m bot.cli place --help
```

---

### Place a MARKET order

```bash
python -m bot.cli place \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

### Place a LIMIT order

```bash
python -m bot.cli place \
  --symbol BTCUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.001 \
  --price 70000
```

### Place a STOP_MARKET order (Bonus)

```bash
python -m bot.cli place \
  --symbol ETHUSDT \
  --side SELL \
  --type STOP_MARKET \
  --quantity 0.01 \
  --stop-price 2900
```

---

### Interactive Mode (Bonus — Enhanced UX)

Launches a guided menu with prompts and inline validation:

```bash
python -m bot.cli interactive
```

Example session:
```
╔══════════════════════════════════════╗
║   Binance Futures Testnet — Bot CLI  ║
╚══════════════════════════════════════╝

  ✔  Testnet reachable

  What would you like to do?
    1) Place an order
    2) Exit

  Choice [1]: 1
  Symbol (e.g. BTCUSDT): BTCUSDT
  Side (BUY/SELL): BUY
  Order Type (MARKET/LIMIT/STOP_MARKET): MARKET
  Quantity: 0.001

  Confirm order?
  Type 'yes' to proceed [no]: yes

── Order Request ──────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
────────────────────────────────────────────────────

=======================================================
  ✅  ORDER PLACED SUCCESSFULLY
=======================================================
  Order ID     : 4751823
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Status       : FILLED
  Orig Qty     : 0.001
  Executed Qty : 0.001
  Avg Price    : 67482.10
=======================================================
```

---

## Log Files

Logs are written to `logs/trading_bot_YYYYMMDD.log`.

- **File handler**: DEBUG level (full request/response detail)
- **Console handler**: INFO level (clean output)

A sample log file is included in `logs/` demonstrating a MARKET order, a LIMIT order, and a STOP_MARKET order.

---

## Error Handling

| Scenario | Behaviour |
|---|---|
| Missing API credentials | Prints instructions and exits cleanly |
| Invalid CLI input | Prints validation error and exits (no API call made) |
| Binance API error (e.g. -1121 Invalid symbol) | Logs error, prints message, exits with code 1 |
| Network / timeout | Logs error, prints message, exits with code 1 |
| Interactive mode errors | Prints error and loops back to menu |

---

## Assumptions

- Only **USDT-M** Futures Testnet is targeted (`https://testnet.binancefuture.com`)
- STOP_MARKET uses `closePosition=false` so a quantity can be specified
- Default `timeInForce` for LIMIT orders is `GTC` (Good Till Cancel)
- No `.env` file loader is included — credentials are passed via environment variables
- The `requests` library is the only third-party dependency

---

## Requirements

```
requests>=2.31.0
```


<img width="753" height="637" alt="image" src="https://github.com/user-attachments/assets/286e5653-f260-46b5-bd71-75785a2463d1" />
<img width="775" height="606" alt="image" src="https://github.com/user-attachments/assets/7b5bf162-a10f-4ec9-be0e-6e8380ec92f1" />

## Which gets updated in the dashboard as well.

<img width="1506" height="779" alt="image" src="https://github.com/user-attachments/assets/d24db13e-1fb5-4af6-8dad-4806e75e3e08" />

## Another way to do is simply by giving details in the CLI single command itself

<img width="859" height="425" alt="image" src="https://github.com/user-attachments/assets/8ae43719-c82f-44c6-b600-5beff63bb816" />

## All the logs are saved aswell
<img width="1346" height="323" alt="image" src="https://github.com/user-attachments/assets/ce836cbe-8bd2-4bd0-a9e5-6251f3522d11" />


