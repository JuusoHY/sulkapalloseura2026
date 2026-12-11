"""Create a reproducible large test database, never overwriting an existing file."""

import argparse
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
import sqlite3

SCHEMA = Path(__file__).with_name("schema.sql")
DEFAULT_USERS = 1000
DEFAULT_ANNOUNCEMENTS = 100000


def announcement_rows(user_count, announcement_count):
    """Generate valid deterministic test announcements without a large Python list."""
    start = date(2027, 1, 1)
    for number in range(announcement_count):
        day = start + timedelta(days=(number * 17) % 365)
        yield (
            number % user_count + 1, f"Testivuoro {number + 1}",
            "Kumpula UniSport" if number % 2 == 0 else "Otaniemi UniSport",
            day.isoformat(), f"{8 + number % 13:02d}:00", 1 + number % 4,
            "Keinotekoinen ilmoitus tehokkuustestiä varten.",
        )


def create_dataset(path, user_count, announcement_count):
    """Create a separate database with synthetic users, announcements and related data."""
    if user_count < 1 or announcement_count < 1:
        raise ValueError("Both counts must be positive")
    path = Path(path)
    if path.name.lower() == "database.db":
        raise ValueError("Use a separate test database, not database.db")
    schema = SCHEMA.read_text(encoding="utf-8")
    # Exclusive creation protects existing databases even when the path is reused.
    path.touch(exist_ok=False)
    try:
        with closing(sqlite3.connect(path)) as connection:
            connection.executescript(schema)
            with connection:
                # These synthetic accounts are deliberately disabled for login.
                connection.executemany(
                    "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                    ((f"seeduser{number}", "!") for number in range(1, user_count + 1)),
                )
                connection.executemany(
                    """INSERT INTO announcements
                       (user_id, title, location, play_date, play_time,
                        players_needed, description) VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    announcement_rows(user_count, announcement_count),
                )
                connection.executemany(
                    """INSERT INTO announcement_classifications (announcement_id, option_id)
                       VALUES (?, ?)""",
                    ((number, option) for number in range(1, announcement_count + 1)
                     for option in (1 + (number - 1) % 2, 4 + number % 3)),
                )
                connection.executemany(
                    """INSERT INTO comments (announcement_id, user_id, content)
                       VALUES (?, ?, ?)""",
                    ((number, number % user_count + 1, "Testiviesti")
                     for number in range(1, announcement_count + 1, 10)),
                )
    except (OSError, sqlite3.Error):
        path.unlink(missing_ok=True)
        raise


def main():
    """Read command-line arguments and generate the requested data."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", default="benchmark.db", type=Path)
    parser.add_argument("--users", default=DEFAULT_USERS, type=int)
    parser.add_argument("--announcements", default=DEFAULT_ANNOUNCEMENTS, type=int)
    args = parser.parse_args()
    create_dataset(args.database, args.users, args.announcements)
    print(f"Testitietokanta: {args.database}; {args.users} käyttäjää, "
          f"{args.announcements} ilmoitusta.")


if __name__ == "__main__":
    main()
