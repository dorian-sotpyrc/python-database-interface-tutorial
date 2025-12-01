Build Your First Python Database Interface
=========================================

A clean, beginner-friendly tutorial and reference implementation for building a SQLite-backed database module in Python.

This project is the code companion to the PLEX article “Build your first Python database interface.” It shows you how to design a small, reusable interface around SQLite using only the Python standard library.

What this project contains
--------------------------

- A DatabaseInterface class that wraps sqlite3 with:
  - Context-managed connections
  - Automatic commits and rollbacks
  - Parameterised SQL queries
- A simple Record dataclass for typed rows
- A CSV-backed seeding script
- A CLI demo script for CRUD operations
- Unit tests using the built-in unittest library

Project layout
--------------

python-database-interface-tutorial/
  src/
    db_interface.py      - DatabaseInterface and Record
    setup_db.py          - Load CSV data into SQLite
    run_demo.py          - Command-line CRUD demo
    utils.py             - Paths and pretty-print helpers
  data/
    python_db_records.csv
  tests/
    test_db_interface.py - Standard-library unit tests
  records.db             - Created at runtime by the scripts

Quick start
-----------

From the project root:

  python3 src/setup_db.py
  python3 src/run_demo.py
  python3 -m unittest tests.test_db_interface

You should see:

- The sample records from data/python_db_records.csv
- A new record created, updated and deleted
- All tests passing with "OK"

How it works
------------

DatabaseInterface (src/db_interface.py) exposes a small API:

- create_table_if_not_exists()
- create_record(...)
- get_record(id)
- get_all_records(limit=None)
- update_record(id, name=None, value=None)
- delete_record(id)
- delete_all_records()

Internally it uses a context-managed get_connection() that:

- Opens a SQLite connection
- Yields it to your code
- Commits on success or rolls back on error
- Closes the connection cleanly

CSV seeding
-----------

src/setup_db.py:

- Reads data/python_db_records.csv
- Clears existing rows in the records table
- Inserts each record using DatabaseInterface.create_record(...)

CLI demo
--------

src/run_demo.py:

- Prints existing records
- Creates a new record
- Updates it
- Deletes it
- Prints the final state of the table

Tests
-----

tests/test_db_interface.py uses temporary SQLite files to verify:

- Create + get
- Update
- Delete

This keeps the tests isolated and fast.

Requirements
------------

- Python 3.10+ (standard library only)
- SQLite (bundled with Python via sqlite3)

No external dependencies are required.

Further reading
---------------

- Python DB-API (PEP 249): https://peps.python.org/pep-0249/
- Python sqlite3 docs: https://docs.python.org/3/library/sqlite3.html
- SQLite official docs: https://sqlite.org/docs.html
