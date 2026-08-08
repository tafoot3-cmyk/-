"""portfolio.db のテスト"""

import sqlite3
import unittest

from portfolio import db

from .support import TempDBTestCase


class InitDBTest(TempDBTestCase):
    def test_creates_all_tables(self):
        with db.get_conn() as conn:
            rows = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        names = {r["name"] for r in rows}
        self.assertIn("stocks", names)
        self.assertIn("assets", names)
        self.assertIn("debts", names)

    def test_is_idempotent(self):
        """CREATE TABLE IF NOT EXISTS なので再実行してもエラーにならない"""
        db.init_db()
        db.init_db()
        with db.get_conn() as conn:
            count = conn.execute("SELECT COUNT(*) AS c FROM stocks").fetchone()["c"]
        self.assertEqual(count, 0)

    def test_get_conn_returns_row_factory(self):
        """列名でアクセスできること（呼び出し側が s["ticker"] を前提にしている）"""
        with db.get_conn() as conn:
            row = conn.execute("SELECT 1 AS answer").fetchone()
        self.assertIsInstance(row, sqlite3.Row)
        self.assertEqual(row["answer"], 1)

    def test_uses_patched_db_path(self):
        """テストが実データを見ていないことの確認"""
        self.assertNotEqual(db.DB_PATH, self._orig_db_path)
        self.assertTrue(db.DB_PATH.exists())


class DefaultDBPathTest(unittest.TestCase):
    def test_db_path_is_in_home(self):
        self.assertEqual(db.DB_PATH.name, ".portfolio.db")


if __name__ == "__main__":
    unittest.main()
