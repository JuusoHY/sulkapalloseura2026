"""Database queries for badminton announcements."""

import db


def get(announcement_id):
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


def get_all(search):
    sql = """SELECT a.id, a.user_id, a.title, a.location, a.play_date,
                    a.play_time, a.players_needed, u.username
             FROM announcements a
             JOIN users u ON u.id = a.user_id"""
    params = []
    if search:
        sql += " WHERE a.title LIKE ? OR a.location LIKE ? OR a.description LIKE ?"
        pattern = f"%{search}%"
        params = [pattern, pattern, pattern]
    sql += " ORDER BY a.play_date, a.play_time, a.id DESC"
    return db.query(sql, params)


def for_user(user_id):
    return db.query(
        """SELECT id, title, location, play_date, play_time, players_needed
           FROM announcements WHERE user_id = ?
           ORDER BY play_date, play_time, id DESC""",
        [user_id],
    )


def create(user_id, values):
    return db.execute(
        """INSERT INTO announcements
           (user_id, title, location, play_date, play_time, players_needed, description)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        [user_id, values["title"], values["location"], values["play_date"],
         values["play_time"], int(values["players_needed"]), values["description"]],
    )


def update(announcement_id, user_id, values):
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
    db.execute("DELETE FROM announcements WHERE id = ? AND user_id = ?",
               [announcement_id, user_id])
