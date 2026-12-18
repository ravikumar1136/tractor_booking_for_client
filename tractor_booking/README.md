# 🚜 Tractor Booking Website

Customer-ku tractor book panna, Owner (unga Appa)-ku mobile-la eppo வேணும்னாலும் bookings பாக்க/confirm பண்ண website.

## What's inside

- **Frontend**: Django templates + plain HTML/CSS/JS (`bookings/static/`, `bookings/templates/`)
- **Backend**: Python Django
- **Database**: SQLite (a real SQL database, needs zero setup — file `db.sqlite3` gets created automatically)

## Features built in

- Home page: tractor photo, name, work types, rate/hour & rate/acre, contact number, village
- Tractor page shows booking requests for the next 30 days.
- Booking form: customer name, phone, village, work type, **Field Type dropdown (Rotator / Hooks - கொக்கி)**, acres, date, time slot
- Unlimited booking: multiple customers can book the same tractor for the same date and time slot. The owner can review and manage every request from the dashboard.
- Owner dashboard (works great on mobile phone): list of all bookings, filter by Pending/Confirmed/Cancelled, one-tap Confirm/Cancel buttons
- When owner taps **Confirm**, an SMS is automatically sent to the customer
- Supports multiple tractors (each has its own separate calendar/bookings)
- Payment kept simple: "Cash on service" (mentioned in booking flow) — online payment easy to add later

## 1. Setup (do this once)

You need Python 3.10+ installed on your computer.

```bash
cd tractor_booking
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Create the database tables

```bash
python manage.py makemigrations
python manage.py migrate
```

## 3. Create the owner (your dad's) login

```bash
python manage.py createsuperuser
```
Enter a username and password — this is what your dad will use to log in to `/owner/login/`.

## 4. Add your tractor(s)

Run the server (see step 5), then go to **http://127.0.0.1:8000/admin/**, log in with the
superuser account, and add a **Tractor**: name, photo, work types (comma separated,
e.g. `ploughing,leveling,harvesting`), rates, contact number, village.

## 5. Run the website

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser — that's the customer-facing site.
Owner logs in at **http://127.0.0.1:8000/owner/login/** then sees the dashboard at **/owner/**.

## 6. Turn on real SMS (important!)

Right now SMS messages are only **printed to the terminal** (safe for testing, doesn't cost
anything). To send real SMS to customers when owner confirms a booking:

1. Sign up with an SMS provider that supports Tamil Nadu numbers — e.g.
   [Fast2SMS](https://www.fast2sms.com/), MSG91, or Twilio.
2. Open `tractor_booking/settings.py`, find `SMS_PROVIDER` and set it to `"fast2sms"` (or
   `"twilio"`), then paste in your `SMS_API_KEY`.
3. That's it — `bookings/utils.py` already has the code to call these providers.

## 7. Putting it online (so customers can access it from anywhere)

For a small local business site, cheap/easy options:
- **PythonAnywhere** (free tier available, easiest for Django beginners)
- **Railway** or **Render** (small monthly cost, very simple deploy)

Before going live: in `tractor_booking/settings.py`, set `DEBUG = False` and change
`SECRET_KEY` to a new random value.

## Folder map

```
tractor_booking/
  manage.py
  tractor_booking/       -> project settings, urls
  bookings/
    models.py            -> Tractor & Booking (database tables)
    views.py              -> all the page logic (booking, availability check, owner actions)
    forms.py              -> the booking form fields
    utils.py              -> SMS sending
    templates/bookings/   -> all HTML pages
    static/bookings/      -> CSS + JS
```

## Adding more tractors later

Just add more rows in the Admin panel (`/admin/`) under **Tractors** — the whole site
(calendar, booking form, owner dashboard) automatically handles each tractor separately,
no code changes needed.
