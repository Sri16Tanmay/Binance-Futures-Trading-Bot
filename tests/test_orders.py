import unittest
from bot.orders import execute_order, format_order_summary, format_order_response

class TestOrders(unittest.TestCase):

    def test_format_order_summary(self):
        params = {
            "symbol": "BTCUSDT",
            "side": "BUY",
            "order_type": "LIMIT",
            "quantity": 0.002,
            "price": 65000.0
        }
        summary = format_order_summary(params)
        self.assertIn("BTCUSDT", summary)
        self.assertIn("BUY", summary)
        self.assertIn("LIMIT", summary)
        self.assertIn("65000.0", summary)

    def test_format_order_response(self):
        res = {
            "orderId": 123456789,
            "symbol": "BTCUSDT",
            "status": "FILLED",
            "executedQty": "0.002",
            "avgPrice": "65100.5"
        }
        formatted = format_order_response(res)
        self.assertIn("123456789", formatted)
        self.assertIn("FILLED", formatted)
        self.assertIn("0.002", formatted)
        self.assertIn("65100.5", formatted)

    def test_execute_order_mock(self):
        res = execute_order(
            symbol="BTCUSDT",
            side="SELL",
            order_type="LIMIT",
            quantity=0.002,
            price=68000,
            mock=True
        )
        self.assertEqual(res["symbol"], "BTCUSDT")
        self.assertEqual(res["side"], "SELL")
        self.assertEqual(res["type"], "LIMIT")
        self.assertEqual(res["status"], "NEW")
        self.assertIn("orderId", res)

if __name__ == "__main__":
    unittest.main()
