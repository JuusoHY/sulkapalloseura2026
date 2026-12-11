"""Available classification options and selections for announcements."""

import db


def available():
    """Return the available classification options."""
    return db.query(
        """SELECT id, category, label FROM classification_options
           ORDER BY category, id"""
    )


def selected(announcement_id):
    """Return the selected option identifiers for an announcement."""
    rows = db.query(
        """SELECT option_id FROM announcement_classifications
           WHERE announcement_id = ? ORDER BY option_id""",
        [announcement_id],
    )
    return [row["option_id"] for row in rows]


def labels(announcement_id):
    """Return the classification labels for an announcement."""
    return db.query(
        """SELECT o.category, o.label
           FROM classification_options o
           JOIN announcement_classifications ac ON ac.option_id = o.id
           WHERE ac.announcement_id = ?
           ORDER BY o.category, o.id""",
        [announcement_id],
    )


def validate(raw_ids, options):
    """Return valid ID list and potential errors, never trusting form values."""
    valid_ids = {row["id"] for row in options}
    result = []
    for raw_id in raw_ids:
        try:
            option_id = int(raw_id)
        except ValueError:
            return [], ["Valittu luokittelu ei ole kelvollinen."]
        if option_id not in valid_ids:
            return [], ["Valittu luokittelu ei ole kelvollinen."]
        if option_id not in result:
            result.append(option_id)
    return result, []


def save(announcement_id, option_ids):
    """Replace announcement classifications in one database transaction."""
    connection = db.get_connection()
    try:
        with connection:
            connection.execute(
                "DELETE FROM announcement_classifications WHERE announcement_id = ?",
                [announcement_id],
            )
            connection.executemany(
                """INSERT INTO announcement_classifications
                   (announcement_id, option_id) VALUES (?, ?)""",
                [(announcement_id, option_id) for option_id in option_ids],
            )
    finally:
        connection.close()
