from __future__ import annotations

from pathlib import Path
from typing import Iterable, Mapping, Any


# Project paths -------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "records.db"
DATA_DIR = PROJECT_ROOT / "data"


def pretty_print_record(record: Mapping[str, Any] | Any) -> None:
    """
    Print a single record in a tidy way.
    Accepts either a dict-like object or the Record dataclass.
    """
    if hasattr(record, "__dict__"):
        data = record.__dict__
    else:
        data = dict(record)

    print(
        f"[Record id={data.get('id')}] "
        f"name={data.get('name')} "
        f"value={data.get('value')} "
        f"created_at={data.get('created_at')}"
    )


def pretty_print_records(records: Iterable[Any]) -> None:
    for rec in records:
        pretty_print_record(rec)
