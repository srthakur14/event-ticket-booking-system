import { useState } from "react";
import { api } from "../api.js";
import { formatPrice } from "../lib/format.js";

/** Lets the user choose how many tickets to book for one event. */
export default function BookModal({ event, onClose, onBooked }) {
  const [tickets, setTickets] = useState(1);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function confirm() {
    setError("");
    setBusy(true);
    try {
      await api.book(event.id, Number(tickets));
      onBooked();
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  }

  return (
    <div className="fixed inset-0 z-20 flex items-center justify-center bg-black/50 p-4" role="dialog" aria-modal="true">
      <div className="w-full max-w-sm rounded-2xl bg-white p-6 shadow-xl">
        <h3 className="text-xl font-bold">Book {event.name}</h3>
        <p className="mt-1 text-sm text-slate-500">{event.seats_available} seats left - {formatPrice(event.price)} each</p>
        <label className="mt-4 block text-sm font-medium">
          Number of tickets
          <input type="number" min="1" max={event.seats_available} value={tickets} onChange={(e) => setTickets(e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2" />
        </label>
        <p className="mt-3 text-lg font-semibold">Total: {formatPrice(event.price * (Number(tickets) || 0))}</p>
        {error && <p role="alert" className="mt-3 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}
        <div className="mt-5 flex gap-3">
          <button onClick={onClose} className="flex-1 rounded-lg border border-slate-300 py-2 hover:bg-slate-50">Cancel</button>
          <button onClick={confirm} disabled={busy} className="flex-1 rounded-lg bg-indigo-600 py-2 font-semibold text-white hover:bg-indigo-700 disabled:opacity-60">
            {busy ? "Booking..." : "Confirm"}
          </button>
        </div>
      </div>
    </div>
  );
}
