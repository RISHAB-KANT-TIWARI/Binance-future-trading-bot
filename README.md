# Binance Futures Testnet Trading Bot

A small Python CLI trading bot for Binance Futures Testnet (USDT-M).

## Project structure

- `cli.py` — command-line entrypoint
- `bot/client.py` — Binance Futures API wrapper and signed request logic
- `bot/orders.py` — market and limit order placement
- `bot/validators.py` — CLI input validation
- `bot/logging_config.py` — file logging setup
- `requirements.txt` — Python dependencies
- `.env` — local environment variables (API keys)
- `bot/trading_bot.log` — request/response log file

## Setup

1. Install Python 3.x.
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Create a `.env` file in the project root with your Binance Futures Testnet credentials:
   ```text
   BINANCE_API_KEY=your_api_key_here
   BINANCE_API_SECRET=your_api_secret_here
   BINANCE_FUTURES_BASE_URL=https://testnet.binancefuture.com
   ```
4. Keep `.env` private and do not commit it to version control.

## How to run

### Dry run (no API key required)

```powershell
python cli.py place-order --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001 --dry-run
```

### Place a MARKET order

```powershell
python cli.py place-order --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001
```

### Place a LIMIT order

```powershell
python cli.py place-order --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.001 --price 68000
```

### Interactive order flow

```powershell
python cli.py interactive-order
```

This command prompts for symbol, side, order type, quantity, price (for LIMIT), and dry-run mode.

### Query an existing order

```powershell
python cli.py query-order --symbol BTCUSDT --order-id 13761138682
```

### Cancel an order

```powershell
python cli.py cancel-order --symbol BTCUSDT --order-id 13761138682
```

## What the bot prints

- order request summary
- order response details:
  - `orderId`
  - `status`
  - `executedQty`
  - `avgPrice`
- success or failure message

## Logging

API requests, responses, and errors are logged to:

- `bot/trading_bot.log`

## Assumptions

- The bot is configured for Binance Futures Testnet (USDT-M).
- API keys are stored in `.env` and loaded with `python-dotenv`.
- The request base URL is `https://testnet.binancefuture.com`.
- The bot uses signed REST calls and handles invalid input and API errors.

## Notes

- If you do not have valid API credentials, use `--dry-run` to validate the CLI behavior.
- Make sure the API key has trading permissions and the testnet key is created from the correct Binance Futures Testnet environment.

## Common Binance Testnet Troubleshooting

- `401 -2015` or invalid API key: verify the key/secret are from Binance Futures Testnet and match the account.
- `400 -1021` timestamp error: sync your system clock and retry.
- `400 -4024` invalid price for LIMIT order: adjust the limit price to a valid level relative to the current market price.
- Dry-run works but live order fails: check API key permissions, testnet endpoint, and that your account has enough margin.
