-- 資産ダッシュボード 初期スキーマ
-- Phase 1で使用するテーブルを中心に、将来フェーズ分も併せて定義する

create extension if not exists "pgcrypto";

-- 口座マスタ
create table accounts (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  type text not null check (type in ('bank', 'securities', 'card', 'point', 'esop', 'other')),
  display_order int not null default 0,
  is_active boolean not null default true
);

-- 月次残高スナップショット
create table balance_snapshots (
  id uuid primary key default gen_random_uuid(),
  account_id uuid not null references accounts(id) on delete cascade,
  snapshot_date date not null,
  balance bigint not null,
  unique (account_id, snapshot_date)
);

-- 取引(CSV取り込み後、ノイズ除外済みのもののみ)
create table transactions (
  id uuid primary key default gen_random_uuid(),
  date date not null,
  amount bigint not null,
  description text not null,
  category text,
  sub_category text,
  account_name text,
  is_transfer boolean not null default false,
  source_hash text not null unique
);

-- 持ち株会 拠出履歴
create table esop_contributions (
  id uuid primary key default gen_random_uuid(),
  month date not null,
  contribution bigint not null,
  incentive bigint not null,
  shares_acquired numeric,
  is_confirmed boolean not null default false,
  unique (month)
);

-- 価格履歴(株式・投資信託 共通)
create table price_history (
  id uuid primary key default gen_random_uuid(),
  asset_type text not null check (asset_type in ('stock', 'fund')),
  code text not null,
  date date not null,
  price numeric not null,
  unique (asset_type, code, date)
);

-- NISA銘柄マスタ
create table nisa_instruments (
  id uuid primary key default gen_random_uuid(),
  asset_type text not null check (asset_type in ('fund', 'jp_stock', 'us_stock')),
  code text not null,
  name text not null,
  nisa_category text not null check (nisa_category in ('tsumitate', 'growth', 'taxable')),
  tsumitate_amount bigint,
  tsumitate_day int,
  is_active boolean not null default true
);

-- NISA取引履歴
create table nisa_transactions (
  id uuid primary key default gen_random_uuid(),
  instrument_id uuid not null references nisa_instruments(id) on delete cascade,
  trade_date date not null,
  trade_type text not null check (trade_type in ('buy', 'sell')),
  amount bigint not null,
  units numeric,
  is_confirmed boolean not null default false,
  is_spot boolean not null default false
);

-- 日次資産サマリ(通知とグラフの元データ)
create table daily_summary (
  date date primary key,
  total_assets bigint not null,
  esop_value bigint not null default 0,
  esop_unrealized_gain bigint not null default 0,
  nisa_value bigint not null default 0,
  nisa_unrealized_gain bigint not null default 0
);

-- サブスクリプション
create table subscriptions (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  amount bigint not null,
  billing_cycle text not null check (billing_cycle in ('monthly', 'yearly')),
  billing_day int,
  next_billing_date date,
  payment_method text,
  category text,
  status text not null default 'active' check (status in ('active', 'review', 'cancelled')),
  match_keyword text,
  notes text
);

-- 目標
create table goals (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  target_amount bigint not null,
  scope text not null check (scope in ('total', 'esop', 'nisa', 'custom')),
  target_date date,
  achieved_at date,
  display_order int not null default 0
);

-- 設定
create table settings (
  key text primary key,
  value jsonb not null
);

create index on balance_snapshots (account_id, snapshot_date);
create index on transactions (date);
create index on price_history (asset_type, code, date);
create index on nisa_transactions (instrument_id, trade_date);

-- RLS: 認証済みの本人ユーザーのみアクセス可
alter table accounts enable row level security;
alter table balance_snapshots enable row level security;
alter table transactions enable row level security;
alter table esop_contributions enable row level security;
alter table price_history enable row level security;
alter table nisa_instruments enable row level security;
alter table nisa_transactions enable row level security;
alter table daily_summary enable row level security;
alter table subscriptions enable row level security;
alter table goals enable row level security;
alter table settings enable row level security;

create policy "authenticated full access" on accounts for all using (auth.role() = 'authenticated') with check (auth.role() = 'authenticated');
create policy "authenticated full access" on balance_snapshots for all using (auth.role() = 'authenticated') with check (auth.role() = 'authenticated');
create policy "authenticated full access" on transactions for all using (auth.role() = 'authenticated') with check (auth.role() = 'authenticated');
create policy "authenticated full access" on esop_contributions for all using (auth.role() = 'authenticated') with check (auth.role() = 'authenticated');
create policy "authenticated full access" on price_history for all using (auth.role() = 'authenticated') with check (auth.role() = 'authenticated');
create policy "authenticated full access" on nisa_instruments for all using (auth.role() = 'authenticated') with check (auth.role() = 'authenticated');
create policy "authenticated full access" on nisa_transactions for all using (auth.role() = 'authenticated') with check (auth.role() = 'authenticated');
create policy "authenticated full access" on daily_summary for all using (auth.role() = 'authenticated') with check (auth.role() = 'authenticated');
create policy "authenticated full access" on subscriptions for all using (auth.role() = 'authenticated') with check (auth.role() = 'authenticated');
create policy "authenticated full access" on goals for all using (auth.role() = 'authenticated') with check (auth.role() = 'authenticated');
create policy "authenticated full access" on settings for all using (auth.role() = 'authenticated') with check (auth.role() = 'authenticated');
