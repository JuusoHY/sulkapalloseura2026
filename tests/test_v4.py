"""Checkpoint 4 feature and security tests using unittest and Flask's test client."""

import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

import app
import db

ROOT = Path(__file__).resolve().parent.parent


class CheckpointFourTests(unittest.TestCase):
    """Test the extended application features and validation."""
    def setUp(self):
        """Create a fresh temporary database and test client."""
        self.old_database = db.DATABASE
        self.tempdir = tempfile.TemporaryDirectory()
        db.DATABASE = str(Path(self.tempdir.name) / "test.db")
        with closing(sqlite3.connect(db.DATABASE)) as connection:
            connection.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
        app.app.config.update(TESTING=True)
        self.client = app.app.test_client()
        self.payload = {
            "title": "Kaksinpeli", "location": "Kumpula UniSport",
            "play_date": "2026-12-01", "play_time": "17:30",
            "players_needed": "2", "description": "Tervetuloa!",
            "class_ids": ["1", "4"],
        }

    def tearDown(self):
        """Remove the temporary database."""
        db.DATABASE = self.old_database
        self.tempdir.cleanup()

    def token(self):
        """Read the current session's CSRF token."""
        self.client.get("/")
        with self.client.session_transaction() as sess:
            return sess["csrf_token"]

    def register_and_login(self, name):
        """Create and authenticate a test user."""
        self.assertEqual(self.client.post("/register", data={
            "csrf_token": self.token(), "username": name,
            "password1": "salasana123", "password2": "salasana123",
        }).status_code, 302)
        self.assertEqual(self.client.post("/login", data={
            "csrf_token": self.token(), "username": name,
            "password": "salasana123",
        }).status_code, 302)

    def create_announcement(self, payload=None):
        """Submit an announcement with a valid token."""
        data = dict(self.payload if payload is None else payload)
        data["csrf_token"] = self.token()
        return self.client.post("/announcements/new", data=data)

    def test_profile_classifications_and_messages(self):
        """Check profiles, classifications and messages."""
        self.register_and_login("pelaaja1")
        self.assertEqual(self.client.get("/users/1").status_code, 200)
        created = self.create_announcement()
        self.assertEqual(created.status_code, 302)
        detail = self.client.get("/announcements/1")
        self.assertIn("Aloittelija".encode(), detail.data)
        self.assertIn(b"Kumpula UniSport", detail.data)
        profile = self.client.get("/users/1")
        self.assertIn(b"Kaksinpeli", profile.data)
        self.assertIn(b"1", profile.data)

        self.client.post("/logout", data={"csrf_token": self.token()})
        self.register_and_login("pelaaja2")
        self.assertEqual(self.client.post(
            "/announcements/1/comments", data={"content": "Hei!"}
        ).status_code, 403)
        response = self.client.post("/announcements/1/comments", data={
            "content": "Tulen mukaan!", "csrf_token": self.token(),
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn("Tulen mukaan!".encode(),
                      self.client.get("/announcements/1").data)
        self.assertEqual(self.client.get("/users/999").status_code, 404)

    def test_input_and_permissions(self):
        """Check combined validation errors and access restrictions."""
        self.register_and_login("pelaaja1")
        bad = dict(self.payload)
        bad.update(title="x", play_time="invalid", class_ids=["9999"])
        response = self.create_announcement(bad)
        self.assertEqual(response.status_code, 400)
        self.assertIn("Otsikon".encode(), response.data)
        self.assertIn("kellonaika".encode(), response.data)
        self.assertIn("luokittelu".encode(), response.data)
        self.assertEqual(self.create_announcement().status_code, 302)
        self.client.post("/logout", data={"csrf_token": self.token()})
        self.register_and_login("pelaaja2")
        self.assertEqual(self.client.get("/announcements/1/edit").status_code, 403)
        self.assertEqual(self.client.post("/announcements/1/delete", data={
            "csrf_token": self.token(),
        }).status_code, 403)
        self.assertEqual(self.client.post("/announcements/1/comments", data={
            "csrf_token": self.token(), "content": " " * 3,
        }).status_code, 302)
        with closing(sqlite3.connect(db.DATABASE)) as connection:
            count = connection.execute("SELECT COUNT(id) FROM comments").fetchone()[0]
        self.assertEqual(count, 0)

    def test_pagination_and_search(self):
        """Check list limits, search counts and page links on both listing views."""
        self.register_and_login("pelaaja1")
        for number in range(app.PAGE_SIZE + 1):
            payload = {**self.payload, "title": f"Testivuoro {number:02d}"}
            self.assertEqual(self.create_announcement(payload).status_code, 302)
        first = self.client.get("/?q=Testivuoro")
        second = self.client.get("/?q=Testivuoro&page=2")
        self.assertIn(b"Sivu 1 / 2", first.data)
        self.assertIn(b"Sivu 2 / 2", second.data)
        self.assertIn(b"Testivuoro 12", first.data)
        self.assertNotIn(b"Testivuoro 00", first.data)
        self.assertIn(b"Testivuoro 00", second.data)
        self.assertNotIn(b"Testivuoro 12", second.data)
        self.assertIn(b"q=Testivuoro", first.data)
        self.assertIn(b"Sivu 2 / 2", self.client.get("/users/1?page=2").data)
        self.assertEqual(self.client.get("/?page=0").status_code, 404)
        self.assertEqual(self.client.get("/?page=3").status_code, 404)
        self.assertEqual(self.client.get("/?q=notfound").status_code, 200)
        self.assertEqual(self.client.get("/?q=notfound&page=2").status_code, 404)

    def test_malformed_csrf(self):
        """Reject non-ASCII CSRF tokens without raising an exception."""
        self.register_and_login("pelaaja1")
        response = self.client.post("/announcements/new", data={
            **self.payload, "csrf_token": "ä" * 32,
        })
        self.assertEqual(response.status_code, 403)

    def test_date_format(self):
        """Require ISO input and display dates in Finnish format."""
        self.register_and_login("pelaaja1")
        response = self.create_announcement({**self.payload, "play_date": "20261201"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.create_announcement().status_code, 302)
        self.assertIn(b"01.12.2026", self.client.get("/announcements/1").data)

    def test_long_password_rejected(self):
        """Reject a password that exceeds the allowed length."""
        response = self.client.post("/register", data={
            "csrf_token": self.token(), "username": "pitkasalasana",
            "password1": "a" * 129, "password2": "a" * 129,
        })
        self.assertEqual(response.status_code, 400)
        with closing(sqlite3.connect(db.DATABASE)) as connection:
            count = connection.execute("SELECT COUNT(id) FROM users").fetchone()[0]
        self.assertEqual(count, 0)


if __name__ == "__main__":
    unittest.main()
