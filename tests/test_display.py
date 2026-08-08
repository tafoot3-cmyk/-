"""portfolio.display のテスト

display は print() で標準出力に書く CLI 専用モジュールなので、
出力を捕捉したうえで戻り値（集計値）と主要な表示内容を検証する。
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest import mock

from portfolio import assets, display, stocks

from .support import TempDBTestCase


def capture(fn, *args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        result = fn(*args)
    return result, buf.getvalue()


class FmtTest(unittest.TestCase):
    def test_jpy_uses_yen_symbol(self):
        self.assertEqual(display.fmt(1234567, "JPY"), "¥1,234,567")

    def test_usd_uses_dollar_symbol(self):
        self.assertEqual(display.fmt(1234.56, "USD"), "$1,235")

    def test_defaults_to_jpy(self):
        self.assertEqual(display.fmt(1000), "¥1,000")

    def test_unknown_currency_falls_back_to_yen(self):
        self.assertEqual(display.fmt(1000, "EUR"), "¥1,000")

    def test_negative_amount(self):
        self.assertEqual(display.fmt(-5000, "JPY"), "¥-5,000")


class ShowStocksTest(TempDBTestCase):
    def test_empty(self):
        total, out = capture(display.show_stocks, stocks.list_stocks())
        self.assertEqual(total, 0)
        self.assertIn("株式なし", out)

    def test_uses_cost_price_when_not_updated(self):
        stocks.add_stock("AAPL", 10, 150, "USD")
        total, out = capture(display.show_stocks, stocks.list_stocks())
        self.assertEqual(total, 1500)
        self.assertIn("未取得", out)

    def test_valuation_uses_current_price(self):
        stocks.add_stock("AAPL", 10, 150, "USD")
        with mock.patch.object(stocks, "_fetch_price", return_value=200.0):
            stocks.update_prices()

        total, out = capture(display.show_stocks, stocks.list_stocks())
        self.assertEqual(total, 2000)
        self.assertIn("AAPL", out)
        self.assertNotIn("未取得", out)

    def test_sums_multiple_holdings(self):
        stocks.add_stock("AAPL", 10, 150, "USD")
        stocks.add_stock("7203.T", 100, 2_500, "JPY")
        total, _ = capture(display.show_stocks, stocks.list_stocks())
        self.assertEqual(total, 1500 + 250_000)


class ShowAssetsTest(TempDBTestCase):
    def test_empty(self):
        total, out = capture(display.show_assets, assets.list_assets())
        self.assertEqual(total, 0)
        self.assertIn("資産なし", out)

    def test_sums_amounts(self):
        assets.add_asset("楽天銀行", "現金・預金", 1_000_000, "JPY")
        assets.add_asset("投信", "投資信託", 500_000, "JPY")
        total, out = capture(display.show_assets, assets.list_assets())
        self.assertEqual(total, 1_500_000)
        self.assertIn("楽天銀行", out)


class ShowDebtsTest(TempDBTestCase):
    def test_empty(self):
        total, out = capture(display.show_debts, assets.list_debts())
        self.assertEqual(total, 0)
        self.assertIn("負債なし", out)

    def test_sums_amounts_and_shows_rate(self):
        assets.add_debt("住宅ローン", "住宅ローン", 20_000_000, "JPY", 0.475)
        total, out = capture(display.show_debts, assets.list_debts())
        self.assertEqual(total, 20_000_000)
        self.assertIn("0.47%", out)

    def test_zero_rate_shown_as_dash(self):
        assets.add_debt("借入", "その他", 1000, "JPY", 0)
        _, out = capture(display.show_debts, assets.list_debts())
        self.assertIn("| -", out)


class ShowSummaryTest(unittest.TestCase):
    """桁揃えの空白に依存しないよう、空白を除去してから検証する"""

    @staticmethod
    def _squash(text):
        return text.replace(" ", "")

    def test_net_worth_is_assets_minus_debts(self):
        _, out = capture(display.show_summary, 1_500_000, 3_000_000, 2_000_000)
        squashed = self._squash(out)
        self.assertIn("総資産:¥4,500,000", squashed)
        self.assertIn("うち株式:¥1,500,000", squashed)
        self.assertIn("うちその他:¥3,000,000", squashed)
        self.assertIn("総負債:¥2,000,000", squashed)
        self.assertIn("純資産:+¥2,500,000", squashed)

    def test_negative_net_worth_has_no_plus_sign(self):
        _, out = capture(display.show_summary, 0, 1_000_000, 5_000_000)
        self.assertIn("純資産:¥-4,000,000", self._squash(out))


if __name__ == "__main__":
    unittest.main()
