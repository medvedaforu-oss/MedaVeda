import { supabase } from "../config/supabase";
import { toCamelCase } from "../utils/caseConvert";
import { isNonplayTestBuild } from "../config/paymentProvider";
import {
  ApplyReferralCodeResult,
  OrderQuote,
  ReferralHistoryItem,
  ReferralListItem,
  ReferralSettings,
  WalletSummary,
} from "../types/referral";

export async function getReferralSettings(): Promise<ReferralSettings | null> {
  if (isNonplayTestBuild) return null;
  const { data, error } = await supabase
    .from("referral_settings")
    .select("*")
    .eq("id", true)
    .maybeSingle();
  if (error) throw error;
  return data ? toCamelCase<ReferralSettings>(data) : null;
}

// Goes through get_my_referrals() (security definer) rather than a table
// select: a student can't read other students' profile rows under RLS, so
// a joined name would always come back empty. The RPC returns the referred
// user's first name only - never email/phone.
export async function getMyReferrals(): Promise<ReferralHistoryItem[]> {
  const { data, error } = await supabase.rpc("get_my_referrals");
  if (error) throw error;
  return (data ?? []).map((row: any) => toCamelCase<ReferralHistoryItem>(row));
}

export async function applyReferralCode(code: string, expectedOwnerId?: string): Promise<ApplyReferralCodeResult> {
  // Pin this attribution to the checked session. A subsequent account switch
  // must not cause the SDK to send the code using the new account's token.
  const { data: auth, error: authError } = await supabase.auth.getSession();
  if (authError) throw authError;
  const session = auth.session;
  if (!session || (expectedOwnerId && session.user.id !== expectedOwnerId)) {
    throw new Error("Referral session changed");
  }
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 15_000);
  try {
    const { data, error } = await supabase.rpc("apply_referral_code", { p_code: code })
      .setHeader("Authorization", `Bearer ${session.access_token}`)
      .abortSignal(controller.signal);
    if (error) throw error;
    return data as ApplyReferralCodeResult;
  } finally { clearTimeout(timer); }
}

export async function getMyWallet(): Promise<WalletSummary> {
  const { data, error } = await supabase.rpc("get_my_wallet");
  if (error) throw error;
  const row = Array.isArray(data) ? data[0] : data;
  return toCamelCase<WalletSummary>(row ?? { available: 0, pending: 0, total_earned: 0, next_available_at: null });
}

export async function getMyReferralList(): Promise<ReferralListItem[]> {
  const { data, error } = await supabase.rpc("get_my_referral_list");
  if (error) throw error;
  return (data ?? []).map((row: any) => toCamelCase<ReferralListItem>(row));
}

export async function quoteOrder(productId: string, useWallet: boolean): Promise<OrderQuote> {
  if (isNonplayTestBuild) return (await import("../services/nonplayTestService")).testQuote(productId,useWallet);
  const { data, error } = await supabase.rpc("quote_my_order", {
    p_product_id: productId,
    p_use_wallet: useWallet,
  });
  if (error) throw error;
  return toCamelCase<OrderQuote>(data);
}
