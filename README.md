# 資産ダッシュボード

「毎日見たくなる資産管理」のための個人用ダッシュボード(Phase 1: コア)。

## 構成

- Next.js (App Router) + TypeScript + Tailwind CSS
- Supabase (PostgreSQL + Auth)
- Vercel (ホスティング)
- GitHub Actions (株価取得・日次サマリ更新・ntfy通知)
- PWA対応 (next-pwa)

## セットアップ

### 1. Supabase

1. Supabaseプロジェクトを作成
2. SQL Editorで以下を順に実行
   - `supabase/migrations/0001_init.sql` (テーブル作成・RLS設定)
   - `supabase/seed.sql` (持ち株会の拠出プランなどの初期データ)
3. Authentication > Users で自分用のユーザーを1名作成(サインアップは無効化されているため管理画面から作成する)
4. `accounts` テーブルに自分の口座を登録(銀行・証券・カードなど。`type` は `bank` / `securities` / `card` / `point` / `other`)

### 2. 環境変数

`.env.example` を参考に以下を設定する。

**Vercel:**

- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`
- `ANTHROPIC_API_KEY` (Phase 3で使用。サーバーサイド専用)

**GitHub Actions (Repository Secrets):**

- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `NTFY_TOPIC` (推測されにくいランダム文字列)

**GitHub Actions (Repository Variables):**

- `DASHBOARD_URL` (通知タップ時に開くURL)

### 3. ローカル開発

```bash
npm install
cp .env.example .env.local  # NEXT_PUBLIC_* を設定
npm run dev
```

### 4. 株価取得・サマリ更新スクリプト(単体実行可能)

```bash
SUPABASE_URL=... SUPABASE_SERVICE_ROLE_KEY=... npm run fetch-price
SUPABASE_URL=... SUPABASE_SERVICE_ROLE_KEY=... npm run generate-esop-draft
SUPABASE_URL=... SUPABASE_SERVICE_ROLE_KEY=... npm run update-daily-summary
SUPABASE_URL=... SUPABASE_SERVICE_ROLE_KEY=... NTFY_TOPIC=... npm run notify-daily
```

GitHub Actionsからはこれらのnpmスクリプトを呼び出すだけ。

- `.github/workflows/daily-update.yml`: 平日 7:30 JST に株価取得・拠出ドラフト生成・サマリ再計算
- `.github/workflows/daily-notify.yml`: 平日 8:00 JST にntfy通知

### 5. デプロイ

Vercelにこのリポジトリを接続し、上記の環境変数を設定してデプロイする。

## Phase 1 の動作確認チェックリスト

- [ ] `/login` でログインできる
- [ ] `/` で総資産・前日比・推移グラフ・持ち株会カードが表示される
- [ ] `/esop` で拠出履歴の確認・株数確定・手動追加ができる
- [ ] GitHub Actionsの手動実行(`workflow_dispatch`)で株価取得・サマリ更新・通知が成功する
- [ ] ntfy.shの通知がPC/スマホに届く
- [ ] スマホでホーム画面に追加し、PWAとして起動できる

## 今後のフェーズ

- Phase 1.5: NISAポートフォリオ (`/nisa`)
- Phase 2: CSV取り込み (`/import`)、サブスク管理 (`/subscriptions`)、残高スナップショット (`/balances`)
- Phase 3: 月次レビュー (`/review/[yyyy-mm]`)、AIレビューアシスタント、目標・マイルストーン、将来シミュレーター (`/simulator`)
