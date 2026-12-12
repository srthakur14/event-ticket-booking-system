import { useState } from "react";
import { useAuth } from "./AuthContext.jsx";
import AuthPage from "./pages/AuthPage.jsx";
import AdminPage from "./pages/AdminPage.jsx";
import EventsPage from "./pages/EventsPage.jsx";
import MyBookingsPage from "./pages/MyBookingsPage.jsx";

// Each entry is one tab in the navigation bar.
const ALL_PAGES = [
  { id: "events", label: "Events", component: EventsPage },
  { id: "bookings", label: "My Bookings", component: MyBookingsPage },
  { id: "admin", label: "Admin", component: AdminPage, adminOnly: true },
];

export default function App() {
  const { user, loading, logout } = useAuth();
  const [pageId, setPageId] = useState("events");

  if (loading) return <p className="p-10 text-center text-slate-500">Loading...</p>;
  if (!user) return <AuthPage />;

  const PAGES = ALL_PAGES.filter((p) => !p.adminOnly || user.is_admin);
  const Page = PAGES.find((p) => p.id === pageId).component;
  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-10 bg-white/90 shadow-sm backdrop-blur">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-4 px-4 py-3">
          <h1 className="bg-gradient-to-r from-indigo-600 to-fuchsia-600 bg-clip-text text-2xl font-extrabold text-transparent">TicketNest</h1>
          <nav className="flex gap-1">
            {PAGES.map((p) => (
              <button key={p.id} onClick={() => setPageId(p.id)}
                className={`rounded-lg px-3 py-1.5 text-sm font-medium ${p.id === pageId ? "bg-indigo-100 text-indigo-700" : "text-slate-600 hover:bg-slate-100"}`}>
                {p.label}
              </button>
            ))}
          </nav>
          <div className="ml-auto flex items-center gap-3 text-sm">
            <span className="text-slate-500">{user.email}{user.is_admin && " (admin)"}</span>
            <button onClick={logout} className="rounded-lg border border-slate-300 px-3 py-1.5 hover:bg-slate-100">Log out</button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-8"><Page /></main>
    </div>
  );
}
