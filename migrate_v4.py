"""Add checkpoint 4 tables to an existing database without removing data."""

from pathlib import Path
import sqlite3

DATABASE = Path("database.db")

MIGRATION = """
CREATE TABLE IF NOT EXISTS classification_options (
    id INTEGER PRIMARY KEY,
    category TEXT NOT NULL CHECK (category IN ('venue', 'skill')),
    label TEXT NOT NULL,
    UNIQUE (category, label)
);
CREATE TABLE IF NOT EXISTS announcement_classifications (
    announcement_id INTEGER NOT NULL REFERENCES announcements(id) ON DELETE CASCADE,
    option_id INTEGER NOT NULL REFERENCES classification_options(id),
    PRIMARY KEY (announcement_id, option_id)
);
INSERT OR IGNORE INTO classification_options (category, label) VALUES
    ('venue', 'Kumpula UniSport'),
    ('venue', 'Otaniemi UniSport'),
    ('venue', 'Muu pelipaikka'),
    ('skill', 'Aloittelija'),
    ('skill', 'Keskitaso'),
    ('skill', 'Edistynyt');
"""


def main():
    if not DATABASE.is_file():
        raise SystemExit("database.db puuttuu. Suorita ensin python init_db.py.")
    connection = sqlite3.connect(DATABASE)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(MIGRATION)
        connection.commit()
    finally:
        connection.close()
    print("Välipalautuksen 4 tietokantataulut ovat kunnossa.")


if __name__ == "__main__":
    main()
