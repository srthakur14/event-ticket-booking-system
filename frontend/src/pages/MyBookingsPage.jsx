import { useEffect, useState } from "react";
import { api } from "../api.js";
import { formatDateTime, formatPrice, hasStarted } from "../lib/format.js";

export default function MyBookingsPage() {
  const [bookings, setBookings] = useState(null);
  const [error, setError] = useState("");

  const load = () => api.myBookings().then(setBookings).catch((err) => setError(err.message));
  useEffect(() => { load(); }, []);

  async function cancel(booking) {
    if (!window.confirm(`Cancel ${booking.tickets} ticket(s) for ${booking.event.name}?`)) return;
    try {
      await api.cancelBooking(booking.id);
      setError("");
      load();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div>
      <h2 className="text-3xl font-extrabold">My bookings</h2>
      {error && <p role="alert" className="mt-4 rounded-lg bg-red-50 px-4 py-2 text-red-700">{error}</p>}
      {bookings && bookings.length === 0 && <p className="mt-10 text-center text-slate-500">You have no bookings yet.</p>}
      <div className="mt-6 space-y-4">
        {(bookings || []).map((b) => {
          const cancelled = b.status === "cancelled";
          const canCancel = !cancelled && !hasStarted(b.event.date_time);
          return (
            <article key={b.id} className="flex flex-wrap items-center gap-4 rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-200">
              <div className="min-w-0 flex-1">
                <h3 className="text-lg font-bold">{b.event.name}</h3>
                <p className="text-sm text-slate-500">{b.event.venue} - {formatDateTime(b.event.date_time)}</p>
                <p className="mt-1 text-sm">{b.tickets} ticket(s) - <strong>{formatPrice(b.total_price)}</strong> - booked {formatDateTime(b.booked_at)}</p>
              </div>
              <span className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${cancelled ? "bg-slate-200 text-slate-600" : "bg-green-100 text-green-700"}`}>{b.status}</span>
              {canCancel && (
                <button onClick={() => cancel(b)} className="rounded-lg border border-red-300 px-4 py-2 text-sm font-semibold text-red-600 hover:bg-red-50">Cancel</button>
              )}
            </article>
          );
        })}
      </div>
    </div>
  );
}
