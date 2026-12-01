import { handleOptions, jsonResponse } from "../_shared/cors.ts";
import { getUserFromAuthHeader, supabaseAdmin } from "../_shared/supabaseAdmin.ts";
import { withinLimit } from "../_shared/rateLimit.ts";
import { consumeProductPurchase, getProductPurchaseV2, GoogleApiError, sha256Hex } from "../_shared/googlePlay.ts";
import { validatePlayPurchaseV2 } from "../_shared/playPurchaseValidation.ts";
// Independent of hosted schema version and configuration. Existing test receipt
// identity checks remain, but shared settlement must never run for this lane.
const STANDALONE_ISOLATION_HOLD = true;

// Independent test gate. Client provider/distribution headers confer no authority.
function standaloneTesterAllowed(userId: string): boolean {
  if (Deno.env.get("PLAY_STANDALONE_TEST_ENABLED") !== "true") return false;
  const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
  const ids = (Deno.env.get("PLAY_STANDALONE_TEST_USER_IDS") ?? "").split(",").map(id => id.trim().toLowerCase());
  // A partially valid configuration must fail closed for every account.
  return uuid.test(userId) && ids.every(id => uuid.test(id)) && ids.includes(userId.toLowerCase());
}


const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
Deno.serve(async (req: Request) => {
  const preflight = handleOptions(req); if (preflight) return preflight;
  if (req.method !== "POST") return jsonResponse({ error: "Method not allowed." }, 405);
  const user = await getUserFromAuthHeader(req).catch(() => null);
  if (!user) return jsonResponse({ error: "Please log in before purchasing." }, 401);
  if (!standaloneTesterAllowed(user.id)) return jsonResponse({ error: "Standalone Play testing is disabled for this account." }, 403);
  const input: unknown = await req.json().catch(() => null);
  if (!input || typeof input !== "object" || Array.isArray(input))
    return jsonResponse({ error: "Invalid request body." }, 400);
  const body = input as { purchaseToken?: unknown; productId?: unknown; internalOrderId?: unknown };
  const token = typeof body.purchaseToken === "string" ? body.purchaseToken : "";
  const productId = typeof body.productId === "string" ? body.productId : "";
  const orderId = typeof body.internalOrderId === "string" ? body.internalOrderId : "";
  if (!UUID.test(orderId) || !productId || productId.length > 100 || token.length < 10 || token.length > 4096)
    return jsonResponse({ error: "Invalid purchase details." }, 400);
  if (!(await withinLimit(`verify-play:${user.id}`, 60, 600, true))) return jsonResponse({ error: "Too many attempts." }, 429);
  const { data: order, error: orderError } = await supabaseAdmin.from("orders")
    .select("id,user_id,product_id,provider,play_sku,play_purchase_option_id,play_order_lane,amount,status,purchase_token,external_transaction_token,external_choice_bound_order_id")
    .eq("id", orderId).maybeSingle();
  if (orderError)
    return jsonResponse({ success: false, pending: true, code: "play_order_unavailable",
      error: "Purchase history is temporarily unavailable. Please retry; do not pay again." }, 503);
  if (!order || order.user_id !== user.id || order.product_id !== productId || order.provider !== "play"
      || !order.play_sku || order.external_transaction_token || order.external_choice_bound_order_id
      || (order.purchase_token && order.purchase_token !== token))
    return jsonResponse({ error: "Purchase order mismatch." }, 403);
  if (order.play_order_lane == null)
    return jsonResponse({ success: false, pending: true, code: "play_order_lane_unknown",
      error: "This purchase needs order history review. Contact support; do not pay again." }, 409);
  if (order.play_order_lane !== "standalone_test" || !order.play_purchase_option_id)
    return jsonResponse({ error: "Purchase order lane mismatch." }, 403);
  try {
    // This endpoint requires an explicit standalone_test lane AND BUY option.
    // v1 recovery belongs to the production verifier / committed-paid worker,
    // never to this tester endpoint. Unknown legacy provenance stays denied.
    const purchase = await getProductPurchaseV2(token);
    const testContext = purchase.testPurchaseContext;
    if (!testContext || typeof testContext !== "object" || Array.isArray(testContext))
      return jsonResponse({ error: "Only Google Play license-test purchases are accepted." }, 403);
    const checked = validatePlayPurchaseV2(purchase, {
      sku: order.play_sku, optionId: order.play_purchase_option_id,
      accountHash: await sha256Hex(user.id), orderHash: await sha256Hex(orderId), now: Date.now(),
    });
    if (checked.status === "pending")
      return jsonResponse({ success: false, pending: true, internalOrderId: orderId });
    if (checked.status === "invalid")
      return jsonResponse({ error: "Play purchase did not match this order." }, 403);
    const { paidMillis, consumed } = checked;
    if (!Number.isSafeInteger(paidMillis) || paidMillis <= 0 || paidMillis > Date.now() + 300_000)
      return jsonResponse({ error: "Play purchase time invalid." }, 403);
    if (consumed && order.status !== "paid")
      return jsonResponse({ error: "Play purchase was already consumed." }, 409);
    if (STANDALONE_ISOLATION_HOLD)
      return jsonResponse({ success: false, pending: true, code: "standalone_test_isolation_hold",
        error: "Test purchase is held for isolated verification. Contact support; do not pay again." }, 409);
    const { data: settlement, error: settleError } = await supabaseAdmin.rpc("settle_play_purchase", {
      p_user_id: user.id, p_order_id: orderId, p_product_id: productId,
      p_play_sku: order.play_sku, p_purchase_token: token, p_paid_at: new Date(paidMillis).toISOString(),
      p_order_lane: "standalone_test",
    });
    if (!settleError && settlement?.code === "standalone_test_isolation_hold")
      return jsonResponse({ success: false, pending: true, code: "standalone_test_isolation_hold",
        error: "Test purchase is held for isolated verification. Contact support; do not pay again." }, 409);
    if (settleError || !settlement?.ok) {
      console.error("verify-play-purchase settlement failed", settleError?.code);
      return jsonResponse({ error: "Purchase confirmation pending. Please retry." }, 503);
    }
    // Bind the settled order to the authenticated buyer and verified receipt snapshot.
    const { data: committedOrder, error: identityError } = await supabaseAdmin.from("orders")
      .select("id,user_id,product_id,provider,status,purchase_token,play_sku,play_purchase_option_id,play_order_lane,amount,external_transaction_token,external_choice_bound_order_id")
      .eq("id", orderId).maybeSingle();
    if (identityError || !committedOrder || committedOrder.id !== orderId ||
        committedOrder.user_id !== user.id || committedOrder.product_id !== productId ||
        committedOrder.provider !== "play" || committedOrder.status !== "paid" ||
        committedOrder.purchase_token !== token || committedOrder.play_sku !== order.play_sku ||
        committedOrder.play_purchase_option_id !== order.play_purchase_option_id ||
        committedOrder.play_order_lane !== "standalone_test" ||
        Number(committedOrder.amount) !== Number(order.amount) ||
        committedOrder.external_transaction_token || committedOrder.external_choice_bound_order_id)
      return jsonResponse({ success: false, pending: true, message: "Notes access confirmation pending. Please retry." }, 503);
    if (settlement.duplicate === true) {
      // A duplicate grants no access and must NOT be consumed. Its payment and
      // duplicate disposition must be durably recorded before releasing checkout.
      const { data: recorded, error: duplicateError } = await supabaseAdmin.rpc("play_duplicate_recorded", {
        p_order_id: orderId, p_token: token,
      });
      if (duplicateError || recorded !== true)
        return jsonResponse({ success: false, pending: true, message: "Payment review confirmation pending. Please retry." }, 503);
      return jsonResponse({ success: false, pending: false, terminal: true, outcome: "duplicate",
        internalOrderId: orderId, message: "This product was already owned. No additional access was granted; contact MedVeda support for a refund." });
    }
    const { data: committed, error: proofError } = await supabaseAdmin.rpc("play_entitlement_committed", {
      p_order_id: orderId, p_token: token,
    });
    if (proofError || committed !== true)
      return jsonResponse({ success: false, pending: true, message: "Notes access confirmation pending. Please retry." }, 503);
    if (consumed) {
      await supabaseAdmin.from("orders").update({ play_consumption_status: "consumed" }).eq("id", orderId).eq("purchase_token", token);
    } else {
      try {
        await consumeProductPurchase(order.play_sku, token);
        await supabaseAdmin.from("orders").update({ play_consumption_status: "consumed" }).eq("id", orderId).eq("purchase_token", token);
      } catch (error) {
        console.error("verify-play-purchase consumption pending", error instanceof GoogleApiError ? error.message : "Consumption request failed");
        // A concurrent verification/worker may already have recorded success.
        await supabaseAdmin.from("orders").update({ play_consumption_status: "failed" })
          .eq("id", orderId).eq("purchase_token", token).neq("play_consumption_status", "consumed");
      }
    }
    const { data: product } = await supabaseAdmin.from("products").select("title").eq("id", productId).maybeSingle();
    return jsonResponse({ success: true, internalOrderId: orderId, amount: Number(settlement.amount),
      productTitle: product?.title ?? "Your content" });
  } catch (error) {
    console.error("verify-play-purchase API unavailable", error instanceof GoogleApiError ? {
      operation: error.operation, status: error.status, reason: error.reason,
      requestId: error.requestId, details: error.details,
    } : "Purchase verification failed");
    if (error instanceof GoogleApiError && [400, 404, 410].includes(error.status))
      return jsonResponse({ error: "Google Play could not validate this purchase." }, 403);
    return jsonResponse({ error: "Play verification unavailable. Please retry." }, 503);
  }
});
