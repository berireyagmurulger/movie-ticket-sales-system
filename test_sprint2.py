import unittest

from movie_catalog_session_service import build_default_system
from checkout_service import CheckoutService


class TestSeatSelection(unittest.TestCase):

    def setUp(self):
        self.system = build_default_system()

    def test_available_seats(self):
        seats = self.system.get_available_seats(1)
        self.assertEqual(len(seats), 15)

    def test_reserve_seats(self):
        result = self.system.reserve_seats(1, ["A1", "A2"])
        self.assertTrue(result)
        self.assertEqual(len(self.system.get_available_seats(1)), 13)

    def test_reserved_seat_rejected(self):
        self.system.reserve_seats(1, ["A1"])
        self.assertFalse(self.system.reserve_seats(1, ["A1"]))

    def test_invalid_seat_rejected(self):
        self.assertFalse(self.system.reserve_seats(1, ["Z99"]))

    def test_duplicate_seats_rejected(self):
        self.assertFalse(self.system.reserve_seats(1, ["A1", "A1"]))

    def test_unavailable_session_rejected(self):
        self.assertFalse(self.system.reserve_seats(2, ["A1"]))


class TestCheckout(unittest.TestCase):

    def setUp(self):
        self.system = build_default_system()
        self.checkout = CheckoutService(self.system)

    def test_booking_total(self):
        booking = self.checkout.create_booking(1, ["A1", "A2"])
        self.assertIsNotNone(booking)
        self.assertEqual(booking.total, 240)

    def test_successful_payment(self):
        booking = self.checkout.create_booking(1, ["A1"])
        result = self.checkout.process_payment(
            booking.booking_id, True
        )
        self.assertEqual(result.status, "confirmed")
        self.assertEqual(len(result.tickets), 1)

    def test_failed_payment(self):
        booking = self.checkout.create_booking(1, ["A1"])
        result = self.checkout.process_payment(
            booking.booking_id, False
        )
        self.assertEqual(result.status, "failed")
        self.assertEqual(len(result.tickets), 0)
        self.assertEqual(len(self.system.get_available_seats(1)), 15)

    def test_cancel_booking(self):
        booking = self.checkout.create_booking(1, ["A1"])
        result = self.checkout.cancel_booking(booking.booking_id)
        self.assertEqual(result.status, "cancelled")
        self.assertEqual(len(self.system.get_available_seats(1)), 15)

    def test_ticket_details(self):
        booking = self.checkout.create_booking(1, ["B1", "B2"])
        result = self.checkout.process_payment(
            booking.booking_id, True
        )
        self.assertEqual(len(result.tickets), 2)
        self.assertEqual(result.tickets[0].movie_title, "Interstellar")
        self.assertEqual(result.tickets[0].seat_id, "B1")

    def test_duplicate_booking_rejected(self):
        self.checkout.create_booking(1, ["A1"])
        self.assertIsNone(self.checkout.create_booking(1, ["A1"]))


if __name__ == "__main__":
    unittest.main()