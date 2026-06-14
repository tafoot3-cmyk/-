import Link from "next/link";
import { formatPercent, formatSignedYen, formatYen } from "@/lib/format";
import type { EsopSummary } from "@/lib/esop";

export default function EsopCard({ summary, currentPrice }: { summary: EsopSummary; currentPrice: number }) {
  return (
    <Link
      href="/esop"
      className="block rounded-2xl bg-white p-4 shadow dark:bg-gray-900"
    >
      <h2 className="mb-2 text-sm font-semibold text-gray-600 dark:text-gray-400">
        持ち株会(戸田建設)
        {summary.hasUnconfirmed && (
          <span className="ml-2 rounded-full bg-amber-100 px-2 py-0.5 text-xs text-amber-700 dark:bg-amber-900 dark:text-amber-300">
            概算
          </span>
        )}
      </h2>
      <p className="text-2xl font-bold">{formatYen(summary.evaluationValue)}</p>
      <dl className="mt-2 grid grid-cols-2 gap-2 text-sm">
        <div>
          <dt className="text-gray-500 dark:text-gray-400">株数</dt>
          <dd>{summary.totalShares.toFixed(2)} 株</dd>
        </div>
        <div>
          <dt className="text-gray-500 dark:text-gray-400">現在値</dt>
          <dd>{formatYen(currentPrice)}</dd>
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
    </Link>
  );
}
