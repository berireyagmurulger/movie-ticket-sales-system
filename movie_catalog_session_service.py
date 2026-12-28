from dataclasses import dataclass
from seat_store import SeatStore
from typing import Dict, List, Optional


# ==============================
# DOMAIN CLASSES
# ==============================

@dataclass
class Movie:
    id: int
    title: str
    genre: str
    duration: int
    rating: str
    description: str = ""


@dataclass
class Session:
    id: int
    movie_id: int
    date: str
    time: str
    available: bool = True
    hall_name: str = "Hall A"


@dataclass
class Seat:
    session_id: int
    row: str
    number: int
    reserved: bool = False


# ==============================
# CINEMA SYSTEM
# ==============================

class CinemaSystem:

    def __init__(
        self,
        movies: Optional[List[Movie]] = None,
        sessions: Optional[List[Session]] = None,
        store=None
    ) -> None:

        self.movies = movies if movies is not None else []
        self.sessions = sessions if sessions is not None else []

        self.selected_screening: Dict[str, object] = {}

        self.store = store if store is not None else SeatStore()
        self.store.seed(self.sessions)

    @property
    def seats(self) -> List[Seat]:
        return [seat for session in self.sessions for seat in self.all_seats(session.id)]

    def all_seats(self, session_id: int) -> List[Seat]:
        return [Seat(r["session_id"], r["row_name"], r["number"],
                     r["status"] != "available")
                for r in self.store.seats_for(session_id)]

    # ==============================
    # US 2.1 - BROWSE MOVIES
    # ==============================

    def list_movies(self) -> List[Movie]:
        return self.movies

    def show_movie_detail(
        self,
        movie_id: int
    ) -> Optional[Movie]:

        return next(
            (
                movie for movie in self.movies
                if movie.id == movie_id
            ),
            None
        )

    # ==============================
    # US 2.2 - SELECT SESSION
    # ==============================

    def select_session(
        self,
        movie_id: int,
        session_id: Optional[int] = None
    ) -> Optional[Session]:

        movie = self.show_movie_detail(movie_id)

        if movie is None:
            return None

        available_sessions = [
            session
            for session in self.sessions
            if session.movie_id == movie_id
            and session.available
        ]

        if not available_sessions:
            return None

        # Original Sprint 1 terminal selection
        if session_id is None:

            available_dates = sorted({
                session.date
                for session in available_sessions
            })

            print("\n--- Available Screening Dates ---")

            for index, date in enumerate(
                available_dates, start=1
            ):
                print(f"{index}. {date}")

            try:
                date_choice = int(
                    input("Select date number: ").strip()
                )

                if not 1 <= date_choice <= len(available_dates):
                    return None

                selected_date = available_dates[date_choice - 1]

                date_sessions = [
                    session
                    for session in available_sessions
                    if session.date == selected_date
                ]

                print("\n--- Available Showtimes ---")

                for session in date_sessions:
                    print(
                        f"[{session.id}] "
                        f"{session.time} | {session.hall_name}"
                    )

                session_id = int(
                    input("Enter Session ID: ").strip()
                )

                available_sessions = date_sessions

            except (ValueError, EOFError):
                return None

        # API and terminal session selection
        selected = next(
            (
                session
                for session in available_sessions
                if session.id == session_id
            ),
            None
        )

        if selected is None:
            return None

        self.selected_screening = {
            "movie_id": movie.id,
            "movie_title": movie.title,
            "session_id": selected.id,
            "date": selected.date,
            "time": selected.time,
            "hall_name": selected.hall_name
        }

        return selected

    # ==============================
    # US 3.1 - GET AVAILABLE SEATS
    # ==============================

    def get_available_seats(
        self,
        session_id: int
    ) -> List[Seat]:

        if not any(s.id == session_id and s.available for s in self.sessions):
            return []
        return [seat for seat in self.all_seats(session_id) if not seat.reserved]

    def reserve_seats(self, session_id: int, seat_ids: List[str]) -> bool:
        if not any(s.id == session_id and s.available for s in self.sessions):
            return False
        return self.store.legacy_reserve(session_id, [s.strip().upper() for s in seat_ids])

    def release_seats(self, session_id: int, seat_ids: List[str]) -> None:
        self.store.legacy_release(session_id, [s.strip().upper() for s in seat_ids])


# ==============================
# DEFAULT SAMPLE DATA
# ==============================

def build_default_system(store=None) -> CinemaSystem:

    movies = [
        Movie(
            1,
            "Interstellar",
            "Sci-Fi",
            169,
            "PG-13",
            "Explorers travel through a wormhole in space."
        ),

        Movie(
            2,
            "The Dark Knight",
            "Action",
            152,
            "PG-13",
            "Batman faces the Joker in Gotham City."
        ),

        Movie(
            3,
            "Amelie",
            "Romance",
            122,
            "PG",
            "A young woman in Paris brightens others' lives."
        )
    ]

    sessions = [
        Session(
            1, 1, "2026-12-16",
            "18:30", True, "Hall A"
        ),

        Session(
            2, 1, "2026-12-16",
            "21:30", False, "Hall A"
        ),

        Session(
            3, 2, "2026-12-17",
            "19:00", True, "Hall B"
        ),

        Session(
            4, 3, "2026-12-17",
            "15:30", True, "Hall C"
        )
    ]

    return CinemaSystem(movies, sessions, store=store)