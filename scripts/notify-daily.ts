/**
 * 当日の総資産サマリをntfy.sh経由で通知する。
 * 株価取得に失敗した日(price_historyに当日分が無い日)はその旨を通知する。
 *
 * 実行: tsx scripts/notify-daily.ts
 */
import { createAdminClient } from "./lib/supabase";
import type { EsopPlan } from "../src/lib/esop";

function todayJst(): string {
  const now = new Date();
  const jst = new Date(now.getTime() + 9 * 60 * 60 * 1000);
  return jst.toISOString().slice(0, 10);
}

function formatYen(amount: number): string {
  return `¥${Math.round(amount).toLocaleString("ja-JP")}`;
}

function formatSignedYen(amount: number): string {
  const sign = amount > 0 ? "+" : "";
  return `${sign}${formatYen(amount)}`;
}

function formatSignedPercent(value: number): string {
  const sign = value > 0 ? "+" : "";
  return `${sign}${value.toFixed(1)}%`;
}

async function sendNtfy(title: string, body: string) {
  const topic = process.env.NTFY_TOPIC;
  if (!topic) throw new Error("NTFY_TOPIC が設定されていません");

  const baseUrl = process.env.NTFY_URL ?? "https://ntfy.sh";
  const dashboardUrl = process.env.DASHBOARD_URL ?? "";

  const headers: Record<string, string> = {
    Title: encodeURIComponent(title),
  };
  if (dashboardUrl) {
    headers.Click = dashboardUrl;
  }

  const res = await fetch(`${baseUrl}/${topic}`, {
    method: "POST",
    headers,
    body,
  });

  if (!res.ok) {
    throw new Error(`ntfy送信に失敗しました: ${res.status} ${await res.text()}`);
  }
}

async function main() {
  const supabase = createAdminClient();
  const today = todayJst();

  const { data: summaries } = await supabase
    .from("daily_summary")
    .select("*")
    .order("date", { ascending: false })
    .limit(2);

  const [latest, previous] = summaries ?? [];

  if (!latest) {
    await sendNtfy("資産ダッシュボード", "本日の資産サマリがまだ計算されていません");
    return;
  }

  const diff = previous ? latest.total_assets - previous.total_assets : 0;
  const esopDiffPct =
    previous && previous.esop_value > 0
      ? ((latest.esop_value - previous.esop_value) / previous.esop_value) * 100
      : 0;

  let body = `今日の資産 ${formatYen(latest.total_assets)}(前日比 ${formatSignedYen(diff)})`;
  body += ` 持ち株会 ${formatSignedPercent(esopDiffPct)}`;

  // 株価取得に失敗していないか確認
  const { data: esopPlanSetting } = await supabase.from("settings").select("value").eq("key", "esop_plan").single();
  const plan = esopPlanSetting?.value as EsopPlan | undefined;

  if (plan?.ticker) {
    const { data: todayPrice } = await supabase
      .from("price_history")
      .select("date")
      .eq("asset_type", "stock")
      .eq("code", plan.ticker)
      .eq("date", today)
      .maybeSingle();

    if (!todayPrice) {
      body += `\n⚠️ ${plan.ticker} の株価取得に失敗しました。前日の値を使用しています。`;
    }
  }

  await sendNtfy("資産ダッシュボード", body);
  console.log("通知を送信しました");
  console.log(body);
}

main().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
