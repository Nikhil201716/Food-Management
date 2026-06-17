from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Iterable

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "food_management.db"

CSV_TABLES = {
    "providers": BASE_DIR / "providers_data.csv",
    "receivers": BASE_DIR / "receivers_data.csv",
    "food_listings": BASE_DIR / "food_listings_data.csv",
    "claims": BASE_DIR / "claims_data.csv",
}

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS providers (
    Provider_ID INTEGER PRIMARY KEY,
    Name TEXT NOT NULL,
    Type TEXT NOT NULL,
    Address TEXT NOT NULL,
    City TEXT NOT NULL,
    Contact TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS receivers (
    Receiver_ID INTEGER PRIMARY KEY,
    Name TEXT NOT NULL,
    Type TEXT NOT NULL,
    City TEXT NOT NULL,
    Contact TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS food_listings (
    Food_ID INTEGER PRIMARY KEY,
    Food_Name TEXT NOT NULL,
    Quantity INTEGER NOT NULL CHECK (Quantity > 0),
    Expiry_Date TEXT NOT NULL,
    Provider_ID INTEGER NOT NULL,
    Provider_Type TEXT NOT NULL,
    Location TEXT NOT NULL,
    Food_Type TEXT NOT NULL,
    Meal_Type TEXT NOT NULL,
    FOREIGN KEY (Provider_ID) REFERENCES providers(Provider_ID)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS claims (
    Claim_ID INTEGER PRIMARY KEY,
    Food_ID INTEGER NOT NULL,
    Receiver_ID INTEGER NOT NULL,
    Status TEXT NOT NULL CHECK (Status IN ('Pending', 'Completed', 'Cancelled')),
    Timestamp TEXT NOT NULL,
    FOREIGN KEY (Food_ID) REFERENCES food_listings(Food_ID)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (Receiver_ID) REFERENCES receivers(Receiver_ID)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_provider_city ON providers(City);
CREATE INDEX IF NOT EXISTS idx_receiver_city ON receivers(City);
CREATE INDEX IF NOT EXISTS idx_food_provider ON food_listings(Provider_ID);
CREATE INDEX IF NOT EXISTS idx_food_location ON food_listings(Location);
CREATE INDEX IF NOT EXISTS idx_food_expiry ON food_listings(Expiry_Date);
CREATE INDEX IF NOT EXISTS idx_claim_food ON claims(Food_ID);
CREATE INDEX IF NOT EXISTS idx_claim_receiver ON claims(Receiver_ID);
CREATE INDEX IF NOT EXISTS idx_claim_status ON claims(Status);
"""


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _prepare_csv(table_name: str, csv_path: Path) -> pd.DataFrame:
    frame = pd.read_csv(csv_path)
    if table_name == "food_listings":
        frame["Expiry_Date"] = pd.to_datetime(frame["Expiry_Date"]).dt.strftime("%Y-%m-%d")
    elif table_name == "claims":
        frame["Timestamp"] = pd.to_datetime(frame["Timestamp"]).dt.strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    return frame


def initialize_database(force: bool = False) -> dict[str, int]:
    missing = [str(path.name) for path in CSV_TABLES.values() if not path.exists()]
    if missing:
        raise FileNotFoundError(f"Missing source files: {', '.join(missing)}")

    with get_connection() as connection:
        if force:
            connection.executescript(
                """
                DROP TABLE IF EXISTS claims;
                DROP TABLE IF EXISTS food_listings;
                DROP TABLE IF EXISTS receivers;
                DROP TABLE IF EXISTS providers;
                """
            )
        connection.executescript(SCHEMA_SQL)

        loaded_rows: dict[str, int] = {}
        for table_name, csv_path in CSV_TABLES.items():
            existing = connection.execute(
                f"SELECT COUNT(*) FROM {table_name}"
            ).fetchone()[0]
            if existing == 0:
                frame = _prepare_csv(table_name, csv_path)
                frame.to_sql(table_name, connection, if_exists="append", index=False)
                loaded_rows[table_name] = len(frame)
            else:
                loaded_rows[table_name] = existing

    return loaded_rows


def fetch_dataframe(query: str, params: dict[str, Any] | None = None) -> pd.DataFrame:
    with get_connection() as connection:
        return pd.read_sql_query(query, connection, params=params or {})


def execute_write(query: str, params: dict[str, Any] | Iterable[Any]) -> int:
    with get_connection() as connection:
        cursor = connection.execute(query, params)
        connection.commit()
        return cursor.rowcount


def next_id(table_name: str, id_column: str) -> int:
    allowed = {
        ("providers", "Provider_ID"),
        ("receivers", "Receiver_ID"),
        ("food_listings", "Food_ID"),
        ("claims", "Claim_ID"),
    }
    if (table_name, id_column) not in allowed:
        raise ValueError("Unsupported table or ID column")

    with get_connection() as connection:
        return int(
            connection.execute(
                f"SELECT COALESCE(MAX({id_column}), 0) + 1 FROM {table_name}"
            ).fetchone()[0]
        )
