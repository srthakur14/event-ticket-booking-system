# TicketNest - Event Ticket Booking System

A full-stack event ticket booking application built as a TDD kata for the Incubyte Software Craftsperson Apprentice assessment.

Users can register, log in, search upcoming events, book tickets and cancel bookings. Admins can add, update and delete events and add seats.

- **Backend:** Python, FastAPI, SQLAlchemy, SQLite (file database), JWT authentication
- **Frontend:** React (Vite), Tailwind CSS, HTML5/CSS3
- **Tests:** pytest (41 tests) covering auth, events, search, booking and cancellation rules

## Screenshots

| Login / Register | Events with search |
|---|---|
| ![Login](docs/screenshots/login.png) | ![Events](docs/screenshots/events.png) |

| Booking tickets | My Bookings |
|---|---|
| ![Booking](docs/screenshots/booking.png) | ![My Bookings](docs/screenshots/my-bookings.png) |

| Admin panel |
|---|
| ![Admin](docs/screenshots/admin.png) |

## Features

**Users**
- Register and log in (JWT token based)
- View upcoming events, sorted by date
- Search by name, venue, category, date range and price range
- Book a chosen number of tickets (the Book button is disabled for sold-out or started events)
- "My Bookings" page with a Cancel button on bookings that can still be cancelled

**Admins**
- Add, edit and delete events
- Add seats to an event

## Business rules (all covered by tests)

- Event codes are unique; a duplicate on create or update is rejected with `409`.
- Ticket count must be a whole number of at least 1 and not more than the seats available; otherwise the request is rejected and seats do not change.
- Past events cannot be booked.
- A booking stores user, event, tickets, total price (price at booking time x tickets), booking time and status (`confirmed` / `cancelled`).
- Only the user who made a booking can cancel it, only before the event starts, and only once. Cancelling returns the tickets to the event.
- An event that already has bookings cannot be deleted.

## API

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/api/auth/register` | Public | Create an account |
| POST | `/api/auth/login` | Public | Get a JWT token |
| GET | `/api/auth/me` | Logged in | Current user (used by the frontend) |
| GET | `/api/events` | Logged in | List upcoming events |
| GET | `/api/events/search` | Logged in | Filter by `name`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price` |
| POST | `/api/events` | Admin | Add an event |
| PUT | `/api/events/:id` | Admin | Update an event |
| DELETE | `/api/events/:id` | Admin | Delete an event |
| POST | `/api/events/:id/add-seats` | Admin | Add seats, body `{ "seats": 50 }` |
| POST | `/api/events/:id/book` | Logged in | Book tickets, body `{ "tickets": 2 }` |
| GET | `/api/bookings/me` | Logged in | My bookings |
| POST | `/api/bookings/:id/cancel` | Owner | Cancel a booking |

Interactive API docs are available at `http://127.0.0.1:8000/docs` while the backend is running.

## Running locally

You need **Python 3.10+** and **Node.js 18+**.

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
ADMIN_EMAIL=you@example.com uvicorn app.main:create_app --factory --reload
```

The API runs on `http://127.0.0.1:8000`. The SQLite database file (`tickets.db`) is created automatically.

**Becoming an admin:** whoever registers with the email set in `ADMIN_EMAIL` becomes an admin. Register with that email in the app.

Optional environment variables:

| Variable | Purpose | Default |
|---|---|---|
| `ADMIN_EMAIL` | Email that gets admin rights on registration | none |
| `JWT_SECRET` | Secret used to sign tokens | random on every start |
| `DATABASE_URL` | Database connection string | `sqlite:///./tickets.db` |

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. In development, Vite forwards `/api` requests to the backend, so no CORS setup is needed.

## Tests

```bash
cd backend
source .venv/bin/activate
python -m pytest -v
```

Each test uses its own temporary SQLite database, so tests do not affect each other or the real data.

### Test report

The full output of the test run is saved in [`docs/test-report.txt`](docs/test-report.txt). Summary of the latest run:

| Area | Tests |
|---|---|
| Authentication (register, login, current user) | 8 |
| Events (CRUD, admin guard, unique code, search) | 19 |
| Bookings (booking rules, cancellation, add seats, delete guard) | 17 |
| **Total** | **44 passed** |

**Red-Green example (GET /api/events/:id):** the tests were written first and failed, then the endpoint made them pass.

![Red: failing tests](docs/screenshots/red.png)
![Green: passing tests](docs/screenshots/green.png)

## Project structure

```
.
├── backend/
│   ├── app/
│   │   ├── main.py        # app factory, wires everything together
│   │   ├── auth.py        # register / login / me
│   │   ├── events.py      # event CRUD, search, add-seats
│   │   ├── bookings.py    # booking, my bookings, cancel
│   │   ├── deps.py        # shared dependencies: DB session, current user, admin guard
│   │   ├── security.py    # password hashing, JWT
│   │   ├── models.py      # SQLAlchemy models
│   │   ├── schemas.py     # request/response validation
│   │   └── database.py
│   └── tests/
├── frontend/
│   └── src/
│       ├── api.js         # all backend calls in one place
│       ├── AuthContext.jsx
│       ├── pages/         # Auth, Events, MyBookings, Admin
│       └── components/    # BookModal
├── docs/                  # screenshots and test report
└── prompts/               # AI chat history
```

## Design decisions

- **App factory (`create_app`)** so tests can create an app with an isolated database.
- **Atomic seat updates:** seats are reduced with a single `UPDATE ... WHERE seats_available >= n` statement, so two people can never book the same last seat.
- **Price snapshot:** the booking stores the total price at booking time, so later price changes do not alter old bookings.
- **UTC everywhere:** dates are stored as UTC and returned with a UTC marker; the browser shows them in local time.
- **Small modules with one job** (routers, dependencies, security, schemas) to keep the code easy to read and test.

## Known limitations

- No frontend tests yet (the backend is fully tested; the UI was checked manually).
- No pagination on event lists.
- Not deployed and no CI pipeline yet.

## My AI Usage

Tools used: Claude (Anthropic). I used Claude to help build this Event Ticket Booking System project, including generating code  planning, coding, testing, and troubleshooting.

How I used it:

I used Claude to help me build the Event Ticket Booking System for the Incubyte Software Craftsperson Apprentice assessment.
Claude helped generate and explain code for the Python/FastAPI backend, the React (Vite) frontend, and the automated tests. The project uses SQLite for data storage and JWT-based authentication.
I used Claude’s help to work through implementation and troubleshooting questions. I ran the application and tests on my own computer and checked the results.
I followed a Red–Green TDD workflow for three test/implementation cycles: I observed the tests fail first (Red), then pass after implementing the feature (Green). The final test run passed all 44 tests. I attached a screenshot of the test results.
Honest notes about my process:

Claude generated substantial parts of the code. I ran and tested the project, and I am continuing to study how it works so I can explain it in the interview.
The test screenshot shows the result of my own test run. My Git history and any Co-authored-by trailers are described only as they actually appear in the repository.
Reflection: Claude helped me make progress more quickly and gave me explanations when I got stuck. The Red–Green cycles helped me understand how tests can guide implementation: first a test shows the missing behaviour, then the code makes it pass. Running 44 tests gave me a way to check that the backend features work together. Next time, I would keep reviewing each change carefully and make small, regular commits so the project history is easy to follow.

The complete, unedited Claude chat history is included in the prompts/ folder.