"""Database queries for badminton announcements."""

import db

USER_PAGE_SQL = """SELECT id, title, location, play_date, play_time, players_needed
                   FROM announcements WHERE user_id = ?
                   ORDER BY play_date, play_time, id DESC LIMIT ? OFFSET ?"""


def get(announcement_id):
    """Return a single announcement and its author, if it exists."""
    rows = db.query(
        """SELECT a.id, a.user_id, a.title, a.location, a.play_date,
                  a.play_time, a.players_needed, a.description, a.created_at,
                  u.username
           FROM announcements a
           JOIN users u ON u.id = a.user_id
           WHERE a.id = ?""",
        [announcement_id],
    )
    return rows[0] if rows else None


def search_filter(search):
    """Return a fixed SQL condition and bound search parameters."""
    if not search:
        return "", []
    pattern = f"%{search}%"
    return (
        " WHERE a.title LIKE ? OR a.location LIKE ? OR a.description LIKE ?",
        [pattern, pattern, pattern],
    )


def count_all(search):
    """Count all announcements matching the search."""
    condition, params = search_filter(search)
    sql = "SELECT COUNT(a.id) FROM announcements a" + condition
    return db.query(sql, params)[0][0]


def get_all(search, page, page_size):
    """Return only one page of announcements in deterministic order."""
    sql = """SELECT a.id, a.user_id, a.title, a.location, a.play_date,
                    a.play_time, a.players_needed, u.username
             FROM announcements a
             JOIN users u ON u.id = a.user_id"""
    condition, params = search_filter(search)
    sql += condition + " ORDER BY a.play_date, a.play_time, a.id DESC LIMIT ? OFFSET ?"
    params.extend([page_size, (page - 1) * page_size])
    return db.query(sql, params)


def for_user(user_id, page, page_size):
    """Return one page of the user's announcements."""
    return db.query(
        USER_PAGE_SQL,
        [user_id, page_size, (page - 1) * page_size],
    )


def create(user_id, values):
    """Insert an announcement and return its database identifier."""
    return db.execute(
        """INSERT INTO announcements
           (user_id, title, location, play_date, play_time, players_needed, description)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        [user_id, values["title"], values["location"], values["play_date"],
         values["play_time"], int(values["players_needed"]), values["description"]],
    )


def update(announcement_id, user_id, values):
    """Update the announcement belonging to the specified user."""
    db.execute(
        """UPDATE announcements
           SET title = ?, location = ?, play_date = ?, play_time = ?,
               players_needed = ?, description = ?
           WHERE id = ? AND user_id = ?""",
        [values["title"], values["location"], values["play_date"],
         values["play_time"], int(values["players_needed"]),
         values["description"], announcement_id, user_id],
    )


def remove(announcement_id, user_id):
    """Delete an announcement belonging to the specified user."""
    db.execute("DELETE FROM announcements WHERE id = ? AND user_id = ?",
               [announcement_id, user_id])
