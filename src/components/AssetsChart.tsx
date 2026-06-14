"use client";

import { useMemo, useState } from "react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
} from "recharts";
import { formatYen } from "@/lib/format";

type Range = "30d" | "1y" | "all";

export interface AssetsChartPoint {
  date: string;
  total_assets: number;
}

export default function AssetsChart({ data }: { data: AssetsChartPoint[] }) {
  const [range, setRange] = useState<Range>("30d");

  const filtered = useMemo(() => {
    if (range === "all") return data;
    const days = range === "30d" ? 30 : 365;
    return data.slice(-days);
  }, [data, range]);

  return (
    <div className="rounded-2xl bg-white p-4 shadow dark:bg-gray-900">
      <div className="mb-2 flex items-center justify-between">
        <h2 className="text-sm font-semibold text-gray-600 dark:text-gray-400">総資産の推移</h2>
        <div className="flex gap-1 text-xs">
          {(["30d", "1y", "all"] as Range[]).map((r) => (
            <button
              key={r}
              onClick={() => setRange(r)}
              className={`rounded-full px-2 py-1 ${
                range === r
                  ? "bg-gray-900 text-white dark:bg-gray-100 dark:text-gray-900"
                  : "bg-gray-100 text-gray-600 dark:bg-gray-800 dark:text-gray-400"
              }`}
            >
              {r === "30d" ? "30日" : r === "1y" ? "1年" : "全期間"}
            </button>
          ))}
        </div>
      </div>
      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={filtered}>
            <XAxis dataKey="date" tick={{ fontSize: 10 }} minTickGap={20} />
            <YAxis
              tick={{ fontSize: 10 }}
              width={60}
              tickFormatter={(v) => `${Math.round(v / 10000)}万`}
            />
            <Tooltip formatter={(v: number) => formatYen(v)} />
            <Line type="monotone" dataKey="total_assets" stroke="#2563eb" dot={false} strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
