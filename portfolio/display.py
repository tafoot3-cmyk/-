def fmt(amount: float, currency: str = "JPY") -> str:
    symbol = "$" if currency == "USD" else "¥"
    return f"{symbol}{amount:,.0f}"


def _col_widths(headers, rows):
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))
    return widths


def _print_table(headers, rows):
    widths = _col_widths(headers, rows)
    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    fmt_row = lambda cells: "| " + " | ".join(str(c).ljust(widths[i]) for i, c in enumerate(cells)) + " |"
    print(sep)
    print(fmt_row(headers))
    print(sep)
    for row in rows:
        print(fmt_row(row))
    print(sep)


def show_stocks(rows):
    if not rows:
        print("株式なし")
        return 0

    table = []
    total_cost = 0
    total_value = 0

    for r in rows:
        cost = r["quantity"] * r["cost_price"]
        cur_price = r["current_price"] or r["cost_price"]
        value = r["quantity"] * cur_price
        pnl = value - cost
        pnl_pct = (pnl / cost * 100) if cost else 0
        total_cost += cost
        total_value += value

        table.append([
            r["id"],
            r["ticker"],
            f"{r['quantity']:,.0f}",
            fmt(r["cost_price"], r["currency"]),
            fmt(cur_price, r["currency"]) if r["current_price"] else "未取得",
            fmt(value, r["currency"]),
            f"{'+' if pnl >= 0 else ''}{fmt(pnl, r['currency'])} ({pnl_pct:+.1f}%)",
        ])

    print("\n【株式】")
    _print_table(["ID", "銘柄", "数量", "取得単価", "現在値", "評価額", "損益"], table)
    total_pnl = total_value - total_cost
    print(f"  合計評価額: ¥{total_value:,.0f}  損益: {'+' if total_pnl >= 0 else ''}¥{total_pnl:,.0f}")
    return total_value


def show_assets(rows):
    if not rows:
        print("資産なし")
        return 0

    table = []
    total = 0
    for r in rows:
        table.append([r["id"], r["name"], r["category"], fmt(r["amount"], r["currency"]), r["note"] or ""])
        total += r["amount"]

    print("\n【資産】")
    _print_table(["ID", "名称", "カテゴリ", "金額", "メモ"], table)
    print(f"  合計: ¥{total:,.0f}")
    return total


def show_debts(rows):
    if not rows:
        print("負債なし")
        return 0

    table = []
    total = 0
    for r in rows:
        rate = f"{r['interest_rate']:.2f}%" if r["interest_rate"] else "-"
        table.append([r["id"], r["name"], r["category"], fmt(r["amount"], r["currency"]), rate, r["note"] or ""])
        total += r["amount"]

    print("\n【負債】")
    _print_table(["ID", "名称", "カテゴリ", "残高", "金利", "メモ"], table)
    print(f"  合計: ¥{total:,.0f}")
    return total


def show_summary(stock_value: float, asset_total: float, debt_total: float):
    total_assets = stock_value + asset_total
    net_worth = total_assets - debt_total
    print("\n" + "=" * 50)
    print("【純資産サマリー】")
    print(f"  総資産        : ¥{total_assets:>15,.0f}")
    print(f"    うち株式    : ¥{stock_value:>15,.0f}")
    print(f"    うちその他  : ¥{asset_total:>15,.0f}")
    print(f"  総負債        : ¥{debt_total:>15,.0f}")
    print(f"  {'─' * 35}")
    sign = "+" if net_worth >= 0 else ""
    print(f"  純資産        : {sign}¥{net_worth:>14,.0f}")
    print("=" * 50)
