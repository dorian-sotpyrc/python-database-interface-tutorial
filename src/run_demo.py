from __future__ import annotations

from db_interface import DatabaseInterface
from utils import DB_PATH, pretty_print_record, pretty_print_records


def main() -> None:
    db = DatabaseInterface(DB_PATH)
    db.create_table_if_not_exists()

    print(f"Using database at: {DB_PATH}")

    # Show existing records
    print("\n--- Existing records ---")
    records = db.get_all_records()
    if records:
        pretty_print_records(records)
    else:
        print("No records yet. Run `python src/setup_db.py` to seed from CSV.")

    # Create a new record
    print("\n--- Creating a new record ---")
    new_id = db.create_record(name="Zeta", value=400.0)
    new_record = db.get_record(new_id)
    if new_record:
        pretty_print_record(new_record)

    # Update the record
    print("\n--- Updating the new record ---")
    updated_rows = db.update_record(new_id, value=425.0)
    print(f"Rows updated: {updated_rows}")
    updated = db.get_record(new_id)
    if updated:
        pretty_print_record(updated)

    # Delete the record
    print("\n--- Deleting the new record ---")
    deleted_rows = db.delete_record(new_id)
    print(f"Rows deleted: {deleted_rows}")

    # Final view
    print("\n--- Final records ---")
    final_records = db.get_all_records()
    pretty_print_records(final_records)


if __name__ == "__main__":
    main()
