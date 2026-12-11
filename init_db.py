"""Create database.db using the schema.sql file."""

from contextlib import closing
from pathlib import Path
import sqlite3

DATABASE = Path("database.db")
SCHEMA = Path(__file__).with_name("schema.sql")


def main():
    """Initialize the database if it does not exist."""
    if DATABASE.exists():
        print("Tietokanta on jo olemassa: database.db (ei ylikirjoitettu)")
        return
    schema = SCHEMA.read_text(encoding="utf-8")
    DATABASE.touch(exist_ok=False)
    try:
        with closing(sqlite3.connect(DATABASE)) as connection:
            connection.executescript(schema)
            connection.commit()
    except (OSError, sqlite3.Error):
        DATABASE.unlink(missing_ok=True)
        raise
    print("Tietokanta luotu: database.db")


if __name__ == "__main__":
    main()
