import unittest
import tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from seat_store import SeatStore
from movie_catalog_session_service import build_default_system
from checkout_service import CheckoutService


class TestPersistentCheckout(unittest.TestCase):
    def setUp(self):
        self.now = 1000.0
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "test.sqlite3"
        self.store = SeatStore(self.path, clock=lambda: self.now)
        self.system = build_default_system(self.store)
        self.checkout = CheckoutService(self.system)

    def tearDown(self):
        self.store.close()
        self.temp.cleanup()

    def test_hold_expires_and_can_be_reused(self):
        booking = self.checkout.create_booking(1, ["A1"])
        self.assertIsNone(self.checkout.create_booking(1, ["A1"]))
        self.now += 301
        new_booking = self.checkout.create_booking(1, ["A1"])
        self.assertIsNotNone(new_booking)
        self.assertEqual(self.checkout.process_payment(booking.booking_id, True).status, "expired")
        self.assertIsNone(self.checkout.create_booking(1, ["A1"]))

    def test_confirmed_tickets_survive_reopening(self):
        booking = self.checkout.create_booking(1, ["B1", "B2"])
        paid = self.checkout.process_payment(booking.booking_id, True)
        other = SeatStore(self.path, clock=lambda: self.now)
        try:
            reopened = CheckoutService(build_default_system(other))
            saved = reopened.get_booking(booking.booking_id)
            self.assertEqual(saved.tickets, paid.tickets)
            self.assertIsNone(reopened.create_booking(1, ["B1"]))
            self.assertEqual(reopened.process_payment(booking.booking_id, True).tickets, paid.tickets)
        finally:
            other.close()

    def test_failed_payment_releases_hold(self):
        booking = self.checkout.create_booking(1, ["C1"])
        self.assertEqual(self.checkout.process_payment(booking.booking_id, False).status, "failed")
        self.assertIsNotNone(self.checkout.create_booking(1, ["C1"]))

    def test_cancel_releases_hold(self):
        booking = self.checkout.create_booking(1, ["C2"])
        self.assertEqual(self.checkout.cancel_booking(booking.booking_id).status, "cancelled")
        self.assertIsNotNone(self.checkout.create_booking(1, ["C2"]))

    def test_concurrent_requests_share_one_seat(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda _: self.checkout.create_booking(1, ["A3"]), range(8)))
        self.assertEqual(sum(r is not None for r in results), 1)

    def test_seats_are_independent_between_sessions(self):
        self.assertIsNotNone(self.checkout.create_booking(1, ["A1"]))
        self.assertIsNotNone(self.checkout.create_booking(3, ["A1"]))


if __name__ == "__main__":
    unittest.main()
