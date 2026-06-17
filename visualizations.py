from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def _grouped_bar(
    frame: pd.DataFrame,
    x: str,
    y: list[str],
    title: str,
    limit: int | None = None,
) -> go.Figure:
    chart_frame = frame.head(limit).copy() if limit else frame.copy()
    return px.bar(chart_frame, x=x, y=y, barmode="group", title=title)


def _single_row_bar(
    frame: pd.DataFrame, columns: list[str], title: str
) -> go.Figure:
    chart_frame = frame[columns].iloc[0].rename_axis("Metric").reset_index(name="Value")
    return px.bar(
        chart_frame,
        x="Metric",
        y="Value",
        color="Metric",
        title=title,
        text_auto=True,
    ).update_layout(showlegend=False)


def build_charts(
    analysis_id: int, frame: pd.DataFrame, title: str
) -> list[tuple[str, go.Figure]]:
    if frame.empty:
        return []

    charts: list[tuple[str, go.Figure]] = []

    if analysis_id == 1:
        chart_frame = frame.sort_values("Coverage_Gap").head(20)
        charts.append(
            (
                "Provider and receiver coverage",
                _grouped_bar(
                    chart_frame,
                    "City",
                    ["Provider_Count", "Receiver_Count"],
                    "Cities with the Largest Provider Coverage Gaps",
                ),
            )
        )
    elif analysis_id == 2:
        charts.append(
            (
                "Contribution by provider type",
                px.bar(
                    frame,
                    x="Provider_Type",
                    y="Total_Quantity",
                    color="Provider_Type",
                    title="Total Food Quantity by Provider Type",
                    text_auto=True,
                ).update_layout(showlegend=False),
            )
        )
    elif analysis_id == 3:
        chart_frame = frame.groupby("Type").size().reset_index(name="Provider_Count")
        charts.append(
            (
                "Provider mix in selected city",
                px.bar(
                    chart_frame,
                    x="Type",
                    y="Provider_Count",
                    color="Type",
                    title="Contactable Providers by Type",
                    text_auto=True,
                ).update_layout(showlegend=False),
            )
        )
    elif analysis_id == 4:
        charts.append(
            (
                "Receiver claims and completions",
                _grouped_bar(
                    frame,
                    "Name",
                    ["Total_Claims", "Completed_Claims"],
                    "Most Active Receivers",
                    15,
                ),
            )
        )
    elif analysis_id == 5:
        charts.append(
            (
                "Inventory availability",
                _single_row_bar(
                    frame,
                    ["Total_Listings", "Unexpired_Listings", "Claimable_Listings"],
                    "Real-Time Listing Availability",
                ),
            )
        )
        charts.append(
            (
                "Quantity availability",
                _single_row_bar(
                    frame,
                    ["Total_Listed_Quantity", "Claimable_Quantity"],
                    "Total Listed Quantity vs Claimable Quantity",
                ),
            )
        )
    elif analysis_id == 6:
        charts.append(
            (
                "Marketplace activity by city",
                _grouped_bar(
                    frame,
                    "City",
                    ["Listing_Count", "Completed_Claims"],
                    "Listings and Completed Claims by City",
                    15,
                ),
            )
        )
    elif analysis_id == 7:
        charts.append(
            (
                "Food-type supply and demand",
                _grouped_bar(
                    frame,
                    "Food_Type",
                    ["Listing_Count", "Total_Claims"],
                    "Food-Type Listings and Claims",
                ),
            )
        )
    elif analysis_id == 8:
        charts.append(
            (
                "Food-item demand",
                _grouped_bar(
                    frame,
                    "Food_Name",
                    ["Total_Claims", "Completed_Claims"],
                    "Food-Item Demand and Completed Claims",
                ),
            )
        )
    elif analysis_id == 9:
        charts.append(
            (
                "Provider fulfillment",
                _grouped_bar(
                    frame,
                    "Name",
                    ["Total_Claims", "Completed_Claims", "Cancelled_Claims"],
                    "Provider Claim Fulfillment",
                    15,
                ),
            )
        )
    elif analysis_id == 10:
        charts.append(
            (
                "Claim status funnel",
                px.pie(
                    frame,
                    names="Status",
                    values="Claim_Count",
                    hole=0.45,
                    title="Claim Status Distribution",
                ),
            )
        )
    elif analysis_id == 11:
        charts.append(
            (
                "Receiver reach",
                _single_row_bar(
                    frame,
                    ["Registered_Receivers", "Receivers_With_Completed_Claims"],
                    "Registered Receivers vs Reached Receivers",
                ),
            )
        )
    elif analysis_id == 12:
        charts.append(
            (
                "Meal-type demand",
                _grouped_bar(
                    frame,
                    "Meal_Type",
                    ["Total_Claims", "Completed_Claims"],
                    "Claims and Completions by Meal Type",
                ),
            )
        )
    elif analysis_id == 13:
        charts.append(
            (
                "Provider donation volume",
                px.bar(
                    frame.head(15),
                    x="Name",
                    y="Donated_Quantity",
                    color="Type",
                    title="Top Providers by Donated Quantity",
                    text_auto=True,
                ),
            )
        )
    elif analysis_id == 14:
        chart_frame = (
            frame.groupby("Food_Name")
            .agg(Unclaimed_Listings=("Food_ID", "count"), Unclaimed_Quantity=("Quantity", "sum"))
            .reset_index()
            .sort_values("Unclaimed_Quantity", ascending=False)
        )
        charts.append(
            (
                "Unclaimed inventory by food item",
                _grouped_bar(
                    chart_frame,
                    "Food_Name",
                    ["Unclaimed_Listings", "Unclaimed_Quantity"],
                    "Unclaimed Inventory Waste Risk",
                ),
            )
        )
    elif analysis_id == 15:
        chart_frame = frame.groupby("Status").size().reset_index(name="Post_Expiry_Claims")
        charts.append(
            (
                "Post-expiry claims by status",
                px.bar(
                    chart_frame,
                    x="Status",
                    y="Post_Expiry_Claims",
                    color="Status",
                    title="Post-Expiry Claims by Status",
                    text_auto=True,
                ).update_layout(showlegend=False),
            )
        )
    elif analysis_id == 16:
        charts.append(
            (
                "Pending-claim age distribution",
                px.histogram(
                    frame,
                    x="Pending_Age_Days",
                    nbins=15,
                    title="Pending Claim Age Distribution",
                ),
            )
        )
    elif analysis_id == 17:
        charts.append(
            (
                "Cancellation risk",
                px.bar(
                    frame,
                    x="Provider_Type",
                    y="Cancellation_Rate",
                    color="Provider_Type",
                    title="Cancellation Rate by Provider Type",
                    text_auto=True,
                ).update_layout(showlegend=False),
            )
        )
    elif analysis_id == 18:
        charts.append(
            (
                "Claims by expiry window",
                _grouped_bar(
                    frame,
                    "Expiry_Window",
                    ["Total_Claims", "Completed_Claims"],
                    "Claims by Time Remaining Before Expiry",
                ),
            )
        )
    elif analysis_id == 19:
        charts.append(
            (
                "Low-utilization cities",
                px.bar(
                    frame.head(20),
                    x="City",
                    y="Claims_Per_Listing",
                    color="Listing_Count",
                    title="Cities with the Lowest Claims per Listing",
                    text_auto=True,
                ),
            )
        )
    elif analysis_id == 20:
        charts.append(
            (
                "Receiver-segment outcomes",
                _grouped_bar(
                    frame,
                    "Receiver_Type",
                    ["Total_Claims", "Completed_Claims", "Cancelled_Claims"],
                    "Claim Outcomes by Receiver Type",
                ),
            )
        )
    elif analysis_id == 21:
        chart_frame = (
            frame.groupby("Completed_Claims")
            .size()
            .reset_index(name="Affected_Listings")
        )
        charts.append(
            (
                "Oversubscription distribution",
                px.bar(
                    chart_frame,
                    x="Completed_Claims",
                    y="Affected_Listings",
                    title="Listings with Multiple Completed Claims",
                    text_auto=True,
                ),
            )
        )

    for _, figure in charts:
        figure.update_layout(
            xaxis_title=None,
            margin=dict(l=20, r=20, t=60, b=20),
        )
    return charts
