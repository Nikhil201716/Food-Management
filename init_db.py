from __future__ import annotations

import argparse

from database import DB_PATH, initialize_database


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize the food management SQLite DB.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Drop existing tables and reload all records from the CSV files.",
    )
    args = parser.parse_args()

    counts = initialize_database(force=args.force)
    print(f"Database ready: {DB_PATH}")
    for table_name, row_count in counts.items():
        print(f"  {table_name}: {row_count} rows")


if __name__ == "__main__":
    main()
