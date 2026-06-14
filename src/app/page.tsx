import { createClient } from "@/lib/supabase/server";
import NavBar from "@/components/NavBar";
import AssetsChart from "@/components/AssetsChart";
import EsopCard from "@/components/EsopCard";
import GoalProgress from "@/components/GoalProgress";
import { calcEsopSummary } from "@/lib/esop";
import { formatPercent, formatSignedYen, formatYen } from "@/lib/format";

const ACCOUNT_TYPE_LABELS: Record<string, string> = {
  bank: "銀行",
  securities: "証券",
  card: "カード",
  point: "ポイント",
  esop: "持ち株会",
  other: "その他",
};

export default async function DashboardPage() {
  const supabase = createClient();

  const [{ data: dailySummaries }, { data: accounts }, { data: esopRows }, { data: prices }, { data: goals }] =
    await Promise.all([
      supabase.from("daily_summary").select("*").order("date", { ascending: true }),
      supabase.from("accounts").select("*").eq("is_active", true).order("display_order"),
      supabase.from("esop_contributions").select("*").order("month"),
      supabase.from("price_history").select("*").eq("asset_type", "stock").order("date", { ascending: false }).limit(1),
      supabase.from("goals").select("*").order("display_order"),
    ]);

  const summaries = dailySummaries ?? [];
  const latest = summaries[summaries.length - 1];
  const previous = summaries[summaries.length - 2];

  const totalAssets = latest?.total_assets ?? 0;
  const diff = latest && previous ? latest.total_assets - previous.total_assets : 0;

  const currentPrice = prices?.[0]?.price ?? 0;
  const esopSummary = calcEsopSummary(esopRows ?? [], currentPrice);

  // 口座別の最新残高を取得
  const accountIds = (accounts ?? []).map((a) => a.id);
  const { data: latestBalances } = accountIds.length
    ? await supabase
        .from("balance_snapshots")
        .select("*")
        .in("account_id", accountIds)
        .order("snapshot_date", { ascending: false })
    : { data: [] as { account_id: string; balance: number; snapshot_date: string }[] };

  const balanceByAccount = new Map<string, { balance: number; snapshot_date: string }>();
  for (const row of latestBalances ?? []) {
    if (!balanceByAccount.has(row.account_id)) {
      balanceByAccount.set(row.account_id, { balance: row.balance, snapshot_date: row.snapshot_date });
    }
  }

  const accountsByType = new Map<string, { name: string; balance: number }[]>();
  for (const account of accounts ?? []) {
    if (account.type === "esop") continue; // 持ち株会は専用カードで表示
    const list = accountsByType.get(account.type) ?? [];
    list.push({ name: account.name, balance: balanceByAccount.get(account.id)?.balance ?? 0 });
    accountsByType.set(account.type, list);
  }

  const goalsWithProgress = (goals ?? []).map((goal) => {
    let current = 0;
    if (goal.scope === "total") current = totalAssets;
    else if (goal.scope === "esop") current = esopSummary.evaluationValue;
    return {
      id: goal.id,
      name: goal.name,
      target_amount: goal.target_amount,
      current_amount: current,
      achieved_at: goal.achieved_at,
    };
  });

  return (
    <div className="min-h-screen pb-12">
      <NavBar />
      <main className="mx-auto max-w-2xl space-y-4 p-4">
        <section className="rounded-2xl bg-white p-6 shadow dark:bg-gray-900">
          <p className="text-sm text-gray-500 dark:text-gray-400">今日の総資産</p>
          <p className="text-4xl font-bold">{formatYen(totalAssets)}</p>
          <p className={`mt-1 text-lg font-medium ${diff >= 0 ? "text-positive" : "text-negative"}`}>
            前日比 {formatSignedYen(diff)}
            {previous && previous.total_assets !== 0
              ? ` (${formatPercent((diff / previous.total_assets) * 100)})`
              : ""}
          </p>
        </section>

        {summaries.length > 0 && (
          <AssetsChart
            data={summaries.map((s) => ({ date: s.date, total_assets: s.total_assets }))}
          />
        )}

        {goalsWithProgress.length > 0 && (
          <section className="space-y-3 rounded-2xl bg-white p-4 shadow dark:bg-gray-900">
            <h2 className="text-sm font-semibold text-gray-600 dark:text-gray-400">目標</h2>
            {goalsWithProgress.map((goal) => (
              <GoalProgress key={goal.id} goal={goal} />
            ))}
          </section>
        )}

        <EsopCard summary={esopSummary} currentPrice={currentPrice} />

        {[...accountsByType.entries()].map(([type, list]) => (
          <section key={type} className="rounded-2xl bg-white p-4 shadow dark:bg-gray-900">
            <h2 className="mb-2 text-sm font-semibold text-gray-600 dark:text-gray-400">
              {ACCOUNT_TYPE_LABELS[type] ?? type}
            </h2>
            <ul className="space-y-1 text-sm">
              {list.map((account) => (
                <li key={account.name} className="flex justify-between">
                  <span>{account.name}</span>
                  <span>{formatYen(account.balance)}</span>
                </li>
              ))}
            </ul>
          </section>
        ))}
      </main>
    </div>
  );
}
