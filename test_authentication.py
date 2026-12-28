
import unittest
from authentication import AuthenticationService


class TestAuthentication(unittest.TestCase):

    def setUp(self):
        self.auth = AuthenticationService()

    def test_successful_registration(self):
        customer = self.auth.register(
            "Berire", "berire@example.com", "123456"
        )
        self.assertIsNotNone(customer)

    def test_duplicate_email(self):
        self.auth.register(
            "Berire", "berire@example.com", "123456"
        )
        result = self.auth.register(
            "Another User", "berire@example.com", "654321"
        )
        self.assertIsNone(result)

    def test_empty_registration_fields(self):
        result = self.auth.register("", "", "")
        self.assertIsNone(result)

    def test_successful_login(self):
        self.auth.register(
            "Berire", "berire@example.com", "123456"
        )
        customer = self.auth.login(
            "berire@example.com", "123456"
        )
        self.assertIsNotNone(customer)

    def test_wrong_password(self):
        self.auth.register(
            "Berire", "berire@example.com", "123456"
        )
        result = self.auth.login(
            "berire@example.com", "wrongpassword"
        )
        self.assertIsNone(result)

    def test_unregistered_email(self):
        result = self.auth.login(
            "unknown@example.com", "123456"
        )
        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
