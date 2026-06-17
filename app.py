from __future__ import annotations

import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from database import execute_write, fetch_dataframe, initialize_database, next_id
from insights import build_finding
from preprocessing import (
    AUDIT_CSV_PATH,
    CLEAN_FILES,
    METHODOLOGY_PATH,
    PREPROCESSING_STEPS,
    REPORT_PATH,
    SOURCE_FILES,
    load_preprocessing_report,
    run_preprocessing,
)
from queries import ANALYSIS_QUERIES
from visualizations import build_charts


st.set_page_config(
    page_title="Local Food Wastage Management",
    page_icon=":material/restaurant:",
    layout="wide",
)

initialize_database()

FOOD_TYPES = ["Vegetarian", "Vegan", "Non-Vegetarian"]
MEAL_TYPES = ["Breakfast", "Lunch", "Dinner", "Snacks"]
CLAIM_STATUSES = ["Pending", "Completed", "Cancelled"]


def refresh_app() -> None:
    st.cache_data.clear()


def option_index(options: list[str], value: str) -> int:
    return options.index(value) if value in options else 0


def show_write_result(action, success_message: str) -> None:
    try:
        action()
    except sqlite3.IntegrityError as exc:
        st.error(f"Database rule prevented the change: {exc}")
    except Exception as exc:
        st.error(f"Could not complete the change: {exc}")
    else:
        refresh_app()
        st.success(success_message)


def render_analysis_results(analysis_id: int, frame: pd.DataFrame, title: str) -> None:
    st.markdown("##### Tabular result")
    st.dataframe(frame, width="stretch", hide_index=True)

    st.markdown("##### Graphs and charts")
    charts = build_charts(analysis_id, frame, title)
    if not charts:
        st.info("No chartable result is available for the current filters.")
        return

    chart_columns = st.columns(min(len(charts), 2))
    for index, (chart_title, figure) in enumerate(charts):
        with chart_columns[index % len(chart_columns)]:
            st.plotly_chart(
                figure,
                width="stretch",
                key=f"analysis_{analysis_id}_{chart_title}",
            )


def analysis_params(selected: dict) -> dict[str, str]:
    if selected.get("parameter") == "city":
        return {"city": "New Carol"}
    return {}


def business_analysis_header(selected: dict, finding: str) -> None:
    labels = st.columns(4)
    labels[0].metric("Priority", selected["priority"])
    labels[1].metric("Business Area", selected["category"])
    labels[2].metric("Decision Owner", selected["owner"])
    labels[3].metric("Live Result Rows", selected.get("_row_count", 0))

    st.markdown("#### Real-life problem statement")
    st.write(selected["problem"])

    finding_column, insight_column = st.columns(2)
    with finding_column:
        st.markdown("#### Live finding")
        st.info(finding)
    with insight_column:
        st.markdown("#### Business insight")
        st.warning(selected["decision"])

    st.markdown("#### Recommended business solution")
    st.success(selected["solution"])
    st.caption(f"Success KPI: {selected['kpi']}")


def dashboard_page() -> None:
    st.title("Local Food Wastage Management System")
    st.caption("Dashboard for providers, receivers, food listings, and claims")

    metrics = fetch_dataframe(
        """
        SELECT
            (SELECT COUNT(*) FROM providers) AS Providers,
            (SELECT COUNT(*) FROM receivers) AS Receivers,
            (SELECT COUNT(*) FROM food_listings) AS Food_Listings,
            (SELECT SUM(Quantity) FROM food_listings) AS Listed_Quantity,
            (SELECT COUNT(*) FROM claims WHERE Status = 'Completed') AS Completed_Claims,
            (SELECT COUNT(*) FROM claims WHERE Status = 'Pending') AS Pending_Claims
        """
    ).iloc[0]

    columns = st.columns(6)
    for column, label in zip(columns, metrics.index):
        column.metric(label.replace("_", " "), f"{int(metrics[label]):,}")

    expiry = fetch_dataframe(
        """
        SELECT MIN(Expiry_Date) AS First_Expiry, MAX(Expiry_Date) AS Last_Expiry,
               SUM(CASE WHEN date(Expiry_Date) >= date('now') THEN 1 ELSE 0 END)
                   AS Currently_Unexpired
        FROM food_listings
        """
    ).iloc[0]
    if int(expiry["Currently_Unexpired"]) == 0:
        st.warning(
            "This is a historical demonstration dataset. All source listings expired "
            f"between {expiry['First_Expiry']} and {expiry['Last_Expiry']}; therefore, "
            f"there are no unexpired source listings on {date.today().isoformat()}."
        )

    st.subheader("Real-Time Business Risk Monitor")
    risk = fetch_dataframe(
        """
        SELECT
            (SELECT COUNT(*) FROM claims WHERE Status = 'Pending') AS Pending_Claims,
            (SELECT COUNT(*) FROM claims c JOIN food_listings f ON f.Food_ID = c.Food_ID
             WHERE datetime(c.Timestamp) > datetime(f.Expiry_Date, '+1 day'))
                AS Post_Expiry_Claims,
            (SELECT COUNT(*) FROM food_listings f
             WHERE NOT EXISTS (SELECT 1 FROM claims c WHERE c.Food_ID = f.Food_ID))
                AS Unclaimed_Listings,
            (SELECT COUNT(*) FROM (
                SELECT Food_ID FROM claims WHERE Status = 'Completed'
                GROUP BY Food_ID HAVING COUNT(*) > 1
            )) AS Oversubscribed_Listings
        """
    ).iloc[0]
    risk_columns = st.columns(4)
    for column, label in zip(risk_columns, risk.index):
        column.metric(label.replace("_", " "), f"{int(risk[label]):,}")

    left, right = st.columns(2)
    with left:
        provider_data = fetch_dataframe(
            """
            SELECT Provider_Type, COUNT(*) AS Listings, SUM(Quantity) AS Total_Quantity
            FROM food_listings GROUP BY Provider_Type ORDER BY Total_Quantity DESC
            """
        )
        figure = px.bar(
            provider_data,
            x="Provider_Type",
            y="Total_Quantity",
            color="Provider_Type",
            title="Food Quantity by Provider Type",
        )
        figure.update_layout(showlegend=False)
        st.plotly_chart(figure, width="stretch")

    with right:
        status_data = fetch_dataframe(
            "SELECT Status, COUNT(*) AS Claims FROM claims GROUP BY Status"
        )
        figure = px.pie(
            status_data,
            names="Status",
            values="Claims",
            hole=0.45,
            title="Claim Status Distribution",
        )
        st.plotly_chart(figure, width="stretch")

    left, right = st.columns(2)
    with left:
        meal_data = fetch_dataframe(
            """
            SELECT f.Meal_Type, COUNT(c.Claim_ID) AS Claims
            FROM food_listings f
            LEFT JOIN claims c ON c.Food_ID = f.Food_ID
            GROUP BY f.Meal_Type ORDER BY Claims DESC
            """
        )
        st.plotly_chart(
            px.bar(
                meal_data,
                x="Meal_Type",
                y="Claims",
                color="Meal_Type",
                title="Claims by Meal Type",
            ).update_layout(showlegend=False),
            width="stretch",
        )

    with right:
        food_type_data = fetch_dataframe(
            """
            SELECT Food_Type, COUNT(*) AS Listings, SUM(Quantity) AS Total_Quantity
            FROM food_listings GROUP BY Food_Type ORDER BY Listings DESC
            """
        )
        st.plotly_chart(
            px.bar(
                food_type_data,
                x="Food_Type",
                y="Listings",
                color="Food_Type",
                title="Listings by Food Type",
            ).update_layout(showlegend=False),
            width="stretch",
        )

    st.subheader("Recent Claims")
    recent_claims = fetch_dataframe(
        """
        SELECT c.Claim_ID, f.Food_Name, r.Name AS Receiver, c.Status, c.Timestamp
        FROM claims c
        JOIN food_listings f ON f.Food_ID = c.Food_ID
        JOIN receivers r ON r.Receiver_ID = c.Receiver_ID
        ORDER BY datetime(c.Timestamp) DESC
        LIMIT 15
        """
    )
    st.dataframe(recent_claims, width="stretch", hide_index=True)


def browse_page() -> None:
    st.title("Browse Food Listings")
    st.write("Filter listings and view provider contact details for coordination.")

    location_options = ["All"] + fetch_dataframe(
        "SELECT DISTINCT Location FROM food_listings ORDER BY Location"
    )["Location"].tolist()
    provider_type_options = ["All"] + fetch_dataframe(
        "SELECT DISTINCT Provider_Type FROM food_listings ORDER BY Provider_Type"
    )["Provider_Type"].tolist()

    filter_columns = st.columns(5)
    location = filter_columns[0].selectbox("City", location_options)
    provider_type = filter_columns[1].selectbox("Provider type", provider_type_options)
    food_type = filter_columns[2].selectbox("Food type", ["All"] + FOOD_TYPES)
    meal_type = filter_columns[3].selectbox("Meal type", ["All"] + MEAL_TYPES)
    availability = filter_columns[4].selectbox(
        "Listing condition", ["All", "Unexpired", "Expired", "Never claimed"]
    )

    where = ["1 = 1"]
    params: dict[str, str] = {}
    if location != "All":
        where.append("f.Location = :location")
        params["location"] = location
    if provider_type != "All":
        where.append("f.Provider_Type = :provider_type")
        params["provider_type"] = provider_type
    if food_type != "All":
        where.append("f.Food_Type = :food_type")
        params["food_type"] = food_type
    if meal_type != "All":
        where.append("f.Meal_Type = :meal_type")
        params["meal_type"] = meal_type
    if availability == "Unexpired":
        where.append("date(f.Expiry_Date) >= date('now')")
    elif availability == "Expired":
        where.append("date(f.Expiry_Date) < date('now')")

    having = "HAVING COUNT(c.Claim_ID) = 0" if availability == "Never claimed" else ""
    listings = fetch_dataframe(
        f"""
        SELECT
            f.Food_ID, f.Food_Name, f.Quantity, f.Expiry_Date, f.Location,
            f.Food_Type, f.Meal_Type, p.Name AS Provider_Name, p.Type AS Provider_Type,
            p.Contact, COUNT(c.Claim_ID) AS Claim_Count
        FROM food_listings f
        JOIN providers p ON p.Provider_ID = f.Provider_ID
        LEFT JOIN claims c ON c.Food_ID = f.Food_ID
        WHERE {' AND '.join(where)}
        GROUP BY f.Food_ID, f.Food_Name, f.Quantity, f.Expiry_Date, f.Location,
                 f.Food_Type, f.Meal_Type, p.Name, p.Type, p.Contact
        {having}
        ORDER BY date(f.Expiry_Date), f.Location, f.Food_Name
        """,
        params,
    )
    st.metric("Matching listings", f"{len(listings):,}")
    st.dataframe(listings, width="stretch", hide_index=True)


def preprocessing_page() -> None:
    st.title("Data Preprocessing and Cleaned Datasets")
    st.write(
        "A transparent, non-destructive preprocessing workflow designed for real-life food "
        "distribution operations. Original files remain unchanged and every source row is retained."
    )

    if st.button("Run preprocessing and refresh cleaned datasets"):
        report = run_preprocessing()
        st.success(
            f"Preprocessing completed at {report['generated_at']}. "
            "All source rows were retained."
        )
    else:
        report = load_preprocessing_report()

    st.info(report["business_rule"])
    st.warning(report["missing_value_strategy"])

    audit = pd.DataFrame(report["audit"])
    total_source = int(audit["Source_Rows"].sum())
    total_cleaned = int(audit["Cleaned_Rows"].sum())
    total_missing = int(audit["Source_Missing_Cells"].sum())
    total_removed = int(audit["Rows_Removed"].sum())
    metric_columns = st.columns(5)
    metric_columns[0].metric("Source Records", f"{total_source:,}")
    metric_columns[1].metric("Cleaned Records", f"{total_cleaned:,}")
    metric_columns[2].metric("Rows Removed", f"{total_removed:,}")
    metric_columns[3].metric("Missing Cells Found", f"{total_missing:,}")
    metric_columns[4].metric(
        "Ready for Use", f"{int(audit['Ready_For_Use_Rows'].sum()):,}"
    )

    st.subheader("Before-and-After Quality Audit")
    st.dataframe(audit, width="stretch", hide_index=True)
    left, right = st.columns(2)
    with left:
        row_chart = px.bar(
            audit,
            x="Dataset",
            y=["Source_Rows", "Cleaned_Rows"],
            barmode="group",
            title="Source Rows vs Cleaned Rows",
        )
        st.plotly_chart(row_chart, width="stretch")
    with right:
        quality_chart = px.bar(
            audit,
            x="Dataset",
            y=["Ready_For_Use_Rows", "Needs_Review_Rows"],
            barmode="stack",
            title="Cleaned Dataset Quality Status",
        )
        st.plotly_chart(quality_chart, width="stretch")

    st.subheader("Preprocessing and Cleaning Steps")
    steps = pd.DataFrame(PREPROCESSING_STEPS)
    st.dataframe(
        steps[["step", "name", "action", "reason", "benefit", "data_removed"]],
        width="stretch",
        hide_index=True,
    )
    for step in PREPROCESSING_STEPS:
        with st.expander(f"Step {step['step']}: {step['name']}"):
            st.markdown(f"**What was done:** {step['action']}")
            st.markdown(f"**Real-life business reason:** {step['reason']}")
            st.markdown(f"**Business benefit:** {step['benefit']}")
            st.markdown(f"**Data removed:** {step['data_removed']}")

    st.subheader("Missing-Value Treatment")
    missing_rows = []
    for dataset, profile in report["before"].items():
        missing_rows.append(
            {
                "Dataset": dataset,
                "Missing_Cells_Found": profile["missing_cells"],
                "Action_Taken": (
                    "No imputation required; no missing values found"
                    if profile["missing_cells"] == 0
                    else "Preserved and flagged as Needs Review"
                ),
                "Business_Reason": (
                    "No invented values were necessary"
                    if profile["missing_cells"] == 0
                    else "Operational values must be confirmed by an authorized person"
                ),
            }
        )
    st.dataframe(pd.DataFrame(missing_rows), width="stretch", hide_index=True)
    st.caption(
        "Future missing values will not be automatically filled because guessed contacts, "
        "quantities, expiry dates, IDs, or statuses can cause unsafe or incorrect operations."
    )

    st.subheader("Inspect and Download Cleaned Datasets")
    selected_dataset = st.selectbox("Cleaned dataset", list(CLEAN_FILES))
    clean_path = Path(CLEAN_FILES[selected_dataset])
    source_path = Path(SOURCE_FILES[selected_dataset])
    cleaned_frame = pd.read_csv(clean_path)
    source_frame = pd.read_csv(source_path)

    source_tab, cleaned_tab, quality_tab = st.tabs(
        ["Source Preview", "Cleaned Preview", "Added Quality Fields"]
    )
    with source_tab:
        st.dataframe(source_frame.head(100), width="stretch", hide_index=True)
    with cleaned_tab:
        st.dataframe(cleaned_frame.head(100), width="stretch", hide_index=True)
    with quality_tab:
        added_columns = [
            column for column in cleaned_frame.columns if column not in source_frame.columns
        ]
        st.write(
            "These fields were added for operational safety, validation, and real-time action:"
        )
        st.dataframe(cleaned_frame[added_columns].head(100), width="stretch", hide_index=True)

    download_columns = st.columns(4)
    download_columns[0].download_button(
        "Download cleaned dataset",
        data=clean_path.read_bytes(),
        file_name=clean_path.name,
        mime="text/csv",
    )
    download_columns[1].download_button(
        "Download preprocessing audit",
        data=Path(AUDIT_CSV_PATH).read_bytes(),
        file_name=Path(AUDIT_CSV_PATH).name,
        mime="text/csv",
    )
    download_columns[2].download_button(
        "Download preprocessing report",
        data=Path(REPORT_PATH).read_bytes(),
        file_name="preprocessing_report.json",
        mime="application/json",
    )
    download_columns[3].download_button(
        "Download methodology",
        data=Path(METHODOLOGY_PATH).read_bytes(),
        file_name="preprocessing_methodology.md",
        mime="text/markdown",
    )


def analysis_page() -> None:
    st.title("21 Real-Life Business Problem Statements")
    st.write(
        "Each analysis converts live database results into a finding, business insight, "
        "management decision, and practical solution."
    )
    categories = ["All"] + sorted({item["category"] for item in ANALYSIS_QUERIES})
    category = st.selectbox("Business area", categories)
    available = [
        item
        for item in ANALYSIS_QUERIES
        if category == "All" or item["category"] == category
    ]
    selected_title = st.selectbox(
        "Select a business problem", [item["title"] for item in available]
    )
    selected = next(
        item for item in ANALYSIS_QUERIES if item["title"] == selected_title
    )
    if selected.get("note"):
        st.info(selected["note"])

    params = {}
    if selected.get("parameter") == "city":
        cities = fetch_dataframe("SELECT DISTINCT City FROM providers ORDER BY City")[
            "City"
        ].tolist()
        selected_city = st.selectbox("Select city", cities)
        params["city"] = selected_city

    result = fetch_dataframe(selected["sql"], params)
    selected_with_count = {**selected, "_row_count": len(result)}
    finding = build_finding(selected["id"], result)
    business_analysis_header(selected_with_count, finding)

    st.markdown("#### Live evidence")
    render_analysis_results(selected["id"], result, selected["title"])

    with st.expander("View SQL query"):
        st.code(selected["sql"].strip(), language="sql")


def action_center_page() -> None:
    st.title("Business Action Center")
    st.write(
        "A management-ready view of all 21 real-life problems. Findings refresh whenever "
        "the underlying SQLite data changes through the CRUD workflow."
    )

    priority_filter = st.multiselect(
        "Priority",
        ["Critical", "High", "Medium"],
        default=["Critical", "High"],
    )
    category_filter = st.multiselect(
        "Business area",
        sorted({item["category"] for item in ANALYSIS_QUERIES}),
    )

    selected_analyses = [
        item
        for item in ANALYSIS_QUERIES
        if item["priority"] in priority_filter
        and (not category_filter or item["category"] in category_filter)
    ]

    summary_rows = []
    analysis_results = {}
    for selected in selected_analyses:
        result = fetch_dataframe(selected["sql"], analysis_params(selected))
        finding = build_finding(selected["id"], result)
        analysis_results[selected["id"]] = (result, finding)
        summary_rows.append(
            {
                "ID": selected["id"],
                "Priority": selected["priority"],
                "Business_Area": selected["category"],
                "Problem": selected["problem"],
                "Live_Finding": finding,
                "Decision_Owner": selected["owner"],
                "KPI": selected["kpi"],
            }
        )

    st.dataframe(pd.DataFrame(summary_rows), width="stretch", hide_index=True)

    st.subheader("Action Plans")
    for selected in selected_analyses:
        result, finding = analysis_results[selected["id"]]
        with st.expander(
            f"{selected['id']}. [{selected['priority']}] {selected['title']}"
        ):
            st.markdown(f"**Problem:** {selected['problem']}")
            st.markdown(f"**Live finding:** {finding}")
            st.markdown(f"**Business insight:** {selected['decision']}")
            st.markdown(f"**Business solution:** {selected['solution']}")
            st.markdown(f"**Owner:** {selected['owner']}")
            st.markdown(f"**Success KPI:** {selected['kpi']}")
            st.dataframe(result.head(10), width="stretch", hide_index=True)


def food_listing_crud() -> None:
    providers = fetch_dataframe(
        "SELECT Provider_ID, Name, Type, City FROM providers ORDER BY Name, Provider_ID"
    )
    provider_map = {
        f"{int(row.Provider_ID)} | {row.Name} | {row.City}": row
        for row in providers.itertuples(index=False)
    }

    add_tab, update_tab, delete_tab = st.tabs(["Add", "Update", "Delete"])
    with add_tab:
        with st.form("add_food_form", clear_on_submit=True):
            food_name = st.text_input("Food name")
            quantity = st.number_input("Quantity", min_value=1, step=1)
            expiry_date = st.date_input("Expiry date", date.today() + timedelta(days=7))
            provider_label = st.selectbox("Provider", list(provider_map))
            food_type = st.selectbox("Food type", FOOD_TYPES)
            meal_type = st.selectbox("Meal type", MEAL_TYPES)
            submitted = st.form_submit_button("Add food listing")

        if submitted:
            provider = provider_map[provider_label]
            if not food_name.strip():
                st.error("Food name is required.")
            else:
                show_write_result(
                    lambda: execute_write(
                        """
                        INSERT INTO food_listings
                        (Food_ID, Food_Name, Quantity, Expiry_Date, Provider_ID,
                         Provider_Type, Location, Food_Type, Meal_Type)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            next_id("food_listings", "Food_ID"),
                            food_name.strip(),
                            int(quantity),
                            expiry_date.isoformat(),
                            int(provider.Provider_ID),
                            provider.Type,
                            provider.City,
                            food_type,
                            meal_type,
                        ),
                    ),
                    "Food listing added.",
                )

    listings = fetch_dataframe(
        "SELECT * FROM food_listings ORDER BY Food_ID DESC"
    )
    listing_map = {
        f"{int(row.Food_ID)} | {row.Food_Name} | {row.Location}": row
        for row in listings.itertuples(index=False)
    }

    with update_tab:
        selected_label = st.selectbox("Listing to update", list(listing_map), key="update_food")
        selected = listing_map[selected_label]
        provider_labels = list(provider_map)
        selected_provider_label = next(
            label
            for label, provider in provider_map.items()
            if int(provider.Provider_ID) == int(selected.Provider_ID)
        )
        with st.form("update_food_form"):
            food_name = st.text_input("Food name", selected.Food_Name)
            quantity = st.number_input(
                "Quantity", min_value=1, step=1, value=int(selected.Quantity)
            )
            expiry_date = st.date_input(
                "Expiry date", pd.to_datetime(selected.Expiry_Date).date()
            )
            provider_label = st.selectbox(
                "Provider",
                provider_labels,
                index=provider_labels.index(selected_provider_label),
            )
            food_type = st.selectbox(
                "Food type", FOOD_TYPES, index=option_index(FOOD_TYPES, selected.Food_Type)
            )
            meal_type = st.selectbox(
                "Meal type", MEAL_TYPES, index=option_index(MEAL_TYPES, selected.Meal_Type)
            )
            submitted = st.form_submit_button("Update listing")

        if submitted:
            provider = provider_map[provider_label]
            show_write_result(
                lambda: execute_write(
                    """
                    UPDATE food_listings
                    SET Food_Name = ?, Quantity = ?, Expiry_Date = ?, Provider_ID = ?,
                        Provider_Type = ?, Location = ?, Food_Type = ?, Meal_Type = ?
                    WHERE Food_ID = ?
                    """,
                    (
                        food_name.strip(),
                        int(quantity),
                        expiry_date.isoformat(),
                        int(provider.Provider_ID),
                        provider.Type,
                        provider.City,
                        food_type,
                        meal_type,
                        int(selected.Food_ID),
                    ),
                ),
                "Food listing updated.",
            )

    with delete_tab:
        selected_label = st.selectbox("Listing to delete", list(listing_map), key="delete_food")
        selected = listing_map[selected_label]
        st.warning("Listings referenced by claims cannot be deleted.")
        confirmed = st.checkbox("I understand and want to delete this listing.")
        if st.button("Delete listing", disabled=not confirmed):
            show_write_result(
                lambda: execute_write(
                    "DELETE FROM food_listings WHERE Food_ID = ?",
                    (int(selected.Food_ID),),
                ),
                "Food listing deleted.",
            )


def claim_crud() -> None:
    add_tab, update_tab, delete_tab = st.tabs(["Add", "Update status", "Delete"])

    with add_tab:
        available = fetch_dataframe(
            """
            SELECT f.Food_ID, f.Food_Name, f.Location, f.Expiry_Date
            FROM food_listings f
            WHERE date(f.Expiry_Date) >= date('now')
              AND NOT EXISTS (
                  SELECT 1 FROM claims c
                  WHERE c.Food_ID = f.Food_ID AND c.Status = 'Completed'
              )
            ORDER BY date(f.Expiry_Date), f.Food_ID
            """
        )
        receivers = fetch_dataframe(
            "SELECT Receiver_ID, Name, City FROM receivers ORDER BY Name, Receiver_ID"
        )
        if available.empty:
            st.warning(
                "There are no unexpired claimable listings. Add a new future-dated food "
                "listing first, then create a claim."
            )
        else:
            food_map = {
                f"{int(row.Food_ID)} | {row.Food_Name} | {row.Location} | {row.Expiry_Date}": row
                for row in available.itertuples(index=False)
            }
            receiver_map = {
                f"{int(row.Receiver_ID)} | {row.Name} | {row.City}": row
                for row in receivers.itertuples(index=False)
            }
            with st.form("add_claim_form", clear_on_submit=True):
                food_label = st.selectbox("Food listing", list(food_map))
                receiver_label = st.selectbox("Receiver", list(receiver_map))
                submitted = st.form_submit_button("Create pending claim")
            if submitted:
                show_write_result(
                    lambda: execute_write(
                        """
                        INSERT INTO claims (Claim_ID, Food_ID, Receiver_ID, Status, Timestamp)
                        VALUES (?, ?, ?, 'Pending', ?)
                        """,
                        (
                            next_id("claims", "Claim_ID"),
                            int(food_map[food_label].Food_ID),
                            int(receiver_map[receiver_label].Receiver_ID),
                            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        ),
                    ),
                    "Pending claim created.",
                )

    claims = fetch_dataframe(
        """
        SELECT c.Claim_ID, c.Food_ID, c.Receiver_ID, c.Status, c.Timestamp,
               f.Food_Name, r.Name AS Receiver_Name
        FROM claims c
        JOIN food_listings f ON f.Food_ID = c.Food_ID
        JOIN receivers r ON r.Receiver_ID = c.Receiver_ID
        ORDER BY c.Claim_ID DESC
        """
    )
    claim_map = {
        f"{int(row.Claim_ID)} | {row.Food_Name} | {row.Receiver_Name} | {row.Status}": row
        for row in claims.itertuples(index=False)
    }

    with update_tab:
        selected_label = st.selectbox("Claim to update", list(claim_map), key="update_claim")
        selected = claim_map[selected_label]
        with st.form("update_claim_form"):
            status = st.selectbox(
                "Status",
                CLAIM_STATUSES,
                index=option_index(CLAIM_STATUSES, selected.Status),
            )
            submitted = st.form_submit_button("Update claim status")
        if submitted:
            show_write_result(
                lambda: execute_write(
                    "UPDATE claims SET Status = ? WHERE Claim_ID = ?",
                    (status, int(selected.Claim_ID)),
                ),
                "Claim status updated.",
            )

    with delete_tab:
        selected_label = st.selectbox("Claim to delete", list(claim_map), key="delete_claim")
        selected = claim_map[selected_label]
        confirmed = st.checkbox("I understand and want to delete this claim.")
        if st.button("Delete claim", disabled=not confirmed):
            show_write_result(
                lambda: execute_write(
                    "DELETE FROM claims WHERE Claim_ID = ?", (int(selected.Claim_ID),)
                ),
                "Claim deleted.",
            )


def crud_page() -> None:
    st.title("CRUD Operations")
    st.write("Create, update, and delete food listings and claims.")
    food_tab, claim_tab = st.tabs(["Food Listings", "Claims"])
    with food_tab:
        food_listing_crud()
    with claim_tab:
        claim_crud()


def quality_page() -> None:
    st.title("Data Quality and Operational Risks")
    quality = fetch_dataframe(
        """
        SELECT
            (SELECT COUNT(*) FROM food_listings f
             WHERE NOT EXISTS (SELECT 1 FROM claims c WHERE c.Food_ID = f.Food_ID))
                AS Unclaimed_Listings,
            (SELECT COUNT(*) FROM food_listings
             WHERE date(Expiry_Date) < date('now')) AS Expired_Listings,
            (SELECT COUNT(*) FROM claims c JOIN food_listings f ON f.Food_ID = c.Food_ID
             WHERE datetime(c.Timestamp) > datetime(f.Expiry_Date, '+1 day'))
                AS Claims_After_Expiry,
            (SELECT COUNT(*) FROM (
                SELECT Food_ID FROM claims WHERE Status = 'Completed'
                GROUP BY Food_ID HAVING COUNT(*) > 1
             )) AS Listings_With_Multiple_Completed_Claims
        """
    ).iloc[0]
    columns = st.columns(4)
    for column, label in zip(columns, quality.index):
        column.metric(label.replace("_", " "), f"{int(quality[label]):,}")

    st.info(
        "The claims dataset does not contain Claim_Quantity. Therefore, partial claims, "
        "remaining quantities, and exact distributed quantities cannot be calculated."
    )

    st.subheader("Claims Submitted After Expiry")
    after_expiry_query = next(item for item in ANALYSIS_QUERIES if item["id"] == 15)
    after_expiry = fetch_dataframe(after_expiry_query["sql"])
    st.dataframe(after_expiry, width="stretch", hide_index=True)

    st.subheader("Listings with Multiple Completed Claims")
    multiple_completed = fetch_dataframe(
        """
        SELECT f.Food_ID, f.Food_Name, f.Quantity, f.Expiry_Date,
               COUNT(c.Claim_ID) AS Completed_Claims
        FROM food_listings f
        JOIN claims c ON c.Food_ID = f.Food_ID AND c.Status = 'Completed'
        GROUP BY f.Food_ID, f.Food_Name, f.Quantity, f.Expiry_Date
        HAVING COUNT(c.Claim_ID) > 1
        ORDER BY Completed_Claims DESC, f.Food_ID
        """
    )
    st.dataframe(multiple_completed, width="stretch", hide_index=True)


PAGES = {
    "Dashboard": dashboard_page,
    "Data Preprocessing": preprocessing_page,
    "Browse Food": browse_page,
    "21 Business Problems": analysis_page,
    "Business Action Center": action_center_page,
    "CRUD Operations": crud_page,
    "Data Quality": quality_page,
}

with st.sidebar:
    st.header("Food Management")
    selected_page = st.radio("Navigation", list(PAGES))
    st.divider()
    st.caption("Python | SQL | Streamlit | Data Analysis")

PAGES[selected_page]()
