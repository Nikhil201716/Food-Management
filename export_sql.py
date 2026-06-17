from __future__ import annotations

from pathlib import Path

from queries import ANALYSIS_QUERIES


OUTPUT_PATH = Path(__file__).resolve().parent / "sql_queries.sql"


def main() -> None:
    sections = [
        "-- Local Food Wastage Management System",
        "-- 21 real-life, business-oriented SQL problem statements",
        "-- Generated from queries.py",
        "",
    ]

    for analysis in ANALYSIS_QUERIES:
        sections.extend(
            [
                f"-- {analysis['id']}. {analysis['title']}",
                f"-- Business problem: {analysis['problem']}",
                analysis["sql"].strip(),
                "",
            ]
        )

    OUTPUT_PATH.write_text("\n".join(sections), encoding="utf-8")
    print(f"Exported {len(ANALYSIS_QUERIES)} SQL analyses to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
