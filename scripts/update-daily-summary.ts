/**
 * 当日の総資産サマリ(daily_summary)を再計算する。
 * 口座残高は各口座の直近の月次スナップショットを使用し、
 * 持ち株会の評価額は最新の株価 × 保有株数で算出する。
 *
 * 実行: tsx scripts/update-daily-summary.ts
 */
import { createAdminClient } from "./lib/supabase";
import { calcEsopSummary, type EsopContributionRow } from "../src/lib/esop";

function todayJst(): string {
  const now = new Date();
  const jst = new Date(now.getTime() + 9 * 60 * 60 * 1000);
  return jst.toISOString().slice(0, 10);
}

async function main() {
  const supabase = createAdminClient();
  const today = todayJst();

  // 口座別の最新残高(persisted accountごとに最新スナップショット)
  const { data: accounts } = await supabase.from("accounts").select("id, type").eq("is_active", true);
  const accountIds = (accounts ?? []).filter((a) => a.type !== "esop").map((a) => a.id);

  let accountsTotal = 0;
  if (accountIds.length > 0) {
    const { data: snapshots } = await supabase
      .from("balance_snapshots")
      .select("account_id, balance, snapshot_date")
      .in("account_id", accountIds)
      .order("snapshot_date", { ascending: false });

    const seen = new Set<string>();
    for (const snap of snapshots ?? []) {
      if (seen.has(snap.account_id)) continue;
      seen.add(snap.account_id);
      accountsTotal += snap.balance;
    }
  }

  // 持ち株会の評価額・損益
  const { data: esopRows } = await supabase.from("esop_contributions").select("*").order("month");
  const { data: prices } = await supabase
    .from("price_history")
    .select("price")
    .eq("asset_type", "stock")
    .order("date", { ascending: false })
    .limit(1);

  const currentPrice = prices?.[0]?.price ?? 0;
  const esopSummary = calcEsopSummary((esopRows ?? []) as EsopContributionRow[], currentPrice);

  // NISA評価額(Phase 1.5以降)
  const nisaValue = 0;
  const nisaUnrealizedGain = 0;

  const totalAssets = accountsTotal + Math.round(esopSummary.evaluationValue) + nisaValue;

  const { error } = await supabase.from("daily_summary").upsert(
    {
      date: today,
      total_assets: totalAssets,
      esop_value: Math.round(esopSummary.evaluationValue),
      esop_unrealized_gain: Math.round(esopSummary.unrealizedGainVsContribution),
      nisa_value: nisaValue,
      nisa_unrealized_gain: nisaUnrealizedGain,
    },
    { onConflict: "date" }
  );

  if (error) {
    console.error(`daily_summary の更新に失敗しました: ${error.message}`);
    process.exitCode = 1;
    return;
  }

  console.log(`${today} の総資産: ${totalAssets.toLocaleString()} 円`);
}

main();
