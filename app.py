"""Sulkapalloseura: Flask application for finding badminton partners."""

from datetime import date
import os
import re
import secrets
import sqlite3

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import announcements
import classifications
import comments
import users

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
PAGE_SIZE = 12


@app.before_request
def prepare_csrf():
    """Create a CSRF token for a new session."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)


def check_csrf():
    """Reject requests without a matching CSRF token."""
    sent = request.form.get("csrf_token", "")
    saved = session.get("csrf_token", "")
    if not sent or not sent.isascii() or not secrets.compare_digest(sent, saved):
        abort(403)


def logged_in():
    """Return whether the session contains a logged-in user."""
    return "user_id" in session


def require_announcement(announcement_id):
    """Fetch an announcement or return a not-found response."""
    announcement = announcements.get(announcement_id)
    if announcement is None:
        abort(404)
    return announcement


def check_owner(announcement):
    """Reject access unless the current user owns the announcement."""
    if not logged_in() or announcement["user_id"] != session["user_id"]:
        abort(403)


def form_values():
    """Read and normalize the announcement form values."""
    return {
        "title": request.form.get("title", "").strip(),
        "location": request.form.get("location", "").strip(),
        "play_date": request.form.get("play_date", "").strip(),
        "play_time": request.form.get("play_time", "").strip(),
        "players_needed": request.form.get("players_needed", "").strip(),
        "description": request.form.get("description", "").strip(),
    }


def validate_announcement(values):
    """Collect all errors so users can correct their form in one go."""
    errors = []
    if not 3 <= len(values["title"]) <= 100:
        errors.append("Otsikon pituuden tulee olla 3–100 merkkiä.")
    if not 2 <= len(values["location"]) <= 100:
        errors.append("Pelipaikan pituuden tulee olla 2–100 merkkiä.")
    try:
        if date.fromisoformat(values["play_date"]).isoformat() != values["play_date"]:
            raise ValueError("Noncanonical date")
    except ValueError:
        errors.append("Anna kelvollinen pelipäivä.")
    if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", values["play_time"]):
        errors.append("Anna kelvollinen kellonaika (TT:MM).")
    try:
        players_needed = int(values["players_needed"])
    except ValueError:
        errors.append("Pelaajien määrä tulee antaa kokonaislukuna.")
    else:
        if not 1 <= players_needed <= 20:
            errors.append("Pelaajien määrän tulee olla 1–20.")
    if len(values["description"]) > 1000:
        errors.append("Kuvaus saa olla enintään 1000 merkkiä.")
    return errors


def class_groups(options):
    """Group database options by their classification category."""
    return {
        "venue": [o for o in options if o["category"] == "venue"],
        "skill": [o for o in options if o["category"] == "skill"],
    }


def announcement_form(heading, announcement, values, selected_ids, errors=None):
    """Render a form with its current values and validation errors."""
    options = classifications.available()
    return render_template(
        "announcement_form.html", heading=heading, announcement=announcement,
        values=values, selected_ids=selected_ids,
        groups=class_groups(options), errors=errors or [],
    )


@app.template_filter("format_date")
def format_date(value):
    """Display a stored date in Finnish format without changing its value."""
    try:
        return date.fromisoformat(value).strftime("%d.%m.%Y")
    except ValueError:
        return value


def page_numbers(total_count):
    """Validate the requested page, keeping page one valid for empty lists."""
    page_count = max(1, (total_count + PAGE_SIZE - 1) // PAGE_SIZE)
    page = request.args.get("page", 1, type=int)
    if not 1 <= page <= page_count:
        abort(404)
    return page, page_count


@app.route("/")
def index():
    """Show a page of matching announcements."""
    search = request.args.get("q", "").strip()[:100]
    total_count = announcements.count_all(search)
    page, page_count = page_numbers(total_count)
    return render_template(
        "index.html", announcements=announcements.get_all(search, page, PAGE_SIZE),
        search=search, total_count=total_count, page=page, page_count=page_count,
    )


@app.route("/users/<int:user_id>")
def show_user(user_id):
    """Show profile statistics and a page of the user's announcements."""
    user = users.profile(user_id)
    if user is None:
        abort(404)
    page, page_count = page_numbers(user["announcement_count"])
    return render_template(
        "user.html", user=user,
        announcements=announcements.for_user(user_id, page, PAGE_SIZE),
        page=page, page_count=page_count,
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register a user after validating all submitted fields."""
    if request.method == "GET":
        return render_template("register.html")
    check_csrf()
    username = request.form.get("username", "").strip()
    password1 = request.form.get("password1", "")
    password2 = request.form.get("password2", "")
    errors = []
    if not 3 <= len(username) <= 30 or not username.isalnum():
        errors.append("Tunnuksen tulee sisältää 3–30 kirjainta tai numeroa.")
    if not 8 <= len(password1) <= 128:
        errors.append("Salasanan pituuden tulee olla 8–128 merkkiä.")
    if password1 != password2:
        errors.append("Salasanat eivät täsmää.")
    if errors:
        return render_template("register.html", errors=errors, username=username), 400
    try:
        users.create(username, generate_password_hash(password1))
    except sqlite3.IntegrityError:
        return render_template("register.html", errors=["Tunnus on jo varattu."],
                               username=username), 400
    flash("Tunnus luotu! Voit nyt kirjautua sisään.")
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    """Authenticate a user and start a fresh session."""
    if request.method == "GET":
        return render_template("login.html")
    check_csrf()
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    user = None
    if 3 <= len(username) <= 30 and 8 <= len(password) <= 128:
        user = users.login_details(username)
    if user is None or not check_password_hash(user["password_hash"], password):
        return render_template("login.html", error="Väärä tunnus tai salasana.",
                               username=username), 400
    session.clear()
    session["user_id"] = user["id"]
    session["username"] = username
    session["csrf_token"] = secrets.token_hex(16)
    flash("Kirjauduit sisään.")
    return redirect(url_for("index"))


@app.route("/logout", methods=["POST"])
def logout():
    """End the session after checking its CSRF token."""
    check_csrf()
    session.clear()
    return redirect(url_for("index"))


@app.route("/announcements/new", methods=["GET", "POST"])
def new_announcement():
    """Display or process the new announcement form."""
    if not logged_in():
        if request.method == "GET":
            return redirect(url_for("login"))
        abort(403)
    if request.method == "GET":
        return announcement_form("Uusi pelivuoro", None, {}, [])
    check_csrf()
    values = form_values()
    options = classifications.available()
    selected_ids, class_errors = classifications.validate(
        request.form.getlist("class_ids"), options,
    )
    errors = validate_announcement(values) + class_errors
    if errors:
        return announcement_form(
            "Uusi pelivuoro", None, values,
            request.form.getlist("class_ids"), errors,
        ), 400
    announcement_id = announcements.create(session["user_id"], values)
    classifications.save(announcement_id, selected_ids)
    flash("Pelivuoro lisätty.")
    return redirect(url_for("show_announcement", announcement_id=announcement_id))


@app.route("/announcements/<int:announcement_id>")
def show_announcement(announcement_id):
    """Display an announcement, its classifications and discussion."""
    announcement = require_announcement(announcement_id)
    return render_template(
        "announcement.html", announcement=announcement,
        class_labels=classifications.labels(announcement_id),
        messages=comments.for_announcement(announcement_id),
    )


@app.route("/announcements/<int:announcement_id>/edit", methods=["GET", "POST"])
def edit_announcement(announcement_id):
    """Allow the owner to update an existing announcement."""
    announcement = require_announcement(announcement_id)
    check_owner(announcement)
    if request.method == "GET":
        return announcement_form(
            "Muokkaa pelivuoroa", announcement, dict(announcement),
            classifications.selected(announcement_id),
        )
    check_csrf()
    values = form_values()
    selected_ids, class_errors = classifications.validate(
        request.form.getlist("class_ids"), classifications.available(),
    )
    errors = validate_announcement(values) + class_errors
    if errors:
        return announcement_form(
            "Muokkaa pelivuoroa", announcement, values,
            request.form.getlist("class_ids"), errors,
        ), 400
    announcements.update(announcement_id, session["user_id"], values)
    classifications.save(announcement_id, selected_ids)
    flash("Pelivuoro päivitetty.")
    return redirect(url_for("show_announcement", announcement_id=announcement_id))


@app.route("/announcements/<int:announcement_id>/delete", methods=["GET", "POST"])
def delete_announcement(announcement_id):
    """Allow the owner to confirm and delete an announcement."""
    announcement = require_announcement(announcement_id)
    check_owner(announcement)
    if request.method == "GET":
        return render_template("delete.html", announcement=announcement)
    check_csrf()
    announcements.remove(announcement_id, session["user_id"])
    flash("Pelivuoro poistettu.")
    return redirect(url_for("index"))


@app.route("/announcements/<int:announcement_id>/comments", methods=["POST"])
def add_comment(announcement_id):
    """Add a validated discussion message to an announcement."""
    if not logged_in():
        abort(403)
    check_csrf()
    require_announcement(announcement_id)
    content = request.form.get("content", "").strip()
    if not 1 <= len(content) <= 1000:
        flash("Viestin pituuden tulee olla 1–1000 merkkiä.")
        return redirect(url_for("show_announcement", announcement_id=announcement_id))
    comments.add(announcement_id, session["user_id"], content)
    flash("Viesti lisätty.")
    return redirect(url_for("show_announcement", announcement_id=announcement_id))


if __name__ == "__main__":
    app.run(debug=True)
