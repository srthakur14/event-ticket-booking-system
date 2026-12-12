import { useEffect, useState } from "react";
import { api } from "../api.js";
import { formatDateTime, formatPrice, toLocalInput } from "../lib/format.js";

const CATEGORIES = ["concert", "conference", "sports", "theatre"];
const EMPTY = { code: "", name: "", venue: "", category: "concert", date_time: "", price: "", seats_available: "" };
const input = "w-full rounded-lg border border-slate-300 px-3 py-2 text-sm";

export default function AdminPage() {
  const [events, setEvents] = useState([]);
  const [form, setForm] = useState(EMPTY);
  const [editingId, setEditingId] = useState(null);
  const [message, setMessage] = useState({ type: "", text: "" });

  const load = () => api.searchEvents({}).then(setEvents).catch((e) => setMessage({ type: "error", text: e.message }));
  useEffect(() => { load(); }, []);

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  async function run(action, successText) {
    try {
      await action();
      setMessage({ type: "ok", text: successText });
      await load();
      return true;
    } catch (err) {
      setMessage({ type: "error", text: err.message });
      return false;
    }
  }

  async function save(e) {
    e.preventDefault();
    const payload = {
      ...form,
      date_time: new Date(form.date_time).toISOString(),
      price: Number(form.price),
      seats_available: Number(form.seats_available),
    };
    const done = await run(
      () => (editingId ? api.updateEvent(editingId, payload) : api.createEvent(payload)),
      editingId ? "Event updated" : "Event created"
    );
    if (done) { setForm(EMPTY); setEditingId(null); }
  }

  function edit(event) {
    setEditingId(event.id);
    setForm({ ...event, date_time: toLocalInput(event.date_time) });
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function remove(event) {
    if (window.confirm(`Delete ${event.name}?`)) run(() => api.deleteEvent(event.id), "Event deleted");
  }

  function addSeats(event) {
    const answer = window.prompt(`How many seats to add to ${event.name}?`, "10");
    if (answer) run(() => api.addSeats(event.id, Number(answer)), "Seats added");
  }

  return (
    <div>
      <h2 className="text-3xl font-extrabold">Admin panel</h2>
      <form onSubmit={save} className="mt-4 grid gap-3 rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-200 sm:grid-cols-2 lg:grid-cols-4">
        <h3 className="font-bold sm:col-span-2 lg:col-span-4">{editingId ? "Edit event" : "Add a new event"}</h3>
        <input className={input} placeholder="Event code (unique)" required value={form.code} onChange={set("code")} />
        <input className={input} placeholder="Name" required value={form.name} onChange={set("name")} />
        <input className={input} placeholder="Venue" required value={form.venue} onChange={set("venue")} />
        <select className={input} value={form.category} onChange={set("category")}>
          {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <input className={input} type="datetime-local" required aria-label="Date and time" value={form.date_time} onChange={set("date_time")} />
        <input className={input} type="number" min="0" placeholder="Ticket price" required value={form.price} onChange={set("price")} />
        <input className={input} type="number" min="0" placeholder="Seats available" required value={form.seats_available} onChange={set("seats_available")} />
        <div className="flex gap-2">
          <button className="flex-1 rounded-lg bg-indigo-600 py-2 font-semibold text-white hover:bg-indigo-700">{editingId ? "Update" : "Add event"}</button>
          {editingId && <button type="button" onClick={() => { setEditingId(null); setForm(EMPTY); }} className="rounded-lg border border-slate-300 px-3 hover:bg-slate-50">Cancel</button>}
        </div>
      </form>

      {message.text && (
        <p role={message.type === "error" ? "alert" : "status"} className={`mt-4 rounded-lg px-4 py-2 ${message.type === "error" ? "bg-red-50 text-red-700" : "bg-green-50 text-green-800"}`}>{message.text}</p>
      )}

      <div className="mt-6 overflow-x-auto rounded-2xl bg-white shadow-sm ring-1 ring-slate-200">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-100 text-slate-600">
            <tr>{["Code", "Name", "Venue", "Date", "Price", "Seats", ""].map((h) => <th key={h} className="px-4 py-3 font-semibold">{h}</th>)}</tr>
          </thead>
          <tbody>
            {events.map((e) => (
              <tr key={e.id} className="border-t border-slate-100">
                <td className="px-4 py-3 font-mono">{e.code}</td>
                <td className="px-4 py-3">{e.name}</td>
                <td className="px-4 py-3">{e.venue}</td>
                <td className="px-4 py-3">{formatDateTime(e.date_time)}</td>
                <td className="px-4 py-3">{formatPrice(e.price)}</td>
                <td className="px-4 py-3">{e.seats_available}</td>
                <td className="whitespace-nowrap px-4 py-3 text-right">
                  <button onClick={() => addSeats(e)} className="mr-3 font-semibold text-indigo-600 hover:underline">+ Seats</button>
                  <button onClick={() => edit(e)} className="mr-3 font-semibold text-slate-700 hover:underline">Edit</button>
                  <button onClick={() => remove(e)} className="font-semibold text-red-600 hover:underline">Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {events.length === 0 && <p className="p-6 text-center text-slate-500">No upcoming events yet. Add one above.</p>}
      </div>
    </div>
  );
}
