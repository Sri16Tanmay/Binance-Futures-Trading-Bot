#!/usr/bin/env python3
import os
import sys
import argparse
from pathlib import Path

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).parent.resolve()))

def load_env_file(env_path: Path = Path(".env")):
    """Simple zero-dependency .env loader."""
    if not env_path.is_file():
        return
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))

load_env_file()

from bot.validators import validate_order_params, ValidationError
from bot.orders import execute_order, format_order_summary, format_order_response
from bot.client import BinanceAPIError, BinanceNetworkError
from bot.logging_config import logger

def interactive_menu():
    """Interactive CLI menu for guided order placement (Bonus requirement)."""
    print("\n========================================")
    print("  BINANCE FUTURES TESTNET TRADING BOT   ")
    print("========================================")
    print("Interactive Mode Activated\n")

    symbol = input("Enter Symbol (e.g. BTCUSDT): ").strip()
    side = input("Enter Side (BUY / SELL): ").strip()
    order_type = input("Enter Order Type (MARKET / LIMIT / STOP_LIMIT): ").strip()
    quantity = input("Enter Quantity (e.g. 0.002): ").strip()

    price = None
    stop_price = None

    if order_type.upper() in ["LIMIT", "STOP_LIMIT"]:
        price = input("Enter Limit Price: ").strip()

    if order_type.upper() == "STOP_LIMIT":
        stop_price = input("Enter Stop Price: ").strip()

    return symbol, side, order_type, quantity, price, stop_price

def main():
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Market Buy Order
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002

  # Limit Sell Order
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.002 --price 65000

  # Stop-Limit Buy Order (Bonus order type)
  python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.002 --price 65000 --stop-price 64800

  # Interactive Menu Mode
  python cli.py --interactive

  # Mock / Dry-Run Mode (for offline testing)
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002 --mock
"""
    )

    parser.add_argument("-s", "--symbol", type=str, help="Trading symbol (e.g., BTCUSDT)")
    parser.add_argument("-S", "--side", type=str, choices=["BUY", "SELL", "buy", "sell"], help="Order side (BUY or SELL)")
    parser.add_argument("-t", "--type", type=str, choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"], help="Order type")
    parser.add_argument("-q", "--quantity", type=str, help="Order quantity (e.g., 0.002)")
    parser.add_argument("-p", "--price", type=str, help="Price (required for LIMIT & STOP_LIMIT)")
    parser.add_argument("-sp", "--stop-price", type=str, help="Stop Price (required for STOP_LIMIT)")
    parser.add_argument("-i", "--interactive", action="store_true", help="Launch interactive menu mode")
    parser.add_argument("-m", "--mock", action="store_true", help="Execute order in mock/dry-run mode (simulated response)")

    args = parser.parse_args()

    # Determine execution mode
    if args.interactive or (not args.symbol and not args.side and not args.type and not args.quantity):
        symbol, side, order_type, quantity, price, stop_price = interactive_menu()
    else:
        symbol = args.symbol
        side = args.side
        order_type = args.type
        quantity = args.quantity
        price = args.price
        stop_price = args.stop_price

    # Step 1: Input Validation
    try:
        validated = validate_order_params(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price
        )
    except ValidationError as ve:
        logger.error(f"Validation Error: {ve}")
        print(f"\n❌ INPUT VALIDATION FAILED: {ve}\n")
        sys.exit(1)

    # Step 2: Print Order Request Summary
    print("\n" + format_order_summary(validated))

    # Step 3: Execute Order & Process Response
    try:
        response = execute_order(
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated["price"],
            stop_price=validated["stop_price"],
            mock=args.mock
        )

        print("\n" + format_order_response(response))
        mode_str = " (MOCK)" if args.mock else ""
        print(f"\n✅ ORDER PLACED SUCCESSFULLY{mode_str}!\n")

    except BinanceAPIError as e:
        logger.error(f"Binance API Error: {e.msg} (Code: {e.code})")
        print(f"\n❌ ORDER FAILED [API Error Code {e.code}]: {e.msg}\n")
        sys.exit(2)
    except BinanceNetworkError as e:
        logger.error(f"Network Error: {str(e)}")
        print(f"\n❌ ORDER FAILED [Network Failure]: {e}\n")
        sys.exit(3)
    except Exception as e:
        logger.exception(f"Unexpected error: {str(e)}")
        print(f"\n❌ UNEXPECTED SYSTEM ERROR: {e}\n")
        sys.exit(4)

if __name__ == "__main__":
    main()
