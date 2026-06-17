from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path
from typing import Any

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
CLEAN_DIR = BASE_DIR / "cleaned_data"
REPORT_PATH = CLEAN_DIR / "preprocessing_report.json"
AUDIT_CSV_PATH = CLEAN_DIR / "preprocessing_audit.csv"
METHODOLOGY_PATH = CLEAN_DIR / "preprocessing_methodology.md"

SOURCE_FILES = {
    "providers": BASE_DIR / "providers_data.csv",
    "receivers": BASE_DIR / "receivers_data.csv",
    "food_listings": BASE_DIR / "food_listings_data.csv",
    "claims": BASE_DIR / "claims_data.csv",
}

CLEAN_FILES = {
    table: CLEAN_DIR / f"{table}_cleaned.csv" for table in SOURCE_FILES
}

PREPROCESSING_STEPS = [
    {
        "step": 1,
        "name": "Preserve source datasets",
        "action": "Original CSV files remain unchanged; cleaned copies are written separately.",
        "reason": (
            "Provider, receiver, food, and claim records are operational evidence. "
            "Overwriting the source would remove traceability."
        ),
        "benefit": (
            "Creates a reliable audit trail and allows the business to reproduce or reverse "
            "every preprocessing decision."
        ),
        "data_removed": "None",
    },
    {
        "step": 2,
        "name": "Profile missing, blank, and duplicate records",
        "action": (
            "Count missing cells, blank strings, duplicate rows, and duplicate primary keys "
            "before cleaning."
        ),
        "reason": (
            "Missing contacts, repeated claims, or duplicated IDs can cause failed pickups, "
            "double allocation, and incorrect reporting."
        ),
        "benefit": "Makes quality risks measurable before data enters operational dashboards.",
        "data_removed": "None",
    },
    {
        "step": 3,
        "name": "Protect identifiers and contact values",
        "action": (
            "IDs are validated as nullable integers; contact values remain text and their "
            "format is not altered."
        ),
        "reason": (
            "IDs must join reliably, while phone numbers may contain country codes, leading "
            "zeros, punctuation, or extensions that would be damaged by numeric conversion."
        ),
        "benefit": "Prevents broken database relationships and preserves contactability.",
        "data_removed": "None",
    },
    {
        "step": 4,
        "name": "Standardize text safely",
        "action": (
            "Leading and trailing whitespace is trimmed from text fields without changing "
            "names, addresses, phone formats, or category meaning."
        ),
        "reason": (
            "Invisible whitespace can split one city or category into multiple dashboard "
            "groups and cause filters to miss valid records."
        ),
        "benefit": "Improves grouping, searching, filtering, and SQL join consistency.",
        "data_removed": "No business values removed; only accidental outer whitespace.",
    },
    {
        "step": 5,
        "name": "Standardize dates while retaining originals",
        "action": (
            "Expiry dates and claim timestamps are converted to ISO formats. Original date "
            "and timestamp text is retained in separate Original_* columns."
        ),
        "reason": (
            "Consistent dates are required for expiry alerts, pending-claim aging, sorting, "
            "and food-safety checks."
        ),
        "benefit": "Enables reliable real-time calculations without losing source evidence.",
        "data_removed": "None",
    },
    {
        "step": 6,
        "name": "Validate quantities and business categories",
        "action": (
            "Quantity is validated as a number; provider type, receiver type, food type, "
            "meal type, and claim status are checked against known operational categories."
        ),
        "reason": (
            "Invalid quantities or status labels can misstate available food and break "
            "operational workflows."
        ),
        "benefit": "Improves KPI accuracy and highlights records requiring human review.",
        "data_removed": "None",
    },
    {
        "step": 7,
        "name": "Validate table relationships",
        "action": (
            "Provider, receiver, and food foreign keys are checked against their master "
            "tables and recorded as validation flags."
        ),
        "reason": (
            "A claim without a valid receiver or listing cannot be fulfilled, and a listing "
            "without a provider cannot be coordinated."
        ),
        "benefit": "Prevents orphan transactions and failed real-world pickups.",
        "data_removed": "None",
    },
    {
        "step": 8,
        "name": "Add real-time operational fields",
        "action": (
            "Add days-to-expiry, expiry status, post-expiry claim flag, missing-field count, "
            "and overall data-quality status."
        ),
        "reason": (
            "Raw data alone does not tell teams which records require immediate action."
        ),
        "benefit": "Turns cleaned data into actionable inventory, safety, and dispatch signals.",
        "data_removed": "None",
    },
    {
        "step": 9,
        "name": "Handle missing values without invented data",
        "action": (
            "Missing values are preserved and flagged as Needs Review; no IDs, dates, contacts, "
            "quantities, or statuses are automatically guessed."
        ),
        "reason": (
            "Inventing a contact, quantity, expiry date, or claim status could cause unsafe "
            "distribution, incorrect outreach, or inaccurate impact reporting."
        ),
        "benefit": "Protects operational accuracy while ensuring no record is deleted.",
        "data_removed": "None",
    },
    {
        "step": 10,
        "name": "Retain duplicates for investigation",
        "action": (
            "Duplicate rows and duplicate IDs are flagged instead of automatically deleted."
        ),
        "reason": (
            "Repeated claims or listings may represent a genuine operational event or a data "
            "entry issue; automatic deletion could erase a legitimate transaction."
        ),
        "benefit": "Supports investigation and prevents accidental loss of business records.",
        "data_removed": "None",
    },
]


def _json_value(value: Any) -> Any:
    if pd.isna(value):
        return None
    if isinstance(value, (pd.Timestamp, datetime, date)):
        return value.isoformat()
    if hasattr(value, "item"):
        return value.item()
    return value


def _profile(frame: pd.DataFrame, primary_key: str) -> dict[str, Any]:
    text_columns = list(frame.select_dtypes(include=["object", "string"]).columns)
    return {
        "rows": int(len(frame)),
        "columns": int(len(frame.columns)),
        "missing_cells": int(frame.isna().sum().sum()),
        "missing_by_column": {
            column: int(count) for column, count in frame.isna().sum().items()
        },
        "blank_text_cells": int(
            sum(frame[column].astype("string").str.strip().eq("").fillna(False).sum() for column in text_columns)
        ),
        "duplicate_rows": int(frame.duplicated().sum()),
        "duplicate_primary_keys": int(frame[primary_key].duplicated(keep=False).sum()),
    }


def _clean_text(frame: pd.DataFrame) -> pd.DataFrame:
    for column in frame.select_dtypes(include=["object", "string"]).columns:
        frame[column] = frame[column].astype("string").str.strip()
    return frame


def _quality_columns(frame: pd.DataFrame, validation_columns: list[str]) -> pd.DataFrame:
    original_columns = [
        column
        for column in frame.columns
        if not column.startswith("Original_")
        and column not in validation_columns
        and column not in {"Missing_Field_Count", "Data_Quality_Status", "Duplicate_Row_Flag"}
    ]
    frame["Missing_Field_Count"] = frame[original_columns].isna().sum(axis=1)
    frame["Duplicate_Row_Flag"] = frame.duplicated(subset=original_columns, keep=False)

    def quality_status(row: pd.Series) -> str:
        if row["Missing_Field_Count"] > 0:
            return "Needs Review - Missing Value"
        if row["Duplicate_Row_Flag"]:
            return "Needs Review - Duplicate"
        if any(not bool(row[column]) for column in validation_columns):
            return "Needs Review - Validation"
        return "Ready for Use"

    frame["Data_Quality_Status"] = frame.apply(quality_status, axis=1)
    return frame


def run_preprocessing() -> dict[str, Any]:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    source = {table: pd.read_csv(path) for table, path in SOURCE_FILES.items()}
    primary_keys = {
        "providers": "Provider_ID",
        "receivers": "Receiver_ID",
        "food_listings": "Food_ID",
        "claims": "Claim_ID",
    }
    before = {
        table: _profile(frame, primary_keys[table]) for table, frame in source.items()
    }

    providers = _clean_text(source["providers"].copy())
    providers["Provider_ID"] = pd.to_numeric(providers["Provider_ID"], errors="coerce").astype("Int64")
    valid_provider_types = {"Restaurant", "Grocery Store", "Supermarket", "Catering Service"}
    providers["Provider_Type_Valid"] = providers["Type"].isin(valid_provider_types)
    providers = _quality_columns(providers, ["Provider_Type_Valid"])

    receivers = _clean_text(source["receivers"].copy())
    receivers["Receiver_ID"] = pd.to_numeric(receivers["Receiver_ID"], errors="coerce").astype("Int64")
    valid_receiver_types = {"NGO", "Charity", "Shelter", "Individual"}
    receivers["Receiver_Type_Valid"] = receivers["Type"].isin(valid_receiver_types)
    receivers = _quality_columns(receivers, ["Receiver_Type_Valid"])

    listings = _clean_text(source["food_listings"].copy())
    listings["Original_Expiry_Date"] = listings["Expiry_Date"]
    listings["Food_ID"] = pd.to_numeric(listings["Food_ID"], errors="coerce").astype("Int64")
    listings["Provider_ID"] = pd.to_numeric(listings["Provider_ID"], errors="coerce").astype("Int64")
    listings["Quantity"] = pd.to_numeric(listings["Quantity"], errors="coerce").astype("Int64")
    parsed_expiry = pd.to_datetime(listings["Expiry_Date"], errors="coerce")
    listings["Expiry_Date"] = parsed_expiry.dt.strftime("%Y-%m-%d").astype("string")
    today = pd.Timestamp(date.today())
    listings["Days_to_Expiry"] = (parsed_expiry.dt.normalize() - today).dt.days.astype("Int64")
    listings["Expiry_Status"] = pd.Series(
        pd.NA, index=listings.index, dtype="string"
    )
    listings.loc[parsed_expiry.notna() & (parsed_expiry.dt.normalize() < today), "Expiry_Status"] = "Expired"
    listings.loc[parsed_expiry.notna() & (parsed_expiry.dt.normalize() == today), "Expiry_Status"] = "Expires Today"
    listings.loc[parsed_expiry.notna() & (parsed_expiry.dt.normalize() > today), "Expiry_Status"] = "Unexpired"
    listings["Provider_Reference_Valid"] = listings["Provider_ID"].isin(providers["Provider_ID"])
    listings["Provider_Type_Valid"] = listings["Provider_Type"].isin(valid_provider_types)
    listings["Food_Type_Valid"] = listings["Food_Type"].isin(
        {"Vegetarian", "Vegan", "Non-Vegetarian"}
    )
    listings["Meal_Type_Valid"] = listings["Meal_Type"].isin(
        {"Breakfast", "Lunch", "Dinner", "Snacks"}
    )
    listings["Quantity_Valid"] = listings["Quantity"].gt(0).fillna(False)
    listings["Expiry_Date_Valid"] = parsed_expiry.notna()
    listings = _quality_columns(
        listings,
        [
            "Provider_Reference_Valid",
            "Provider_Type_Valid",
            "Food_Type_Valid",
            "Meal_Type_Valid",
            "Quantity_Valid",
            "Expiry_Date_Valid",
        ],
    )

    claims = _clean_text(source["claims"].copy())
    claims["Original_Timestamp"] = claims["Timestamp"]
    claims["Claim_ID"] = pd.to_numeric(claims["Claim_ID"], errors="coerce").astype("Int64")
    claims["Food_ID"] = pd.to_numeric(claims["Food_ID"], errors="coerce").astype("Int64")
    claims["Receiver_ID"] = pd.to_numeric(claims["Receiver_ID"], errors="coerce").astype("Int64")
    parsed_timestamp = pd.to_datetime(claims["Timestamp"], errors="coerce")
    claims["Timestamp"] = parsed_timestamp.dt.strftime("%Y-%m-%d %H:%M:%S").astype("string")
    claims["Claim_Date"] = parsed_timestamp.dt.strftime("%Y-%m-%d").astype("string")
    claims["Food_Reference_Valid"] = claims["Food_ID"].isin(listings["Food_ID"])
    claims["Receiver_Reference_Valid"] = claims["Receiver_ID"].isin(receivers["Receiver_ID"])
    claims["Status_Valid"] = claims["Status"].isin({"Pending", "Completed", "Cancelled"})
    claims["Timestamp_Valid"] = parsed_timestamp.notna()
    expiry_map = listings.set_index("Food_ID")["Expiry_Date"]
    linked_expiry = pd.to_datetime(claims["Food_ID"].map(expiry_map), errors="coerce")
    claims["Claim_After_Expiry"] = (
        parsed_timestamp.dt.normalize() > linked_expiry.dt.normalize()
    ).fillna(False)
    claims = _quality_columns(
        claims,
        [
            "Food_Reference_Valid",
            "Receiver_Reference_Valid",
            "Status_Valid",
            "Timestamp_Valid",
        ],
    )

    cleaned = {
        "providers": providers,
        "receivers": receivers,
        "food_listings": listings,
        "claims": claims,
    }
    for table, frame in cleaned.items():
        frame.to_csv(CLEAN_FILES[table], index=False)

    after = {
        table: _profile(frame, primary_keys[table]) for table, frame in cleaned.items()
    }
    audit_rows = []
    for table in SOURCE_FILES:
        audit_rows.append(
            {
                "Dataset": table,
                "Source_Rows": before[table]["rows"],
                "Cleaned_Rows": after[table]["rows"],
                "Rows_Removed": before[table]["rows"] - after[table]["rows"],
                "Source_Missing_Cells": before[table]["missing_cells"],
                "Source_Duplicate_Rows": before[table]["duplicate_rows"],
                "Ready_For_Use_Rows": int(
                    (cleaned[table]["Data_Quality_Status"] == "Ready for Use").sum()
                ),
                "Needs_Review_Rows": int(
                    (cleaned[table]["Data_Quality_Status"] != "Ready for Use").sum()
                ),
            }
        )
    audit_frame = pd.DataFrame(audit_rows)
    audit_frame.to_csv(AUDIT_CSV_PATH, index=False)

    report = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "business_rule": "No source rows or business values are automatically removed.",
        "missing_value_strategy": (
            "No source dataset currently contains missing values. If future missing values "
            "appear, they remain missing and are flagged Needs Review because automatically "
            "guessing IDs, contacts, quantities, dates, or statuses could cause unsafe or "
            "incorrect operations."
        ),
        "steps": PREPROCESSING_STEPS,
        "before": before,
        "after": after,
        "audit": audit_rows,
        "cleaned_files": {table: str(path) for table, path in CLEAN_FILES.items()},
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2, default=_json_value), encoding="utf-8")
    methodology = [
        "# Data Preprocessing and Cleaning Methodology",
        "",
        f"Generated: {report['generated_at']}",
        "",
        "## Core Business Rule",
        "",
        report["business_rule"],
        "",
        "## Missing-Value Strategy",
        "",
        report["missing_value_strategy"],
        "",
        "## Before-and-After Audit",
        "",
        "| Dataset | Source Rows | Cleaned Rows | Rows Removed | Missing Cells | Ready for Use | Needs Review |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in audit_rows:
        methodology.append(
            f"| {row['Dataset']} | {row['Source_Rows']} | {row['Cleaned_Rows']} | "
            f"{row['Rows_Removed']} | {row['Source_Missing_Cells']} | "
            f"{row['Ready_For_Use_Rows']} | {row['Needs_Review_Rows']} |"
        )
    methodology.extend(["", "## Preprocessing Steps", ""])
    for step in PREPROCESSING_STEPS:
        methodology.extend(
            [
                f"### {step['step']}. {step['name']}",
                "",
                f"**What was done:** {step['action']}",
                "",
                f"**Real-life business reason:** {step['reason']}",
                "",
                f"**Business benefit:** {step['benefit']}",
                "",
                f"**Data removed:** {step['data_removed']}",
                "",
            ]
        )
    METHODOLOGY_PATH.write_text("\n".join(methodology), encoding="utf-8")
    return report


def load_preprocessing_report(refresh: bool = False) -> dict[str, Any]:
    required_outputs = [
        REPORT_PATH,
        AUDIT_CSV_PATH,
        METHODOLOGY_PATH,
        *CLEAN_FILES.values(),
    ]
    if refresh or not all(path.exists() for path in required_outputs):
        return run_preprocessing()
    return json.loads(REPORT_PATH.read_text(encoding="utf-8"))


if __name__ == "__main__":
    result = run_preprocessing()
    print(f"Cleaned datasets created in {CLEAN_DIR}")
    for row in result["audit"]:
        print(
            f"{row['Dataset']}: {row['Source_Rows']} source rows, "
            f"{row['Cleaned_Rows']} cleaned rows, {row['Rows_Removed']} removed"
        )
