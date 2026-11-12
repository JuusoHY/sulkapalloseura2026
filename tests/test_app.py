"""Basic feature and authorization tests using Flask's built-in test client."""

import sqlite3
import tempfile
import unittest
from pathlib import Path

import app
import db

ROOT = Path(__file__).resolve().parent.parent


class SulkapalloseuraTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        db.DATABASE = str(Path(self.tempdir.name) / "test.db")
        connection = sqlite3.connect(db.DATABASE)
        connection.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
        connection.close()
        app.app.config.update(TESTING=True)
        self.client = app.app.test_client()
        self.payload = {
            "title": "Kaksinpeli Kumpulassa", "location": "Kumpula UniSport",
            "play_date": "2026-12-01", "play_time": "17:30",
            "players_needed": "2", "description": "Aloittelijat tervetulleita"
        }

    def tearDown(self):
        self.tempdir.cleanup()

    def token(self):
        self.client.get("/")
        with self.client.session_transaction() as session:
            return session["csrf_token"]

    def register(self, name):
        return self.client.post("/register", data={
            "username": name, "password1": "salasana123", "password2": "salasana123",
            "csrf_token": self.token()
        })

    def login(self, name):
        return self.client.post("/login", data={
            "username": name, "password": "salasana123", "csrf_token": self.token()
        })

    def test_register_login_logout(self):
        self.assertEqual(self.register("testaaja").status_code, 302)
        self.assertEqual(self.login("testaaja").status_code, 302)
        response = self.client.get("/")
        self.assertIn("testaaja".encode(), response.data)
        response = self.client.post("/logout", data={"csrf_token": self.token()})
        self.assertEqual(response.status_code, 302)
        with self.client.session_transaction() as session:
            self.assertNotIn("user_id", session)

    def test_create_search_edit_delete(self):
        self.register("pelaaja")
        self.login("pelaaja")
        response = self.client.post("/announcements/new", data={
            **self.payload, "csrf_token": self.token()
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn("/announcements/1", response.location)
        self.assertIn(b"Kumpula UniSport", self.client.get("/").data)
        self.assertIn(b"Kaksinpeli", self.client.get("/?q=Kaksinpeli").data)
        self.assertNotIn(b"Kaksinpeli", self.client.get("/?q=Otaniemi").data)
        update = {**self.payload, "title": "Muokattu vuoro", "csrf_token": self.token()}
        self.assertEqual(self.client.post("/announcements/1/edit", data=update).status_code, 302)
        self.assertIn(b"Muokattu vuoro", self.client.get("/announcements/1").data)
        self.assertEqual(self.client.post("/announcements/1/delete", data={
            "csrf_token": self.token()
        }).status_code, 302)
        self.assertEqual(self.client.get("/announcements/1").status_code, 404)

    def test_permissions_csrf_and_input(self):
        self.register("pelaaja1")
        self.login("pelaaja1")
        self.assertEqual(self.client.post("/announcements/new", data=self.payload).status_code, 403)
        bad = {**self.payload, "players_needed": "99", "csrf_token": self.token()}
        self.assertEqual(self.client.post("/announcements/new", data=bad).status_code, 400)
        self.assertEqual(self.client.post("/announcements/new", data={
            **self.payload, "csrf_token": self.token()
        }).status_code, 302)
        self.client.post("/logout", data={"csrf_token": self.token()})
        self.register("pelaaja2")
        self.login("pelaaja2")
        self.assertEqual(self.client.get("/announcements/1").status_code, 200)
        self.assertEqual(self.client.get("/announcements/1/edit").status_code, 403)
        self.assertEqual(self.client.post("/announcements/1/delete", data={
            "csrf_token": self.token()
        }).status_code, 403)
        self.assertEqual(self.client.get("/announcements/999").status_code, 404)


if __name__ == "__main__":
    unittest.main()
