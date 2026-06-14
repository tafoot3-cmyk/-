import { formatYen } from "@/lib/format";

export interface GoalWithProgress {
  id: string;
  name: string;
  target_amount: number;
  current_amount: number;
  achieved_at: string | null;
}

export default function GoalProgress({ goal }: { goal: GoalWithProgress }) {
  const pct = Math.min(100, (goal.current_amount / goal.target_amount) * 100);

  return (
    <div>
      <div className="mb-1 flex items-center justify-between text-sm">
        <span className="font-medium">
          {goal.name}
          {goal.achieved_at && <span className="ml-1 text-positive">達成済み</span>}
        </span>
        <span className="text-gray-500 dark:text-gray-400">
          {formatYen(goal.current_amount)} / {formatYen(goal.target_amount)}
        </span>
      </div>
      <div className="h-2 w-full rounded-full bg-gray-100 dark:bg-gray-800">
        <div
          className={`h-2 rounded-full ${goal.achieved_at ? "bg-positive" : "bg-blue-500"}`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}
