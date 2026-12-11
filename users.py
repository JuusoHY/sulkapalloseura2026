"""Database queries for users and profile statistics."""

import db


def create(username, password_hash):
    """Insert a new user and return the database identifier."""
    return db.execute(
        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
        [username, password_hash],
    )


def login_details(username):
    """Return the identifier and password hash for a username."""
    rows = db.query("SELECT id, password_hash FROM users WHERE username = ?",
                    [username])
    return rows[0] if rows else None


def profile(user_id):
    """Return a user and their announcement count, if the user exists."""
    rows = db.query(
        """SELECT u.id, u.username, COUNT(a.id) AS announcement_count
           FROM users u
           LEFT JOIN announcements a ON a.user_id = u.id
           WHERE u.id = ? GROUP BY u.id, u.username""",
        [user_id],
    )
    return rows[0] if rows else None
