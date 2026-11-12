"""Create database.db using the schema.sql file."""

from pathlib import Path
import sqlite3

DATABASE = Path("database.db")
SCHEMA = Path(__file__).with_name("schema.sql")


def main():
    if DATABASE.exists():
        print("Tietokanta on jo olemassa: database.db (ei ylikirjoitettu)")
        return
    connection = sqlite3.connect(DATABASE)
    try:
        connection.executescript(SCHEMA.read_text(encoding="utf-8"))
        connection.commit()
    except Exception:
        connection.close()
        DATABASE.unlink(missing_ok=True)
        raise
    finally:
        connection.close()
    print("Tietokanta luotu: database.db")


if __name__ == "__main__":
    main()
