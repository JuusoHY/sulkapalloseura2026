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
CREATE TABLE IF NOT EXISTS comments (
    id INTEGER PRIMARY KEY,
    announcement_id INTEGER NOT NULL REFERENCES announcements(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id),
    content TEXT NOT NULL CHECK (length(content) BETWEEN 1 AND 1000),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_comments_announcement ON comments(announcement_id, id);
INSERT OR IGNORE INTO classification_options (category, label) VALUES
    ('venue', 'Kumpula UniSport'),
    ('venue', 'Otaniemi UniSport'),
    ('venue', 'Muu pelipaikka'),
    ('skill', 'Aloittelija'),
    ('skill', 'Keskitaso'),
    ('skill', 'Edistynyt');
"""


def main():
    """Add missing tables and options to an existing database."""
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
