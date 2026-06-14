export interface EsopPlan {
  company_name: string;
  ticker: string;
  monthly_contribution: number;
  bonus_contribution: number;
  bonus_months: number[];
  incentive_rate: number;
  salary_day: number;
  start_month: string; // YYYY-MM-01
}

export interface EsopContributionRow {
  month: string; // YYYY-MM-DD
  contribution: number;
  incentive: number;
  shares_acquired: number | null;
  is_confirmed: boolean;
}

/** 指定月の自己拠出額・奨励金を計算する */
export function calcContribution(plan: EsopPlan, month: number): { contribution: number; incentive: number } {
  const contribution = plan.bonus_months.includes(month)
    ? plan.bonus_contribution
    : plan.monthly_contribution;
  const incentive = Math.round(contribution * plan.incentive_rate);
  return { contribution, incentive };
}

export interface EsopSummary {
  totalShares: number;
  evaluationValue: number;
  contributionTotal: number;
  acquisitionTotal: number;
  unrealizedGainVsContribution: number;
  unrealizedGainVsAcquisition: number;
  unrealizedGainVsContributionPct: number;
  unrealizedGainVsAcquisitionPct: number;
  hasUnconfirmed: boolean;
}

/**
 * 拠出履歴と現在の株価から評価額・含み損益を計算する。
 * 未確定(株数未入力)の行は 取得額(自己拠出+奨励金) / 終値 で概算株数を算出する。
 */
export function calcEsopSummary(rows: EsopContributionRow[], currentPrice: number): EsopSummary {
  let totalShares = 0;
  let contributionTotal = 0;
  let acquisitionTotal = 0;
  let hasUnconfirmed = false;

  for (const row of rows) {
    contributionTotal += row.contribution;
    acquisitionTotal += row.contribution + row.incentive;

    if (row.is_confirmed && row.shares_acquired != null) {
      totalShares += row.shares_acquired;
    } else {
      hasUnconfirmed = true;
      if (currentPrice > 0) {
        totalShares += (row.contribution + row.incentive) / currentPrice;
      }
    }
  }

  const evaluationValue = totalShares * currentPrice;
  const unrealizedGainVsContribution = evaluationValue - contributionTotal;
  const unrealizedGainVsAcquisition = evaluationValue - acquisitionTotal;

  return {
    totalShares,
    evaluationValue,
    contributionTotal,
    acquisitionTotal,
    unrealizedGainVsContribution,
    unrealizedGainVsAcquisition,
    unrealizedGainVsContributionPct:
      contributionTotal > 0 ? (unrealizedGainVsContribution / contributionTotal) * 100 : 0,
    unrealizedGainVsAcquisitionPct:
      acquisitionTotal > 0 ? (unrealizedGainVsAcquisition / acquisitionTotal) * 100 : 0,
    hasUnconfirmed,
  };
}
