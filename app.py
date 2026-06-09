#!/usr/bin/env python3
"""個人資産管理ツール — Flask Web UI"""

from flask import Flask, request, redirect, url_for, render_template, jsonify

from portfolio.db import init_db
from portfolio import stocks as stock_ops
from portfolio import assets as asset_ops

app = Flask(__name__)


def _stock_value(stocks):
    """保有株式の評価総額を返す（現在値がない場合は取得単価で代用）"""
    total = 0.0
    for s in stocks:
        price = s["current_price"] if s["current_price"] is not None else s["cost_price"]
        total += price * s["quantity"]
    return total


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    init_db()
    stocks = stock_ops.list_stocks()
    assets = asset_ops.list_assets()
    debts = asset_ops.list_debts()

    stock_value = _stock_value(stocks)
    asset_total = sum(a["amount"] for a in assets)
    debt_total = sum(d["amount"] for d in debts)
    net_worth = stock_value + asset_total - debt_total

    # sqlite3.Row をテンプレートで扱いやすいように dict に変換
    stocks_list = [dict(s) for s in stocks]
    assets_list = [dict(a) for a in assets]
    debts_list = [dict(d) for d in debts]

    return render_template(
        "index.html",
        stocks=stocks_list,
        assets=assets_list,
        debts=debts_list,
        stock_value=stock_value,
        asset_total=asset_total,
        debt_total=debt_total,
        net_worth=net_worth,
    )


# ---------------------------------------------------------------------------
# Stock routes
# ---------------------------------------------------------------------------

@app.route("/add-stock", methods=["POST"])
def add_stock():
    ticker = request.form.get("ticker", "").strip()
    quantity = float(request.form.get("quantity", 0))
    cost_price = float(request.form.get("cost_price", 0))
    currency = request.form.get("currency", "JPY").strip().upper()
    if ticker:
        stock_ops.add_stock(ticker, quantity, cost_price, currency)
    return redirect(url_for("index"))


@app.route("/del-stock", methods=["POST"])
def del_stock():
    stock_id = int(request.form.get("id", 0))
    stock_ops.delete_stock(stock_id)
    return redirect(url_for("index"))


@app.route("/update", methods=["POST"])
def update_prices():
    stock_ops.update_prices()
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# Asset routes
# ---------------------------------------------------------------------------

@app.route("/add-asset", methods=["POST"])
def add_asset():
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "その他").strip()
    amount = float(request.form.get("amount", 0))
    currency = request.form.get("currency", "JPY").strip().upper()
    note = request.form.get("note", "").strip()
    if name:
        asset_ops.add_asset(name, category, amount, currency, note)
    return redirect(url_for("index"))


@app.route("/del-asset", methods=["POST"])
def del_asset():
    asset_id = int(request.form.get("id", 0))
    asset_ops.delete_asset(asset_id)
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# Debt routes
# ---------------------------------------------------------------------------

@app.route("/add-debt", methods=["POST"])
def add_debt():
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "その他").strip()
    amount = float(request.form.get("amount", 0))
    currency = request.form.get("currency", "JPY").strip().upper()
    interest_rate = float(request.form.get("interest_rate", 0))
    note = request.form.get("note", "").strip()
    if name:
        asset_ops.add_debt(name, category, amount, currency, interest_rate, note)
    return redirect(url_for("index"))


@app.route("/del-debt", methods=["POST"])
def del_debt():
    debt_id = int(request.form.get("id", 0))
    asset_ops.delete_debt(debt_id)
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# JSON API
# ---------------------------------------------------------------------------

@app.route("/api/summary")
def api_summary():
    init_db()
    stocks = stock_ops.list_stocks()
    assets = asset_ops.list_assets()
    debts = asset_ops.list_debts()

    stock_value = _stock_value(stocks)
    asset_total = sum(a["amount"] for a in assets)
    debt_total = sum(d["amount"] for d in debts)
    net_worth = stock_value + asset_total - debt_total

    return jsonify(
        stock_value=stock_value,
        asset_total=asset_total,
        debt_total=debt_total,
        net_worth=net_worth,
    )


# ---------------------------------------------------------------------------

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
