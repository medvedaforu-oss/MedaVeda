export type BillingState = "ready" | "pending" | "running" | "failed" | "stale" |
  "catalog_inactive" | "tier_inactive" | "not_billable_notes" | "missing_paid_pdf" | "free" | "unsupported_price";

export interface BillingStatus {
  productRevision: number;
  status: BillingState;
  message: string | null;
  lastSyncedAt: string | null;
  mapping?: { sku: string; purchaseOptionId: string };
}

export type BillingStatuses = Record<string, BillingStatus>;
