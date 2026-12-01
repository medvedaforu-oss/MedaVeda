import { getAuthEpoch, getCurrentUser } from "./authState";
import { bindPendingReferral, clearPendingReferral, getPendingReferral } from "../utils/pendingReferral";
import {
  applyReferralCode as applyReferralCodeRepo,
  getMyReferrals,
  getMyReferralList,
  getMyWallet,
  getReferralSettings,
  quoteOrder,
} from "../repositories/referralsRepository";

import type { ApplyReferralCodeResult } from "../types/referral";
import { logDebug } from "../utils/logger";

export type {
  ReferralSettings,
  ReferralHistoryItem,
  ApplyReferralCodeResult,
  ReferralListItem,
  ReferralListStatus,
  WalletSummary,
  OrderQuote,
} from "../types/referral";

export {
  getReferralSettings as fetchReferralSettings,
  getMyReferrals as fetchMyReferrals,
  getMyReferralList as fetchMyReferralList,
  getMyWallet as fetchMyWallet,
  quoteOrder as fetchOrderQuote,
};

// "₹49" / "₹49.50" - whole rupees without decimals.
export function formatRupees(value: number | null | undefined): string {
  const n = Number(value ?? 0);
  return `₹${Number.isInteger(n) ? n : n.toFixed(2)}`;
}

// "notes" / "notes and videos" - which purchases referral balance may pay for,
// straight from referral_settings.wallet_product_types (never hardcoded).
const WALLET_PRODUCT_LABEL: Record<string, string> = {
  notes: "notes",
  notes_bundle: "notes",
  video: "videos",
  other: "other items",
};

export function walletProductsText(types: string[] | null | undefined): string {
  const labels = Array.from(new Set((types ?? []).map((t) => WALLET_PRODUCT_LABEL[t] ?? t)));
  if (labels.length === 0) return "no products";
  return labels.length === 1 ? labels[0] : `${labels.slice(0, -1).join(", ")} and ${labels[labels.length - 1]}`;
}

// Referral codes are uppercase A-Z/2-9 (see generate_unique_referral_code
// in the migration). Used to validate the optional Register field before
// a code is ever sent to the server.
export const REFERRAL_CODE_PATTERN = /^[A-Z2-9]{6,10}$/;

export function normalizeReferralCode(raw: string): string {
  return raw.trim().toUpperCase();
}

export function isValidReferralCodeFormat(raw: string): boolean {
  return REFERRAL_CODE_PATTERN.test(normalizeReferralCode(raw));
}

export async function applyReferralCode(raw: string) {
  return applyReferralCodeRepo(normalizeReferralCode(raw));
}

// Applies a code saved at sign-up once a session exists. Only the account
// that registered with it can claim it. A network/server failure leaves it
// in place to retry next launch; any definitive answer (applied, or rejected
// for a reason retrying can't fix) clears it. Never throws - registration and
// login must not depend on this.
const TERMINAL_ATTRIBUTION_STATUSES = new Set([
  "success", "invalid_code", "self_referral", "referrer_blocked", "already_referred",
  "too_late", "already_purchased", "referrer_limit_reached",
]);
const pendingApplications = new Map<string, Promise<ApplyReferralCodeResult | null>>();

export async function applyPendingReferralCode(): Promise<ApplyReferralCodeResult | null> {
  const user = getCurrentUser();
  const epoch = getAuthEpoch();
  if (!user?.id) return null;
  const pending = await getPendingReferral();
  if (!pending || getCurrentUser()?.id !== user.id || getAuthEpoch() !== epoch) return null;
  if (pending.ownerId ? pending.ownerId !== user.id : pending.email !== user.email?.trim().toLowerCase()) return null;
  const key = JSON.stringify([user.id, epoch, pending.generation, pending.code, pending.email]);
  const existing = pendingApplications.get(key);
  if (existing) return existing;
  const application = applySavedReferral(pending, user.id, epoch);
  pendingApplications.set(key, application);
  try { return await application; }
  finally { if (pendingApplications.get(key) === application) pendingApplications.delete(key); }
}

async function applySavedReferral(pending: import("../utils/pendingReferral").PendingReferral, ownerId: string, epoch: number): Promise<ApplyReferralCodeResult | null> {
  try {
    const ownsSession = () => getCurrentUser()?.id === ownerId && getAuthEpoch() === epoch;
    const bound = await bindPendingReferral(pending, ownerId);
    if (!bound || !ownsSession()) return null;

    const result = await applyReferralCodeRepo(bound.code, ownerId);
    if (!ownsSession()) return null;
    // Unknown or malformed responses are not permission to discard the code.
    // Disabled, rate limited, unverified phone and generic errors can recover.
    if (result && typeof result.message === "string" && TERMINAL_ATTRIBUTION_STATUSES.has(result.status)) {
      await clearPendingReferral(bound);
    }
    return result ?? null;
  } catch (error) {
    logDebug("applyPendingReferralCode failed, will retry later:", error);
    return null;
  }
}
