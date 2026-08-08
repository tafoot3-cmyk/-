"""portfolio.stocks のテスト

_fetch_price を差し替えることで、外部 API（Yahoo Finance）を呼ばずに検証する。
"""

import unittest
from unittest import mock

from portfolio import stocks

from .support import TempDBTestCase


class AddStockTest(TempDBTestCase):
    def test_add_and_list(self):
        stocks.add_stock("7203.T", 100, 2_500, "JPY")
        rows = stocks.list_stocks()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["ticker"], "7203.T")
        self.assertEqual(rows[0]["quantity"], 100)
        self.assertEqual(rows[0]["cost_price"], 2_500)
        self.assertEqual(rows[0]["currency"], "JPY")

    def test_ticker_is_uppercased(self):
        returned = stocks.add_stock("aapl", 10, 150, "USD")
        self.assertEqual(returned, "AAPL")
        self.assertEqual(stocks.list_stocks()[0]["ticker"], "AAPL")

    def test_current_price_is_null_until_updated(self):
        stocks.add_stock("AAPL", 10, 150, "USD")
        row = stocks.list_stocks()[0]
        self.assertIsNone(row["current_price"])
        self.assertIsNone(row["updated_at"])

    def test_name_column_is_not_populated(self):
        """既存の挙動。name は定義されているが add_stock は値を入れない"""
        stocks.add_stock("AAPL", 10, 150, "USD")
        self.assertIsNone(stocks.list_stocks()[0]["name"])

    def test_list_is_sorted_by_ticker(self):
        for ticker in ("MSFT", "AAPL", "7203.T"):
            stocks.add_stock(ticker, 1, 1, "JPY")
        tickers = [r["ticker"] for r in stocks.list_stocks()]
        self.assertEqual(tickers, sorted(tickers))

    def test_delete(self):
        stocks.add_stock("AAPL", 10, 150, "USD")
        stock_id = stocks.list_stocks()[0]["id"]
        stocks.delete_stock(stock_id)
        self.assertEqual(stocks.list_stocks(), [])


class UpdatePricesTest(TempDBTestCase):
    def test_updates_price_and_timestamp(self):
        stocks.add_stock("AAPL", 10, 150, "USD")
        with mock.patch.object(stocks, "_fetch_price", return_value=190.5):
            updated, errors = stocks.update_prices()

        self.assertEqual(updated, [("AAPL", 190.5)])
        self.assertEqual(errors, [])
        row = stocks.list_stocks()[0]
        self.assertEqual(row["current_price"], 190.5)
        self.assertIsNotNone(row["updated_at"])

    def test_collects_errors_without_raising(self):
        stocks.add_stock("BADTICKER", 1, 1, "JPY")
        with mock.patch.object(stocks, "_fetch_price", side_effect=OSError("timeout")):
            updated, errors = stocks.update_prices()

        self.assertEqual(updated, [])
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0][0], "BADTICKER")
        self.assertIn("timeout", errors[0][1])
        self.assertIsNone(stocks.list_stocks()[0]["current_price"])

    def test_one_failure_does_not_stop_others(self):
        stocks.add_stock("AAPL", 1, 1, "USD")
        stocks.add_stock("BAD", 1, 1, "USD")

        def fake_fetch(ticker):
            if ticker == "BAD":
                raise ValueError("not found")
            return 100.0

        with mock.patch.object(stocks, "_fetch_price", side_effect=fake_fetch):
            updated, errors = stocks.update_prices()

        self.assertEqual(updated, [("AAPL", 100.0)])
        self.assertEqual([t for t, _ in errors], ["BAD"])

    def test_fetches_each_ticker_once(self):
        """SELECT DISTINCT ticker のため、同一銘柄が複数行でも取得は1回"""
        stocks.add_stock("AAPL", 10, 150, "USD")
        stocks.add_stock("AAPL", 5, 180, "USD")

        with mock.patch.object(stocks, "_fetch_price", return_value=200.0) as fetch:
            updated, errors = stocks.update_prices()

        self.assertEqual(fetch.call_count, 1)
        self.assertEqual(updated, [("AAPL", 200.0)])
        self.assertEqual(errors, [])

    def test_updates_every_row_sharing_a_ticker(self):
        """既存の挙動。UPDATE は ticker 単位なので同一銘柄の全行が更新される"""
        stocks.add_stock("AAPL", 10, 150, "USD")
        stocks.add_stock("AAPL", 5, 180, "USD")

        with mock.patch.object(stocks, "_fetch_price", return_value=200.0):
            stocks.update_prices()

        prices = [r["current_price"] for r in stocks.list_stocks()]
        self.assertEqual(prices, [200.0, 200.0])

    def test_no_stocks_is_noop(self):
        with mock.patch.object(stocks, "_fetch_price") as fetch:
            updated, errors = stocks.update_prices()
        fetch.assert_not_called()
        self.assertEqual((updated, errors), ([], []))


class FetchPriceTest(unittest.TestCase):
    """_fetch_price のレスポンス解釈。urlopen は差し替える"""

    def _fake_response(self, meta):
        import json

        payload = json.dumps({"chart": {"result": [{"meta": meta}]}}).encode()

        class FakeResp:
            def read(self):
                return payload

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

        return FakeResp()

    def test_prefers_regular_market_price(self):
        resp = self._fake_response(
            {"regularMarketPrice": 190.5, "previousClose": 188.0}
        )
        with mock.patch.object(stocks.urllib.request, "urlopen", return_value=resp):
            self.assertEqual(stocks._fetch_price("AAPL"), 190.5)

    def test_falls_back_to_previous_close(self):
        resp = self._fake_response({"previousClose": 188.0})
        with mock.patch.object(stocks.urllib.request, "urlopen", return_value=resp):
            self.assertEqual(stocks._fetch_price("AAPL"), 188.0)

    def test_returns_float(self):
        resp = self._fake_response({"regularMarketPrice": 190})
        with mock.patch.object(stocks.urllib.request, "urlopen", return_value=resp):
            price = stocks._fetch_price("AAPL")
        self.assertIsInstance(price, float)


if __name__ == "__main__":
    unittest.main()
