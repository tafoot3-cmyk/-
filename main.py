#!/usr/bin/env python3
"""個人資産管理ツール"""

import sys
from portfolio.db import init_db
from portfolio import stocks as stock_ops
from portfolio import assets as asset_ops
from portfolio import display


def prompt(msg, default=None):
    suffix = f" [{default}]" if default is not None else ""
    val = input(f"{msg}{suffix}: ").strip()
    return val if val else default


def prompt_float(msg, default=None):
    while True:
        val = prompt(msg, default)
        try:
            return float(str(val).replace(",", ""))
        except (ValueError, TypeError):
            print("数値を入力してください")


def cmd_add_stock():
    while True:
        ticker = prompt("ティッカー（例: 7203.T, AAPL）")
        if ticker:
            ticker = ticker.upper()
            break
        print("ティッカーを入力してください")
    quantity = prompt_float("保有数量")
    cost = prompt_float("取得単価")
    currency = (prompt("通貨 (JPY/USD)", "JPY") or "JPY").upper()
    t = stock_ops.add_stock(ticker, quantity, cost, currency)
    print(f"追加しました: {t}  {quantity:,.0f}株 @ {cost:,.0f} {currency}")


def cmd_del_stock():
    sid = prompt("削除するID")
    stock_ops.delete_stock(int(sid))
    print(f"削除しました (ID={sid})")


def cmd_update():
    print("株価を取得中...")
    updated, errors = stock_ops.update_prices()
    for ticker, price in updated:
        print(f"  {ticker}: {price:,.2f}")
    for ticker, err in errors:
        print(f"  {ticker}: エラー ({err})", file=sys.stderr)
    print(f"完了: {len(updated)}件更新, {len(errors)}件失敗")


def cmd_add_asset():
    name = prompt("名称（例: 楽天銀行）")
    category = prompt("カテゴリ（現金・預金／投資信託／不動産／その他）")
    amount = prompt_float("金額")
    currency = prompt("通貨 (JPY/USD)", "JPY").upper()
    note = prompt("メモ（任意）", "")
    asset_ops.add_asset(name, category, amount, currency, note)
    print(f"追加しました: {name} ({category}) {amount:,.0f} {currency}")


def cmd_del_asset():
    aid = prompt("削除するID")
    asset_ops.delete_asset(int(aid))
    print(f"削除しました (ID={aid})")


def cmd_add_debt():
    name = prompt("名称（例: 住宅ローン）")
    category = prompt("カテゴリ（住宅ローン／カーローン／カードローン／その他）")
    amount = prompt_float("残高")
    currency = prompt("通貨 (JPY/USD)", "JPY").upper()
    rate = prompt_float("金利（%、0でOK）", 0)
    note = prompt("メモ（任意）", "")
    asset_ops.add_debt(name, category, amount, currency, rate, note)
    print(f"追加しました: {name} ({category}) {amount:,.0f} {currency}")


def cmd_del_debt():
    did = prompt("削除するID")
    asset_ops.delete_debt(int(did))
    print(f"削除しました (ID={did})")


def cmd_show():
    stocks = stock_ops.list_stocks()
    assets = asset_ops.list_assets()
    debts = asset_ops.list_debts()

    stock_value = display.show_stocks(stocks)
    asset_total = display.show_assets(assets)
    debt_total = display.show_debts(debts)
    display.show_summary(stock_value, asset_total, debt_total)


COMMANDS = {
    "add-stock":  ("株式を追加", cmd_add_stock),
    "del-stock":  ("株式を削除", cmd_del_stock),
    "update":     ("株価を更新", cmd_update),
    "add-asset":  ("資産を追加", cmd_add_asset),
    "del-asset":  ("資産を削除", cmd_del_asset),
    "add-debt":   ("負債を追加", cmd_add_debt),
    "del-debt":   ("負債を削除", cmd_del_debt),
    "show":       ("一覧表示",   cmd_show),
}


def print_help():
    print("使い方: python main.py <コマンド>")
    print()
    print("コマンド一覧:")
    for cmd, (desc, _) in COMMANDS.items():
        print(f"  {cmd:<12} {desc}")


def main():
    init_db()

    if len(sys.argv) < 2:
        print_help()
        return

    cmd = sys.argv[1]
    if cmd in ("--help", "-h", "help"):
        print_help()
        return

    if cmd not in COMMANDS:
        print(f"不明なコマンド: {cmd}")
        print_help()
        sys.exit(1)

    _, fn = COMMANDS[cmd]
    fn()


if __name__ == "__main__":
    main()
