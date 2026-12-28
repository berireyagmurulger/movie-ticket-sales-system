# AYDIN ADNAN MENDERES UNIVERSITY
## CSE 305 – SOFTWARE ENGINEERING
### ASSIGNMENT #5 — Agile Process (MVP – Sprint #3)

**Project:** Movie Ticket Sales System  
**Release Tag:** `v1.0`  
**GitHub Repository:** https://github.com/nazlicankeve-lang/Movie-Ticket-Sales-System  
**Trello Board:** https://trello.com/b/D6CAGxf6/movie-ticket-sales-system  

**Team Members:**
- Nazlıcan Keve — `231805047`
- Berire Yağmur Ulger — `231805070`

---

## 1. Product Backlog & MVP Scope

Following the Sprint #2 review, all five core functional user stories (`US 1.1`, `US 2.1`, `US 2.2`, `US 3.1`, `US 3.2`) were functional, while three stabilization and quality gaps remained from the Sprint #2 retrospective and final release requirements: persistent customer storage, stronger input validation & sign-out usability, and comprehensive automated unit/system/non-functional testing.

### MVP Scope Definition & Justification
The **Minimum Viable Product (MVP — v1.0)** consists of the complete end-to-end customer ticket purchasing journey:
1. **US 1.1 — Registration and Login (5 SP)** — Required so customers can create persistent accounts and sign in securely.
2. **US 2.1 — Browse Movies (3 SP)** — Required to discover available films and details.
3. **US 2.2 — Select Date and Showtime (3 SP)** — Required to pick an available screening and hall.
4. **US 3.1 — Interactive Seat Selection (8 SP)** — Required to view live seat availability and temporarily hold seats without double-booking.
5. **US 3.2 — Payment and Digital Ticket (8 SP)** — Required to complete checkout (simulated), handle failure/cancellation, and generate persistent digital tickets.
6. **US 3.3 — Account Persistence, Validation & Sign-Out (5 SP, Sprint #3)** — Directly resolves the Sprint #2 remaining risk of in-memory accounts and enables complete end-to-end session switching.
7. **US 3.4 — Automated System & Non-Functional Verification + Release Packaging (7 SP, Sprint #3)** — Ensures MVP reliability via Selenium WebDriver tests, mock/boundary unit tests, NFR verification, README, and `v1.0` release.

**Excluded from MVP (Future Backlog):** Real payment gateway integration, email ticket delivery, refund workflows, and admin movie management panel — excluded because they require external third-party services outside the local course prototype scope.

---

## 2. Sprint #3 Goal, Backlog & Velocity Justification

### Sprint #3 Goal
Harden the integrated Movie Ticket Sales System into a release-ready `v1.0` MVP by persisting customer accounts in SQLite, fixing validation and sign-out defects, verifying all user stories with automated unit (boundary + mock), Selenium WebDriver system, and non-functional tests, and delivering complete user/setup documentation.

### Sprint #3 Backlog & Tasks
| Story ID | Story / Task | Acceptance Criteria | SP | Assignee | Status |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **US 3.3** | Persist customer accounts in SQLite, enforce email/password validation, add Sign Out button | Registered accounts survive server restart; invalid emails and passwords `< 6` chars are rejected; signed-in users can sign out from the navbar. | 5 | Berire Yağmur Ulger | Done |
| **US 3.4a** | Expand unit tests with boundary values, `unittest.mock` isolation, and measurable NFR tests | Boundary tests pass for password, email, seat count/labels, and hold expiry; `CheckoutService` tested with mocked `SeatStore`; NFR-01 (`< 500ms`) and NFR-02 (security) pass. | 3 | Berire Yağmur Ulger | Done |
| **US 3.4b** | Automate end-to-end system tests with Selenium WebDriver (`ST-01`–`ST-11`) & release `v1.0` | Every MVP story has ≥1 success and ≥1 failure automated test; `README.md`, `requirements.txt`, user manual, and `v1.0` tag are published. | 4 | Nazlıcan Keve | Done |
| **Total** | | | **12 SP** | | **12 / 12 Done** |

### Capacity & Velocity Justification
- **Sprint #1 Velocity:** `11 SP` (11 / 11 completed)
- **Sprint #2 Velocity:** `16 SP` (16 / 16 completed — noted as 5 SP above baseline and higher risk)
- **Average Previous Velocity:** `(11 + 16) / 2 = 13.5 SP`
- **Sprint #3 Commitment:** `12 SP`, intentionally kept slightly below the 13.5 SP average to leave buffer for defect fixes, Selenium automation, and demo preparation.

---

## 3. Trello Tracking, Burndown & Velocity Charts

**Trello Board URL:** https://trello.com/b/D6CAGxf6/movie-ticket-sales-system

> **[INSERT SCREENSHOT: Updated Trello Board showing Sprint #3 cards in Done]**

### Sprint #3 Burndown Data
| Milestone | Remaining SP |
| :--- | :---: |
| Sprint #3 Start | 12 |
| US 3.3 Completed (Persistence, Validation, Sign-Out) | 7 |
| US 3.4a Completed (Boundary, Mock & NFR Tests) | 4 |
| US 3.4b Completed (Selenium Tests, Docs & v1.0 Release) | 0 |

### All-Sprint Velocity Summary
| Sprint | Planned SP | Completed SP |
| :--- | :---: | :---: |
| Sprint #1 | 11 | 11 |
| Sprint #2 | 16 | 16 |
| Sprint #3 | 12 | 12 |

> **[INSERT CHARTS: Sprint #3 Burndown Chart & Sprint 1–3 Velocity Bar Chart]**

---

## 4. Final Increment & Short User Manual

### Installation & Execution Steps
1. Clone the repository and open the folder:
   ```bash
   git clone https://github.com/nazlicankeve-lang/Movie-Ticket-Sales-System.git
   cd Movie-Ticket-Sales-System
   ```
2. Install required Python packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Launch the application:
   ```bash
   python -m uvicorn api:app --reload
   ```
4. Open `http://127.0.0.1:8000` in a web browser.

### Short User Manual
1. **Create an Account & Sign In:** Click **Join Now**, fill in your full name, a valid email address, and a password (at least 6 characters), then click **Create Account**. On the Sign In page, enter your credentials to log in. Use **Sign Out** in the top bar whenever you want to switch accounts.
   > **[INSERT SCREENSHOT: Register & Sign In pages]**
2. **Browse Movies & Choose a Screening:** On the home page, click **View Details** on any movie card (`Interstellar`, `The Dark Knight`, or `Amelie`), pick an available date under **Available Days**, and click **Select** next to a showtime.
   > **[INSERT SCREENSHOT: Movie details, date & showtime selection]**
3. **Select Seats & Complete Payment:** Click one or more available seats in the interactive seat map and press **Continue to Checkout**. Review the selected seats, total price (`120 TRY` per seat), and 5-minute countdown timer. Choose **Successful Payment** (or **Failed Payment** / **Cancel**) and click **Confirm Demo Payment**.
   > **[INSERT SCREENSHOT: Seat map, checkout countdown, and generated digital tickets]**

---

## 5. Sprint #3 Review & Full Project Retrospective

### Sprint #3 Review
- **Completed:** `US 3.3` (persistent SQLite customer accounts, strict email/password validation, Sign Out UI) and `US 3.4` (boundary & mock unit tests, NFR-01/NFR-02 verification, Selenium WebDriver suite `ST-01`–`ST-11`, `README.md`, `requirements.txt`, `v1.0` tag).
- **Excluded:** Real payment gateway integration, email notifications, and admin panel remain out of scope for the local classroom MVP.

### Application of Sprint #2 Retrospective Improvements
| Sprint #2 Improvement Action | Applied in Sprint #3? | Evidence |
| :--- | :---: | :--- |
| Persist customer accounts instead of in-memory storage | **Yes** | `authentication.py` now persists accounts in `movie_tickets.sqlite3` (`DEF-01`). |
| Review sprint capacity against previous velocity | **Yes** | Sprint #3 committed 12 SP vs. 13.5 SP historical average. |
| Define acceptance tests systematically alongside code | **Yes** | Added `test_sprint3_unit_and_nfr.py` and `test_system_selenium.py` mapped to all 5 User Stories. |
| Record daily remaining points and task owners on Trello | **Yes** | Updated Sprint #3 cards with assignees and story points. |

### Overall Project Retrospective
- **What went well:** Clean modular Python/FastAPI architecture allowed smooth addition of SQLite persistence and automated tests without breaking Sprint 1–2 functionality (all 44 unit/NFR tests pass).
- **Challenges:** Setting up end-to-end browser automation required isolating test databases via the `MOVIE_DB_PATH` environment variable so repeated Selenium runs always start from a clean seat state.
- **Lessons learned:** Automated system tests catch UI state bugs (such as missing Sign Out controls) that backend-only unit tests miss.

---

## 6. Test Plan

- **Scope:** All 5 MVP user stories (`US 1.1`, `US 2.1`, `US 2.2`, `US 3.1`, `US 3.2`), data persistence, concurrency, and 2 non-functional requirements (Performance & Security).
- **Test Levels:**
  1. **Unit Testing:** Isolated testing of `AuthenticationService`, `CinemaSystem`, `CheckoutService`, and `SeatStore` (valid, invalid, boundary values, and mock isolation).
  2. **Integration / Persistence Testing:** SQLite persistence across restarts, hold expiration, and multi-threaded concurrent seat booking.
  3. **System Testing (End-to-End):** Automated browser testing of the complete running web application via Selenium WebDriver.
  4. **Non-Functional Testing:** Automated HTTP response-time benchmark and security verification.
- **Tools:** Python `unittest` (Python equivalent of JUnit 5), `unittest.mock` (Python equivalent of Mockito), **Selenium WebDriver** (Chrome/Edge), `uvicorn` + `FastAPI`, `sqlite3`.
- **Test Environment:** Windows 11, Python 3.12 / 3.13, FastAPI + Uvicorn local server (`127.0.0.1`), Chrome/Edge WebDriver, isolated temporary SQLite databases.
- **Responsibilities:**
  - **Berire Yağmur Ulger:** Unit tests (`test_authentication.py`, `test_sprint3_unit_and_nfr.py`), persistence & NFR tests, defect fixes (`DEF-01`, `DEF-02`, `DEF-03`).
  - **Nazlıcan Keve:** Selenium WebDriver system tests (`test_system_selenium.py`), test case documentation, traceability matrix, demo video.
- **Pass / Fail Criteria:** 100% of unit, persistence, NFR, and Selenium system tests must pass with zero critical or high-severity open defects.

---

## 7. Unit & Non-Functional Test Results

**Command:**
```bash
python -m unittest test_authentication.py test_movie_catalog.py test_persistence.py test_sprint2.py test_sprint3_unit_and_nfr.py -v
```
**Result:** **44 / 44 tests PASSED (`OK`)** in ~5.1 seconds.

### Highlights
- **Valid / Invalid / Boundary Values (`TestSprint3BoundaryValues`):**
  - Password length: `5` chars rejected, `6` chars accepted.
  - Email format: `@`, `user@`, `@domain.com`, `user@domain`, `a b@c.com` rejected; `a@b.co` accepted.
  - Seat count & labels: `0` seats, `A0`, `A6`, `D1`, and 16th seat rejected; all `15` seats (`A1`–`C5`) accepted (`1800 TRY`).
  - Hold expiry boundary: rejected at `t + 299s`, released at exact `t + 300s`.
- **Mock Isolation (`TestSprint3MockIsolation`):** `CheckoutService` tested against `unittest.mock.MagicMock` for `SeatStore`, verifying seat label normalization, `hold()`, and `finish()` calls without touching SQLite.
- **Non-Functional Requirements:**
  - **NFR-01 (Performance — Response Time):** Criterion: average `< 200 ms`, max `< 500 ms` across 60 requests (`/movies`, `/movies/1/sessions`, `/sessions/1/seats`). **Measured result:** `avg = 8.44 ms`, `max = 28.77 ms` → **PASS**.
  - **NFR-02 (Security — Password Storage & Auth Control):** Criterion: no plaintext passwords in SQLite, unique 16-byte random salt & 64-char PBKDF2-SHA256 hash per user, HTTP `401` with identical error message for wrong password and unknown email. **Measured result:** Verified directly in SQLite and via HTTP → **PASS**.

---

## 8. System Test Cases (Selenium WebDriver)

**Command:** `python -m unittest test_system_selenium.py -v`

| ID | Use case / Story | Steps and test data | Expected result | Actual result | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **ST-01** | US 1.1 – Register (Success) | Open `/register.html`, enter `"Berire Yagmur"`, `"berire@cinema.test"`, `"cinema123"`, click **Create Account**. | Account is created and browser redirects to `/login.html`. | Redirected to `/login.html` after showing success message. | Pass |
| **ST-02** | US 1.1 – Login & Sign Out (Success) | On `/login.html`, enter `"berire@cinema.test"` and `"cinema123"`, click **Sign In**; then click **Sign Out**. | Redirects to `/`, shows `"Welcome, Berire Yagmur"`; clicking **Sign Out** restores Sign In link. | Welcome message displayed and Sign Out restored login link. | Pass |
| **ST-03** | US 1.1 – Login (Failure) | On `/login.html`, enter `"berire@cinema.test"` and wrong password `"wrongpass"`, click **Sign In**. | `"Invalid email or password."` is shown and user stays on `/login.html`. | Error shown; URL remained `/login.html`. | Pass |
| **ST-04** | US 1.1 – Duplicate Register (Failure) | On `/register.html`, register again with `"berire@cinema.test"`. | `"Registration failed..."` error message is shown. | Error message displayed on `/register.html`. | Pass |
| **ST-05** | US 2.1 – Browse Movies (Success) | Open `/`, verify movie cards, click **View Details** on `"Interstellar"`. | 3 movies listed (`Interstellar`, `The Dark Knight`, `Amelie`); details show description, genre, duration, rating. | All 3 movies rendered and Interstellar details displayed. | Pass |
| **ST-06** | US 2.1 – Invalid Movie (Failure) | Request nonexistent movie endpoint `GET /movies/999`. | HTTP `404` `"Movie not found."` returned. | Returned HTTP `404`. | Pass |
| **ST-07** | US 2.2 – Select Date & Showtime (Success) | Select `Interstellar`, click available date button, click **Select** on `18:30 | Hall A`. | Status shows `"Screening selected: ... Hall A"` and seat map becomes visible. | Screening selected and 15-seat map opened. | Pass |
| **ST-08** | US 2.2 – Unavailable Session (Failure) | Check `Interstellar` showtimes in UI and send `POST /movies/1/select-session` with `session_id: 2`. | Unavailable `21:30` session is not shown in UI and API returns HTTP `400`. | `21:30` hidden in UI; API returned HTTP `400`. | Pass |
| **ST-09** | US 3.2 – Failed Payment (Failure) | Select seat `B1`, click **Continue to Checkout**, choose **Failed Payment**, click **Confirm Demo Payment**. | Shows `"Payment was not completed. Seats released..."`, no tickets issued, `B1` becomes selectable again. | Seat `B1` released and enabled; ticket section hidden. | Pass |
| **ST-10** | US 3.1 & US 3.2 – Book & Pay (Success) | Select seats `A1` and `A2`, click **Continue to Checkout** (`240 TRY`), choose **Successful Payment**, click **Confirm Demo Payment**. | 2 digital ticket cards generated with Ticket IDs, movie title, seat, and price. | 2 ticket cards rendered with unique Ticket IDs. | Pass |
| **ST-11** | US 3.1 – Occupied Seat (Failure) | After `ST-10`, inspect seat `A1` in the refreshed seat map. | Seat `A1` is disabled (`disabled=true`) and cannot be selected again. | Seat `A1` button disabled. | Pass |

> **[INSERT SCREENSHOT: Terminal output of `python -m unittest test_system_selenium.py -v` showing all tests OK]**

---

## 9. Defect Report

| Defect ID | Description | Severity | Steps to Reproduce | Status | Fix Commit |
| :--- | :--- | :---: | :--- | :---: | :--- |
| **DEF-01** | Registered customer accounts were stored only in memory (`dict`), causing all users to be lost after restarting the Uvicorn server. | High | 1. Register a user at `/register.html`. 2. Restart `uvicorn api:app`. 3. Attempt to log in with the registered email and password → `401 Invalid email or password`. | Fixed | `[PASTE COMMIT HASH AFTER PUSH]` |
| **DEF-02** | `AuthenticationService.register()` accepted malformed emails (e.g., `"@"`, `"user@"`) and passwords shorter than 6 characters. | Medium | 1. Call `POST /auth/register` with `email: "a@"` and `password: "1"`. 2. Registration succeeded instead of returning HTTP `400`. | Fixed | `[PASTE COMMIT HASH AFTER PUSH]` |
| **DEF-03** | Signed-in users had no **Sign Out** button in the navigation bar, preventing account switching without manually clearing `sessionStorage`. | Low | 1. Log in at `/login.html`. 2. Return to `/`. 3. Sign In and Join Now links are hidden with no Sign Out action available. | Fixed | `[PASTE COMMIT HASH AFTER PUSH]` |

---

## 10. Traceability Matrix

| Requirement / Story | Unit & Persistence Tests | System / NFR Tests |
| :--- | :--- | :--- |
| **US 1.1** — Registration & Login | `test_authentication.py`, `TestAuthPersistence`, `TestSprint3BoundaryValues` (password & email) | `ST-01`, `ST-02`, `ST-03`, `ST-04` |
| **US 2.1** — Browse Movies | `test_movie_catalog.py` (`test_list_movies`, `test_empty_movie_catalog`, `test_show_movie_details`, `test_invalid_movie_id`) | `ST-05`, `ST-06` |
| **US 2.2** — Select Date & Showtime | `test_movie_catalog.py` (`test_select_available_session`, `test_select_unavailable_session`, `test_invalid_session_input`, `test_nonexistent_session`) | `ST-07`, `ST-08` |
| **US 3.1** — Interactive Seat Selection | `test_sprint2.py` (`TestSeatSelection`), `test_persistence.py`, `TestSprint3BoundaryValues` (seats & hold expiry) | `ST-10`, `ST-11` |
| **US 3.2** — Payment & Digital Ticket | `test_sprint2.py` (`TestCheckout`), `test_persistence.py`, `TestSprint3MockIsolation` | `ST-09`, `ST-10` |
| **US 3.3** — Persistence, Validation & Sign-Out | `TestAuthPersistence`, `TestSprint3BoundaryValues` | `ST-01`, `ST-02` |
| **NFR-01** — Response Time (`< 500ms`) | — | `test_nfr01_api_response_time_under_500ms` |
| **NFR-02** — Password Hashing & Auth Security | — | `test_nfr02_security_password_hashing_and_auth_control` |

---

## 11. Demo Video Checklist (5–10 Minutes)
1. **Intro (0:30):** Show GitHub repo (`v1.0` tag) and start the app (`python -m uvicorn api:app --reload`).
2. **Manual App Walkthrough (3:00):** Register → Sign In → Sign Out → Sign In → Browse Movies → Pick Date & Showtime → Select Seats → Failed Payment (show seats released) → Successful Payment (show digital tickets & occupied seats).
3. **Unit & NFR Tests (1:30):** Run `python -m unittest test_authentication.py test_movie_catalog.py test_persistence.py test_sprint2.py test_sprint3_unit_and_nfr.py -v` and highlight `44 tests OK` + NFR-01 response time output.
4. **Live Selenium System Tests (2:00):** Run `python -m unittest test_system_selenium.py -v` (visible browser mode) so the grader watches Chrome/Edge execute all scenarios automatically and finish with `OK`.
