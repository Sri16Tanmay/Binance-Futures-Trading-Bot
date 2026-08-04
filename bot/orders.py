import os
from typing import Dict, Any, Optional
from bot.client import BinanceFuturesClient, BinanceAPIError, BinanceNetworkError
from bot.validators import validate_order_params, ValidationError
from bot.logging_config import logger

def get_client() -> BinanceFuturesClient:
    """
    Instantiates the BinanceFuturesClient using environment variables.
    """
    api_key = os.getenv("BINANCE_TESTNET_API_KEY", "")
    secret_key = os.getenv("BINANCE_TESTNET_SECRET_KEY", "")
    
    if not api_key or not secret_key:
        logger.warning("API credentials not found in environment variables. Live API orders will fail until configured.")

    return BinanceFuturesClient(api_key=api_key, secret_key=secret_key)

def execute_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
    client: Optional[BinanceFuturesClient] = None,
    mock: bool = False
) -> Dict[str, Any]:
    """
    High-level order execution function.
    Validates input parameters, submits order via API client (or mock simulator),
    and returns response summary.
    """
    # Step 1: Input Validation
    validated_params = validate_order_params(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price
    )

    if mock:
        import time
        import random
        mock_id = random.randint(1000000000, 9999999999)
        status = "FILLED" if validated_params["order_type"] == "MARKET" else "NEW"
        avg_price = str(validated_params["price"] or 65000.0)
        exec_qty = str(validated_params["quantity"]) if status == "FILLED" else "0.0"
        logger.info(f"[MOCK] Executing {validated_params['order_type']} {validated_params['side']} order for {validated_params['quantity']} {validated_params['symbol']}")
        logger.info(f"[MOCK] Order placed successfully. Order ID: {mock_id} | Status: {status}")
        return {
            "orderId": mock_id,
            "symbol": validated_params["symbol"],
            "status": status,
            "clientOrderId": f"mock_{int(time.time())}",
            "price": str(validated_params["price"] or "0.0"),
            "avgPrice": avg_price,
            "origQty": str(validated_params["quantity"]),
            "executedQty": exec_qty,
            "type": validated_params["order_type"],
            "side": validated_params["side"],
            "timeInForce": "GTC",
            "updateTime": int(time.time() * 1000)
        }

    if client is None:
        client = get_client()

    # Step 2: Order Placement
    order_response = client.place_futures_order(
        symbol=validated_params["symbol"],
        side=validated_params["side"],
        order_type=validated_params["order_type"],
        quantity=validated_params["quantity"],
        price=validated_params["price"],
        stop_price=validated_params["stop_price"]
    )

    return order_response

def format_order_summary(params: Dict[str, Any]) -> str:
    """Formats the order request summary string."""
    summary_lines = [
        "========================================",
        "          ORDER REQUEST SUMMARY         ",
        "========================================",
        f" Symbol     : {params.get('symbol')}",
        f" Side       : {params.get('side')}",
        f" Order Type : {params.get('order_type')}",
        f" Quantity   : {params.get('quantity')}",
    ]
    if params.get("price") is not None:
        summary_lines.append(f" Price      : {params.get('price')}")
    if params.get("stop_price") is not None:
        summary_lines.append(f" Stop Price : {params.get('stop_price')}")
    summary_lines.append("========================================")
    return "\n".join(summary_lines)

def format_order_response(response: Dict[str, Any]) -> str:
    """Formats the order API execution response string."""
    order_id = response.get("orderId", "N/A")
    status = response.get("status", "UNKNOWN")
    executed_qty = response.get("executedQty", "0.0")
    avg_price = response.get("avgPrice", "0.0")
    if avg_price in ["0.00000", "0.0", 0, "0"]:
        avg_price = response.get("price", "N/A (Market)")

    res_lines = [
        "----------------------------------------",
        "         ORDER RESPONSE DETAILS         ",
        "----------------------------------------",
        f" Status       : SUCCESS ({status})",
        f" Order ID     : {order_id}",
        f" Symbol       : {response.get('symbol')}",
        f" Executed Qty : {executed_qty}",
        f" Avg/Ref Price: {avg_price}",
        "----------------------------------------"
    ]
    return "\n".join(res_lines)
