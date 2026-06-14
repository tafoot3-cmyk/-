/**
 * stooq.com のCSVエンドポイントから株価の終値を取得し price_history に保存する。
 * 取得に失敗した銘柄は前日値を維持し、エラーとして報告する(終了コード1)。
 *
 * 実行: npm run fetch-price
 */
import { createAdminClient } from "./lib/supabase";

interface PriceTarget {
  assetType: "stock" | "fund";
  code: string; // 例: '1860.jp'
}

async function fetchStooqClose(code: string): Promise<{ date: string; close: number } | null> {
  const url = `https://stooq.com/q/l/?s=${encodeURIComponent(code)}&f=sd2t2ohlcv&h&e=csv`;
  const res = await fetch(url);
  if (!res.ok) return null;

  const csv = await res.text();
  const lines = csv.trim().split("\n");
  if (lines.length < 2) return null;

  const [, dateStr, , , , , closeStr] = lines[1].split(",");
  const close = Number(closeStr);
  if (!dateStr || dateStr === "N/D" || !Number.isFinite(close)) return null;

  return { date: dateStr, close };
}

async function getTargets(): Promise<PriceTarget[]> {
  const supabase = createAdminClient();
  const targets: PriceTarget[] = [];

  const { data: esopPlan } = await supabase.from("settings").select("value").eq("key", "esop_plan").single();
  if (esopPlan?.value?.ticker) {
    targets.push({ assetType: "stock", code: esopPlan.value.ticker });
  }

  const { data: instruments } = await supabase
    .from("nisa_instruments")
    .select("asset_type, code")
    .eq("is_active", true);
  for (const inst of instruments ?? []) {
    if (inst.asset_type === "jp_stock") {
      targets.push({ assetType: "stock", code: inst.code });
    }
    // 投資信託の基準価額取得は別途 fetch-fund-price で扱う
  }

  return targets;
}

async function main() {
  const supabase = createAdminClient();
  const targets = await getTargets();
  const failures: string[] = [];

  for (const target of targets) {
    if (target.assetType !== "stock") continue;

    const result = await fetchStooqClose(target.code);
    if (!result) {
      failures.push(target.code);
      continue;
    }

    const { error } = await supabase.from("price_history").upsert(
      {
        asset_type: target.assetType,
        code: target.code,
        date: result.date,
        price: result.close,
      },
      { onConflict: "asset_type,code,date" }
    );

    if (error) {
      failures.push(`${target.code} (DB保存失敗: ${error.message})`);
      continue;
    }

    console.log(`${target.code}: ${result.date} 終値 ${result.close}`);
  }

  if (failures.length > 0) {
    console.error(`価格取得に失敗しました: ${failures.join(", ")}`);
    process.exitCode = 1;
  }
}

main();
