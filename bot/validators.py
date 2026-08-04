import re
from typing import Dict, Any, Optional

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}

class ValidationError(Exception):
    """Custom exception raised when input validation fails."""
    pass

def validate_symbol(symbol: str) -> str:
    """Validates and formats trading symbol (e.g. BTCUSDT)."""
    if not symbol or not isinstance(symbol, str):
        raise ValidationError("Symbol must be a non-empty string.")
    
    clean_symbol = symbol.strip().upper()
    if not re.match(r"^[A-Z0-9]{5,15}$", clean_symbol):
        raise ValidationError(f"Invalid symbol format '{symbol}'. Example of valid symbol: BTCUSDT")
    
    return clean_symbol

def validate_side(side: str) -> str:
    """Validates order side (BUY or SELL)."""
    if not side or not isinstance(side, str):
        raise ValidationError("Order side must be specified.")
    
    clean_side = side.strip().upper()
    if clean_side not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}")
    
    return clean_side

def validate_order_type(order_type: str) -> str:
    """Validates order type (MARKET, LIMIT, STOP_LIMIT)."""
    if not order_type or not isinstance(order_type, str):
        raise ValidationError("Order type must be specified.")
    
    clean_type = order_type.strip().upper()
    if clean_type not in VALID_ORDER_TYPES:
        raise ValidationError(f"Invalid order type '{order_type}'. Supported types: {', '.join(VALID_ORDER_TYPES)}")
    
    return clean_type

def validate_quantity(quantity: Any) -> float:
    """Validates order quantity (must be positive number)."""
    try:
        qty = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Quantity must be a valid number, got '{quantity}'.")
    
    if qty <= 0:
        raise ValidationError(f"Quantity must be greater than 0, got {qty}.")
    
    return qty

def validate_price(price: Optional[Any], order_type: str) -> Optional[float]:
    """Validates order price (required for LIMIT and STOP_LIMIT orders)."""
    if order_type in {"LIMIT", "STOP_LIMIT"}:
        if price is None:
            raise ValidationError(f"Price is required for {order_type} orders.")
        try:
            p = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"Price must be a valid number, got '{price}'.")
        
        if p <= 0:
            raise ValidationError(f"Price must be greater than 0, got {p}.")
        return p
    return None

def validate_stop_price(stop_price: Optional[Any], order_type: str) -> Optional[float]:
    """Validates stop price (required for STOP_LIMIT orders)."""
    if order_type == "STOP_LIMIT":
        if stop_price is None:
            raise ValidationError("Stop Price is required for STOP_LIMIT orders.")
        try:
            sp = float(stop_price)
        except (ValueError, TypeError):
            raise ValidationError(f"Stop price must be a valid number, got '{stop_price}'.")
        
        if sp <= 0:
            raise ValidationError(f"Stop price must be greater than 0, got {sp}.")
        return sp
    return None

def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: Any,
    price: Optional[Any] = None,
    stop_price: Optional[Any] = None
) -> Dict[str, Any]:
    """
    Validates all parameters for order placement and returns clean, typed inputs.
    """
    v_symbol = validate_symbol(symbol)
    v_side = validate_side(side)
    v_type = validate_order_type(order_type)
    v_qty = validate_quantity(quantity)
    v_price = validate_price(price, v_type)
    v_stop_price = validate_stop_price(stop_price, v_type)

    return {
        "symbol": v_symbol,
        "side": v_side,
        "order_type": v_type,
        "quantity": v_qty,
        "price": v_price,
        "stop_price": v_stop_price,
    }
