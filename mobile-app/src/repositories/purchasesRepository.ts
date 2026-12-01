import { supabase } from "../config/supabase";
import { toCamelCase } from "../utils/caseConvert";
import { isNonplayTestBuild } from "../config/paymentProvider";

export async function getPurchasesByUser(uid: string, history = false) {
  if (history) {
    // The RPC derives ownership from auth.uid(), never a caller-supplied UUID.
    // Pin every page to the initiating session. A concurrent account switch must
    // not change the bearer halfway through a history scan or search-cache fill.
    const { data: auth, error: authError } = await supabase.auth.getSession();
    if (authError || !auth.session?.access_token || auth.session.user.id !== uid)
      throw new Error("The signed-in account changed. Reload your purchases.");
    const bearer = auth.session.access_token;
    const rows: any[] = [];
    let cursor: string | null = null;
    for (;;) {
      const { data, error } = await supabase.rpc("get_my_purchase_history", { p_after_id: cursor })
        .setHeader("Authorization", `Bearer ${bearer}`);
      if (error) throw error;
      if (!Array.isArray(data)) throw new Error("Invalid purchase history response");
      if (!data.length) break;
      const page = data as { id: string }[];
      if (page.some((row, index) => typeof row.id !== "string" || !row.id ||
          (index > 0 ? row.id <= page[index - 1].id : cursor !== null && row.id <= cursor)))
        throw new Error("Invalid purchase history cursor");
      rows.push(...page.map(row => toCamelCase<any>(row)));
      cursor = page[page.length - 1].id;
    }
    if (!isNonplayTestBuild) return rows;
    const test = await import("../services/nonplayTestService");
    const catalog = await test.testCatalog().catch(() => test.EMPTY_TEST_CATALOG);
    return [...rows, ...catalog.purchases];
  }
  const { data, error } = await supabase.from("purchases").select("*").eq("user_id", uid).eq("status", "success");
  if (error) throw error;

  // Returned camelCase (id + fields) - purchasesService maps these into
  // both OwnedScope[] and MyPurchase[] shapes depending on the caller.
  const real=(data ?? []).map((row) => toCamelCase<any>(row));
  if (!isNonplayTestBuild) return real;
  const test=await import("../services/nonplayTestService");
  const catalog=await test.testCatalog().catch(() => test.EMPTY_TEST_CATALOG);
  return [...real,...catalog.purchases];
}
