"""Measure the actual Flask profile response with and without the new index."""

import argparse
from contextlib import closing
from pathlib import Path
import platform
import sqlite3
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

import announcements
import app
import db
from migrate_final import INDEX_SQL
from seed import DEFAULT_ANNOUNCEMENTS, DEFAULT_USERS, create_dataset

PAGE_URL = "/users/1?page=1"
WARMUP = 5
REPEATS = 30
START = "<!-- benchmark-start -->"
END = "<!-- benchmark-end -->"
README = Path(__file__).with_name("README.md")


def measure(client):
    """Time complete HTTP responses, including SQL and Jinja rendering."""
    times = []
    response = None
    for number in range(WARMUP + REPEATS):
        start = perf_counter()
        response = client.get(PAGE_URL)
        elapsed = (perf_counter() - start) * 1000
        if response.status_code != 200 or b"seeduser1" not in response.data:
            raise RuntimeError("Profile request failed")
        if number >= WARMUP:
            times.append(elapsed)
    return median(times), response.data


def query_plan(connection):
    """Show SQLite's plan for the paginated profile list query."""
    rows = connection.execute(
        "EXPLAIN QUERY PLAN " + announcements.USER_PAGE_SQL,
        (1, app.PAGE_SIZE, 0),
    ).fetchall()
    return "; ".join(row[3] for row in rows)


def compare(path):
    """Compare otherwise identical requests in a disposable database."""
    old_database = db.DATABASE
    db.DATABASE = str(path)
    try:
        with closing(sqlite3.connect(path)) as connection:
            connection.execute("DROP INDEX IF EXISTS idx_announcements_user_date")
            connection.commit()
            plan_without = query_plan(connection)
            with app.app.test_client() as client:
                without, html_without = measure(client)
                connection.execute(INDEX_SQL)
                connection.commit()
                plan_with = query_plan(connection)
                with_index, html_with = measure(client)
            if html_without != html_with:
                raise RuntimeError("The two profile responses differ")
        return without, with_index, plan_without, plan_with
    finally:
        db.DATABASE = old_database


def report_text(results, user_count, announcement_count):
    """Format the measured results as Markdown for the course report."""
    without, with_index, plan_without, plan_with = results
    return f"""Testi suoritettiin erillisellä automaattisesti luodulla SQLite-tietokannalla.
Tietokannassa oli {user_count} käyttäjää, {announcement_count} ilmoitusta,
{announcement_count * 2} luokitteluvalintaa ja {(announcement_count + 9) // 10} viestiä.
Testidata on toistettavissa tiedostolla `seed.py`.

Testattu sivu: käyttäjän 1 profiilisivu (`{PAGE_URL}`). Sivulla näytetään
ilmoitusten kokonaismäärä ja enintään {app.PAGE_SIZE} ilmoitusta. Mittaus tehtiin
Flaskin testiasiakkaalla koko HTTP-vastauksen muodostamisesta (SQL-kyselyt ja
HTML-sivupohja mukaan lukien), ilman selaimen tai verkkoyhteyden viivettä.
Kummassakin tilanteessa tehtiin {WARMUP} lämmityspyyntöä ja {REPEATS} mitattua
pyyntöä. Taulukon ajat ovat mediaaneja.

| Indeksi | Sivun muodostamisaika |
| --- | ---: |
| Ilman käyttäjäindeksiä | {without:.3f} ms |
| Käyttäjäindeksin kanssa | {with_index:.3f} ms |

Indeksi `idx_announcements_user_date` on määritelty sarakkeille
`(user_id, play_date, play_time, id DESC)`. Se auttaa hakemaan käyttäjän
ilmoituksia suoraan oikeassa järjestyksessä ja laskemaan ilmoitusten määrän.
Muut indeksit pysyivät molemmissa mittauksissa samoina.

Ilman indeksiä / indeksin kanssa -aikojen suhde: {without / with_index:.2f}.
Yli yhden oleva suhde tarkoittaa, että sivun muodostaminen nopeutui.
Molemmilla kerroilla palvelimen palauttama HTML oli sama.

SQLite `EXPLAIN QUERY PLAN`:

- Ilman indeksiä: `{plan_without}`
- Indeksin kanssa: `{plan_with}`

Mittausympäristö: {platform.system()} {platform.machine()},
Python {platform.python_version()}, SQLite {sqlite3.sqlite_version}.
Ajat kuvaavat tätä testiä ja vaihtelevat koneen ja kuormituksen mukaan."""


def write_readme(report):
    """Replace only the reserved measurement section in README.md."""
    text = README.read_text(encoding="utf-8")
    before, marker, rest = text.partition(START)
    _, end_marker, after = rest.partition(END)
    if not marker or not end_marker:
        raise RuntimeError("README measurement markers are missing")
    README.write_text(before + START + "\n\n" + report + "\n\n" + END + after,
                      encoding="utf-8")


def main():
    """Generate temporary test data, measure both cases and report the results."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--users", default=DEFAULT_USERS, type=int)
    parser.add_argument("--announcements", default=DEFAULT_ANNOUNCEMENTS, type=int)
    parser.add_argument("--write-readme", action="store_true")
    args = parser.parse_args()
    with TemporaryDirectory() as directory:
        path = Path(directory) / "benchmark.db"
        create_dataset(path, args.users, args.announcements)
        results = compare(path)
    report = report_text(results, args.users, args.announcements)
    print(report)
    if args.write_readme:
        write_readme(report)


if __name__ == "__main__":
    main()
