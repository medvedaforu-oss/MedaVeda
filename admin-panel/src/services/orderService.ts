import { supabase } from "../config/supabase";
import { toCamelCase } from "../utils/caseConvert";
import type { Order, OrderStatus } from "../types/order";
import { applyContentFilters, fetchAllPages } from "../utils/filters";
import type { ContentFilters } from "../types/filters";

const TABLE = "orders";

// Orders join user + product info for display (the Firestore version
// denormalized these fields onto the order itself; Postgres joins them
// live instead, so the data is never stale).
export async function getOrders(filters: ContentFilters = {}): Promise<Order[]> {
  // Bound all pages, including profiles. Preserve HTTP status before unwrapping errors.
  const signal = AbortSignal.timeout(45_000);
  function checkRead(result: { data: unknown; error: unknown; status: number }, expectRows = true) {
    if (signal.aborted) throw { status: 408 };
    if (result.error || result.status < 200 || result.status >= 300) {
      throw { ...result.error as object, status: result.status };
    }
    if (expectRows && !Array.isArray(result.data)) throw new Error("Invalid order response");
  }
  const rows = await fetchAllPages<any>(() => ({
    async range(start: number, end: number) {
      const response = await applyContentFilters(
        supabase
          .from(TABLE)
          .select(`id,user_id,product_id,amount,status,razorpay_order_id,razorpay_payment_id,created_at,updated_at,scope,chapter_id,subject_id,year_id,year_ids,course_id,provider,play_sku, products ( title ), courses ( name )`)
          .order("created_at", { ascending: false }).order("id"),
        { courseId: filters.courseId }
      ).range(start, end).abortSignal(signal);
      checkRead(response);
      return response;
    },
  }));
  if (!rows.length) {
    // RLS can also return an empty array after admin access is revoked.
    const gate = await supabase.rpc("am_i_admin").abortSignal(signal);
    checkRead(gate, false);
    if (gate.data !== true) throw { status: 403 };
  }

  // orders.user_id references auth.users, not profiles, so PostgREST cannot
  // embed profiles on orders. Fetch the names/emails separately. user_id is
  // null for deleted accounts (their order rows are kept for tax records but
  // anonymised), so those are labelled instead of looked up.
  const userIds = [...new Set(rows.map((r: any) => r.user_id).filter(Boolean))] as string[];
  const profileById = new Map<string, { name: string; email: string }>();
  for (let i = 0; i < userIds.length; i += 100) {
    const response = await supabase
      .from("profiles")
      .select("id, name, email")
      .in("id", userIds.slice(i, i + 100))
      .abortSignal(signal);
    checkRead(response);
    for (const p of response.data ?? []) profileById.set(p.id, { name: p.name, email: p.email });
  }

  return rows.map((row: any) => {
    const profile = row.user_id ? profileById.get(row.user_id) : undefined;
    return {
      ...toCamelCase<Order>(row),
      userDeleted: !row.user_id,
      userName: row.user_id ? profile?.name ?? "" : "Deleted user",
      userEmail: profile?.email ?? "",
      productTitle: row.products?.title ?? "",
      courseTitle: row.courses?.name ?? "",
      paymentId: row.razorpay_payment_id ?? undefined,
    };
  });
}

export async function updateOrderStatus(id: string, status: OrderStatus) {
  if (status !== "failed" && status !== "cancelled") throw new Error("Only unpaid cancellation or failure is permitted; payment status is provider managed.");
  // Direct UPDATEs on orders are no longer allowed for any client. Admins can
  // only cancel/fail an unpaid order, through this RPC (never mark it paid).
  const { error } = await supabase.rpc("admin_set_order_status", { p_order_id: id, p_status: status });
  if (error) throw error;
}
