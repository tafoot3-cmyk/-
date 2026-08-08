"""app.py（Flask Web UI）のテスト

Flask が未インストールの環境ではスキップされる。CLI 側は標準ライブラリのみで
動くため、Flask を必須にはしない。
"""

import unittest

try:
    import flask  # noqa: F401

    HAS_FLASK = True
except ImportError:
    HAS_FLASK = False

from portfolio import assets, stocks

from .support import TempDBTestCase


@unittest.skipUnless(HAS_FLASK, "Flask 未インストール（pip install -r requirements.txt）")
class AppTestCase(TempDBTestCase):
    def setUp(self):
        super().setUp()
        import app as app_module

        self.app_module = app_module
        app_module.app.config["TESTING"] = True
        self.client = app_module.app.test_client()


class StockValueTest(AppTestCase):
    def test_falls_back_to_cost_price(self):
        stocks.add_stock("AAPL", 10, 150, "USD")
        self.assertEqual(self.app_module._stock_value(stocks.list_stocks()), 1500)

    def test_uses_current_price_when_available(self):
        from unittest import mock

        stocks.add_stock("AAPL", 10, 150, "USD")
        with mock.patch.object(stocks, "_fetch_price", return_value=200.0):
            stocks.update_prices()
        self.assertEqual(self.app_module._stock_value(stocks.list_stocks()), 2000)

    def test_empty_is_zero(self):
        self.assertEqual(self.app_module._stock_value([]), 0.0)


class IndexTest(AppTestCase):
    def test_renders_empty_portfolio(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)

    def test_renders_registered_rows(self):
        stocks.add_stock("7203.T", 100, 2_500, "JPY")
        assets.add_asset("楽天銀行", "現金・預金", 1_000_000, "JPY")
        assets.add_debt("住宅ローン", "住宅ローン", 20_000_000, "JPY", 0.5)

        resp = self.client.get("/")
        body = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn("7203.T", body)
        self.assertIn("楽天銀行", body)
        self.assertIn("住宅ローン", body)


class ApiSummaryTest(AppTestCase):
    def test_empty_summary(self):
        data = self.client.get("/api/summary").get_json()
        self.assertEqual(
            data,
            {
                "stock_value": 0.0,
                "asset_total": 0,
                "debt_total": 0,
                "net_worth": 0.0,
            },
        )

    def test_net_worth_calculation(self):
        stocks.add_stock("AAPL", 10, 150, "USD")  # 1,500
        assets.add_asset("預金", "現金・預金", 1_000_000, "JPY")
        assets.add_debt("ローン", "住宅ローン", 500_000, "JPY")

        data = self.client.get("/api/summary").get_json()
        self.assertEqual(data["stock_value"], 1500)
        self.assertEqual(data["asset_total"], 1_000_000)
        self.assertEqual(data["debt_total"], 500_000)
        self.assertEqual(data["net_worth"], 1500 + 1_000_000 - 500_000)


class StockRouteTest(AppTestCase):
    def test_add_stock_redirects_and_persists(self):
        resp = self.client.post(
            "/add-stock",
            data={"ticker": "aapl", "quantity": "10", "cost_price": "150", "currency": "usd"},
        )
        self.assertEqual(resp.status_code, 302)
        row = stocks.list_stocks()[0]
        self.assertEqual(row["ticker"], "AAPL")
        self.assertEqual(row["currency"], "USD")

    def test_add_stock_ignores_blank_ticker(self):
        self.client.post(
            "/add-stock", data={"ticker": "  ", "quantity": "10", "cost_price": "150"}
        )
        self.assertEqual(stocks.list_stocks(), [])

    def test_del_stock(self):
        stocks.add_stock("AAPL", 10, 150, "USD")
        stock_id = stocks.list_stocks()[0]["id"]
        resp = self.client.post("/del-stock", data={"id": str(stock_id)})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(stocks.list_stocks(), [])

    def test_update_route_does_not_hit_network_on_empty_portfolio(self):
        resp = self.client.post("/update")
        self.assertEqual(resp.status_code, 302)


class AssetRouteTest(AppTestCase):
    def test_add_asset(self):
        resp = self.client.post(
            "/add-asset",
            data={
                "name": "楽天銀行",
                "category": "現金・預金",
                "amount": "1000000",
                "currency": "jpy",
                "note": "給与",
            },
        )
        self.assertEqual(resp.status_code, 302)
        row = assets.list_assets()[0]
        self.assertEqual(row["name"], "楽天銀行")
        self.assertEqual(row["currency"], "JPY")
        self.assertEqual(row["note"], "給与")

    def test_add_asset_ignores_blank_name(self):
        self.client.post("/add-asset", data={"name": "", "amount": "100"})
        self.assertEqual(assets.list_assets(), [])

    def test_del_asset(self):
        assets.add_asset("削除対象", "その他", 1, "JPY")
        asset_id = assets.list_assets()[0]["id"]
        self.client.post("/del-asset", data={"id": str(asset_id)})
        self.assertEqual(assets.list_assets(), [])


class DebtRouteTest(AppTestCase):
    def test_add_debt(self):
        resp = self.client.post(
            "/add-debt",
            data={
                "name": "住宅ローン",
                "category": "住宅ローン",
                "amount": "20000000",
                "currency": "JPY",
                "interest_rate": "0.475",
                "note": "35年",
            },
        )
        self.assertEqual(resp.status_code, 302)
        row = assets.list_debts()[0]
        self.assertEqual(row["name"], "住宅ローン")
        self.assertAlmostEqual(row["interest_rate"], 0.475)

    def test_add_debt_ignores_blank_name(self):
        self.client.post("/add-debt", data={"name": "", "amount": "100"})
        self.assertEqual(assets.list_debts(), [])

    def test_del_debt(self):
        assets.add_debt("完済", "その他", 1, "JPY")
        debt_id = assets.list_debts()[0]["id"]
        self.client.post("/del-debt", data={"id": str(debt_id)})
        self.assertEqual(assets.list_debts(), [])


if __name__ == "__main__":
    unittest.main()
