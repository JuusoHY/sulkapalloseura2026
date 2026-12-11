"""Add the final profile index to an existing database without deleting data."""

from pathlib import Path

import db

INDEX_SQL = """CREATE INDEX IF NOT EXISTS idx_announcements_user_date
               ON announcements(user_id, play_date, play_time, id DESC)"""


def main():
    """Create the index in the existing application database."""
    if not Path(db.DATABASE).is_file():
        raise SystemExit("Tietokanta puuttuu. Suorita ensin python init_db.py.")
    db.execute(INDEX_SQL)
    print("Käyttäjäsivujen indeksi on kunnossa.")


if __name__ == "__main__":
    main()
