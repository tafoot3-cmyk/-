# AGENTS.md

このリポジトリでコーディングエージェント（Codex など）が作業するための指示書です。

## プロジェクト概要

個人の資産・負債を一元管理するツール。同じロジック（`portfolio/` パッケージ）を
**CLI** と **Web UI** の2つのフロントエンドから利用します。

- 保有株式の登録・削除と、Yahoo Finance からの株価取得
- 現金・預金／投資信託／不動産などの資産の登録・削除
- 住宅ローンなどの負債の登録・削除
- 総資産・総負債・純資産のサマリー表示

表示・入力・カテゴリ名はすべて日本語です。金額は円建てで集計します。

## 技術スタック

- Python 3.6+ を想定（CI で検証しているのは 3.9 / 3.11 / 3.13）
- 標準ライブラリのみで CLI は動作（`sqlite3` / `urllib.request`）
- Web UI のみ Flask に依存
- 永続化は SQLite（外部 DB サーバーなし）
- 株価取得は Yahoo Finance の非公開 chart API（`query1.finance.yahoo.com/v8/finance/chart/`）

## ディレクトリ構成

```
main.py               CLI エントリポイント。対話プロンプトとコマンド振り分け
app.py                Flask エントリポイント。ルーティングとフォーム処理
portfolio/
  db.py               SQLite 接続とスキーマ定義（init_db）
  stocks.py           株式の CRUD と株価取得（_fetch_price / update_prices）
  assets.py           資産・負債の CRUD、カテゴリ定数
  display.py          CLI 用のテーブル整形・サマリー出力（CLI 専用）
templates/
  index.html          Web UI の単一テンプレート。CSS を内包した1ファイル構成
tests/
  support.py          TempDBTestCase（一時DBを使う基底クラス）
  test_*.py           unittest によるテスト
.github/workflows/
  ci.yml              push / PR で実行されるテスト
requirements.txt      Flask のみ
```

依存の向きは `main.py` / `app.py` → `portfolio/*` → `portfolio/db.py` の一方向です。
`portfolio/` 側からフロントエンド（`main.py` / `app.py`）を参照してはいけません。

## セットアップと実行

```bash
# Web UI を使う場合のみ必要
pip3 install -r requirements.txt

# CLI
python3 main.py --help          # コマンド一覧
python3 main.py show            # 一覧表示
python3 main.py add-stock       # 対話形式で株式を追加
python3 main.py update          # 保有銘柄の株価を一括更新（要ネットワーク）

# Web UI（http://127.0.0.1:5000）
python3 app.py
```

DB は初回実行時に `init_db()` が自動作成します。手動のマイグレーション操作は不要です。

## 動作確認

**変更したら必ずテストを実行してください。**

```bash
# リポジトリルートで実行する
python3 -m unittest discover          # 全テスト
python3 -m unittest discover -v       # 詳細表示
python3 -m unittest tests.test_stocks # 特定モジュールのみ

# 構文エラーとインポート切れの検出
python3 -m compileall -q main.py app.py portfolio tests
```

テストは標準ライブラリの `unittest` のみで書かれており、追加インストールは不要です。
ただし `tests/test_app.py`（Flask ルート）は Flask が入っていない環境では
自動的にスキップされます。スキップ数が多い場合は `pip3 install -r requirements.txt`
を実行してください。

### テストを追加するときの必須ルール

- `tests/support.py` の `TempDBTestCase` を継承すること。これが `portfolio.db.DB_PATH` を
  一時ディレクトリへ差し替え、`tearDown` で元に戻します。**この基底クラスを使わないと
  ユーザーの実データ（`~/.portfolio.db`）を書き換えてしまいます**
- 外部 API を叩かないこと。株価取得のテストは `portfolio.stocks._fetch_price` を
  `unittest.mock.patch.object` で差し替える（`tests/test_stocks.py` を参照）。
  ネットワークなしで全テストが通る状態を維持してください
- Flask に依存するテストは `tests/test_app.py` に置き、`@unittest.skipUnless(HAS_FLASK, ...)`
  を付けること。CLI 側のテストが Flask を必要としない状態を崩さないこと

`python3 main.py update` と Web UI の「更新」ボタンは実際に外部 API を叩きます。
手動確認以外では実行しないでください。

## CI

`.github/workflows/ci.yml` が push と pull request で以下を実行します。

- Python 3.9 / 3.11 / 3.13 のマトリクス
- `pip install -r requirements.txt`（Flask が入るため、スキップなしで全テストが走る）
- `compileall` による構文チェックと `python -m unittest discover`

## データベース

- 実体は `~/.portfolio.db`（`portfolio/db.py` の `DB_PATH`）。リポジトリ内ではなくホームディレクトリ
- テーブルは `stocks` / `assets` / `debts` の3つ。定義は `init_db()` の `executescript` に集約
- スキーマ変更は `CREATE TABLE IF NOT EXISTS` のみで管理しているため、**既存 DB には反映されません**。
  カラムを追加・変更する場合は `ALTER TABLE` によるマイグレーション処理も併せて実装すること
- 開発中に DB を初期化したいときは `rm ~/.portfolio.db`

## コーディング規約

- インデント4スペース、コメントと docstring は日本語
- 型ヒントは関数引数に付ける（`portfolio/` の既存コードに合わせる）。戻り値の型は必須ではない
- SQL は必ずプレースホルダ `?` でパラメータ化する。f-string で値を埋め込まない
- DB アクセスは `with get_conn() as conn:` の形で書く。`get_conn()` を直接呼び出して閉じ忘れない
- 新しい外部ライブラリは原則追加しない。CLI は標準ライブラリのみで動く状態を維持する
- 追加するユーザー向け文字列（プロンプト・ラベル・エラーメッセージ）は日本語で書く

## 実装上の注意点

以下は既存コードの挙動です。修正対象として扱う場合は意図的に行ってください。

- `list_stocks()` / `list_assets()` / `list_debts()` が返すのは `sqlite3.Row` であって `dict` ではありません。
  `app.py` はテンプレートに渡す前に `dict()` へ変換しています。同じ扱いが必要です
- `update_prices()` は銘柄（ticker）単位で `UPDATE` します。同じ ticker の行が複数あると全行が更新されます
- `stocks` テーブルの `name` カラムは定義されているだけで、`add_stock()` は値を入れていません
- `display.py` は `print()` で標準出力に書く CLI 専用モジュールです。`app.py` から呼ばないこと
- `app.py` は `app.run(debug=True)` で起動します。ローカル開発専用の設定です
- 為替換算は実装されていません。USD 建ての行も円と同じ数値のまま合算されます

上記のうち「name カラム未使用」「ticker 単位の UPDATE」は、現状の挙動を固定する
テストが `tests/` にあります。仕様として変更する場合は、対応するテストも
併せて更新してください。

## やらないこと

- `~/.portfolio.db` の中身（ユーザーの実データ）を削除・上書きしない
- 資産額・銘柄などの実データをコミットやログに含めない
- 依頼されていないリファクタリング（ファイル分割、フレームワーク変更など）を行わない
