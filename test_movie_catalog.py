
import unittest
from unittest.mock import patch

from movie_catalog_session_service import (
    CinemaSystem,
    Movie,
    Session,
    build_default_system
)


class TestMovieCatalog(unittest.TestCase):

    def setUp(self):
        # Create a fresh system before every test
        self.system = build_default_system()

    # US 2.1 - Browse Movies

    def test_list_movies(self):
        movies = self.system.list_movies()

        self.assertEqual(len(movies), 3)

    def test_empty_movie_catalog(self):
        empty_system = CinemaSystem()

        movies = empty_system.list_movies()

        self.assertEqual(movies, [])

    def test_show_movie_details(self):
        movie = self.system.show_movie_detail(1)

        self.assertIsNotNone(movie)
        self.assertEqual(movie.title, "Interstellar")

    def test_invalid_movie_id(self):
        movie = self.system.show_movie_detail(999)

        self.assertIsNone(movie)

    # US 2.2 - Select Movie Date and Showtime

    @patch("builtins.input", return_value="1")
    def test_select_available_session(self, mock_input):
        session = self.system.select_session(1)

        self.assertIsNotNone(session)
        self.assertEqual(session.id, 1)
        self.assertEqual(
            self.system.selected_screening["movie_title"],
            "Interstellar"
        )

    @patch("builtins.input", return_value="2")
    def test_select_unavailable_session(self, mock_input):
        session = self.system.select_session(1)

        self.assertIsNone(session)
        self.assertEqual(self.system.selected_screening, {})

    @patch("builtins.input", return_value="abc")
    def test_invalid_session_input(self, mock_input):
        session = self.system.select_session(1)

        self.assertIsNone(session)

    @patch("builtins.input", return_value="999")
    def test_nonexistent_session(self, mock_input):
        session = self.system.select_session(1)

        self.assertIsNone(session)

    def test_movie_without_sessions(self):
        movie = Movie(
            4, "Test Movie", "Drama", 120, "PG"
        )

        system = CinemaSystem(
            movies=[movie],
            sessions=[]
        )

        session = system.select_session(4)

        self.assertIsNone(session)

    def test_invalid_movie_for_session(self):
        session = self.system.select_session(999)

        self.assertIsNone(session)


if __name__ == "__main__":
    unittest.main()
