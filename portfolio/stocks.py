import urllib.request
import json
from datetime import datetime
from .db import get_conn


def _fetch_price(ticker: str):
    """Yahoo Finance v8 APIで株価を取得する"""
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?interval=1d&range=1d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
    result = data["chart"]["result"][0]
    meta = result["meta"]
    price = meta.get("regularMarketPrice") or meta.get("previousClose")
    return float(price)


def add_stock(ticker: str, quantity: float, cost_price: float, currency: str):
    ticker = ticker.upper()
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO stocks (ticker, quantity, cost_price, currency) VALUES (?, ?, ?, ?)",
            (ticker, quantity, cost_price, currency),
        )
    return ticker


def update_prices():
    with get_conn() as conn:
        rows = conn.execute("SELECT DISTINCT ticker FROM stocks").fetchall()

    updated = []
    errors = []
    for row in rows:
        ticker = row["ticker"]
        try:
            price = _fetch_price(ticker)
            with get_conn() as conn:
                conn.execute(
                    "UPDATE stocks SET current_price=?, updated_at=? WHERE ticker=?",
                    (price, datetime.now().isoformat(), ticker),
                )
            updated.append((ticker, price))
        except Exception as e:
            errors.append((ticker, str(e)))

    return updated, errors


def list_stocks():
    with get_conn() as conn:
        return conn.execute("SELECT * FROM stocks ORDER BY ticker").fetchall()


def delete_stock(stock_id: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM stocks WHERE id=?", (stock_id,))
