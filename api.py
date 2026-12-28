import os
from pathlib import Path
from seat_store import SeatStore
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List

from movie_catalog_session_service import build_default_system
from authentication import AuthenticationService
from dataclasses import asdict
from checkout_service import CheckoutService

app = FastAPI(
    title="Movie Ticket Sales System API",
    description="Movie, session and seat selection API",
    version="1.0.0"
)

DB_PATH = Path(os.environ.get("MOVIE_DB_PATH", str(Path(__file__).with_name("movie_tickets.sqlite3"))))

system = build_default_system(SeatStore(DB_PATH))

checkout = CheckoutService(system)
auth_service = AuthenticationService(DB_PATH)


# ==============================
# REQUEST MODELS
# ==============================

class RegisterRequest(BaseModel):
    full_name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class SessionSelection(BaseModel):
    session_id: int


class SeatSelection(BaseModel):
    seat_ids: List[str]


# ==============================
# US 1.1 - REGISTER
# ==============================

@app.post("/auth/register")
def register_user(data: RegisterRequest):

    customer = auth_service.register(
        data.full_name,
        data.email,
        data.password
    )

    if customer is None:
        raise HTTPException(
            status_code=400,
            detail="Registration failed. Check your information or email."
        )

    return {
        "message": "Registration successful",
        "customer": {
            "customer_id": customer.customer_id,
            "full_name": customer.full_name,
            "email": customer.email
        }
    }


# ==============================
# US 1.1 - LOGIN
# ==============================

@app.post("/auth/login")
def login_user(data: LoginRequest):

    customer = auth_service.login(
        data.email,
        data.password
    )

    if customer is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    return {
        "message": "Login successful",
        "customer": {
            "customer_id": customer.customer_id,
            "full_name": customer.full_name,
            "email": customer.email
        }
    }


# ==============================
# US 2.1 - BROWSE MOVIES
# ==============================

@app.get("/movies")
def get_movies():

    return [
        {
            "id": movie.id,
            "title": movie.title,
            "genre": movie.genre,
            "duration": movie.duration,
            "rating": movie.rating
        }
        for movie in system.movies
    ]


@app.get("/movies/{movie_id}")
def get_movie(movie_id: int):

    movie = next(
        (m for m in system.movies if m.id == movie_id),
        None
    )

    if movie is None:
        raise HTTPException(
            status_code=404,
            detail="Movie not found."
        )

    return {
        "id": movie.id,
        "title": movie.title,
        "genre": movie.genre,
        "duration": movie.duration,
        "rating": movie.rating,
        "description": movie.description
    }


# ==============================
# US 2.2 - SELECT DATE AND SHOWTIME
# ==============================

@app.get("/movies/{movie_id}/sessions")
def get_sessions(
    movie_id: int,
    date: Optional[str] = None
):

    movie = next(
        (m for m in system.movies if m.id == movie_id),
        None
    )

    if movie is None:
        raise HTTPException(
            status_code=404,
            detail="Movie not found."
        )

    return [
        {
            "session_id": session.id,
            "date": session.date,
            "time": session.time,
            "hall": session.hall_name,
            "available": session.available
        }
        for session in system.sessions
        if session.movie_id == movie_id
        and session.available
        and (date is None or session.date == date)
    ]


@app.post("/movies/{movie_id}/select-session")
def select_session(
    movie_id: int,
    selection: SessionSelection
):

    movie = next(
        (m for m in system.movies if m.id == movie_id),
        None
    )

    if movie is None:
        raise HTTPException(
            status_code=404,
            detail="Movie not found."
        )

    session = next(
        (
            s for s in system.sessions
            if s.id == selection.session_id
            and s.movie_id == movie_id
            and s.available
        ),
        None
    )

    if session is None:
        raise HTTPException(
            status_code=400,
            detail="Session is unavailable."
        )

    system.selected_screening = {
        "movie_id": movie.id,
        "movie_title": movie.title,
        "session_id": session.id,
        "date": session.date,
        "time": session.time,
        "hall_name": session.hall_name
    }

    return {
        "message": "Screening selected successfully",
        "selection": system.selected_screening
    }


# ==============================
# US 3.1 - GET SEATS
# ==============================

@app.get("/sessions/{session_id}/seats")
def get_seats(session_id: int):

    session = next(
        (
            s for s in system.sessions
            if s.id == session_id and s.available
        ),
        None
    )

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found or unavailable."
        )

    seats = [
        {
            "seat_id": f"{seat.row}{seat.number}",
            "row": seat.row,
            "number": seat.number,
            "available": not seat.reserved
        }
        for seat in system.all_seats(session_id)
    ]

    return {
        "session_id": session_id,
        "seats": seats
    }


# ==============================
# US 3.1 - RESERVE SEATS
# ==============================

@app.post("/sessions/{session_id}/reserve-seats")
def reserve_seats(
    session_id: int,
    selection: SeatSelection
):

    seat_ids = [
        seat.strip().upper()
        for seat in selection.seat_ids
    ]

    booking = checkout.create_booking(session_id, seat_ids)
    if booking is None:
        raise HTTPException(status_code=400, detail="Invalid or unavailable seats.")
    return {
        "message": "Seats held temporarily",
        "session_id": session_id,
        "seat_ids": booking.seat_ids,
        "booking_id": booking.booking_id,
        "expires_at": booking.expires_at
    }
# US 3.2 - Booking and payment

class BookingRequest(BaseModel):
    session_id: int
    seat_ids: List[str]


class PaymentRequest(BaseModel):
    success: bool


@app.post("/bookings")
def create_booking(data: BookingRequest):

    booking = checkout.create_booking(
        data.session_id,
        data.seat_ids
    )

    if booking is None:
        raise HTTPException(
            status_code=400,
            detail="Seats are invalid or unavailable."
        )

    return {
        "booking_id": booking.booking_id,
        "seat_ids": booking.seat_ids,
        "total": booking.total,
        "currency": "TRY",
        "status": booking.status,
        "expires_at": booking.expires_at
    }


@app.get("/bookings/{booking_id}")
def get_booking(booking_id: str):
    booking = checkout.get_booking(booking_id)
    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found.")
    return asdict(booking)


@app.post("/bookings/{booking_id}/payment")
def pay_booking(
    booking_id: str, data: PaymentRequest
):

    booking = checkout.process_payment(
        booking_id, data.success
    )

    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found."
        )

    return {
        "booking_id": booking.booking_id,
        "status": booking.status,
        "total": booking.total,
        "currency": "TRY",
        "tickets": [
            asdict(ticket)
            for ticket in booking.tickets
        ]
    }


@app.post("/bookings/{booking_id}/cancel")
def cancel_booking(booking_id: str):

    booking = checkout.cancel_booking(booking_id)

    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found."
        )

    return {
        "booking_id": booking.booking_id,
        "status": booking.status
    }

# ==============================
# WEB APPLICATION
# ==============================

app.mount(
    "/",
    StaticFiles(directory=str(Path(__file__).with_name("static")), html=True),
    name="static"
)