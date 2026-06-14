"use server";

import { revalidatePath } from "next/cache";
import { createClient } from "@/lib/supabase/server";

export async function confirmShares(formData: FormData) {
  const id = formData.get("id") as string;
  const shares = Number(formData.get("shares_acquired"));

  const supabase = createClient();
  await supabase
    .from("esop_contributions")
    .update({ shares_acquired: shares, is_confirmed: true })
    .eq("id", id);

  revalidatePath("/esop");
  revalidatePath("/");
}

export async function addContribution(formData: FormData) {
  const month = formData.get("month") as string;
  const contribution = Number(formData.get("contribution"));
  const incentive = Number(formData.get("incentive"));
  const sharesRaw = formData.get("shares_acquired") as string;
  const shares = sharesRaw ? Number(sharesRaw) : null;

  const supabase = createClient();
  await supabase.from("esop_contributions").upsert(
    {
      month,
      contribution,
      incentive,
      shares_acquired: shares,
      is_confirmed: shares != null,
    },
    { onConflict: "month" }
  );

  revalidatePath("/esop");
  revalidatePath("/");
}
