import { useState } from "react";
import { NavLink } from "react-router-dom";

const menus = [
  { name: "Dashboard", path: "/" },
  { name: "Courses", path: "/courses" },
  { name: "Academic Years", path: "/years" },
  { name: "Subjects", path: "/subjects" },
  { name: "Chapters", path: "/chapters" },
  { name: "Question Papers", path: "/question-papers" },
  { name: "Products", path: "/products" },
  { name: "Notes", path: "/notes" },
  { name: "Videos", path: "/videos" },
  { name: "Quiz", path: "/quiz" },
  { name: "Orders", path: "/orders" },
  { name: "Users", path: "/users" },
  { name: "Referrals", path: "/referrals" },
  { name: "Review Flags", path: "/review-flags" },
  { name: "Notifications", path: "/notifications" },
  { name: "Analytics", path: "/analytics" },
  { name: "Settings", path: "/settings" },
];

export default function Sidebar() {
  const [open, setOpen] = useState(false);
  return (
    <aside className="bg-green-700 text-white p-4 lg:min-h-screen lg:w-64 lg:shrink-0 lg:p-6">
      <button type="button" className="float-right rounded border px-3 py-1 lg:hidden"
        aria-expanded={open} aria-controls="admin-navigation" onClick={() => setOpen(!open)}>
        Menu
      </button>
      <h1 className="text-3xl font-bold">
        MedVeda
      </h1>

      <p className="text-green-100 lg:mb-10">
        Admin Panel
      </p>

      <nav id="admin-navigation" className={`${open ? "block" : "hidden"} mt-4 space-y-2 lg:mt-0 lg:block`}>
        {menus.map((menu) => (
          <NavLink
            key={menu.path}
            onClick={() => setOpen(false)}
            to={menu.path}
            end={menu.path === "/"}
            className={({ isActive }) =>
              `block rounded-lg px-4 py-3 transition ${
                isActive
                  ? "bg-white text-green-700 font-semibold"
                  : "hover:bg-green-600"
              }`
            }
          >
            {menu.name}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
