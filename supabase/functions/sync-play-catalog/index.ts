import { jsonResponse } from "../_shared/cors.ts";
import { supabaseAdmin } from "../_shared/supabaseAdmin.ts";
import { GoogleApiError } from "../_shared/googlePlay.ts";
import { activateBuyOption, createOneTimeProduct, getOneTimeProduct,
  optionNeedsActivation, PlayCatalogConfigurationError, priceCents, verifiedBuyOption } from "../_shared/playCatalog.ts";

type Job = { price_inr: string; candidate_sku: string; purchase_option_id: string; lease_id: string };
const PROVIDER_BUDGET_MS = 80_000;
// A cold stage may need a 15s OAuth request and a 15s Publisher request.
const PROVIDER_STAGE_RESERVE_MS = 30_000;

function authorized(req: Request): boolean {
  const expected = Deno.env.get("PLAY_CATALOG_CRON_SECRET") ?? "";
  const received = req.headers.get("x-play-catalog-cron-secret") ?? "";
  if (expected.length < 32 || received.length !== expected.length) return false;
  let difference = 0;
  for (let i = 0; i < expected.length; i++) difference |= expected.charCodeAt(i) ^ received.charCodeAt(i);
  return difference === 0;
}

async function rpc<T>(name: string, args: Record<string, unknown>): Promise<T> {
  const { data, error } = await supabaseAdmin.rpc(name, args);
  if (error) throw new Error(`${name}: ${error.code ?? "database_error"}`);
  return data as T;
}

// Catalog reads are the default. An owner must explicitly approve each exact
// SKU/BUY-option/price before this worker can create or activate it. This secret
// is independent of tester authorization and is never returned to clients.
function requireWriteApproval(sku: string, optionId: string, cents: number): void {
  let approvals: unknown;
  try { approvals = JSON.parse(Deno.env.get("PLAY_CATALOG_WRITE_APPROVALS") ?? "[]"); }
  catch { throw new PlayCatalogConfigurationError("Catalog write approvals invalid; owner review required"); }
  if (!Array.isArray(approvals) || !approvals.every((entry) => {
    if (!entry || typeof entry !== "object" || Array.isArray(entry)) return false;
    const item = entry as Record<string, unknown>;
    if (typeof item.sku !== "string" || !/^[a-z0-9][a-z0-9_.]{0,149}$/.test(item.sku) ||
        typeof item.purchaseOptionId !== "string" || !/^[a-z0-9][a-z0-9-]{0,62}$/.test(item.purchaseOptionId) ||
        typeof item.priceInr !== "string") return false;
    try { return Number.isSafeInteger(priceCents(item.priceInr)); } catch { return false; }
  })) throw new PlayCatalogConfigurationError("Catalog write approvals invalid; owner review required");
  if (!approvals.some((item) => item.sku === sku && item.purchaseOptionId === optionId &&
      priceCents(item.priceInr) === cents))
    throw new PlayCatalogConfigurationError("Catalog write not approved for this SKU, BUY option and price; owner review required");
}

async function sync(job: Job, deadline: number): Promise<void> {
  const requireProviderBudget = () => {
    if (deadline - Date.now() < PROVIDER_STAGE_RESERVE_MS)
      throw new Error("Catalog provider work deferred to next retry");
  };
  // The database owns the applicable India price rule. Check before OAuth or
  // any catalog request, including against jobs claimed by an older schema.
  let validation: string | null;
  try { validation = await rpc<string | null>("play_price_validation", { p_price: job.price_inr }); }
  catch { throw new PlayCatalogConfigurationError("Google Play price validation unavailable; administrator review required"); }
  if (validation !== null)
    throw new PlayCatalogConfigurationError(typeof validation === "string" ? validation :
      "Google Play price validation response invalid");
  if (await rpc<boolean>("play_price_has_eligible_product", { p_price: job.price_inr }) !== true)
    throw new Error("No eligible paid-notes product uses this price");
  const cents = priceCents(job.price_inr);
  const sku = job.candidate_sku;
  requireProviderBudget();
  let product = await getOneTimeProduct(sku);
  if (product && !verifiedBuyOption(product, sku, job.purchase_option_id, cents) &&
      !optionNeedsActivation(product, sku, job.purchase_option_id, cents)) {
    // Never silently replace an existing product ID or reprice a Console item.
    throw new PlayCatalogConfigurationError("Existing Play SKU conflicts with the expected price or BUY option; owner review required");
  }
  if (!product) {
    requireWriteApproval(sku, job.purchase_option_id, cents);
    requireProviderBudget();
    await createOneTimeProduct(sku, job.purchase_option_id, cents);
    requireProviderBudget();
    product = await getOneTimeProduct(sku, "catalog.readback.created");
  }
  if (product && optionNeedsActivation(product, sku, job.purchase_option_id, cents)) {
    requireWriteApproval(sku, job.purchase_option_id, cents);
    requireProviderBudget();
    await activateBuyOption(sku, job.purchase_option_id, cents);
    requireProviderBudget();
    product = await getOneTimeProduct(sku, "catalog.readback.activated");
  }
  if (!product || !verifiedBuyOption(product, sku, job.purchase_option_id, cents))
    throw new Error("Play read-back did not confirm active India BUY option and exact INR price");
  if (await rpc<boolean>("finish_play_price_sync", {
    p_price: job.price_inr, p_lease: job.lease_id, p_sku: sku, p_option: job.purchase_option_id,
  }) !== true) throw new Error("Play sync lease expired before tier activation");
}

Deno.serve(async (req: Request) => {
  if (req.method !== "POST") return jsonResponse({ error: "Method not allowed" }, 405);
  if (!authorized(req))
    return jsonResponse({ error: "Unauthorized" }, 401);
  const deadline = Date.now() + PROVIDER_BUDGET_MS;
  try {
    const requeued = await rpc<number>("requeue_stale_play_price_sync", {});
    if (!Number.isSafeInteger(requeued) || requeued < 0) throw new Error("Catalog recheck response invalid");
  }
  catch { return jsonResponse({ error: "Catalog recheck unavailable" }, 503); }
  const { data, error } = await supabaseAdmin.rpc("claim_play_price_sync");
  if (error) return jsonResponse({ error: "Catalog queue unavailable" }, 503);
  if (!Array.isArray(data) || data.length > 1 || data.some(job =>
    !job || typeof job.price_inr !== "string" && typeof job.price_inr !== "number" ||
    typeof job.candidate_sku !== "string" || !job.candidate_sku ||
    typeof job.purchase_option_id !== "string" || !job.purchase_option_id ||
    typeof job.lease_id !== "string" || !job.lease_id))
    return jsonResponse({ error: "Catalog queue response invalid" }, 503);
  const job = (data as Job[] | null)?.[0];
  if (!job) return jsonResponse({ processed: 0 });
  try {
    await sync(job, deadline);
    return jsonResponse({ processed: 1, status: "ready" });
  } catch (failure) {
    const status = failure instanceof GoogleApiError ? failure.status : undefined;
    const reason = failure instanceof GoogleApiError ? failure.message :
      failure instanceof PlayCatalogConfigurationError ? "Catalog configuration requires review" : "Catalog sync failed";
    const retry = failure instanceof GoogleApiError ? failure.retryable :
      !(failure instanceof PlayCatalogConfigurationError) &&
      !(failure instanceof Error && failure.message === "No eligible paid-notes product uses this price");
    if (failure instanceof GoogleApiError) console.error("play_catalog_failure", JSON.stringify({
      operation: failure.operation, status, reason: failure.reason, requestId: failure.requestId,
      details: failure.details,
      ...(failure.catalogPatchDiagnostic ? {
        requestIdSource: "application", catalogPatchDiagnostic: failure.catalogPatchDiagnostic,
      } : {}),
      jobId: job.price_inr, leaseId: job.lease_id, retryable: retry,
    }));
    else console.error("play_catalog_failure", { reason, jobId: job.price_inr, retryable: retry });
    try {
      if (await rpc<boolean>("fail_play_price_sync", {
        p_price: job.price_inr, p_lease: job.lease_id, p_reason: reason, p_retry: retry,
      }) !== true) return jsonResponse({ error: "Catalog job lease lost" }, 503);
    } catch {
      return jsonResponse({ error: "Catalog failure could not be recorded" }, 503);
    }
    return jsonResponse({ processed: 1, status: retry ? "retry" : "failed" });
  }
});
