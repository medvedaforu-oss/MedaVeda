import { supabase } from "../config/supabase";
import { toCamelCase } from "../utils/caseConvert";
import { Order } from "../types/order";
import { withDeadline } from "../utils/deadline";

export interface RecoveryLookupContext {
  signal: AbortSignal;
  isCurrent(): boolean;
}

// Receipt and external payment tokens stay on the server.
const ORDER_FIELDS = "id,user_id,product_id,amount,status,provider,play_sku,razorpay_order_id,razorpay_payment_id,created_at,updated_at,scope,chapter_id,subject_id,year_id,year_ids,course_id";

export async function getOrderById(orderId: string): Promise<Order | null> {
  const { data, error } = await supabase.from("orders").select(ORDER_FIELDS).eq("id", orderId).maybeSingle();
  if (error) throw error;
  if (!data) return null;
  return toCamelCase<Order>(data);
}

export async function getOrdersByUser(uid: string): Promise<Order[]> {
  const { data, error } = await supabase.from("orders").select(ORDER_FIELDS).eq("user_id", uid);
  if (error) throw error;
  return (data ?? []).map((row) => toCamelCase<Order>(row));
}

function checkRecovery(context: RecoveryLookupContext): void {
  if (context.signal.aborted || !context.isCurrent()) throw new Error("Order recovery interrupted. Retry with the purchasing account.");
}

function recoveryOrder(row: any, uid: string): Order {
  if (!row || row.user_id !== uid || row.provider !== "play" || typeof row.id !== "string" || !row.id ||
      typeof row.product_id !== "string" || !row.product_id || typeof row.status !== "string")
    throw new Error("Order recovery returned an invalid identity. Retry.");
  return toCamelCase<Order>(row);
}

/** Exact owner/provider lookup; unrelated history and API list caps are irrelevant. */
export async function getPlayOrderById(uid: string, id: string, context: RecoveryLookupContext): Promise<Order | null> {
  checkRecovery(context);
  if (!uid || !id || id.length > 256) throw new Error("Invalid order recovery request.");
  const { data, error } = await supabase.from("orders").select(ORDER_FIELDS)
    .eq("user_id", uid).eq("provider", "play").eq("id", id).abortSignal(context.signal).maybeSingle();
  checkRecovery(context);
  if (error) throw error;
  if (!data) return null;
  const order = recoveryOrder(data, uid);
  if (order.id !== id) throw new Error("Order recovery identity mismatch.");
  return order;
}

/** Immutable unique text IDs provide the seek order (timestamps are not cursors).
 * Freeze an upper ID to exclude an endlessly growing tail. Continue after EVERY
 * nonempty page, including server-capped short pages. Inserts behind the cursor
 * or membership changes can be seen on retry: no match is never proof of absence.
 * Status updates do not move rows because status is not a membership filter.
 */
export async function findPlayOrderForReceipt(uid: string, sku: string, matches: (order: Order) => boolean,
  context: RecoveryLookupContext): Promise<Order | null> {
  return withDeadline(async signal => {
    const scoped = { ...context, signal };
    const query = () => supabase.from("orders").select(ORDER_FIELDS)
      .eq("user_id", uid).eq("provider", "play").eq("play_sku", sku);
    checkRecovery(scoped);
    if (!uid || !sku) throw new Error("Invalid receipt recovery request.");
    const top = await query().order("id", { ascending: false }).limit(1).abortSignal(signal);
    checkRecovery(scoped);
    if (top.error) throw top.error;
    if (!Array.isArray(top.data) || top.data.length > 1) throw new Error("Invalid recovery boundary.");
    if (!top.data.length) return null;
    const boundary = recoveryOrder(top.data[0], uid);
    if (boundary.playSku !== sku) throw new Error("Invalid receipt recovery boundary.");
    const upper = boundary.id;
    let cursor: string | undefined, scanned = 0;
    const seen = new Set<string>();
    for (let page = 0; page < 2048; page++) {
      checkRecovery(scoped);
      let request = query().lte("id", upper).order("id", { ascending: true }).limit(200);
      if (cursor !== undefined) request = request.gt("id", cursor);
      const { data, error } = await request.abortSignal(signal);
      checkRecovery(scoped);
      if (error) throw error;
      if (!Array.isArray(data) || data.length > 200) throw new Error("Invalid recovery page.");
      if (!data.length) return null;
      const orders = data.map(row => recoveryOrder(row, uid));
      // PostgreSQL's collation defines text ordering. Do not compare legacy
      // text IDs with JavaScript locale/code-point ordering; SQL gt/lte seek.
      for (const order of orders) {
        if (order.playSku !== sku || seen.has(order.id))
          throw new Error("Order recovery did not advance safely. Retry.");
        seen.add(order.id);
      }
      scanned += orders.length;
      if (scanned > 20000) throw new Error("Order recovery limit reached. Retry or contact support.");
      const match = orders.find(matches);
      checkRecovery(scoped);
      if (match) return match;
      cursor = orders[orders.length - 1].id;
    }
    throw new Error("Order recovery is incomplete. Retry or contact support.");
  }, 15000, "Order recovery timed out. Retry; do not pay again.", context.signal);
}
