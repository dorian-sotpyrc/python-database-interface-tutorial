from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from db_interface import DatabaseInterface
from utils import DB_PATH, DATA_DIR


def load_csv_records(csv_path: Path) -> list[dict]:
    """
    Load records from a CSV file into a list of dicts.

    Expected CSV columns: id, name, value, created_at
    (created_at can be blank; we will fill with today's date).
    """
    records: list[dict] = []

    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not row.get("name"):
                continue  # skip empty lines

            created_at = row.get("created_at") or datetime.utcnow().date().isoformat()

            records.append(
                {
                    "id": int(row["id"]),
                    "name": row["name"],
                    "value": float(row["value"]),
                    "created_at": created_at,
                }
            )

    return records


def main() -> None:
    db = DatabaseInterface(DB_PATH)
    db.create_table_if_not_exists()

    csv_path = DATA_DIR / "python_db_records.csv"
    if not csv_path.exists():
        raise SystemExit(
            f"CSV not found at {csv_path}. "
            "Make sure data/python_db_records.csv exists."
        )

    records = load_csv_records(csv_path)

    # Clear existing data, then load fresh from CSV
    deleted = db.delete_all_records()
    print(f"Cleared {deleted} existing records.")

    for rec in records:
        db.create_record(
            name=rec["name"],
            value=rec["value"],
            created_at=rec["created_at"],
            id_override=rec["id"],
        )

    print(f"Inserted {len(records)} records from CSV into {DB_PATH}.")


if __name__ == "__main__":
    main()
