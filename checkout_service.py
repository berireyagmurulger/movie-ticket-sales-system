from dataclasses import dataclass, field
from typing import List, Optional
from uuid import uuid4
from movie_catalog_session_service import CinemaSystem


@dataclass
class Ticket:
    ticket_id: str
    movie_title: str
    session_id: int
    seat_id: str
    date: str
    time: str
    hall: str
    price: int


@dataclass
class Booking:
    booking_id: str
    session_id: int
    seat_ids: List[str]
    total: int
    status: str = "pending"
    tickets: List[Ticket] = field(default_factory=list)
    expires_at: float = 0


class CheckoutService:
    def __init__(self, system: CinemaSystem):
        self.system = system
        self.store = system.store
        self.price_per_seat = 120
        self.hold_seconds = 300

    def get_booking(self, booking_id) -> Optional[Booking]:
        data = self.store.booking_data(booking_id)
        if data is None:
            return None
        tickets = [
            Ticket(t["ticket_id"], data["movie_title"], data["session_id"],
                   t["seat_id"], data["date"], data["time"], data["hall"],
                   data["price"])
            for t in data["tickets"]
        ]
        return Booking(data["booking_id"], data["session_id"], data["seat_ids"],
                       data["total"], data["status"], tickets, data["expires_at"])

    def create_booking(self, session_id: int, seat_ids: List[str]) -> Optional[Booking]:
        session = next((s for s in self.system.sessions
                        if s.id == session_id and s.available), None)
        if session is None:
            return None
        movie = self.system.show_movie_detail(session.movie_id)
        if movie is None:
            return None
        labels = [s.strip().upper() for s in seat_ids]
        booking_id = uuid4().hex
        if not self.store.hold(booking_id, session, movie, labels,
                               self.price_per_seat, self.hold_seconds):
            return None
        return self.get_booking(booking_id)

    def process_payment(self, booking_id: str, success: bool) -> Optional[Booking]:
        self.store.finish(booking_id, "confirmed" if success else "failed",
                          lambda: uuid4().hex[:12].upper())
        return self.get_booking(booking_id)

    def cancel_booking(self, booking_id: str) -> Optional[Booking]:
        self.store.finish(booking_id, "cancelled", lambda: uuid4().hex)
        return self.get_booking(booking_id)
