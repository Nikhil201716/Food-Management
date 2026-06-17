from __future__ import annotations

from datetime import datetime
from pathlib import Path

from database import fetch_dataframe, initialize_database
from insights import build_finding
from queries import ANALYSIS_QUERIES


OUTPUT_PATH = Path(__file__).resolve().parent / "business_analysis_report.md"


def main() -> None:
    initialize_database()
    lines = [
        "# Business Analysis Report",
        "",
        "## Local Food Wastage Management System",
        "",
        f"Generated from the current SQLite database on {datetime.now():%Y-%m-%d %H:%M}.",
        "",
        (
            "This report converts 21 real-life operational problems into live findings, "
            "business insights, decisions, solutions, owners, and measurable KPIs."
        ),
        "",
        (
            "> Dataset context: the original records describe March 2025 activity. "
            "Real-time findings use the current database state and today's date; CRUD "
            "changes are reflected the next time this report is generated."
        ),
        "",
    ]

    for analysis in ANALYSIS_QUERIES:
        params = {"city": "New Carol"} if analysis.get("parameter") == "city" else {}
        result = fetch_dataframe(analysis["sql"], params)
        finding = build_finding(analysis["id"], result)
        lines.extend(
            [
                f"## {analysis['id']}. {analysis['title']}",
                "",
                f"**Category:** {analysis['category']}  ",
                f"**Priority:** {analysis['priority']}  ",
                f"**Decision owner:** {analysis['owner']}  ",
                f"**Problem statement:** {analysis['problem']}  ",
                f"**Live finding:** {finding}  ",
                f"**Business insight:** {analysis['decision']}  ",
                f"**Recommended solution:** {analysis['solution']}  ",
                f"**Success KPI:** {analysis['kpi']}  ",
                "",
            ]
        )
        if analysis.get("note"):
            lines.extend([f"**Data limitation:** {analysis['note']}", ""])

    OUTPUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
