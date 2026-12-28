import sqlite3
import time
import weakref
from contextlib import contextmanager
from threading import RLock


class SeatStore:
    """SQLite storage for seat holds, bookings, payments and tickets."""

    def __init__(self, path=":memory:", clock=time.time):
        self.clock = clock
        self.lock = RLock()
        self.db = sqlite3.connect(str(path), check_same_thread=False,
                                  isolation_level=None, timeout=10)
        self._close = weakref.finalize(self, self.db.close)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS seats (
            session_id INTEGER NOT NULL, seat_id TEXT NOT NULL,
            row_name TEXT NOT NULL, number INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'available',
            booking_id TEXT, expires_at REAL,
            PRIMARY KEY (session_id, seat_id)
        );
        CREATE TABLE IF NOT EXISTS bookings (
            booking_id TEXT PRIMARY KEY, session_id INTEGER NOT NULL,
            total INTEGER NOT NULL, status TEXT NOT NULL,
            expires_at REAL NOT NULL, movie_title TEXT NOT NULL,
            date TEXT NOT NULL, time TEXT NOT NULL, hall TEXT NOT NULL,
            price INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS booking_seats (
            booking_id TEXT NOT NULL REFERENCES bookings(booking_id),
            seat_id TEXT NOT NULL, position INTEGER NOT NULL,
            PRIMARY KEY (booking_id, seat_id)
        );
        CREATE TABLE IF NOT EXISTS payments (
            booking_id TEXT PRIMARY KEY REFERENCES bookings(booking_id),
            result TEXT NOT NULL, recorded_at REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id TEXT PRIMARY KEY,
            booking_id TEXT NOT NULL REFERENCES bookings(booking_id),
            seat_id TEXT NOT NULL, UNIQUE(booking_id, seat_id)
        );
        """)

    @contextmanager
    def transaction(self):
        with self.lock:
            self.db.execute("BEGIN IMMEDIATE")
            try:
                yield self.db
                self.db.execute("COMMIT")
            except BaseException:
                self.db.execute("ROLLBACK")
                raise

    def seed(self, sessions):
        with self.transaction() as db:
            db.executemany(
                "INSERT OR IGNORE INTO seats(session_id,seat_id,row_name,number) VALUES(?,?,?,?)",
                [(s.id, f"{row}{n}", row, n) for s in sessions
                 for row in ("A", "B", "C") for n in range(1, 6)])

    def expire(self, db):
        now = self.clock()
        db.execute("UPDATE bookings SET status='expired' WHERE status='pending' AND expires_at<=?", (now,))
        db.execute("UPDATE seats SET status='available',booking_id=NULL,expires_at=NULL WHERE status='held' AND expires_at<=?", (now,))

    def seats_for(self, session_id):
        with self.transaction() as db:
            self.expire(db)
            return [dict(r) for r in db.execute(
                "SELECT * FROM seats WHERE session_id=? ORDER BY row_name,number", (session_id,))]

    def valid_free(self, db, session_id, labels):
        if not labels or len(labels) != len(set(labels)):
            return False
        free = {r[0] for r in db.execute(
            "SELECT seat_id FROM seats WHERE session_id=? AND status='available'", (session_id,))}
        return all(label in free for label in labels)

    def legacy_reserve(self, session_id, labels):
        with self.transaction() as db:
            self.expire(db)
            if not self.valid_free(db, session_id, labels):
                return False
            db.executemany("UPDATE seats SET status='reserved' WHERE session_id=? AND seat_id=?",
                           [(session_id, label) for label in labels])
            return True

    def legacy_release(self, session_id, labels):
        with self.transaction() as db:
            db.executemany("UPDATE seats SET status='available' WHERE session_id=? AND seat_id=? AND status='reserved'",
                           [(session_id, label) for label in labels])

    def hold(self, booking_id, session, movie, labels, price, seconds):
        with self.transaction() as db:
            self.expire(db)
            if not self.valid_free(db, session.id, labels):
                return False
            expires = self.clock() + seconds
            db.execute("INSERT INTO bookings VALUES(?,?,?,?,?,?,?,?,?,?)",
                       (booking_id, session.id, len(labels)*price, "pending", expires,
                        movie.title, session.date, session.time, session.hall_name, price))
            for pos, label in enumerate(labels):
                db.execute("INSERT INTO booking_seats VALUES(?,?,?)", (booking_id, label, pos))
                db.execute("UPDATE seats SET status='held',booking_id=?,expires_at=? WHERE session_id=? AND seat_id=?",
                           (booking_id, expires, session.id, label))
            return True

    def finish(self, booking_id, action, ticket_id_factory):
        with self.transaction() as db:
            self.expire(db)
            row = db.execute("SELECT status FROM bookings WHERE booking_id=?", (booking_id,)).fetchone()
            if row is None:
                return None
            if row["status"] == "pending":
                if action == "cancelled":
                    db.execute("UPDATE bookings SET status='cancelled' WHERE booking_id=?", (booking_id,))
                    db.execute("UPDATE seats SET status='available',booking_id=NULL,expires_at=NULL WHERE booking_id=? AND status='held'", (booking_id,))
                else:
                    db.execute("INSERT INTO payments VALUES(?,?,?)", (booking_id, action, self.clock()))
                    db.execute("UPDATE bookings SET status=? WHERE booking_id=?", (action, booking_id))
                    if action == "confirmed":
                        seats = db.execute("SELECT seat_id FROM booking_seats WHERE booking_id=? ORDER BY position", (booking_id,)).fetchall()
                        for seat in seats:
                            db.execute("INSERT INTO tickets VALUES(?,?,?)", (ticket_id_factory(), booking_id, seat["seat_id"]))
                        db.execute("UPDATE seats SET status='sold',expires_at=NULL WHERE booking_id=? AND status='held'", (booking_id,))
                    else:
                        db.execute("UPDATE seats SET status='available',booking_id=NULL,expires_at=NULL WHERE booking_id=? AND status='held'", (booking_id,))
        return self.booking_data(booking_id)

    def booking_data(self, booking_id):
        with self.transaction() as db:
            self.expire(db)
            row = db.execute("SELECT * FROM bookings WHERE booking_id=?", (booking_id,)).fetchone()
            if row is None:
                return None
            data = dict(row)
            data["seat_ids"] = [r[0] for r in db.execute(
                "SELECT seat_id FROM booking_seats WHERE booking_id=? ORDER BY position", (booking_id,))]
            data["tickets"] = [dict(r) for r in db.execute(
                "SELECT t.ticket_id,t.seat_id FROM tickets t JOIN booking_seats s ON s.booking_id=t.booking_id AND s.seat_id=t.seat_id WHERE t.booking_id=? ORDER BY s.position", (booking_id,))]
            return data

    def close(self):
        self._close()
