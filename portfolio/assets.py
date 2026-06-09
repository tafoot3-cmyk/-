from .db import get_conn

ASSET_CATEGORIES = ["現金・預金", "投資信託", "不動産", "その他"]
DEBT_CATEGORIES = ["住宅ローン", "カーローン", "カードローン", "その他"]


def add_asset(name: str, category: str, amount: float, currency: str, note: str = ""):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO assets (name, category, amount, currency, note) VALUES (?, ?, ?, ?, ?)",
            (name, category, amount, currency, note),
        )


def add_debt(name: str, category: str, amount: float, currency: str, interest_rate: float = 0.0, note: str = ""):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO debts (name, category, amount, currency, interest_rate, note) VALUES (?, ?, ?, ?, ?, ?)",
            (name, category, amount, currency, interest_rate, note),
        )


def list_assets():
    with get_conn() as conn:
        return conn.execute("SELECT * FROM assets ORDER BY category, name").fetchall()


def list_debts():
    with get_conn() as conn:
        return conn.execute("SELECT * FROM debts ORDER BY category, name").fetchall()


def delete_asset(asset_id: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM assets WHERE id=?", (asset_id,))


def delete_debt(debt_id: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM debts WHERE id=?", (debt_id,))
