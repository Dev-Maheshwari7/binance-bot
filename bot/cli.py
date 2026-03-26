#!/usr/bin/env python3
"""
Trading Bot CLI — Binance Futures Testnet
=========================================
Usage examples:
  python -m bot.cli --help
  python -m bot.cli place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
  python -m bot.cli place --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000
  python -m bot.cli place --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 45000
  python -m bot.cli interactive
"""
from __future__ import annotations

import argparse
import os
import sys
import textwrap

from .client import BinanceAPIError, BinanceClient
from .logging_config import setup_logging
from .orders import (
    format_order_response,
    place_limit_order,
    place_market_order,
    place_stop_market_order,
)
from .validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

logger = setup_logging()

# ------------------------------------------------------------------ #
#  Colour helpers (safe fallback on Windows without ANSI)             #
# ------------------------------------------------------------------ #
_ANSI = sys.stdout.isatty()


def _c(text: str, code: str) -> str:
    return f"\033[{code}m{text}\033[0m" if _ANSI else text


def green(t):  return _c(t, "32")
def red(t):    return _c(t, "31")
def cyan(t):   return _c(t, "36")
def yellow(t): return _c(t, "33")
def bold(t):   return _c(t, "1")


# ------------------------------------------------------------------ #
#  Client factory                                                      #
# ------------------------------------------------------------------ #

def _make_client() -> BinanceClient:
    api_key    = os.getenv("BINANCE_TESTNET_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_TESTNET_API_SECRET", "").strip()

    if not api_key or not api_secret:
        print(red("\n[ERROR] API credentials not found."))
        print("Set environment variables before running:\n")
        print("  export BINANCE_TESTNET_API_KEY=<your_key>")
        print("  export BINANCE_TESTNET_API_SECRET=<your_secret>\n")
        sys.exit(1)

    client = BinanceClient(api_key, api_secret)
    logger.debug("BinanceClient created (testnet).")
    return client


# ------------------------------------------------------------------ #
#  Core dispatch                                                       #
# ------------------------------------------------------------------ #

def _dispatch_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None,
    stop_price: float | None,
) -> None:
    # Print request summary
    print(cyan("\n── Order Request ──────────────────────────────────"))
    print(f"  Symbol     : {bold(symbol)}")
    print(f"  Side       : {bold(side)}")
    print(f"  Type       : {bold(order_type)}")
    print(f"  Quantity   : {bold(str(quantity))}")
    if price is not None:
        print(f"  Price      : {bold(str(price))}")
    if stop_price is not None:
        print(f"  Stop Price : {bold(str(stop_price))}")
    print(cyan("────────────────────────────────────────────────────\n"))

    logger.info(
        "CLI dispatch — symbol=%s side=%s type=%s qty=%s price=%s stop=%s",
        symbol, side, order_type, quantity, price, stop_price,
    )

    if order_type == "MARKET":
        response = place_market_order(client, symbol, side, quantity)
    elif order_type == "LIMIT":
        response = place_limit_order(client, symbol, side, quantity, price)
    else:  # STOP_MARKET
        response = place_stop_market_order(client, symbol, side, quantity, stop_price)

    print(green(format_order_response(response)))


# ------------------------------------------------------------------ #
#  Sub-command: place (non-interactive)                               #
# ------------------------------------------------------------------ #

def cmd_place(args: argparse.Namespace) -> None:
    try:
        symbol     = validate_symbol(args.symbol)
        side       = validate_side(args.side)
        order_type = validate_order_type(args.type)
        quantity   = validate_quantity(str(args.quantity))
        price      = validate_price(str(args.price) if args.price else None, order_type)
        stop_price = validate_stop_price(str(args.stop_price) if args.stop_price else None, order_type)
    except ValidationError as exc:
        print(red(f"\n[VALIDATION ERROR] {exc}\n"))
        logger.warning("Validation error: %s", exc)
        sys.exit(1)

    client = _make_client()

    try:
        _dispatch_order(client, symbol, side, order_type, quantity, price, stop_price)
    except BinanceAPIError as exc:
        print(red(f"\n[API ERROR] {exc}\n"))
        logger.error("BinanceAPIError: %s", exc)
        sys.exit(1)
    except (ConnectionError, TimeoutError) as exc:
        print(red(f"\n[NETWORK ERROR] {exc}\n"))
        logger.error("Network error: %s", exc)
        sys.exit(1)


# ------------------------------------------------------------------ #
#  Sub-command: interactive (enhanced UX menu)                        #
# ------------------------------------------------------------------ #

def _prompt(label: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    return input(f"  {label}{suffix}: ").strip() or default


def _prompt_choice(label: str, choices: list[str]) -> str:
    display = "/".join(choices)
    while True:
        val = input(f"  {label} ({display}): ").strip().upper()
        if val in choices:
            return val
        print(yellow(f"    ↳ Please enter one of: {display}"))


def cmd_interactive(_args: argparse.Namespace) -> None:
    print(bold(cyan("\n╔══════════════════════════════════════╗")))
    print(bold(cyan("║   Binance Futures Testnet — Bot CLI  ║")))
    print(bold(cyan("╚══════════════════════════════════════╝\n")))

    client = _make_client()

    if client.ping():
        print(green("  ✔  Testnet reachable\n"))
        logger.info("Testnet ping successful.")
    else:
        print(yellow("  ⚠  Could not ping testnet — proceeding anyway.\n"))
        logger.warning("Testnet ping failed.")

    while True:
        print(bold("\n  What would you like to do?"))
        print("    1) Place an order")
        print("    2) Exit\n")

        choice = _prompt("Choice", "1")

        if choice == "2":
            print(cyan("\n  Bye! 👋\n"))
            break

        if choice != "1":
            print(yellow("  Please enter 1 or 2."))
            continue

        # Collect and validate fields one by one with inline error feedback
        def ask_validated(label, validator, *v_args):
            while True:
                raw = _prompt(label)
                try:
                    return validator(raw, *v_args)
                except ValidationError as e:
                    print(yellow(f"    ↳ {e}"))

        symbol     = ask_validated("Symbol (e.g. BTCUSDT)", validate_symbol)
        side       = _prompt_choice("Side", ["BUY", "SELL"])
        order_type = _prompt_choice("Order Type", ["MARKET", "LIMIT", "STOP_MARKET"])
        quantity   = ask_validated("Quantity", validate_quantity)

        price = None
        stop_price = None

        if order_type == "LIMIT":
            while True:
                raw = _prompt("Limit Price")
                try:
                    price = validate_price(raw, "LIMIT")
                    break
                except ValidationError as e:
                    print(yellow(f"    ↳ {e}"))

        elif order_type == "STOP_MARKET":
            while True:
                raw = _prompt("Stop Price")
                try:
                    stop_price = validate_stop_price(raw, "STOP_MARKET")
                    break
                except ValidationError as e:
                    print(yellow(f"    ↳ {e}"))

        print(yellow("\n  Confirm order?"))
        confirm = _prompt("Type 'yes' to proceed", "no")
        if confirm.lower() != "yes":
            print(cyan("  Order cancelled.\n"))
            logger.info("User cancelled order at confirmation prompt.")
            continue

        try:
            _dispatch_order(client, symbol, side, order_type, quantity, price, stop_price)
        except BinanceAPIError as exc:
            print(red(f"\n  [API ERROR] {exc}\n"))
            logger.error("BinanceAPIError during interactive order: %s", exc)
        except (ConnectionError, TimeoutError) as exc:
            print(red(f"\n  [NETWORK ERROR] {exc}\n"))
            logger.error("Network error during interactive order: %s", exc)


# ------------------------------------------------------------------ #
#  Argument parser                                                     #
# ------------------------------------------------------------------ #

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description=textwrap.dedent("""\
            Binance Futures Testnet — Trading Bot
            ─────────────────────────────────────
            Place MARKET, LIMIT, or STOP_MARKET orders on USDT-M testnet.
        """),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Environment variables:
              BINANCE_TESTNET_API_KEY      Your testnet API key
              BINANCE_TESTNET_API_SECRET   Your testnet API secret

            Examples:
              %(prog)s place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
              %(prog)s place --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 1800
              %(prog)s place --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 45000
              %(prog)s interactive
        """),
    )

    sub = parser.add_subparsers(dest="command", metavar="COMMAND")
    sub.required = True

    # --- place ---
    place = sub.add_parser("place", help="Place a single order (non-interactive)")
    place.add_argument("--symbol",     required=True, help="Trading pair, e.g. BTCUSDT")
    place.add_argument("--side",       required=True, choices=["BUY", "SELL"], help="BUY or SELL")
    place.add_argument("--type",       required=True, dest="type",
                       choices=["MARKET", "LIMIT", "STOP_MARKET"], help="Order type")
    place.add_argument("--quantity",   required=True, type=float, help="Order quantity")
    place.add_argument("--price",      type=float, default=None, help="Limit price (required for LIMIT)")
    place.add_argument("--stop-price", type=float, default=None, dest="stop_price",
                       help="Stop trigger price (required for STOP_MARKET)")
    place.set_defaults(func=cmd_place)

    # --- interactive ---
    iact = sub.add_parser("interactive", help="Guided interactive order menu")
    iact.set_defaults(func=cmd_interactive)

    return parser


# ------------------------------------------------------------------ #
#  Entry point                                                         #
# ------------------------------------------------------------------ #

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
