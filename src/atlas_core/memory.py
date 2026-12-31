import sqlite3


def initialize_schema(db: sqlite3.Connection) -> None:
    """Initialize the database schema."""

    db.execute("""
        CREATE TABLE IF NOT EXISTS event_revisions (
            id INTEGER PRIMARY KEY,
            event_key TEXT NOT NULL,
            title TEXT NOT NULL,
            starts_at TEXT NOT NULL,
            recorded_at TEXT NOT NULL,
            source TEXT NOT NULL
        )
    """)
def record_event_revision(
    db: sqlite3.Connection,
    event_key: str,
    title: str,
    starts_at: str,
    recorded_at: str,
    source: str
) -> None:
    """Store a new revision of an event."""

    db.execute(
        """
        INSERT INTO event_revisions
            (event_key, title, starts_at, recorded_at, source)
        VALUES (?, ?, ?, ?, ?)
        """,
        (event_key, title, starts_at, recorded_at, source)
    )
def get_latest_event(
    db: sqlite3.Connection,
    event_key: str
) -> tuple | None:
    """Retrieve the latest revision of an event."""

    return db.execute(
        """
        SELECT *
        FROM event_revisions
        WHERE event_key = ?
        ORDER BY recorded_at DESC, id DESC
        LIMIT 1
        """,
        (event_key,)
    ).fetchone()
def get_latest_events(db: sqlite3.Connection) -> list:
    keys = db.execute(
        "SELECT DISTINCT event_key FROM event_revisions"
    ).fetchall()

    events = []

    for (event_key,) in keys:
        event = get_latest_event(db, event_key)

        if event is not None:
            events.append(event)

    return events