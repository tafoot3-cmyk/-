import NavBar from "@/components/NavBar";
import { createClient } from "@/lib/supabase/server";
import { calcEsopSummary, calcContribution, type EsopPlan } from "@/lib/esop";
import { formatPercent, formatSignedYen, formatYen } from "@/lib/format";
import { confirmShares, addContribution } from "./actions";

export default async function EsopPage() {
  const supabase = createClient();

  const [{ data: rows }, { data: prices }, { data: settings }] = await Promise.all([
    supabase.from("esop_contributions").select("*").order("month", { ascending: false }),
    supabase.from("price_history").select("*").eq("asset_type", "stock").order("date", { ascending: false }).limit(1),
    supabase.from("settings").select("*").eq("key", "esop_plan").single(),
  ]);

  const currentPrice = prices?.[0]?.price ?? 0;
  const summary = calcEsopSummary(rows ?? [], currentPrice);
  const plan = settings?.value as EsopPlan | undefined;

  return (
    <div className="min-h-screen pb-12">
      <NavBar />
      <main className="mx-auto max-w-2xl space-y-4 p-4">
        <section className="rounded-2xl bg-white p-6 shadow dark:bg-gray-900">
          <h1 className="mb-3 text-lg font-bold">持ち株会({plan?.company_name ?? ""})</h1>
          <dl className="grid grid-cols-2 gap-3 text-sm">
            <div>
              <dt className="text-gray-500 dark:text-gray-400">評価額</dt>
              <dd className="text-xl font-bold">{formatYen(summary.evaluationValue)}</dd>
            </div>
            <div>
              <dt className="text-gray-500 dark:text-gray-400">株数</dt>
              <dd className="text-xl font-bold">{summary.totalShares.toFixed(2)} 株</dd>
            </div>
            <div>
              <dt className="text-gray-500 dark:text-gray-400">自己拠出累計</dt>
              <dd>{formatYen(summary.contributionTotal)}</dd>
            </div>
            <div>
              <dt className="text-gray-500 dark:text-gray-400">取得額累計(奨励金込み)</dt>
              <dd>{formatYen(summary.acquisitionTotal)}</dd>
            </div>
            <div>
              <dt className="text-gray-500 dark:text-gray-400">含み損益(自己拠出比)</dt>
              <dd className={summary.unrealizedGainVsContribution >= 0 ? "text-positive" : "text-negative"}>
                {formatSignedYen(summary.unrealizedGainVsContribution)} (
                {formatPercent(summary.unrealizedGainVsContributionPct)})
              </dd>
            </div>
            <div>
              <dt className="text-gray-500 dark:text-gray-400">含み損益(取得額比)</dt>
              <dd className={summary.unrealizedGainVsAcquisition >= 0 ? "text-positive" : "text-negative"}>
                {formatSignedYen(summary.unrealizedGainVsAcquisition)} (
                {formatPercent(summary.unrealizedGainVsAcquisitionPct)})
              </dd>
            </div>
          </dl>
        </section>

        <section className="rounded-2xl bg-white p-4 shadow dark:bg-gray-900">
          <h2 className="mb-2 text-sm font-semibold text-gray-600 dark:text-gray-400">拠出履歴</h2>
          <table className="w-full text-sm">
            <thead className="text-left text-gray-500 dark:text-gray-400">
              <tr>
                <th className="py-1">月</th>
                <th className="py-1">自己拠出</th>
                <th className="py-1">奨励金</th>
                <th className="py-1">株数</th>
                <th className="py-1"></th>
              </tr>
            </thead>
            <tbody>
              {(rows ?? []).map((row) => {
                const estimatedShares =
                  currentPrice > 0 ? (row.contribution + row.incentive) / currentPrice : 0;
                return (
                  <tr key={row.month} className="border-t border-gray-100 dark:border-gray-800">
                    <td className="py-1">{row.month}</td>
                    <td className="py-1">{formatYen(row.contribution)}</td>
                    <td className="py-1">{formatYen(row.incentive)}</td>
                    <td className="py-1">
                      {row.is_confirmed && row.shares_acquired != null ? (
                        Number(row.shares_acquired).toFixed(4)
                      ) : (
                        <span className="text-gray-400">
                          {estimatedShares.toFixed(4)} (概算)
                        </span>
                      )}
                    </td>
                    <td className="py-1">
                      {!row.is_confirmed && (
                        <form action={confirmShares} className="flex items-center gap-1">
                          <input type="hidden" name="id" value={row.id} />
                          <input
                            type="number"
                            step="0.0001"
                            name="shares_acquired"
                            placeholder="株数"
                            required
                            className="w-24 rounded border border-gray-300 bg-transparent px-1 py-0.5 text-xs dark:border-gray-700"
                          />
                          <button type="submit" className="rounded bg-gray-900 px-2 py-0.5 text-xs text-white dark:bg-gray-100 dark:text-gray-900">
                            確定
                          </button>
                        </form>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </section>

        <section className="rounded-2xl bg-white p-4 shadow dark:bg-gray-900">
          <h2 className="mb-2 text-sm font-semibold text-gray-600 dark:text-gray-400">拠出履歴を手動で追加・修正</h2>
          <form action={addContribution} className="grid grid-cols-2 gap-2 text-sm">
            <label className="col-span-2 flex flex-col gap-1">
              月(月初日)
              <input type="date" name="month" required className="rounded border border-gray-300 bg-transparent px-2 py-1 dark:border-gray-700" />
            </label>
            <label className="flex flex-col gap-1">
              自己拠出額
              <input type="number" name="contribution" required className="rounded border border-gray-300 bg-transparent px-2 py-1 dark:border-gray-700" />
            </label>
            <label className="flex flex-col gap-1">
              奨励金
              <input type="number" name="incentive" required className="rounded border border-gray-300 bg-transparent px-2 py-1 dark:border-gray-700" />
            </label>
            <label className="col-span-2 flex flex-col gap-1">
              取得株数(任意・未入力なら概算表示)
              <input type="number" step="0.0001" name="shares_acquired" className="rounded border border-gray-300 bg-transparent px-2 py-1 dark:border-gray-700" />
            </label>
            <button type="submit" className="col-span-2 rounded bg-gray-900 px-3 py-2 text-white dark:bg-gray-100 dark:text-gray-900">
              保存
            </button>
          </form>
        </section>
      </main>
    </div>
  );
}
