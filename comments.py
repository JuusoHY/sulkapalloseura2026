"""Database queries for discussion messages on badminton announcements."""

import db


def for_announcement(announcement_id):
    return db.query(
        """SELECT c.id, c.user_id, c.content, c.created_at, u.username
           FROM comments c JOIN users u ON u.id = c.user_id
           WHERE c.announcement_id = ?
           ORDER BY c.id""",
        [announcement_id],
    )


def add(announcement_id, user_id, content):
    return db.execute(
        """INSERT INTO comments (announcement_id, user_id, content)
           VALUES (?, ?, ?)""",
        [announcement_id, user_id, content],
    )
