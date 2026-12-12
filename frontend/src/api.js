// Thin wrapper around fetch for the backend API. Keeps the JWT in localStorage.
const TOKEN_KEY = "token";

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (token) =>
  token ? localStorage.setItem(TOKEN_KEY, token) : localStorage.removeItem(TOKEN_KEY);

/** Turns the backend's error body into one readable sentence. */
function errorMessage(data, status) {
  if (typeof data?.detail === "string") return data.detail;
  if (Array.isArray(data?.detail)) {
    const first = data.detail[0];
    const field = first.loc?.[first.loc.length - 1];
    return `${field}: ${first.msg}`;
  }
  return `Request failed (${status})`;
}

async function request(path, { method = "GET", body, params } = {}) {
  const cleaned = Object.entries(params || {}).filter(([, v]) => v !== "" && v != null);
  const query = cleaned.length ? `?${new URLSearchParams(cleaned)}` : "";
  const token = getToken();
  const response = await fetch(`/api${path}${query}`, {
    method,
    headers: {
      ...(body && { "Content-Type": "application/json" }),
      ...(token && { Authorization: `Bearer ${token}` }),
    },
    body: body && JSON.stringify(body),
  });
  if (response.status === 204) return null;
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new Error(errorMessage(data, response.status));
  return data;
}

export const api = {
  register: (email, password) => request("/auth/register", { method: "POST", body: { email, password } }),
  login: (email, password) => request("/auth/login", { method: "POST", body: { email, password } }),
  me: () => request("/auth/me"),
  searchEvents: (filters) => request("/events/search", { params: filters }),
  createEvent: (event) => request("/events", { method: "POST", body: event }),
  updateEvent: (id, event) => request(`/events/${id}`, { method: "PUT", body: event }),
  deleteEvent: (id) => request(`/events/${id}`, { method: "DELETE" }),
  addSeats: (id, seats) => request(`/events/${id}/add-seats`, { method: "POST", body: { seats } }),
  book: (id, tickets) => request(`/events/${id}/book`, { method: "POST", body: { tickets } }),
  myBookings: () => request("/bookings/me"),
  cancelBooking: (id) => request(`/bookings/${id}/cancel`, { method: "POST" }),
};
