import argparse
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3


# Customize these fields to match the records you want to collect.
FIELDS = [
    ("name", True),
    ("notes", False),
]


def initialize_database(connection):
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            data TEXT NOT NULL
        )
        """
    )


def prompt_for_record():
    record = {}
    print("\nEnter a record (:q at any prompt to quit).")
    for field, required in FIELDS:
        requirement = "required" if required else "optional"
        while True:
            try:
                value = input(f"{field} ({requirement}): ").strip()
            except EOFError:
                print()
                return None

            if value == ":q":
                return None
            if required and not value:
                print(f"{field} cannot be blank.")
                continue
            record[field] = value
            break
    return record


def save_record(connection, record):
    created_at = datetime.now(timezone.utc).isoformat()
    connection.execute(
        "INSERT INTO records (created_at, data) VALUES (?, ?)",
        (created_at, json.dumps(record)),
    )


def list_records(connection):
    rows = connection.execute(
        "SELECT id, created_at, data FROM records ORDER BY id"
    ).fetchall()
    if not rows:
        print("No records saved yet.")
        return

    for record_id, created_at, data in rows:
        print(f"\nRecord #{record_id} — {created_at}")
        for field, value in json.loads(data).items():
            print(f"  {field}: {value}")


def main():
    parser = argparse.ArgumentParser(description="Enter and review custom records.")
    parser.add_argument(
        "--database",
        default="records.sqlite3",
        help="SQLite database file (default: records.sqlite3)",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="show saved records instead of entering a new one",
    )
    args = parser.parse_args()

    database_path = Path(args.database)
    database_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with closing(sqlite3.connect(database_path)) as connection, connection:
            initialize_database(connection)
            if args.list:
                list_records(connection)
                return

            print("Data entry framework")
            while True:
                record = prompt_for_record()
                if record is None:
                    print("Finished.")
                    return

                save_record(connection, record)
                print("Record saved.")
                try:
                    again = input("Add another record? [Y/n] ").strip().lower()
                except EOFError:
                    print("\nFinished.")
                    return
                if again in {"n", "no"}:
                    print("Finished.")
                    return
    except (OSError, sqlite3.Error) as error:
        parser.exit(1, f"Error accessing the database: {error}\n")


if __name__ == "__main__":
    main()
