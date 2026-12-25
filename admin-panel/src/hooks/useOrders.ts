import useRequestGuard from "./useRequestGuard";
import { useCallback, useEffect, useState } from "react";
import type { ContentFilters } from "../types/filters";

import { getOrders, updateOrderStatus } from "../services/orderService";

import type { Order, OrderStatus } from "../types/order";

function orderReadFailure(reason: unknown) {
  const { status, code, message, name } = (reason ?? {}) as {
    status?: number; code?: string; message?: string; name?: string;
  };
  if (status === 401 || ["PGRST301", "PGRST303", "session_expired", "bad_jwt"].includes(code ?? "")) {
    return { sensitive: true, message: "Your session has expired. Sign in again to view orders." };
  }
  if (status === 403 || code === "42501") {
    return { sensitive: true, message: "You do not have permission to view orders. Check your admin access." };
  }
  if (status === 408 || status === 504 || code === "57014" || /TimeoutError|timed? ?out|AbortError/i.test([name, message].join(" "))) {
    return { sensitive: false, message: "The order request timed out. Please retry." };
  }
  if (status === 0 || /offline|network|failed to fetch|fetch failed/i.test(message ?? "")) {
    return { sensitive: false, message: "Could not connect. Check your network and retry." };
  }
  return { sensitive: false, message: "The server could not load orders. Please retry." };
}

export default function useOrders(filters: ContentFilters = {}) {
  const { courseId, yearId } = filters;
  const scope = JSON.stringify([courseId, yearId]);
  const beginRequest = useRequestGuard(scope);
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [readState, setReadState] = useState({ scope, hasLoaded: false });

  const loadOrders = useCallback(async () => {
    const current = beginRequest();
    if (!current()) return;
    try {
      setLoading(true);
      const data = await getOrders({ courseId, yearId });
      if (!current()) return;
      setOrders(data);
      setReadState({ scope, hasLoaded: true });
      setError(null);
    } catch (err) {
      if (!current()) return;
      const failure = orderReadFailure(err);
      if (failure.sensitive) setOrders([]);
      setReadState((previous) => ({
        scope, hasLoaded: !failure.sensitive && previous.scope === scope && previous.hasLoaded,
      }));
      setError(failure.message);
    } finally {
      if (current()) setLoading(false);
    }
  }, [courseId, yearId, scope, beginRequest]);

  useEffect(() => {
    void loadOrders();
  }, [loadOrders]);

  async function changeStatus(id: string, status: OrderStatus) {
    await updateOrderStatus(id, status);
    await loadOrders();
  }

  const hasLoaded = readState.scope === scope && readState.hasLoaded;
  return {
    orders: hasLoaded ? orders : [],
    hasLoaded,
    loading: loading || readState.scope !== scope,
    error: readState.scope === scope ? error : null,
    reload: loadOrders,
    changeStatus,
  };
}
