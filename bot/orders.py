"""High-level order placement logic (sits between CLI and raw client)."""
from __future__ import annotations

from typing import Any

from .client import BinanceClient
from .logging_config import setup_logging

logger = setup_logging()


def _build_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
    stop_price: float | None = None,
    time_in_force: str = "GTC",
) -> dict:
    params: dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
    }

    if order_type == "LIMIT":
        params["price"] = price
        params["timeInForce"] = time_in_force

    elif order_type == "STOP_MARKET":
        params["stopPrice"] = stop_price
        # Binance Futures STOP_MARKET also needs closePosition=false if qty given
        params["closePosition"] = "false"

    return params


def place_market_order(client: BinanceClient, symbol: str, side: str, quantity: float) -> dict:
    """Place a MARKET order and return the raw API response."""
    params = _build_order_params(symbol, side, "MARKET", quantity)
    logger.info("Submitting MARKET %s %s qty=%s", side, symbol, quantity)
    return client.place_order(**params)


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> dict:
    """Place a LIMIT order and return the raw API response."""
    params = _build_order_params(symbol, side, "LIMIT", quantity, price=price, time_in_force=time_in_force)
    logger.info("Submitting LIMIT %s %s qty=%s price=%s TIF=%s", side, symbol, quantity, price, time_in_force)
    return client.place_order(**params)


def place_stop_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    stop_price: float,
) -> dict:
    """Place a STOP_MARKET order (bonus order type) and return the raw API response."""
    params = _build_order_params(symbol, side, "STOP_MARKET", quantity, stop_price=stop_price)
    logger.info("Submitting STOP_MARKET %s %s qty=%s stopPrice=%s", side, symbol, quantity, stop_price)
    return client.place_order(**params)


def format_order_response(response: dict) -> str:
    """Return a human-readable summary of a Binance order response."""
    lines = [
        "",
        "=" * 55,
        "  ✅  ORDER PLACED SUCCESSFULLY",
        "=" * 55,
        f"  Order ID     : {response.get('orderId', 'N/A')}",
        f"  Symbol       : {response.get('symbol', 'N/A')}",
        f"  Side         : {response.get('side', 'N/A')}",
        f"  Type         : {response.get('type', 'N/A')}",
        f"  Status       : {response.get('status', 'N/A')}",
        f"  Orig Qty     : {response.get('origQty', 'N/A')}",
        f"  Executed Qty : {response.get('executedQty', 'N/A')}",
        f"  Avg Price    : {response.get('avgPrice', 'N/A')}",
        f"  Price        : {response.get('price', 'N/A')}",
        f"  Stop Price   : {response.get('stopPrice', 'N/A')}",
        f"  Time in Force: {response.get('timeInForce', 'N/A')}",
        f"  Client OID   : {response.get('clientOrderId', 'N/A')}",
        "=" * 55,
        "",
    ]
    return "\n".join(lines)
