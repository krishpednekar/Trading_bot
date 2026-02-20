#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet Trading Bot.

Usage examples:
    # Market BUY
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

    # Limit SELL
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000

    # Stop-Market SELL (stop at 60000)
    python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --price 60000
"""

import argparse
import sys
from typing import Optional

from bot.logging_config import setup_logging, get_logger
from bot.validators import validate_all, ValidationError
from bot.client import BinanceFuturesClient
from bot.orders import OrderManager, OrderError

# Initialise logging before anything else
setup_logging()
logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    """Build and return the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Binance USDT-M Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--symbol",
        required=True,
        metavar="SYMBOL",
        help="Trading pair, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side",
        required=True,
        metavar="SIDE",
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        metavar="TYPE",
        help="Order type: MARKET, LIMIT, or STOP_MARKET",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        type=float,
        metavar="QTY",
        help="Order quantity (must be > 0)",
    )
    parser.add_argument(
        "--price",
        required=False,
        type=float,
        default=None,
        metavar="PRICE",
        help="Limit / stop price (required for LIMIT and STOP_MARKET orders)",
    )
    return parser


def _print_request_summary(params: dict) -> None:
    """Pretty-print the validated order request."""
    print()
    print("=== ORDER REQUEST SUMMARY ===")
    print(f"  Symbol   : {params['symbol']}")
    print(f"  Side     : {params['side']}")
    print(f"  Type     : {params['type']}")
    print(f"  Quantity : {params['quantity']}")
    if params["price"] is not None:
        print(f"  Price    : {params['price']}")
    print()


def _print_order_response(response: dict) -> None:
    """Pretty-print the Binance API order response."""
    print("=== ORDER RESPONSE ===")
    print(f"  Order ID     : {response.get('orderId', 'N/A')}")
    print(f"  Status       : {response.get('status', 'N/A')}")
    print(f"  Executed Qty : {response.get('executedQty', 'N/A')}")
    # avgPrice present on futures responses; fall back to price
    avg_price = response.get("avgPrice") or response.get("price", "N/A")
    print(f"  Avg Price    : {avg_price}")
    print()


def _abort(message: str, exit_code: int = 1) -> None:
    """Print failure message and exit."""
    print(f"\n✗  {message}\n")
    logger.error("Bot aborted: %s", message)
    sys.exit(exit_code)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    """Entry point — parse args, validate, place order, report result."""
    parser = _build_parser()

    # Let argparse handle completely missing required args
    try:
        args = parser.parse_args()
    except SystemExit:
        # argparse already printed the usage message
        sys.exit(2)

    logger.info(
        "CLI invoked — symbol=%s side=%s type=%s qty=%s price=%s",
        args.symbol,
        args.side,
        args.order_type,
        args.quantity,
        args.price,
    )

    # ------------------------------------------------------------------ #
    # 1. Validate all inputs                                               #
    # ------------------------------------------------------------------ #
    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        _abort(f"Input validation failed: {exc}")

    _print_request_summary(params)

    # ------------------------------------------------------------------ #
    # 2. Initialise Binance client                                         #
    # ------------------------------------------------------------------ #
    try:
        futures_client = BinanceFuturesClient()
    except EnvironmentError as exc:
        _abort(str(exc))
    except Exception as exc:  # noqa: BLE001
        _abort(f"Failed to connect to Binance: {exc}")

    raw_client = futures_client.get_client()

    # ------------------------------------------------------------------ #
    # 3. Place order                                                       #
    # ------------------------------------------------------------------ #
    order_manager = OrderManager(client=raw_client)

    try:
        response = order_manager.place_order(
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["type"],
            quantity=params["quantity"],
            price=params["price"],
        )
    except OrderError as exc:
        _abort(f"Order placement failed: {exc}")
    except Exception as exc:  # noqa: BLE001
        _abort(f"Unexpected error during order placement: {exc}")

    # ------------------------------------------------------------------ #
    # 4. Report result                                                     #
    # ------------------------------------------------------------------ #
    _print_order_response(response)
    print(f"✓  Order placed successfully! (ID: {response.get('orderId')})\n")
    logger.info("Order placed successfully. orderId=%s", response.get("orderId"))


if __name__ == "__main__":
    main()