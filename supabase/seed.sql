-- Phase 1 初期データ

-- 持ち株会の拠出プラン
insert into settings (key, value) values (
  'esop_plan',
  jsonb_build_object(
    'company_name', '戸田建設',
    'ticker', '1860.jp',
    'monthly_contribution', 12000,
    'bonus_contribution', 36000,
    'bonus_months', jsonb_build_array(7, 12),
    'incentive_rate', 0.10,
    'salary_day', 20,
    'start_month', '2026-06-01'
  )
);

-- 通知設定
insert into settings (key, value) values (
  'notification',
  jsonb_build_object(
    'morning_time', '08:00',
    'timezone', 'Asia/Tokyo'
  )
);

-- 持ち株会の口座マスタ登録
insert into accounts (name, type, display_order, is_active) values
  ('持ち株会(戸田建設)', 'esop', 100, true);
