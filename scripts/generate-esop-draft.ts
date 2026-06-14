/**
 * 毎月の給与日(salary_day)に、持ち株会の拠出ドラフトを自動生成する。
 * 既に同月のレコードがある場合は何もしない。
 *
 * 実行: tsx scripts/generate-esop-draft.ts
 */
import { createAdminClient } from "./lib/supabase";
import { calcContribution, type EsopPlan } from "../src/lib/esop";

async function main() {
  const supabase = createAdminClient();

  const { data: settings } = await supabase.from("settings").select("value").eq("key", "esop_plan").single();
  const plan = settings?.value as EsopPlan | undefined;
  if (!plan) {
    console.error("settings.esop_plan が見つかりません");
    process.exitCode = 1;
    return;
  }

  const now = new Date();
  const jstNow = new Date(now.getTime() + 9 * 60 * 60 * 1000);
  const today = jstNow.getUTCDate();

  if (today !== plan.salary_day) {
    console.log(`今日(${today}日)は給与日(${plan.salary_day}日)ではないため何もしません`);
    return;
  }

  const month = `${jstNow.getUTCFullYear()}-${String(jstNow.getUTCMonth() + 1).padStart(2, "0")}-01`;
  if (month < plan.start_month) {
    console.log(`開始月(${plan.start_month})より前のため何もしません`);
    return;
  }

  const { data: existing } = await supabase.from("esop_contributions").select("id").eq("month", month).maybeSingle();
  if (existing) {
    console.log(`${month} の拠出レコードは既に存在します`);
    return;
  }

  const { contribution, incentive } = calcContribution(plan, jstNow.getUTCMonth() + 1);

  const { error } = await supabase.from("esop_contributions").insert({
    month,
    contribution,
    incentive,
    shares_acquired: null,
    is_confirmed: false,
  });

  if (error) {
    console.error(`拠出ドラフトの作成に失敗しました: ${error.message}`);
    process.exitCode = 1;
    return;
  }

  console.log(`${month} の拠出ドラフトを作成しました (自己拠出 ${contribution} / 奨励金 ${incentive})`);
}

main();
