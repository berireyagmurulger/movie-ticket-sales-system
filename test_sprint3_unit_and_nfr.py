import json
import os
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import MagicMock
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from authentication import AuthenticationService
from checkout_service import CheckoutService
from movie_catalog_session_service import build_default_system
from seat_store import SeatStore


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class TestSprint3BoundaryValues(unittest.TestCase):
    """Boundary value unit tests for authentication, seat selection, and hold expiry."""

    def setUp(self):
        self.auth = AuthenticationService()
        self.now = 1000.0
        self.store = SeatStore(":memory:", clock=lambda: self.now)
        self.system = build_default_system(self.store)
        self.checkout = CheckoutService(self.system)

    def tearDown(self):
        self.auth.close()
        self.store.close()

    def test_password_length_boundary(self):
        # 5 chars (below minimum of 6) -> rejected
        self.assertIsNone(self.auth.register("Ali", "ali@example.com", "12345"))
        # 6 chars (exact lower boundary) -> accepted
        customer = self.auth.register("Ali", "ali@example.com", "123456")
        self.assertIsNotNone(customer)

    def test_email_format_boundaries(self):
        for bad_email in ("@", "user@", "@domain.com", "user@domain", "a b@c.com"):
            self.assertIsNone(
                self.auth.register("Test User", bad_email, "secret123"),
                f"Expected invalid email {bad_email!r} to be rejected",
            )
        self.assertIsNotNone(self.auth.register("Test User", "a@b.co", "secret123"))

    def test_seat_count_and_label_boundaries(self):
        # 0 seats -> rejected
        self.assertIsNone(self.checkout.create_booking(1, []))
        # Out-of-range row/number boundaries -> rejected
        for invalid in (["A0"], ["A6"], ["D1"]):
            self.assertIsNone(self.checkout.create_booking(1, invalid))
        # All 15 valid seats in Hall A -> accepted
        all_15 = [f"{r}{n}" for r in ("A", "B", "C") for n in range(1, 6)]
        booking = self.checkout.create_booking(1, all_15)
        self.assertIsNotNone(booking)
        self.assertEqual(booking.total, 15 * 120)
        # No seats left -> next booking rejected
        self.assertIsNone(self.checkout.create_booking(1, ["A1"]))

    def test_hold_expiry_exact_boundary(self):
        booking = self.checkout.create_booking(1, ["A1"])
        self.assertIsNotNone(booking)
        # 1 second before expiry -> still held
        self.now += 299.0
        self.assertIsNone(self.checkout.create_booking(1, ["A1"]))
        # Exact expiry timestamp (300s) -> expired and seat released
        self.now += 1.0
        self.assertIsNotNone(self.checkout.create_booking(1, ["A1"]))


class TestSprint3MockIsolation(unittest.TestCase):
    """Unit tests isolating CheckoutService from SeatStore using unittest.mock."""

    def test_create_booking_delegates_to_mock_store(self):
        mock_store = MagicMock()
        mock_store.hold.return_value = True
        mock_store.booking_data.return_value = {
            "booking_id": "mock-id",
            "session_id": 1,
            "seat_ids": ["A1", "A2"],
            "total": 240,
            "status": "pending",
            "expires_at": 1300.0,
            "movie_title": "Interstellar",
            "date": "2026-12-16",
            "time": "18:30",
            "hall": "Hall A",
            "price": 120,
            "tickets": [],
        }

        system = build_default_system(store=mock_store)
        checkout = CheckoutService(system)
        booking = checkout.create_booking(1, [" a1 ", "a2"])

        self.assertIsNotNone(booking)
        self.assertEqual(booking.total, 240)
        self.assertEqual(booking.seat_ids, ["A1", "A2"])
        mock_store.hold.assert_called_once()
        # Verify labels were normalized before reaching storage
        passed_labels = mock_store.hold.call_args[0][3]
        self.assertEqual(passed_labels, ["A1", "A2"])

    def test_create_booking_returns_none_when_mock_store_rejects_hold(self):
        mock_store = MagicMock()
        mock_store.hold.return_value = False
        system = build_default_system(store=mock_store)
        checkout = CheckoutService(system)

        result = checkout.create_booking(1, ["A1"])
        self.assertIsNone(result)
        mock_store.booking_data.assert_not_called()

    def test_process_payment_calls_finish_with_expected_action(self):
        mock_store = MagicMock()
        mock_store.booking_data.return_value = {
            "booking_id": "b-1",
            "session_id": 1,
            "seat_ids": ["B1"],
            "total": 120,
            "status": "confirmed",
            "expires_at": 1300.0,
            "movie_title": "Interstellar",
            "date": "2026-12-16",
            "time": "18:30",
            "hall": "Hall A",
            "price": 120,
            "tickets": [{"ticket_id": "TICKET001", "seat_id": "B1"}],
        }
        system = build_default_system(store=mock_store)
        checkout = CheckoutService(system)

        booking = checkout.process_payment("b-1", True)
        self.assertEqual(booking.status, "confirmed")
        self.assertEqual(len(booking.tickets), 1)
        mock_store.finish.assert_called_once()
        self.assertEqual(mock_store.finish.call_args[0][0], "b-1")
        self.assertEqual(mock_store.finish.call_args[0][1], "confirmed")


class TestAuthPersistence(unittest.TestCase):
    """Verify DEF-01 fix: customer accounts persist across service restarts."""

    def test_registered_customer_survives_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "auth_test.sqlite3"
            auth1 = AuthenticationService(db_path)
            created = auth1.register("Nazlican Keve", "nazli@example.com", "pass123")
            self.assertIsNotNone(created)
            auth1.close()

            auth2 = AuthenticationService(db_path)
            try:
                logged_in = auth2.login("nazli@example.com", "pass123")
                self.assertIsNotNone(logged_in)
                self.assertEqual(logged_in.full_name, "Nazlican Keve")
            finally:
                auth2.close()


class TestNonFunctionalRequirements(unittest.TestCase):
    """Measurable Non-Functional Requirement (NFR) verification tests."""

    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.TemporaryDirectory()
        cls.db_path = Path(cls.temp_dir.name) / "nfr_test.sqlite3"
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
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        # Wait up to 10s for server startup
        deadline = time.time() + 10
        while time.time() < deadline:
            try:
                with urlopen(f"{cls.base_url}/movies", timeout=1) as resp:
                    if resp.status == 200:
                        return
            except Exception:
                time.sleep(0.2)
        cls.tearDownClass()
        raise RuntimeError("Test server failed to start within 10 seconds.")

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "server") and cls.server.poll() is None:
            cls.server.terminate()
            try:
                cls.server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                cls.server.kill()
        if hasattr(cls, "temp_dir"):
            cls.temp_dir.cleanup()

    def test_nfr01_api_response_time_under_500ms(self):
        """NFR-01 (Performance): Average < 200ms and max < 500ms across 20 requests."""
        endpoints = ["/movies", "/movies/1/sessions", "/sessions/1/seats"]
        durations_ms = []

        for _ in range(20):
            for ep in endpoints:
                start = time.perf_counter()
                with urlopen(f"{self.base_url}{ep}", timeout=2) as resp:
                    self.assertEqual(resp.status, 200)
                    resp.read()
                durations_ms.append((time.perf_counter() - start) * 1000.0)

        avg_ms = sum(durations_ms) / len(durations_ms)
        max_ms = max(durations_ms)
        print(f"\n[NFR-01 Performance] 60 requests -> avg={avg_ms:.2f}ms, max={max_ms:.2f}ms")
        self.assertLess(avg_ms, 200.0)
        self.assertLess(max_ms, 500.0)

    def test_nfr02_security_password_hashing_and_auth_control(self):
        """NFR-02 (Security): Passwords hashed with unique salts; invalid login returns 401."""
        for idx in (1, 2):
            payload = json.dumps({
                "full_name": f"User {idx}",
                "email": f"sec{idx}@example.com",
                "password": "SamePassword123",
            }).encode("utf-8")
            req = Request(
                f"{self.base_url}/auth/register",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(req, timeout=2) as resp:
                self.assertEqual(resp.status, 200)

        # Check database directly: no plaintext password, unique hashes & salts
        conn = sqlite3.connect(self.db_path)
        try:
            rows = conn.execute(
                "SELECT email, password_hash, salt FROM customers ORDER BY email"
            ).fetchall()
        finally:
            conn.close()

        self.assertEqual(len(rows), 2)
        for email, pw_hash, salt in rows:
            self.assertNotIn("SamePassword123", pw_hash)
            self.assertEqual(len(pw_hash), 64)  # SHA-256 hex digest
            self.assertEqual(len(salt), 32)     # 16 random bytes hex
        self.assertNotEqual(rows[0][1], rows[1][1])
        self.assertNotEqual(rows[0][2], rows[1][2])

        # Verify wrong password and nonexistent email both return HTTP 401 with same message
        details = []
        for email, pw in (("sec1@example.com", "WrongPass"), ("nobody@example.com", "WrongPass")):
            payload = json.dumps({"email": email, "password": pw}).encode("utf-8")
            req = Request(
                f"{self.base_url}/auth/login",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with self.assertRaises(HTTPError) as ctx:
                urlopen(req, timeout=2)
            self.assertEqual(ctx.exception.code, 401)
            body = json.loads(ctx.exception.read().decode("utf-8"))
            details.append(body["detail"])
        self.assertEqual(details[0], details[1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
