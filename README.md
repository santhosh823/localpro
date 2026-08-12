# LocalPro — Local Services Marketplace (Django)

A Django implementation of the local services marketplace problem statement:
connect local service providers (electricians, plumbers, tutors, etc.) with
customers, letting users search, book services, and leave ratings and reviews.

## Features

- **Two-section login (`/login/`)** — one page with a Customer tab and a
  Worker tab. Each logs in against the same `User` model; LocalPro tells
  them apart via a `CustomerProfile` (customer) or a linked `Provider`
  record (worker) and blocks cross-login with a friendly error.
- **Customer sign up (`/register/customer/`)** — collects name, username,
  email, phone and location, then creates the account and logs the
  customer straight in.
- **Worker sign up (`/register/worker/`)** — collects the same basic
  details plus work details (trade/category, service area, years of
  experience, hourly rate, bio) and creates a linked `Provider` listing
  that immediately shows up on the marketplace board.
- **Search & filter** — keyword search across name/skill/area, category filter,
  sort by rating / reviews / price (all server-side, via GET query params).
- **Category board** — browse by trade (Electrician, Plumber, Tutor, Carpenter,
  Cleaner, AC Repair, Painter, Appliance Repair).
- **Provider detail page** — tabs for Details / Reviews / Book.
- **Booking** — pick a day + time slot, submit contact details, get a
  confirmed ticket with a generated booking ID (`BK-1001`, etc.).
- **Reviews** — star rating (1–5) + comment, instantly recalculates the
  provider's average rating (computed in the DB with `Avg`/`Count`).
- **My Bookings** — session-based (no login required) list of everything
  booked in the current browser session, with cancel.
- **Django admin** — full CRUD over Categories, Providers, Reviews and
  Bookings at `/admin/`, with inline reviews/bookings on each provider.

## Project layout

```
dispatch/
├── manage.py
├── requirements.txt
├── dispatch/              # project settings, urls, wsgi/asgi
└── marketplace/            # the app
    ├── models.py           # Category, Provider, Review, Booking
    ├── views.py            # home, provider_detail, my_bookings, cancel_booking
    ├── forms.py            # ReviewForm, BookingForm
    ├── admin.py
    ├── urls.py
    ├── migrations/
    ├── management/commands/seed_data.py   # demo data loader
    ├── templatetags/marketplace_extras.py # category icons, star rendering
    ├── templates/marketplace/
    │   ├── base.html
    │   ├── home.html
    │   ├── provider_detail.html
    │   └── my_bookings.html
    └── static/marketplace/css/style.css
```

## Setup

```bash
# 1. Create and activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Apply migrations
cd dispatch
python manage.py migrate

# 4. Load demo data (10 providers across 8 categories, with seed reviews)
python manage.py seed_data

# 5. (Optional) create an admin login
python manage.py createsuperuser

# 6. Run the dev server
python manage.py runserver
```

Then open:
- `http://127.0.0.1:8000/` — the marketplace
- `http://127.0.0.1:8000/admin/` — Django admin

## Notes

- Booking/review data lives in SQLite (`db.sqlite3`) by default — swap the
  `DATABASES` setting in `dispatch/settings.py` for Postgres/MySQL in
  production.
- "My Bookings" is tracked via the Django session (no user accounts needed
  for this demo). Add `django.contrib.auth` login if you want bookings tied
  to real customer accounts instead.
- `SECRET_KEY` and `DEBUG=True` in `settings.py` are for local development
  only — replace them before deploying.
