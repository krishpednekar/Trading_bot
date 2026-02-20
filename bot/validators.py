"""
Input validation for trading bot CLI parameters.
All validators raise ValueError with descriptive messages on failure.
"""

from typing import Optional
from bot.logging_config import get_logger

logger = get_logger(__name__)

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}


class ValidationError(ValueError):
    """Raised when CLI input fails validation."""
    pass


def validate_side(side: str) -> str:
    """
    Validate the order side.

    Args:
        side: Must be 'BUY' or 'SELL' (case-insensitive).

    Returns:
        Uppercase side string.

    Raises:
        ValidationError: If side is not in VALID_SIDES.
    """
    normalised = side.upper().strip()
    if normalised not in VALID_SIDES:
        msg = f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}."
        logger.error("Validation failed — side: %s", msg)
        raise ValidationError(msg)
    return normalised


def validate_order_type(order_type: str) -> str:
    """
    Validate the order type.

    Args:
        order_type: Must be 'MARKET', 'LIMIT', or 'STOP_MARKET' (case-insensitive).

    Returns:
        Uppercase order type string.

    Raises:
        ValidationError: If order_type is not supported.
    """
    normalised = order_type.upper().strip()
    if normalised not in VALID_ORDER_TYPES:
        msg = (
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
        logger.error("Validation failed — order type: %s", msg)
        raise ValidationError(msg)
    return normalised


def validate_quantity(quantity: float) -> float:
    """
    Validate the order quantity.

    Args:
        quantity: Must be a positive float.

    Returns:
        The validated quantity.

    Raises:
        ValidationError: If quantity <= 0.
    """
    if quantity <= 0:
        msg = f"Quantity must be greater than 0, got {quantity}."
        logger.error("Validation failed — quantity: %s", msg)
        raise ValidationError(msg)
    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate the order price against the order type.

    - LIMIT orders require a positive price.
    - STOP_MARKET orders require a positive stop price.
    - MARKET orders must not supply a price.

    Args:
        price: Price value from CLI (may be None).
        order_type: Already-validated order type string.

    Returns:
        The validated price, or None for MARKET orders.

    Raises:
        ValidationError: On price/type mismatches or non-positive price.
    """
    normalised_type = order_type.upper()

    if normalised_type in {"LIMIT", "STOP_MARKET"}:
        if price is None:
            msg = f"--price is required for {normalised_type} orders."
            logger.error("Validation failed — price: %s", msg)
            raise ValidationError(msg)
        if price <= 0:
            msg = f"Price must be greater than 0 for {normalised_type} orders, got {price}."
            logger.error("Validation failed — price: %s", msg)
            raise ValidationError(msg)
        return price

    # MARKET order
    if price is not None:
        logger.warning(
            "Price %s supplied for MARKET order — it will be ignored.", price
        )
    return None


def validate_symbol(symbol: str) -> str:
    """
    Basic symbol validation.

    Args:
        symbol: Trading pair symbol (e.g. BTCUSDT).

    Returns:
        Uppercase symbol string.

    Raises:
        ValidationError: If symbol is empty or contains spaces.
    """
    normalised = symbol.upper().strip()
    if not normalised:
        msg = "Symbol cannot be empty."
        logger.error("Validation failed — symbol: %s", msg)
        raise ValidationError(msg)
    if " " in normalised:
        msg = f"Symbol '{symbol}' must not contain spaces."
        logger.error("Validation failed — symbol: %s", msg)
        raise ValidationError(msg)
    return normalised


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
) -> dict:
    """
    Run all validators and return a clean parameter dict.

    Args:
        symbol:     Trading pair (e.g. BTCUSDT).
        side:       BUY or SELL.
        order_type: MARKET, LIMIT, or STOP_MARKET.
        quantity:   Positive float.
        price:      Required for LIMIT/STOP_MARKET; ignored for MARKET.

    Returns:
        Dict with keys: symbol, side, type, quantity, price.

    Raises:
        ValidationError: On any validation failure.
    """
    clean_symbol = validate_symbol(symbol)
    clean_side = validate_side(side)
    clean_type = validate_order_type(order_type)
    clean_quantity = validate_quantity(quantity)
    clean_price = validate_price(price, clean_type)

    logger.debug(
        "Validation passed — symbol=%s side=%s type=%s qty=%s price=%s",
        clean_symbol,
        clean_side,
        clean_type,
        clean_quantity,
        clean_price,
    )

    return {
        "symbol": clean_symbol,
        "side": clean_side,
        "type": clean_type,
        "quantity": clean_quantity,
        "price": clean_price,
    }