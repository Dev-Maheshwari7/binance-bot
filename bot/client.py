"""Low-level Binance Futures Testnet REST client."""
from __future__ import annotations

import hashlib
import hmac
import time
from typing import Any
from urllib.parse import urlencode

import requests

from .logging_config import setup_logging

BASE_URL = "https://testnet.binancefuture.com"
logger = setup_logging()


class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, code: int, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(f"Binance API error {code}: {message}")


class BinanceClient:
    """Thin wrapper around the Binance Futures Testnet REST API."""

    def __init__(self, api_key: str, api_secret: str, timeout: int = 10) -> None:
        if not api_key or not api_secret:
            raise ValueError("api_key and api_secret must not be empty.")
        self._api_key = api_key
        self._api_secret = api_secret.encode()
        self._timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({"X-MBX-APIKEY": self._api_key})

    # ------------------------------------------------------------------ #
    #  Internal helpers                                                     #
    # ------------------------------------------------------------------ #

    def _sign(self, params: dict) -> dict:
        params["timestamp"] = int(time.time() * 1000)
        query = urlencode(params)
        signature = hmac.new(self._api_secret, query.encode(), hashlib.sha256).hexdigest()
        params["signature"] = signature
        return params

    def _request(self, method: str, path: str, signed: bool = True, **kwargs) -> Any:
        url = BASE_URL + path
        params = kwargs.pop("params", {})

        if signed:
            params = self._sign(params)

        logger.debug("REQUEST  %s %s  params=%s", method.upper(), url, params)

        try:
            resp = self._session.request(
                method, url, params=params, timeout=self._timeout, **kwargs
            )
        except requests.exceptions.ConnectionError as exc:
            logger.error("Network error reaching %s: %s", url, exc)
            raise ConnectionError(f"Could not reach Binance Testnet: {exc}") from exc
        except requests.exceptions.Timeout:
            logger.error("Request to %s timed out after %ds.", url, self._timeout)
            raise TimeoutError(f"Request timed out after {self._timeout}s.")

        logger.debug("RESPONSE %s %s  body=%s", resp.status_code, url, resp.text[:500])

        data = resp.json()
        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            logger.error("API error %s: %s", data["code"], data.get("msg", ""))
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

        return data

    # ------------------------------------------------------------------ #
    #  Public endpoints                                                     #
    # ------------------------------------------------------------------ #

    def ping(self) -> bool:
        """Return True if the testnet is reachable."""
        try:
            self._request("GET", "/fapi/v1/ping", signed=False)
            return True
        except Exception:
            return False

    def get_account_info(self) -> dict:
        return self._request("GET", "/fapi/v2/account")

    def get_exchange_info(self, symbol: str | None = None) -> dict:
        params = {}
        if symbol:
            params["symbol"] = symbol
        return self._request("GET", "/fapi/v1/exchangeInfo", signed=False, params=params)

    # ------------------------------------------------------------------ #
    #  Order methods                                                        #
    # ------------------------------------------------------------------ #

    def place_order(self, **order_params) -> dict:
        """
        Generic order placement.  Caller must provide all required fields:
        symbol, side, type, quantity, and optionally price / stopPrice.
        """
        params = {k.upper() if k == "type" else k: v for k, v in order_params.items()}
        logger.info("Placing order: %s", params)
        result = self._request("POST", "/fapi/v1/order", params=params)
        logger.info("Order response: %s", result)
        return result

    def cancel_order(self, symbol: str, order_id: int) -> dict:
        params = {"symbol": symbol, "orderId": order_id}
        return self._request("DELETE", "/fapi/v1/order", params=params)

    def get_order(self, symbol: str, order_id: int) -> dict:
        params = {"symbol": symbol, "orderId": order_id}
        return self._request("GET", "/fapi/v1/order", params=params)
