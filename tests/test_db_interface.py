from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

# Ensure the src/ folder is on the import path
ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from db_interface import DatabaseInterface  # noqa: E402


class TestDatabaseInterface(unittest.TestCase):
    def setUp(self) -> None:
        tmp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(tmp_dir.cleanup)

        self.db_path = Path(tmp_dir.name) / "test.db"
        self.db = DatabaseInterface(self.db_path)
        self.db.create_table_if_not_exists()

    def test_create_and_get_record(self) -> None:
        new_id = self.db.create_record(name="Alpha", value=123.0)
        rec = self.db.get_record(new_id)
        self.assertIsNotNone(rec)
        self.assertEqual(rec.name, "Alpha")
        self.assertAlmostEqual(rec.value, 123.0)

    def test_update_record(self) -> None:
        new_id = self.db.create_record(name="Beta", value=50.0)
        rows = self.db.update_record(new_id, value=75.0)
        self.assertEqual(rows, 1)

        rec = self.db.get_record(new_id)
        self.assertIsNotNone(rec)
        self.assertAlmostEqual(rec.value, 75.0)

    def test_delete_record(self) -> None:
        new_id = self.db.create_record(name="Gamma", value=10.0)
        rows = self.db.delete_record(new_id)
        self.assertEqual(rows, 1)

        rec = self.db.get_record(new_id)
        self.assertIsNone(rec)


if __name__ == "__main__":
    unittest.main()
