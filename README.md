# 個人資産管理ツール

株式・資産・負債をまとめて記録し、純資産を把握するためのツールです。
CLI と Web UI の2つの使い方があり、どちらも同じデータ（SQLite）を参照します。

## できること

- 保有株式の登録・削除、Yahoo Finance からの株価取得と評価損益の計算
- 現金・預金／投資信託／不動産／その他の資産の登録・削除
- 住宅ローン／カーローン／カードローン／その他の負債の登録・削除
- 総資産・総負債・純資産のサマリー表示

## 必要環境

- Python 3.6 以上
- Flask（Web UI を使う場合のみ）

CLI だけを使う場合、追加インストールは不要です。

## セットアップ

```bash
git clone <このリポジトリ>
cd <リポジトリ>

# Web UI を使う場合
pip3 install -r requirements.txt
```

データベース（`~/.portfolio.db`）は初回起動時に自動作成されます。

## 使い方

### CLI

```bash
python3 main.py --help
```

| コマンド | 説明 |
| --- | --- |
| `add-stock` | 株式を追加（対話形式でティッカー・数量・取得単価・通貨を入力） |
| `del-stock` | 株式を ID 指定で削除 |
| `update` | 保有銘柄の株価をまとめて更新 |
| `add-asset` | 資産を追加 |
| `del-asset` | 資産を ID 指定で削除 |
| `add-debt` | 負債を追加 |
| `del-debt` | 負債を ID 指定で削除 |
| `show` | 株式・資産・負債の一覧と純資産サマリーを表示 |

ティッカーは Yahoo Finance の表記に従います（例: トヨタ自動車 `7203.T`、Apple `AAPL`）。

### Web UI

```bash
python3 app.py
```

起動後 http://127.0.0.1:5000 を開きます。1ページ上で登録・削除・株価更新・
サマリー確認ができます。

`GET /api/summary` で集計値を JSON でも取得できます。

```json
{
  "stock_value": 1500000.0,
  "asset_total": 3000000.0,
  "debt_total": 20000000.0,
  "net_worth": -15500000.0
}
```

## データの保存場所

すべてのデータはローカルの `~/.portfolio.db`（SQLite）に保存されます。
外部に送信されるのは株価取得時のティッカー名のみで、保有数量や金額は送信されません。

バックアップはこのファイルをコピーするだけで済みます。

```bash
cp ~/.portfolio.db ~/portfolio-backup-$(date +%Y%m%d).db
```

## 制限事項

- 為替換算は未実装です。USD 建てで登録した金額も、円建ての金額とそのまま合算されます
- 株価取得は Yahoo Finance の非公開 API を利用しているため、仕様変更で停止する可能性があります
- Web UI は `debug=True` で起動します。ローカル利用のみを想定しており、認証機能はありません

## 開発

### テスト

標準ライブラリの `unittest` のみを使っています。追加インストールなしで実行できます。

```bash
python3 -m unittest discover
```

Flask をインストールしていない場合、Web UI のテストはスキップされます。
全テストを走らせるには `pip3 install -r requirements.txt` を先に実行してください。

テストは一時ディレクトリ上の DB を使うため、`~/.portfolio.db` の実データには影響しません。
また外部 API も呼びません（株価取得はモックに差し替えています）。

push と pull request では GitHub Actions が Python 3.9 / 3.11 / 3.13 で同じテストを実行します。

### その他

コーディング規約、実装上の注意点、テスト追加時のルールは [AGENTS.md](AGENTS.md) にまとめています。
