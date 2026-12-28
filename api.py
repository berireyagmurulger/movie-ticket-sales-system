
from dataclasses import dataclass
from typing import Dict, Optional
import hashlib
import hmac
import re
import secrets
import sqlite3
import weakref
from threading import RLock


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD_LENGTH = 6


@dataclass
class Customer:
    customer_id: int
    full_name: str
    email: str
    password_hash: str
    salt: str


class AuthenticationService:

    def __init__(self, db_path: Optional[object] = None):
        self.lock = RLock()
        self.db_path = str(db_path) if db_path is not None else ":memory:"
        self.db = sqlite3.connect(
            self.db_path,
            check_same_thread=False,
            isolation_level=None,
            timeout=10
        )
        self._close = weakref.finalize(self, self.db.close)
        self.db.row_factory = sqlite3.Row
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL
            )
        """)

    @property
    def customers(self) -> Dict[str, Customer]:
        with self.lock:
            rows = self.db.execute(
                "SELECT customer_id, full_name, email, password_hash, salt FROM customers"
            ).fetchall()
            return {
                r["email"]: Customer(
                    customer_id=r["customer_id"],
                    full_name=r["full_name"],
                    email=r["email"],
                    password_hash=r["password_hash"],
                    salt=r["salt"]
                )
                for r in rows
            }

    def close(self):
        self._close()

    def _hash_password(self, password: str, salt: str) -> str:
        return hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            100000
        ).hex()

    # Registration
    def register(self, full_name: str, email: str,
                 password: str) -> Optional[Customer]:

        full_name = full_name.strip()
        email = email.strip().lower()

        if not full_name or not email or not password:
            print("All fields are required.")
            return None

        if not EMAIL_PATTERN.match(email):
            print("Invalid email address.")
            return None

        if len(password) < MIN_PASSWORD_LENGTH:
            print("Password must be at least 6 characters.")
            return None

        salt = secrets.token_hex(16)
        password_hash = self._hash_password(password, salt)

        with self.lock:
            try:
                cur = self.db.execute(
                    "INSERT INTO customers(full_name, email, password_hash, salt) VALUES (?, ?, ?, ?)",
                    (full_name, email, password_hash, salt)
                )
                customer_id = cur.lastrowid
            except sqlite3.IntegrityError:
                print("This email is already registered.")
                return None

        customer = Customer(
            customer_id=customer_id,
            full_name=full_name,
            email=email,
            password_hash=password_hash,
            salt=salt
        )

        print("Registration successful.")
        return customer

    # Login
    def login(self, email: str,
              password: str) -> Optional[Customer]:

        email = email.strip().lower()
        with self.lock:
            row = self.db.execute(
                "SELECT customer_id, full_name, email, password_hash, salt FROM customers WHERE email = ?",
                (email,)
            ).fetchone()

        if row is None:
            print("Invalid email or password.")
            return None

        customer = Customer(
            customer_id=row["customer_id"],
            full_name=row["full_name"],
            email=row["email"],
            password_hash=row["password_hash"],
            salt=row["salt"]
        )

        entered_hash = self._hash_password(
            password, customer.salt
        )

        if not hmac.compare_digest(
            entered_hash, customer.password_hash
        ):
            print("Invalid email or password.")
            return None

        print(f"Welcome, {customer.full_name}!")
        return customer
