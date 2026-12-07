# Event Ticketing

> Project #74 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A compact event ticketing app: publish events, sell tickets with capacity limits, issue unique codes and check guests in at the door.

## Features

- Event listing with date, venue, price and remaining seats
- Capacity-aware ticket sales
- Unique ticket code per order
- Door check-in by code
- Revenue and tickets-sold dashboard

## Run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Data is stored in `app.db` (SQLite) next to the code.

## Routes

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Dashboard |
| GET | `/t/events/` | List Events |
| GET/POST | `/t/events/new` | Create Event |
| GET/POST | `/t/events/<id>/edit` | Edit Event |
| POST | `/t/events/<id>/delete` | Delete Event |
| GET | `/t/tickets/` | List Tickets |
| GET/POST | `/t/tickets/new` | Create Ticket |
| GET/POST | `/t/tickets/<id>/edit` | Edit Ticket |
| POST | `/t/tickets/<id>/delete` | Delete Ticket |
| GET | `/events` | Event list |
| POST | `/events/<id>/buy` | Buy |
| GET/POST | `/check-in` | Door check-in |

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `app.py` | App spec, custom routes and business rules |
| `kit.py` | Shared dashboard, CRUD screens, validation and UI |
| `test_app.py` | Tests |
| `requirements.txt` | Flask |

## How it works

Ticket sales are guarded by a single query that sums sold seats for the event. Codes come from `uuid4`, and check-in is a one-way status change, so a code cannot be used twice.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 4: Full Stack & Impact.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/event-ticketing)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t event-ticketing .
docker run -p 8000:8000 -e PORT=8000 event-ticketing
```
