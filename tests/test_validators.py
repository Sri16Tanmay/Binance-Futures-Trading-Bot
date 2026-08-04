import unittest
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
    validate_order_params,
    ValidationError
)

class TestValidators(unittest.TestCase):

    def test_validate_symbol_valid(self):
        self.assertEqual(validate_symbol("btcusdt"), "BTCUSDT")
        self.assertEqual(validate_symbol("ETHUSDT"), "ETHUSDT")

    def test_validate_symbol_invalid(self):
        with self.assertRaises(ValidationError):
            validate_symbol("")
        with self.assertRaises(ValidationError):
            validate_symbol("BTC-USDT!!")

    def test_validate_side_valid(self):
        self.assertEqual(validate_side("buy"), "BUY")
        self.assertEqual(validate_side("SELL"), "SELL")

    def test_validate_side_invalid(self):
        with self.assertRaises(ValidationError):
            validate_side("HOLD")
        with self.assertRaises(ValidationError):
            validate_side("")

    def test_validate_order_type_valid(self):
        self.assertEqual(validate_order_type("market"), "MARKET")
        self.assertEqual(validate_order_type("limit"), "LIMIT")
        self.assertEqual(validate_order_type("stop_limit"), "STOP_LIMIT")

    def test_validate_order_type_invalid(self):
        with self.assertRaises(ValidationError):
            validate_order_type("TRAILING_STOP")

    def test_validate_quantity_valid(self):
        self.assertEqual(validate_quantity("0.002"), 0.002)
        self.assertEqual(validate_quantity(1.5), 1.5)

    def test_validate_quantity_invalid(self):
        with self.assertRaises(ValidationError):
            validate_quantity("abc")
        with self.assertRaises(ValidationError):
            validate_quantity(-1.0)
        with self.assertRaises(ValidationError):
            validate_quantity(0)

    def test_validate_price_required_for_limit(self):
        with self.assertRaises(ValidationError):
            validate_price(None, "LIMIT")
        self.assertEqual(validate_price("65000", "LIMIT"), 65000.0)
        self.assertIsNone(validate_price(None, "MARKET"))

    def test_validate_stop_price_required_for_stop_limit(self):
        with self.assertRaises(ValidationError):
            validate_stop_price(None, "STOP_LIMIT")
        self.assertEqual(validate_stop_price("64800", "STOP_LIMIT"), 64800.0)

    def test_validate_order_params_success(self):
        params = validate_order_params(
            symbol="btcusdt",
            side="buy",
            order_type="limit",
            quantity="0.005",
            price="66000"
        )
        self.assertEqual(params["symbol"], "BTCUSDT")
        self.assertEqual(params["side"], "BUY")
        self.assertEqual(params["order_type"], "LIMIT")
        self.assertEqual(params["quantity"], 0.005)
        self.assertEqual(params["price"], 66000.0)

if __name__ == "__main__":
    unittest.main()
