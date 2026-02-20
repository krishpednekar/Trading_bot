"""
Order placement logic for Binance USDT-M Futures Testnet.

Supports:
  - MARKET  orders (BUY / SELL)
  - LIMIT   orders (BUY / SELL)
  - STOP_MARKET orders (BUY / SELL)
"""

from typing import Optional, Dict, Any

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.logging_config import get_logger

logger = get_logger(__name__)


class OrderError(RuntimeError):
    """Raised when an order cannot be placed."""
    pass


class OrderManager:
    """
    Handles all order placement operations against Binance Futures Testnet.

    Args:
        client: Authenticated python-binance Client instance.
    """

    def __init__(self, client: Client) -> None:
        self._client = client

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Dispatch to the correct order handler based on *order_type*.

        Args:
            symbol:     Trading pair (e.g. BTCUSDT).
            side:       'BUY' or 'SELL'.
            order_type: 'MARKET', 'LIMIT', or 'STOP_MARKET'.
            quantity:   Positive float — contract quantity.
            price:      Required for LIMIT and STOP_MARKET; None for MARKET.

        Returns:
            Raw Binance API response dict.

        Raises:
            OrderError: On API or network failure.
            ValueError: On unsupported order type (should be caught by validators).
        """
        logger.info(
            "Placing order — symbol=%s side=%s type=%s qty=%s price=%s",
            symbol,
            side,
            order_type,
            quantity,
            price,
        )

        dispatch = {
            "MARKET": self._place_market_order,
            "LIMIT": self._place_limit_order,
            "STOP_MARKET": self._place_stop_market_order,
        }

        handler = dispatch.get(order_type.upper())
        if handler is None:
            raise ValueError(f"Unsupported order type: {order_type}")

        return handler(symbol=symbol, side=side, quantity=quantity, price=price)

    # ------------------------------------------------------------------
    # Private order handlers
    # ------------------------------------------------------------------

    def _place_market_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        **_kwargs,  # absorbs unused 'price' kwarg
    ) -> Dict[str, Any]:
        """
        Place a MARKET order.

        Args:
            symbol:   Trading pair.
            side:     'BUY' or 'SELL'.
            quantity: Contract quantity.

        Returns:
            Binance API response.
        """
        logger.debug("Sending MARKET order: %s %s qty=%s", side, symbol, quantity)
        try:
            response = self._client.futures_create_order(
                symbol=symbol,
                side=side,
                type=Client.FUTURE_ORDER_TYPE_MARKET,
                quantity=quantity,
            )
            logger.info("MARKET order response: %s", response)
            return response
        except (BinanceAPIException, BinanceRequestException) as exc:
            self._handle_api_error(exc)

    def _place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        **_kwargs,
    ) -> Dict[str, Any]:
        """
        Place a LIMIT order (GTC time-in-force).

        Args:
            symbol:   Trading pair.
            side:     'BUY' or 'SELL'.
            quantity: Contract quantity.
            price:    Limit price.

        Returns:
            Binance API response.
        """
        logger.debug(
            "Sending LIMIT order: %s %s qty=%s price=%s", side, symbol, quantity, price
        )
        try:
            response = self._client.futures_create_order(
                symbol=symbol,
                side=side,
                type=Client.FUTURE_ORDER_TYPE_LIMIT,
                timeInForce=Client.TIME_IN_FORCE_GTC,
                quantity=quantity,
                price=price,
            )
            logger.info("LIMIT order response: %s", response)
            return response
        except (BinanceAPIException, BinanceRequestException) as exc:
            self._handle_api_error(exc)

    def _place_stop_market_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        **_kwargs,
    ) -> Dict[str, Any]:
        """
        Place a STOP_MARKET order (stop price triggers a market order).

        Args:
            symbol:    Trading pair.
            side:      'BUY' or 'SELL'.
            quantity:  Contract quantity.
            price:     Stop trigger price.

        Returns:
            Binance API response.
        """
        logger.debug(
            "Sending STOP_MARKET order: %s %s qty=%s stopPrice=%s",
            side,
            symbol,
            quantity,
            price,
        )
        try:
            response = self._client.futures_create_order(
                symbol=symbol,
                side=side,
                type="STOP_MARKET",
                quantity=quantity,
                stopPrice=price,
            )
            logger.info("STOP_MARKET order response: %s", response)
            return response
        except (BinanceAPIException, BinanceRequestException) as exc:
            self._handle_api_error(exc)

    # ------------------------------------------------------------------
    # Error handling
    # ------------------------------------------------------------------

    @staticmethod
    def _handle_api_error(exc: Exception) -> None:
        """
        Log and re-raise API / network errors as OrderError.

        Args:
            exc: The original exception.

        Raises:
            OrderError: Always.
        """
        if isinstance(exc, BinanceAPIException):
            msg = (
                f"Binance API error [{exc.status_code}] — "
                f"code={exc.code}, message={exc.message}"
            )
        else:
            msg = f"Network / request error: {exc}"

        logger.error(msg)
        raise OrderError(msg) from exc