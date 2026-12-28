"""
Automated System Tests using Selenium WebDriver (CSE 305 - Assignment #5).

Covers all 5 MVP User Stories (US 1.1, US 2.1, US 2.2, US 3.1, US 3.2),
with at least one successful and one unsuccessful scenario per story.

Run:
    python -m unittest test_system_selenium.py -v

Optional headless mode:
    $env:SELENIUM_HEADLESS="1"; python -m unittest test_system_selenium.py -v
"""

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _create_driver():
    headless = os.environ.get("SELENIUM_HEADLESS", "0") == "1"
    try:
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1280,900")
        return webdriver.Chrome(options=options)
    except Exception:
        options = webdriver.EdgeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1280,900")
        return webdriver.Edge(options=options)


class TestMovieTicketSystemSelenium(unittest.TestCase):
    """End-to-end Selenium WebDriver system tests (ST-01 through ST-11)."""

    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.TemporaryDirectory()
        cls.db_path = Path(cls.temp_dir.name) / "selenium_test.sqlite3"
        cls.port = _find_free_port()
        cls.base_url = f"http://127.0.0.1:{cls.port}"

        env = os.environ.copy()
        env["MOVIE_DB_PATH"] = str(cls.db_path)

        cls.server = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "api:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(cls.port),
            ],
            cwd=str(Path(__file__).parent),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )

        deadline = time.time() + 25
        started = False
        while time.time() < deadline:
            if cls.server.poll() is not None:
                output = cls.server.stdout.read() if cls.server.stdout else ""
                cls.tearDownClass()
                raise RuntimeError(f"Local FastAPI server exited early:\n{output}")
            try:
                with urlopen(f"{cls.base_url}/movies", timeout=1) as resp:
                    if resp.status == 200:
                        started = True
                        break
            except Exception:
                time.sleep(0.25)

        if not started:
            cls.tearDownClass()
            raise RuntimeError("Local FastAPI server did not start within 25 seconds.")

        try:
            cls.driver = _create_driver()
        except Exception:
            cls.tearDownClass()
            raise
        cls.wait = WebDriverWait(cls.driver, 10)

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "driver") and cls.driver is not None:
            cls.driver.quit()
        if hasattr(cls, "server") and cls.server.poll() is None:
            cls.server.terminate()
            try:
                cls.server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                cls.server.kill()
        if hasattr(cls, "temp_dir"):
            try:
                cls.temp_dir.cleanup()
            except OSError:
                pass

    def _safe_click(self, element):
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center', behavior: 'instant'});",
            element,
        )
        time.sleep(0.15)
        try:
            element.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", element)

    def _select_interstellar_screening(self):
        self.driver.get(self.base_url)
        self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".movie-card")))
        first_details_btn = self.driver.find_element(By.CSS_SELECTOR, ".movie-card button")
        self._safe_click(first_details_btn)

        date_btn = self.wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "#screeningDates .btn-date"))
        )
        self._safe_click(date_btn)

        select_btn = self.wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "#sessions .session button"))
        )
        self._safe_click(select_btn)

        self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "#seatMap .seat-button")))

    def _find_seat_button(self, seat_label: str):
        buttons = self.driver.find_elements(By.CSS_SELECTOR, "#seatMap .seat-button")
        for btn in buttons:
            if btn.text.strip() == seat_label:
                return btn
        raise AssertionError(f"Seat button {seat_label} not found.")

    # ------------------------------
    # US 1.1 — Registration & Login
    # ------------------------------

    def test_01_st01_register_success_and_login_success(self):
        """ST-01 / ST-02 (US 1.1 - Success): Register new user, sign in, verify navbar greeting, sign out."""
        self.driver.get(f"{self.base_url}/register.html")
        self.driver.find_element(By.ID, "fullName").send_keys("Berire Yagmur")
        self.driver.find_element(By.ID, "email").send_keys("berire@cinema.test")
        self.driver.find_element(By.ID, "password").send_keys("cinema123")
        self.driver.find_element(By.CSS_SELECTOR, "#registerForm button[type='submit']").click()

        self.wait.until(EC.url_contains("/login.html"))

        self.driver.find_element(By.ID, "email").send_keys("berire@cinema.test")
        self.driver.find_element(By.ID, "password").send_keys("cinema123")
        self.driver.find_element(By.CSS_SELECTOR, "#loginForm button[type='submit']").click()

        welcome = self.wait.until(EC.visibility_of_element_located((By.ID, "welcomeUser")))
        self.assertIn("Welcome, Berire Yagmur", welcome.text)

        # Verify DEF-03 Sign Out button
        logout_btn = self.wait.until(EC.element_to_be_clickable((By.ID, "logoutButton")))
        logout_btn.click()
        self.wait.until(EC.visibility_of_element_located((By.ID, "loginLink")))

    def test_02_st03_login_wrong_password_fails(self):
        """ST-03 (US 1.1 - Failure): Login with wrong password shows error and stays on login page."""
        self.driver.get(f"{self.base_url}/login.html")
        self.driver.find_element(By.ID, "email").send_keys("berire@cinema.test")
        self.driver.find_element(By.ID, "password").send_keys("wrongpass")
        self.driver.find_element(By.CSS_SELECTOR, "#loginForm button[type='submit']").click()

        msg = self.wait.until(
            lambda d: d.find_element(By.ID, "authMessage").text
            if "Invalid" in d.find_element(By.ID, "authMessage").text
            else False
        )
        self.assertIn("Invalid email or password", msg)
        self.assertIn("/login.html", self.driver.current_url)

    def test_03_st04_duplicate_registration_fails(self):
        """ST-04 (US 1.1 - Failure): Registering with an already used email shows error."""
        self.driver.get(f"{self.base_url}/register.html")
        self.driver.find_element(By.ID, "fullName").send_keys("Duplicate User")
        self.driver.find_element(By.ID, "email").send_keys("berire@cinema.test")
        self.driver.find_element(By.ID, "password").send_keys("another123")
        self.driver.find_element(By.CSS_SELECTOR, "#registerForm button[type='submit']").click()

        msg = self.wait.until(
            lambda d: d.find_element(By.ID, "authMessage").text
            if "failed" in d.find_element(By.ID, "authMessage").text.lower()
            else False
        )
        self.assertIn("Registration failed", msg)

    # ------------------------------
    # US 2.1 — Browse Movies
    # ------------------------------

    def test_04_st05_browse_movies_and_view_details_success(self):
        """ST-05 (US 2.1 - Success): Home page lists all 3 movies and displays selected movie details."""
        self.driver.get(self.base_url)
        cards = self.wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, ".movie-card"))
        self.assertEqual(len(cards), 3)

        titles = [c.find_element(By.TAG_NAME, "h3").text for c in cards]
        self.assertEqual(titles, ["Interstellar", "The Dark Knight", "Amelie"])

        self._safe_click(cards[0].find_element(By.TAG_NAME, "button"))
        selected_text = self.wait.until(
            lambda d: d.find_element(By.ID, "selectedMovie").text
            if "wormhole" in d.find_element(By.ID, "selectedMovie").text.lower()
            else False
        )
        self.assertIn("Interstellar", selected_text)

    def test_05_st06_nonexistent_movie_returns_404(self):
        """ST-06 (US 2.1 - Failure): Requesting nonexistent movie ID returns 404 Movie not found."""
        with self.assertRaises(HTTPError) as ctx:
            urlopen(f"{self.base_url}/movies/999", timeout=2)
        self.assertEqual(ctx.exception.code, 404)

    # ------------------------------
    # US 2.2 — Select Date & Showtime
    # ------------------------------

    def test_06_st07_select_date_and_showtime_success(self):
        """ST-07 (US 2.2 - Success): Selecting available date & screening opens seat selection."""
        self._select_interstellar_screening()
        msg = self.driver.find_element(By.ID, "message").text
        self.assertIn("Screening selected:", msg)
        self.assertIn("Hall A", msg)
        self.assertFalse(self.driver.find_element(By.ID, "seatSection").get_attribute("hidden"))

    def test_07_st08_unavailable_session_hidden_and_rejected(self):
        """ST-08 (US 2.2 - Failure): Unavailable session (21:30, ID 2) is not listed and rejected by API."""
        self.driver.get(self.base_url)
        self._safe_click(self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".movie-card button"))))
        self._safe_click(self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#screeningDates .btn-date"))))
        self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "#sessions .session")))

        sessions_text = self.driver.find_element(By.ID, "sessions").text
        self.assertIn("18:30", sessions_text)
        self.assertNotIn("21:30", sessions_text)

        req = Request(
            f"{self.base_url}/movies/1/select-session",
            data=json.dumps({"session_id": 2}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as ctx:
            urlopen(req, timeout=2)
        self.assertEqual(ctx.exception.code, 400)

    # ------------------------------
    # US 3.1 & US 3.2 — Seat Selection, Payment, Cancellation & Digital Tickets
    # ------------------------------

    def test_08_st09_failed_payment_releases_seats(self):
        """ST-09 (US 3.2 - Failure): Failed demo payment releases held seats and issues no tickets."""
        self._select_interstellar_screening()

        seat_b1 = self._find_seat_button("B1")
        self._safe_click(seat_b1)
        self._safe_click(self.driver.find_element(By.ID, "reserveButton"))

        self.wait.until(EC.visibility_of_element_located((By.ID, "checkoutSection")))
        Select(self.driver.find_element(By.ID, "demoResult")).select_by_value("failure")
        self._safe_click(self.driver.find_element(By.ID, "payButton"))

        seat_msg = self.wait.until(
            lambda d: d.find_element(By.ID, "seatMessage").text
            if "not completed" in d.find_element(By.ID, "seatMessage").text.lower()
            else False
        )
        self.assertIn("Seats released", seat_msg)
        self.assertTrue(self.driver.find_element(By.ID, "ticketSection").get_attribute("hidden"))
        self.assertTrue(self._find_seat_button("B1").is_enabled())

    def test_09_st10_successful_payment_issues_tickets_and_locks_seats(self):
        """ST-10 / ST-11 (US 3.1 & US 3.2 - Success & Failure): Confirm payment -> tickets shown -> sold seat disabled."""
        self._select_interstellar_screening()

        self._safe_click(self._find_seat_button("A1"))
        self._safe_click(self._find_seat_button("A2"))
        self.assertIn("A1", self.driver.find_element(By.ID, "selectedSeats").text)
        self.assertIn("A2", self.driver.find_element(By.ID, "selectedSeats").text)

        self._safe_click(self.driver.find_element(By.ID, "reserveButton"))
        summary = self.wait.until(EC.visibility_of_element_located((By.ID, "checkoutSummary")))
        self.assertIn("240 TRY", summary.text)

        Select(self.driver.find_element(By.ID, "demoResult")).select_by_value("success")
        self._safe_click(self.driver.find_element(By.ID, "payButton"))

        self.wait.until(EC.visibility_of_element_located((By.ID, "ticketSection")))
        tickets = self.driver.find_elements(By.CSS_SELECTOR, "#ticketList .ticket-card")
        self.assertEqual(len(tickets), 2)
        self.assertIn("Ticket ID:", tickets[0].text)
        self.assertIn("Interstellar", tickets[0].text)

        # ST-11 (US 3.1 - Failure): Sold seat A1 must now be disabled and unselectable
        seat_a1_after = self._find_seat_button("A1")
        self.assertFalse(seat_a1_after.is_enabled())


if __name__ == "__main__":
    unittest.main(verbosity=2)
