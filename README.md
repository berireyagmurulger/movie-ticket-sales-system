# Movie Ticket Sales System (v1.0)

A web-based movie ticket sales prototype developed for **CSE 305 – Software Engineering** at **Aydın Adnan Menderes University**.

## Team Members
- **Nazlıcan Keve** — `231805047`
- **Berire Yağmur Ulger** — `231805070`

## MVP Scope (v1.0)
- **US 1.1 — Registration and Login:** Customer registration with email/password validation, salted PBKDF2-SHA256 password hashing, persistent SQLite storage, login, and sign-out.
- **US 2.1 — Browse Movies:** View movie catalogue and detailed movie information.
- **US 2.2 — Select Date and Showtime:** Browse available screening dates and select a showtime/hall.
- **US 3.1 — Interactive Seat Selection:** View real-time seat availability per screening, select multiple free seats, enforce 5-minute temporary seat holds, and prevent duplicate/concurrent bookings.
- **US 3.2 — Payment and Digital Ticket:** Review checkout total and countdown timer, process simulated payment (success/failure) or cancellation, release seats on failure/cancellation/expiry, and generate persistent digital tickets.

## Prerequisites
- **Python 3.10+** (tested on Python 3.12 / 3.13)
- **Google Chrome** or **Microsoft Edge** (for Selenium WebDriver system tests)

## Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/nazlicankeve-lang/Movie-Ticket-Sales-System.git
   cd Movie-Ticket-Sales-System
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application
Start the FastAPI server with Uvicorn:
```bash
python -m uvicorn api:app --reload
```
Then open your browser at:
- **Web Application:** `http://127.0.0.1:8000`
- **Interactive API Docs (Swagger):** `http://127.0.0.1:8000/docs`

> Data is persisted locally in `movie_tickets.sqlite3` (created automatically on first run).

## Running Tests

### 1. Unit, Persistence, Mock & Non-Functional Tests (44 tests)
```bash
python -m unittest test_authentication.py test_movie_catalog.py test_persistence.py test_sprint2.py test_sprint3_unit_and_nfr.py -v
```

### 2. Automated System Tests (Selenium WebDriver)
Make sure Chrome or Edge is installed, then run:
```bash
python -m unittest test_system_selenium.py -v
```
To run Selenium in headless mode (without opening a visible browser window):
```powershell
$env:SELENIUM_HEADLESS="1"
python -m unittest test_system_selenium.py -v
```

## Project Structure
```text
Movie-Ticket-Sales-System/
├── api.py                             # FastAPI backend & static file hosting
├── authentication.py                  # Customer registration & login (SQLite + PBKDF2-SHA256)
├── movie_catalog_session_service.py   # Movie catalogue & screening session domain logic
├── seat_store.py                      # SQLite storage for seats, holds, bookings, payments, tickets
├── checkout_service.py                # Booking, hold expiry, simulated payment & ticketing service
├── static/                            # HTML, CSS, and JavaScript web frontend
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── css/style.css
│   └── js/ (auth.js, main.js, checkout.js)
├── test_authentication.py             # US 1.1 unit tests
├── test_movie_catalog.py              # US 2.1 & US 2.2 unit tests
├── test_sprint2.py                    # US 3.1 & US 3.2 unit tests
├── test_persistence.py                # Persistence, expiry & concurrency tests
├── test_sprint3_unit_and_nfr.py       # Boundary values, mock isolation, auth persistence & NFR tests
├── test_system_selenium.py            # End-to-end Selenium WebDriver system tests (ST-01..ST-11)
├── requirements.txt                   # Python dependencies
└── README.md                          # Build, run, and test instructions
```
