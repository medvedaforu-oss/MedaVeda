import { Suspense } from "react";
import { Outlet } from "react-router-dom";

import Sidebar from "../components/Sidebar";
import Header from "../components/Header";
import RouteErrorBoundary from "../components/RouteErrorBoundary";

export default function AdminLayout() {
  return (
    <div className="flex flex-col lg:flex-row bg-slate-100 min-h-screen">

      <Sidebar />

      <div className="min-w-0 flex-1 p-4 sm:p-8">

        <Header />

        <div className="mt-8 overflow-x-auto">
          <RouteErrorBoundary>
            <Suspense fallback={<p className="text-gray-500">Loading...</p>}>
              <Outlet />
            </Suspense>
          </RouteErrorBoundary>
        </div>

      </div>
    </div>
  );
}