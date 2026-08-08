"""portfolio.assets のテスト"""

import unittest

from portfolio import assets

from .support import TempDBTestCase


class AssetTest(TempDBTestCase):
    def test_add_and_list(self):
        assets.add_asset("楽天銀行", "現金・預金", 1_000_000, "JPY", "給与振込")
        rows = assets.list_assets()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name"], "楽天銀行")
        self.assertEqual(rows[0]["category"], "現金・預金")
        self.assertEqual(rows[0]["amount"], 1_000_000)
        self.assertEqual(rows[0]["currency"], "JPY")
        self.assertEqual(rows[0]["note"], "給与振込")

    def test_note_defaults_to_empty(self):
        assets.add_asset("現金", "現金・預金", 50_000, "JPY")
        self.assertEqual(assets.list_assets()[0]["note"], "")

    def test_list_is_sorted_by_category_then_name(self):
        assets.add_asset("Bファンド", "投資信託", 1, "JPY")
        assets.add_asset("Aファンド", "投資信託", 1, "JPY")
        assets.add_asset("自宅", "不動産", 1, "JPY")
        ordered = [(r["category"], r["name"]) for r in assets.list_assets()]
        self.assertEqual(ordered, sorted(ordered))

    def test_delete(self):
        assets.add_asset("削除対象", "その他", 100, "JPY")
        asset_id = assets.list_assets()[0]["id"]
        assets.delete_asset(asset_id)
        self.assertEqual(assets.list_assets(), [])

    def test_delete_missing_id_is_noop(self):
        assets.add_asset("残る", "その他", 100, "JPY")
        assets.delete_asset(9999)
        self.assertEqual(len(assets.list_assets()), 1)


class DebtTest(TempDBTestCase):
    def test_add_and_list(self):
        assets.add_debt("住宅ローン", "住宅ローン", 20_000_000, "JPY", 0.475, "35年")
        rows = assets.list_debts()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name"], "住宅ローン")
        self.assertEqual(rows[0]["amount"], 20_000_000)
        self.assertAlmostEqual(rows[0]["interest_rate"], 0.475)
        self.assertEqual(rows[0]["note"], "35年")

    def test_interest_rate_and_note_default(self):
        assets.add_debt("カードローン", "カードローン", 30_000, "JPY")
        row = assets.list_debts()[0]
        self.assertEqual(row["interest_rate"], 0.0)
        self.assertEqual(row["note"], "")

    def test_delete(self):
        assets.add_debt("完済予定", "その他", 1, "JPY")
        debt_id = assets.list_debts()[0]["id"]
        assets.delete_debt(debt_id)
        self.assertEqual(assets.list_debts(), [])

    def test_assets_and_debts_are_separate_tables(self):
        assets.add_asset("資産", "その他", 1, "JPY")
        assets.add_debt("負債", "その他", 1, "JPY")
        self.assertEqual(len(assets.list_assets()), 1)
        self.assertEqual(len(assets.list_debts()), 1)


class CategoryConstantsTest(unittest.TestCase):
    """main.py / templates のプロンプト文言と対応している定数"""

    def test_asset_categories(self):
        self.assertEqual(
            assets.ASSET_CATEGORIES, ["現金・預金", "投資信託", "不動産", "その他"]
        )

    def test_debt_categories(self):
        self.assertEqual(
            assets.DEBT_CATEGORIES, ["住宅ローン", "カーローン", "カードローン", "その他"]
        )


class SQLInjectionTest(TempDBTestCase):
    """SQL がパラメータ化されていること"""

    def test_quote_in_name_is_stored_literally(self):
        nasty = "'); DROP TABLE assets; --"
        assets.add_asset(nasty, "その他", 1, "JPY")
        rows = assets.list_assets()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name"], nasty)


if __name__ == "__main__":
    unittest.main()
