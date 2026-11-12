"""Sulkapalloseura: Flask web application for finding badminton partners."""

from datetime import date
import re
import secrets
import sqlite3
import os

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import db

app = Flask(__name__)
# For local development a fresh key is created at every server restart.
# Set SECRET_KEY in the environment if persistent sessions are needed.
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)


@app.before_request
def prepare_csrf():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)


def check_csrf():
    sent_token = request.form.get("csrf_token", "")
    saved_token = session.get("csrf_token", "")
    if not sent_token or not secrets.compare_digest(sent_token, saved_token):
        abort(403)


def logged_in():
    return "user_id" in session


def get_announcement(announcement_id):
    sql = """SELECT a.*, u.username
             FROM announcements a JOIN users u ON u.id = a.user_id
             WHERE a.id = ?"""
    results = db.query(sql, [announcement_id])
    if not results:
        abort(404)
    return results[0]


def check_owner(announcement):
    if not logged_in() or announcement["user_id"] != session["user_id"]:
        abort(403)


def form_values():
    return {
        "title": request.form.get("title", "").strip(),
        "location": request.form.get("location", "").strip(),
        "play_date": request.form.get("play_date", "").strip(),
        "play_time": request.form.get("play_time", "").strip(),
        "players_needed": request.form.get("players_needed", "").strip(),
        "description": request.form.get("description", "").strip(),
    }


def validate_announcement(values):
    if not 3 <= len(values["title"]) <= 100:
        return "Otsikon pituuden tulee olla 3–100 merkkiä."
    if not 2 <= len(values["location"]) <= 100:
        return "Pelipaikan pituuden tulee olla 2–100 merkkiä."
    try:
        date.fromisoformat(values["play_date"])
    except ValueError:
        return "Anna kelvollinen pelipäivä."
    if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", values["play_time"]):
        return "Anna kelvollinen kellonaika (TT:MM)."
    try:
        players_needed = int(values["players_needed"])
    except ValueError:
        return "Pelaajien määrä tulee antaa kokonaislukuna."
    if not 1 <= players_needed <= 20:
        return "Pelaajien määrän tulee olla 1–20."
    if len(values["description"]) > 1000:
        return "Kuvaus saa olla enintään 1000 merkkiä."
    return None


@app.route("/")
def index():
    search = request.args.get("q", "").strip()[:100]
    sql = """SELECT a.id, a.title, a.location, a.play_date, a.play_time,
                    a.players_needed, u.username
             FROM announcements a JOIN users u ON u.id = a.user_id"""
    params = []
    if search:
        sql += " WHERE a.title LIKE ? OR a.location LIKE ? OR a.description LIKE ?"
        pattern = "%" + search + "%"
        params = [pattern, pattern, pattern]
    sql += " ORDER BY a.play_date, a.play_time, a.id DESC"
    announcements = db.query(sql, params)
    return render_template("index.html", announcements=announcements, search=search)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    check_csrf()
    username = request.form.get("username", "").strip()
    password1 = request.form.get("password1", "")
    password2 = request.form.get("password2", "")
    error = None
    if not 3 <= len(username) <= 30 or not username.isalnum():
        error = "Tunnuksen tulee sisältää 3–30 kirjainta tai numeroa."
    elif not 8 <= len(password1) <= 128:
        error = "Salasanan pituuden tulee olla 8–128 merkkiä."
    elif password1 != password2:
        error = "Salasanat eivät täsmää."
    if error:
        return render_template("register.html", error=error, username=username), 400

    try:
        db.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                   [username, generate_password_hash(password1)])
    except sqlite3.IntegrityError:
        return render_template("register.html", error="Tunnus on jo varattu.",
                               username=username), 400
    flash("Tunnus luotu! Voit nyt kirjautua sisään.")
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    check_csrf()
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    users = db.query("SELECT id, password_hash FROM users WHERE username = ?", [username])
    if not users or not check_password_hash(users[0]["password_hash"], password):
        return render_template("login.html", error="Väärä tunnus tai salasana.",
                               username=username), 400

    session.clear()
    session["user_id"] = users[0]["id"]
    session["username"] = username
    session["csrf_token"] = secrets.token_hex(16)
    return redirect(url_for("index"))


@app.route("/logout", methods=["POST"])
def logout():
    check_csrf()
    session.clear()
    return redirect(url_for("index"))


@app.route("/announcements/new", methods=["GET", "POST"])
def new_announcement():
    if not logged_in():
        if request.method == "GET":
            return redirect(url_for("login"))
        abort(403)
    if request.method == "GET":
        return render_template("announcement_form.html", heading="Uusi pelivuoro",
                               announcement=None, values={})

    check_csrf()
    values = form_values()
    error = validate_announcement(values)
    if error:
        return render_template("announcement_form.html", heading="Uusi pelivuoro",
                               announcement=None, values=values, error=error), 400
    announcement_id = db.execute(
        """INSERT INTO announcements
           (user_id, title, location, play_date, play_time, players_needed, description)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        [session["user_id"], values["title"], values["location"],
         values["play_date"], values["play_time"], int(values["players_needed"]),
         values["description"]],
    )
    flash("Pelivuoro lisätty.")
    return redirect(url_for("show_announcement", announcement_id=announcement_id))


@app.route("/announcements/<int:announcement_id>")
def show_announcement(announcement_id):
    announcement = get_announcement(announcement_id)
    return render_template("announcement.html", announcement=announcement)


@app.route("/announcements/<int:announcement_id>/edit", methods=["GET", "POST"])
def edit_announcement(announcement_id):
    announcement = get_announcement(announcement_id)
    check_owner(announcement)
    if request.method == "GET":
        return render_template("announcement_form.html", heading="Muokkaa pelivuoroa",
                               announcement=announcement, values=dict(announcement))

    check_csrf()
    values = form_values()
    error = validate_announcement(values)
    if error:
        return render_template("announcement_form.html", heading="Muokkaa pelivuoroa",
                               announcement=announcement, values=values, error=error), 400
    db.execute(
        """UPDATE announcements
           SET title = ?, location = ?, play_date = ?, play_time = ?,
               players_needed = ?, description = ?
           WHERE id = ? AND user_id = ?""",
        [values["title"], values["location"], values["play_date"],
         values["play_time"], int(values["players_needed"]),
         values["description"], announcement_id, session["user_id"]],
    )
    flash("Pelivuoro päivitetty.")
    return redirect(url_for("show_announcement", announcement_id=announcement_id))


@app.route("/announcements/<int:announcement_id>/delete", methods=["GET", "POST"])
def delete_announcement(announcement_id):
    announcement = get_announcement(announcement_id)
    check_owner(announcement)
    if request.method == "GET":
        return render_template("delete.html", announcement=announcement)
    check_csrf()
    db.execute("DELETE FROM announcements WHERE id = ? AND user_id = ?",
               [announcement_id, session["user_id"]])
    flash("Pelivuoro poistettu.")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
