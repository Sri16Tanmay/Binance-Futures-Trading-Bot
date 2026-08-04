import hmac
import hashlib
import time
import json
import urllib.request
import urllib.parse
import urllib.error
from typing import Dict, Any, Optional

from bot.logging_config import logger

DEFAULT_TESTNET_BASE_URL = "https://testnet.binancefuture.com"

class BinanceAPIError(Exception):
    """Custom exception raised when Binance API returns an error response."""
    def __init__(self, code: int, msg: str, status_code: int = 400):
        self.code = code
        self.msg = msg
        self.status_code = status_code
        super().__init__(f"Binance API Error [{code}]: {msg} (HTTP {status_code})")

class BinanceNetworkError(Exception):
    """Custom exception raised when network call fails."""
    pass

class BinanceFuturesClient:
    """
    REST API Client wrapper for Binance Futures Testnet (USDT-M).
    Uses standard library urllib for zero external dependency runtime overhead.
    Handles authentication, HMAC SHA256 signing, request/response logging,
    and error handling.
    """
    def __init__(
        self,
        api_key: str,
        secret_key: str,
        base_url: str = DEFAULT_TESTNET_BASE_URL,
        recv_window: int = 5000
    ):
        self.api_key = api_key.strip() if api_key else ""
        self.secret_key = secret_key.strip() if secret_key else ""
        self.base_url = base_url.rstrip("/")
        self.recv_window = recv_window

    def _generate_signature(self, params: Dict[str, Any]) -> str:
        """Generates HMAC SHA256 signature for signed endpoint requests."""
        query_string = urllib.parse.urlencode(params)
        return hmac.new(
            self.secret_key.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    def _request(self, method: str, endpoint: str, signed: bool = False, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Executes HTTP request to Binance API with error handling & logging.
        """
        url = f"{self.base_url}{endpoint}"
        req_params = params.copy() if params else {}

        if signed:
            if not self.api_key or not self.secret_key:
                raise ValueError("API Key and Secret Key are required for signed endpoints.")
            req_params["timestamp"] = int(time.time() * 1000)
            req_params["recvWindow"] = self.recv_window
            req_params["signature"] = self._generate_signature(req_params)

        method = method.upper()
        logger.debug(f"API Request: {method} {url} | Params: {req_params}")

        headers = {
            "User-Agent": "BinanceFuturesTradingBot/1.0",
            "X-MBX-APIKEY": self.api_key,
        }

        data_bytes = None
        if req_params:
            encoded_query = urllib.parse.urlencode(req_params)
            if method in ["GET", "DELETE"]:
                url = f"{url}?{encoded_query}"
            elif method == "POST":
                data_bytes = encoded_query.encode("utf-8")
                headers["Content-Type"] = "application/x-www-form-urlencoded"

        try:
            import requests
            session = requests.Session()
            session.headers.update(headers)
            if method == "GET":
                resp = session.get(url, params=req_params, timeout=10)
            elif method == "POST":
                resp = session.post(url, data=req_params, timeout=10)
            elif method == "DELETE":
                resp = session.delete(url, params=req_params, timeout=10)
            else:
                resp = session.request(method, url, data=req_params, timeout=10)
            status_code = resp.status_code
            response_text = resp.text
        except ImportError:
            # Fallback to standard library urllib (zero external dependency)
            data_bytes = None
            if req_params:
                encoded_query = urllib.parse.urlencode(req_params)
                if method in ["GET", "DELETE"]:
                    url = f"{url}?{encoded_query}"
                elif method == "POST":
                    data_bytes = encoded_query.encode("utf-8")
                    headers["Content-Type"] = "application/x-www-form-urlencoded"

            req = urllib.request.Request(url=url, data=data_bytes, headers=headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=10) as response:
                    status_code = response.status
                    response_text = response.read().decode("utf-8")
            except urllib.error.HTTPError as e:
                status_code = e.code
                response_text = e.read().decode("utf-8")
        except Exception as e:
            logger.error(f"Network failure during {method} {url}: {str(e)}")
            raise BinanceNetworkError(f"Failed to communicate with Binance Futures Testnet: {str(e)}")

        logger.debug(f"API Response Status [{status_code}]: {response_text}")

        try:
            data = json.loads(response_text) if response_text else {}
        except Exception:
            logger.error(f"Failed to parse JSON response: {response_text}")
            raise BinanceAPIError(
                code=-9000,
                msg=f"Invalid JSON response from server: {response_text[:100]}",
                status_code=status_code
            )

        if status_code >= 400 or (isinstance(data, dict) and "code" in data and data["code"] != 200):
            err_code = data.get("code", -1000) if isinstance(data, dict) else -1000
            err_msg = data.get("msg", "Unknown API error") if isinstance(data, dict) else response_text
            logger.error(f"Binance API Error Response [{err_code}]: {err_msg}")
            raise BinanceAPIError(code=err_code, msg=err_msg, status_code=status_code)

        return data

    def ping(self) -> bool:
        """Tests connectivity to the Testnet API."""
        res = self._request("GET", "/fapi/v1/ping", signed=False)
        return res == {}

    def get_account_information(self) -> Dict[str, Any]:
        """Fetches account information including balances and positions."""
        return self._request("GET", "/fapi/v2/account", signed=True)

    def place_futures_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: str = "GTC"
    ) -> Dict[str, Any]:
        """
        Places a new order on Binance Futures Testnet (USDT-M).
        Supports MARKET, LIMIT, and STOP_LIMIT orders.
        """
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type if order_type != "STOP_LIMIT" else "STOP",
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force
        elif order_type == "STOP_LIMIT":
            params["price"] = price
            params["stopPrice"] = stop_price
            params["timeInForce"] = time_in_force

        logger.info(f"Submitting {order_type} {side} order for {quantity} {symbol}...")
        res = self._request("POST", "/fapi/v1/order", signed=True, params=params)
        logger.info(f"Order successfully placed. Order ID: {res.get('orderId')} | Status: {res.get('status')}")
        return res
