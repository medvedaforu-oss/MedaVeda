import LookupStatus from "../components/LookupStatus";
import { useMemo, useState } from "react";
import useCourses from "../hooks/useCourses";
import CoursePicker from "../components/CoursePicker";

import useOrders from "../hooks/useOrders";

import OrdersTable from "../components/OrdersTable";
import OrderFilter from "../components/OrderFilter";
import SearchBar from "../components/SearchBar";
import ConfirmDialog from "../components/ConfirmDialog";

import type { Order, OrderStatus } from "../types/order";

export default function Orders() {
  const { courses, loading: coursesLoading, error: coursesError, reload: reloadCourses } = useCourses();
  const [courseFilter, setCourseFilter] = useState("");

  const { orders, loading, hasLoaded, error, reload, changeStatus } = useOrders({ courseId: courseFilter || undefined });

  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");

  const [pendingChange, setPendingChange] = useState<{
    order: Order;
    status: OrderStatus;
  } | null>(null);
  const [saving, setSaving] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);

  const filteredOrders = useMemo(() => {
    return orders.filter((order) => {
      const matchesSearch =
        !search || order.userName?.toLowerCase().includes(search.toLowerCase()) ||
        order.userEmail?.toLowerCase().includes(search.toLowerCase()) ||
        order.productTitle?.toLowerCase().includes(search.toLowerCase());

      const matchesStatus = !status || order.status === status;

      return matchesSearch && matchesStatus;
    });
  }, [orders, search, status]);

  function requestStatusChange(order: Order, newStatus: OrderStatus) {
    if (newStatus === order.status) return;
    setActionError(null);
    setPendingChange({ order, status: newStatus });
  }

  async function confirmStatusChange() {
    if (!pendingChange) return;
    try {
      setSaving(true);
      setActionError(null);
      await changeStatus(pendingChange.order.id, pendingChange.status);
      setPendingChange(null);
    } catch (err) {
      console.error("Could not update this order:", err);
      setActionError(err instanceof Error ? err.message : "Could not update this order. Please try again.");
    } finally {
      setSaving(false);
    }
  }

  const filtered = Boolean(search || status || courseFilter);

  if (loading && !hasLoaded) {
    return (
      <h2 role="status" className="text-xl">
        {error ? "Retrying orders..." : "Loading orders..."}
      </h2>
    );
  }

  return (
    <div>
      <LookupStatus label="courses" loading={coursesLoading} error={coursesError} onRetry={reloadCourses} />
      {loading && <p role="status" className="mb-4 text-sm text-gray-500">{error ? "Retrying orders..." : "Refreshing orders..."}</p>}
      <div className="mb-6">
        <h1 className="text-3xl font-bold">Orders</h1>
        <p className="text-gray-500 mt-1">
          View and manage student purchases.
        </p>
      </div>

      <div className="flex flex-wrap gap-4 mb-6">
        <div className="w-48">
          <CoursePicker
            courses={courses}
            value={courseFilter}
            onChange={(id) => {
              setCourseFilter(id);
            }}
            label=""
            placeholder="All Courses"
          />
        </div>

        <SearchBar value={search} onChange={setSearch} placeholder="Search orders" />
        <OrderFilter value={status} onChange={setStatus} />
        {hasLoaded && !error && (
          <button type="button" disabled={loading} onClick={() => { void reload(); }}
            className="min-h-11 rounded-lg border px-4 text-green-800 disabled:opacity-60">
            Refresh orders
          </button>
        )}
      </div>

      {error && <div role="alert" className="mb-4 rounded-lg border border-red-200 bg-red-50 p-4 text-red-800">
        <p>{error}</p>
        {hasLoaded && orders.length > 0 && <p>Showing the last successful results. These orders may be out of date.</p>}
        <button type="button" disabled={loading} className="min-h-11 font-semibold underline disabled:opacity-60"
          onClick={() => { void reload(); }}>Retry</button>
      </div>}

      {search && !error && !loading && <h2 className="mb-3 font-semibold">Order search results ({filteredOrders.length})</h2>}
      {hasLoaded && !error && !loading && filteredOrders.length === 0 && (
        <div role="status" className="bg-white rounded-xl p-10 text-center shadow">
          <h2 className="text-xl font-semibold">{filtered ? "No matching orders" : "No Orders Found"}</h2>
          {filtered && <p className="text-gray-500 mt-2">Try changing your search or filters.</p>}
        </div>
      )}
      {filteredOrders.length > 0 && (
        <OrdersTable orders={filteredOrders} onStatusChange={requestStatusChange} />
      )}

      <ConfirmDialog
        open={!!pendingChange}
        title="Change Order Status?"
        message={
          pendingChange
            ? `Mark this order as "${pendingChange.status}" for ${pendingChange.order.userName || "this student"}?`
            : ""
        }
        error={actionError}
        loading={saving}
        confirmLabel="Update Status"
        loadingLabel="Updating..."
        onCancel={() => setPendingChange(null)}
        onConfirm={confirmStatusChange}
      />
    </div>
  );
}
