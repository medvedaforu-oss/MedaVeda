import { jsonResponse } from "../_shared/cors.ts";
import { supabaseAdmin } from "../_shared/supabaseAdmin.ts";
import {
  consumeProductPurchase,
  getProductPurchase, getProductPurchaseV2, sha256Hex,
  getVoidedPurchasesPage,
  GoogleApiError,
} from "../_shared/googlePlay.ts";
import { runBounded } from "../_shared/paymentQueue.ts";
import { alertUcb } from "../_shared/ucbAlert.ts";

import { validatePlayPurchaseV1, validatePlayPurchaseV2 } from "../_shared/playPurchaseValidation.ts";

const CONCURRENCY = 4;
type Phase = "consume" | "reconcile" | "voids";
type Job = { order_id: string; lease_id: string };
type PlayOrder = {
  id: string;
  user_id: string;
  product_id: string;
  play_purchase_option_id: string | null;
  external_transaction_token: string | null;
  external_choice_bound_order_id: string | null;
  provider: string;
  status: string;
  play_sku: string | null;
  purchase_token: string | null;
  play_consumption_status: string | null;
};

function authorized(req: Request): boolean {
  const expected = Deno.env.get("PLAY_PAYMENT_CRON_SECRET") ?? "";
  const received = req.headers.get("x-play-payment-cron-secret") ?? "";
  if (expected.length < 32 || received.length !== expected.length) return false;
  let difference = 0;
  for (let i = 0; i < expected.length; i++) {
    difference |= expected.charCodeAt(i) ^ received.charCodeAt(i);
  }
  return difference === 0;
}

async function orderFor(job: Job): Promise<PlayOrder | null> {
  const { data, error } = await supabaseAdmin.from("orders")
    .select(
      "id,user_id,product_id,provider,status,play_sku,play_purchase_option_id,purchase_token,play_consumption_status,external_transaction_token,external_choice_bound_order_id",
    )
    .eq("id", job.order_id).maybeSingle();
  if (error) throw new Error("Play order lookup failed");
  if (data === null) return null; // A deleted order is legitimate empty work.
  if (!data || Array.isArray(data) || data.id !== job.order_id ||
      typeof data.provider !== "string" || typeof data.status !== "string")
    throw new Error("Play order response invalid");
  if (data.provider !== "play" || data.status !== "paid") return null;
  if (![data.user_id, data.product_id, data.play_sku, data.purchase_token]
        .every(value => typeof value === "string" && value.length > 0) ||
      data.external_transaction_token || data.external_choice_bound_order_id) {
    throw new Error("Paid Play order missing SKU or token");
  }
  return data as PlayOrder;
}

async function reverse(token: string): Promise<void> {
  const { data, error } = await supabaseAdmin.rpc("reverse_play_payment", {
    p_purchase_token: token,
  });
  if (error || !data || ![
      "no_referral_credit", "already_cancelled", "credit_cancelled", "already_reversed",
      "referrer_gone", "credit_expired", "credit_reversed",
    ].includes(data.status) || !Number.isSafeInteger(data.purchases_revoked) || data.purchases_revoked < 0) {
    throw new Error("Play entitlement reversal failed");
  }
}

async function processJob(
  phase: "consume" | "reconcile",
  job: Job,
): Promise<string> {
  let success = false;
  let reason: string | null = null;
  try {
    const order = await orderFor(job);
    if (order) {
      const token = order.purchase_token as string;
      const sku = order.play_sku as string;
      const { data: knownVoid, error: voidError } = await supabaseAdmin.from(
        "play_void_tokens",
      )
        .select("purchase_token").eq("purchase_token", token).maybeSingle();
      if (voidError) throw new Error("Play void token lookup failed");
      if (knownVoid) {
        await reverse(token);
        await alertUcb("Previously voided Play purchase reversed", order.id);
      } else {
        if (phase === "reconcile") {
          const { error } = await supabaseAdmin.from("orders")
            .update({ play_last_attempt_at: new Date().toISOString() })
            .eq("id", order.id).eq("provider", "play").eq("status", "paid").eq(
              "purchase_token",
              token,
            );
          if (error) throw new Error("Could not record Play check attempt");
        }
        const purchase = await getProductPurchase(sku, token);
        if (
          (purchase.productId && purchase.productId !== sku) ||
          (purchase.purchaseToken && purchase.purchaseToken !== token) ||
          purchase.obfuscatedExternalAccountId !== await sha256Hex(order.user_id) ||
          purchase.obfuscatedExternalProfileId !== await sha256Hex(order.id)
        ) {
          throw new Error("Google Play purchase identity mismatch");
        }
        if (purchase.purchaseState === 1 || purchase.refundableQuantity === 0) {
          await reverse(token);
          await alertUcb(
            "Play purchase refunded; entitlement reversed",
            order.id,
          );
        } else if (purchase.purchaseState !== 0) {
          throw new Error("Play purchase is not completed");
        } else if (
          phase === "consume" && order.play_consumption_status !== "consumed"
        ) {
          const checkedReceipt = async () => {
            const expected = { sku, accountHash: await sha256Hex(order.user_id),
              orderHash: await sha256Hex(order.id), now: Date.now() };
            return order.play_purchase_option_id
              ? validatePlayPurchaseV2(await getProductPurchaseV2(token), { ...expected, optionId: order.play_purchase_option_id })
              : validatePlayPurchaseV1(await getProductPurchase(sku, token), { ...expected, token });
          };
          const checked = await checkedReceipt();
          if (checked.status !== "valid") throw new Error("Play consumption receipt mismatch");
          const { data: committed, error: proofError } = await supabaseAdmin.rpc("play_entitlement_committed", {
            p_order_id: order.id, p_token: token,
          });
          if (proofError || committed !== true) throw new Error("Play entitlement commitment not confirmed");
          if (!checked.consumed) {
            try {
              await consumeProductPurchase(sku, token);
            } catch (error) {
              // A concurrent direct verification may have consumed it first.
              if (!(error instanceof GoogleApiError) || error.status !== 409) {
                throw error;
              }
              const fresh = await checkedReceipt();
              if (fresh.status !== "valid" || !fresh.consumed) {
                throw error;
              }
            }
          }
          const { error } = await supabaseAdmin.from("orders")
            .update({ play_consumption_status: "consumed" })
            .eq("id", order.id).eq("provider", "play").eq("status", "paid").eq(
              "purchase_token",
              token,
            );
          if (error) throw new Error("Could not record Play consumption");
        }
        if (phase === "reconcile") {
          const { error } = await supabaseAdmin.from("orders")
            .update({ play_last_checked_at: new Date().toISOString() })
            .eq("id", order.id).eq("provider", "play").eq("status", "paid").eq(
              "purchase_token",
              token,
            );
          if (error) throw new Error("Could not record Play refund check");
        }
      }
    }
    success = true;
  } catch (error) {
    reason = error instanceof GoogleApiError
      ? `Google Play API ${error.status}`
      : "Play recovery operation failed";
    console.error("Play payment job failed", {
      phase,
      orderId: job.order_id,
      error: reason,
    });
  }
  const { data: state, error: finishError } = await supabaseAdmin.rpc(
    "finish_play_payment_job",
    {
      p_kind: phase,
      p_order_id: job.order_id,
      p_lease_id: job.lease_id,
      p_success: success,
      p_error: reason,
    },
  );
  if (finishError || (success ? state !== "done" : state !== "pending" && state !== "parked")) {
    throw new Error("Play job lease lost or finish failed");
  }
  if (state === "parked") {
    await alertUcb("Play payment job parked after retry limit", job.order_id);
  }
  return success ? "done" : state === "parked" ? "parked" : "retry";
}

async function processVoids(): Promise<{ processed: number; state: string }> {
  const { data: claim, error: claimError } = await supabaseAdmin.rpc(
    "claim_play_recovery_cursor",
  );
  if (claimError) throw new Error("Play void cursor claim failed");
  if (!claim || typeof claim !== "object" || Array.isArray(claim) || typeof claim.ok !== "boolean")
    throw new Error("Play void cursor response invalid");
  if (claim.ok === false) return { processed: 0, state: "busy" };
  if (typeof claim.lease_id !== "string" || !claim.lease_id)
    throw new Error("Play void cursor lease invalid");
  const lease = String(claim.lease_id);
  let processed = 0;
  let success = false;
  let nextPage: string | null = null;
  let reason: string | null = null;
  try {
    const start = Number(claim.start_time_ms);
    const end = Number(claim.end_time_ms);
    if (
      ![claim.start_time_ms, claim.end_time_ms].every(value =>
        typeof value === "number" || typeof value === "string" && /^\d+$/.test(value)) ||
      !Number.isSafeInteger(start) || !Number.isSafeInteger(end) ||
      start >= end || end > Date.now() ||
      start < Date.now() - 29 * 86400_000
    ) throw new Error("Play void cursor outside safe Google history");
    if (claim.next_page_token !== null && claim.next_page_token !== undefined &&
        (typeof claim.next_page_token !== "string" || !claim.next_page_token || claim.next_page_token.length > 4096))
      throw new Error("Play stored void cursor invalid");
    const page = await getVoidedPurchasesPage(
      start,
      claim.next_page_token || undefined,
      end,
      40,
    );
    if (!page || typeof page !== "object" || Array.isArray(page) ||
        (page.tokenPagination !== undefined && (!page.tokenPagination ||
          typeof page.tokenPagination !== "object" || Array.isArray(page.tokenPagination))) ||
        (page.voidedPurchases !== undefined && !Array.isArray(page.voidedPurchases)) ||
        (page.voidedPurchases ?? []).some((item) => !item ||
          typeof item.purchaseToken !== "string" || item.purchaseToken.length < 10 ||
          item.purchaseToken.length > 4096))
      throw new Error("Google Play void page invalid");
    const tokens = [
      ...new Set(
        (page.voidedPurchases ?? [])
          .map((item) => item.purchaseToken).filter((token): token is string =>
            !!token
          ),
      ),
    ];
    if (tokens.length) {
      const { error: recordError } = await supabaseAdmin.rpc(
        "record_play_void_tokens",
        { p_tokens: tokens },
      );
      if (recordError) throw new Error("Could not retain Play void tokens");
      const { data: orders, error } = await supabaseAdmin.from("orders")
        .select("id,purchase_token").eq("provider", "play").eq("status", "paid")
        .in("purchase_token", tokens);
      if (error) throw new Error("Voided Play token lookup failed");
      if (!Array.isArray(orders) || orders.some(order =>
        !order || typeof order.id !== "string" || !order.id ||
        typeof order.purchase_token !== "string" || !tokens.includes(order.purchase_token)))
        throw new Error("Voided Play order response invalid");
      await runBounded(orders, CONCURRENCY, async (order) => {
        await reverse(order.purchase_token);
        processed++;
        await alertUcb("Play purchase voided; entitlement reversed", order.id);
      });
    }
    const pageToken = page.tokenPagination?.nextPageToken;
    if (pageToken != null && (typeof pageToken !== "string" || !pageToken || pageToken.length > 4096))
      throw new Error("Google Play void page cursor invalid");
    if (pageToken != null && pageToken === claim.next_page_token)
      throw new Error("Google Play void page cursor did not advance");
    nextPage = pageToken ?? null;
    success = true;
  } catch (error) {
    reason = error instanceof GoogleApiError
      ? `Google Play API ${error.status}`
      : "Play void recovery operation failed";
    console.error("Play void sweep failed", reason);
    await alertUcb("Play void sweep failed");
  }
  const { data: state, error: finishError } = await supabaseAdmin.rpc(
    "finish_play_recovery_cursor",
    {
      p_lease_id: lease,
      p_success: success,
      p_next_page_token: nextPage,
      p_error: reason,
    },
  );
  if (finishError || (success ? state !== "done" : state !== "retry")) {
    throw new Error("Play void cursor lease lost or finish failed");
  }
  return { processed, state: success ? "done" : "retry" };
}

Deno.serve(async (req: Request) => {
  if (req.method !== "POST") {
    return jsonResponse({ error: "Method not allowed." }, 405);
  }
  if (!authorized(req)) return jsonResponse({ error: "Unauthorized." }, 401);
  const body: unknown = await req.json().catch(() => null);
  if (!body || typeof body !== "object" || Array.isArray(body))
    return jsonResponse({ error: "Invalid Play worker request." }, 400);
  const phase = (body as { phase?: unknown }).phase;
  if (phase !== "consume" && phase !== "reconcile" && phase !== "voids") {
    return jsonResponse({ error: "Invalid Play worker phase." }, 400);
  }
  try {
    if (phase === "voids") {
      const result = await processVoids();
      return jsonResponse({
        ok: result.state === "done" || result.state === "busy",
        phase,
        ...result,
      }, result.state === "retry" ? 503 : 200);
    }
    const { error: enqueueError } = await supabaseAdmin.rpc(
      "enqueue_play_payment_jobs",
    );
    if (enqueueError) throw new Error("Play job enqueue failed");
    const { data: jobs, error: claimError } = await supabaseAdmin.rpc(
      "claim_play_payment_jobs",
      {
        p_kind: phase,
        // One provider-call wave for both phases. Five reconcile waves could
        // spend 75 seconds in Publisher alone, before OAuth and database work.
        p_limit: CONCURRENCY,
      },
    );
    if (claimError) throw new Error("Play job claim failed");
    // A set-returning RPC produces [] for an empty queue. Null/malformed data
    // must not turn a schema/protocol failure into a healthy empty sweep.
    if (!Array.isArray(jobs) || jobs.length > CONCURRENCY ||
        jobs.some(job => !job || typeof job.order_id !== "string" || !job.order_id ||
          typeof job.lease_id !== "string" || !job.lease_id) ||
        new Set(jobs.map(job => job.order_id)).size !== jobs.length)
      throw new Error("Play job claim response invalid");
    const counts = { done: 0, retry: 0, parked: 0, failed: 0 };
    await runBounded((jobs ?? []) as Job[], CONCURRENCY, async (job) => {
      try {
        counts[await processJob(phase, job) as "done" | "retry" | "parked"]++;
      } catch {
        counts.failed++;
        console.error("Play job completion failed", { phase, orderId: job.order_id });
      }
    });
    const { data: metrics, error: metricsError } = await supabaseAdmin.from(
      "play_recovery_metrics",
    )
      .select(
        "backlog_count,parked_count,oldest_job_at,cursor_lag_seconds,cursor_failures",
      ).maybeSingle();
    if (metricsError || !metrics ||
        ![metrics.backlog_count, metrics.parked_count, metrics.cursor_lag_seconds, metrics.cursor_failures]
          .every(value => (typeof value === "number" || typeof value === "string" && /^\d+(?:\.\d+)?$/.test(value)) &&
            Number.isFinite(Number(value)) && Number(value) >= 0) ||
        ![metrics.backlog_count, metrics.parked_count, metrics.cursor_failures]
          .every(value => Number.isSafeInteger(Number(value))) ||
        (metrics.oldest_job_at !== null && (typeof metrics.oldest_job_at !== "string" ||
          !Number.isFinite(Date.parse(metrics.oldest_job_at)))))
      throw new Error("Play recovery metrics unavailable");
    if (
      metrics &&
      (Number(metrics.parked_count) > 0 ||
        Number(metrics.cursor_lag_seconds) > 3600 ||
        (metrics.oldest_job_at &&
          Date.parse(metrics.oldest_job_at) < Date.now() - 2 * 3600_000))
    ) {
      await alertUcb("Play recovery backlog requires attention");
    }
    return jsonResponse({
      ok: counts.retry === 0 && counts.parked === 0 && counts.failed === 0,
      phase,
      claimed: (jobs ?? []).length,
      ...counts,
    }, counts.retry || counts.parked || counts.failed ? 503 : 200);
  } catch {
    console.error("Play worker unavailable", { phase });
    return jsonResponse({ error: "Play worker unavailable." }, 503);
  }
});
