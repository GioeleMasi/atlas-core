from atlas_core.memory import record_event_revision
import sqlite3
import unittest

from atlas_core.memory import initialize_schema, get_latest_event


class MemoryTests(unittest.TestCase):

    def test_missing_event(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)

        initialize_schema(db)

        self.assertIsNone(get_latest_event(db, "unknown"))
    def test_latest_revision(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)

        # Arrange
        initialize_schema(db)

        record_event_revision(
            db, "interview-001", "Job interview",
            "2026-12-30T09:00:00Z",
            "2026-12-28T08:00:00Z",
            "synthetic_test"
        )

        record_event_revision(
            db, "interview-001", "Job interview",
            "2026-12-30T11:00:00Z",
            "2026-12-29T14:00:00Z",
            "synthetic_test"
        )

        # Act
        event = get_latest_event(db, "interview-001")

        # Assert
        self.assertIsNotNone(event)
        self.assertEqual(event[3], "2026-12-30T11:00:00Z")
        history = db.execute(
            "SELECT starts_at FROM event_revisions ORDER BY id"
        ).fetchall()

        self.assertEqual(len(history), 2)
