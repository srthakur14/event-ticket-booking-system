import { useEffect, useState } from "react";
import { api } from "../api.js";
import BookModal from "../components/BookModal.jsx";
import { formatDateTime, formatPrice, hasStarted } from "../lib/format.js";

const CATEGORIES = ["concert", "conference", "sports", "theatre"];
const EMPTY_FILTERS = { name: "", venue: "", category: "", date_from: "", date_to: "", min_price: "", max_price: "" };
const field = "rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm";

export default function EventsPage() {
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [events, setEvents] = useState([]);
  const [error, setError] = useState("");
  const [selected, setSelected] = useState(null);
  const [notice, setNotice] = useState("");
  const [reloadKey, setReloadKey] = useState(0);

  // Search as the user types (small delay so we don't call the API on every keystroke).
  useEffect(() => {
    const timer = setTimeout(() => {
      api.searchEvents(filters).then((data) => { setEvents(data); setError(""); }).catch((err) => setError(err.message));
    }, 300);
    return () => clearTimeout(timer);
  }, [filters, reloadKey]);

  const update = (key) => (e) => setFilters({ ...filters, [key]: e.target.value });

  function handleBooked() {
    setSelected(null);
    setNotice("Booking confirmed! See it under My Bookings.");
    setReloadKey((k) => k + 1);
  }

  return (
    <div>
      <h2 className="text-3xl font-extrabold">Upcoming events</h2>
      <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <input className={field} placeholder="Search by name" value={filters.name} onChange={update("name")} />
        <input className={field} placeholder="Venue" value={filters.venue} onChange={update("venue")} />
        <select className={field} value={filters.category} onChange={update("category")}>
          <option value="">All categories</option>
          {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <button onClick={() => setFilters(EMPTY_FILTERS)} className={`${field} hover:bg-slate-100`}>Clear filters</button>
        <input className={field} type="date" aria-label="From date" value={filters.date_from} onChange={update("date_from")} />
        <input className={field} type="date" aria-label="To date" value={filters.date_to} onChange={update("date_to")} />
        <input className={field} type="number" min="0" placeholder="Min price" value={filters.min_price} onChange={update("min_price")} />
        <input className={field} type="number" min="0" placeholder="Max price" value={filters.max_price} onChange={update("max_price")} />
      </div>

      {notice && <p className="mt-4 rounded-lg bg-green-50 px-4 py-2 text-green-800">{notice}</p>}
      {error && <p role="alert" className="mt-4 rounded-lg bg-red-50 px-4 py-2 text-red-700">{error}</p>}
      {!error && events.length === 0 && <p className="mt-10 text-center text-slate-500">No events match your search.</p>}

      <div className="mt-6 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {events.map((event) => {
          const soldOut = event.seats_available === 0;
          const started = hasStarted(event.date_time);
          return (
            <article key={event.id} className="flex flex-col rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-200 transition hover:shadow-md">
              <span className="w-fit rounded-full bg-indigo-100 px-3 py-1 text-xs font-semibold capitalize text-indigo-700">{event.category}</span>
              <h3 className="mt-3 text-xl font-bold">{event.name}</h3>
              <p className="text-sm text-slate-500">{event.venue}</p>
              <p className="mt-2 text-sm">{formatDateTime(event.date_time)}</p>
              <div className="mt-4 flex items-end justify-between">
                <span className="text-2xl font-extrabold">{formatPrice(event.price)}</span>
                <span className={`text-sm font-medium ${event.seats_available < 10 ? "text-red-600" : "text-slate-500"}`}>
                  {soldOut ? "Sold out" : `${event.seats_available} seats left`}
                </span>
              </div>
              <button disabled={soldOut || started} onClick={() => { setNotice(""); setSelected(event); }}
                className="mt-4 rounded-lg bg-indigo-600 py-2 font-semibold text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-300">
                {started ? "Started" : soldOut ? "Sold out" : "Book"}
              </button>
            </article>
          );
        })}
      </div>
      {selected && <BookModal event={selected} onClose={() => setSelected(null)} onBooked={handleBooked} />}
    </div>
  );
}
