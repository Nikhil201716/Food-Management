from __future__ import annotations

from typing import Any

import pandas as pd


def _number(value: Any) -> str:
    if pd.isna(value):
        return "0"
    if isinstance(value, float) and not value.is_integer():
        return f"{value:,.2f}"
    return f"{int(value):,}"


def _pct(value: Any) -> str:
    return f"{float(value):.1f}%"


def build_finding(analysis_id: int, frame: pd.DataFrame) -> str:
    if frame.empty:
        return "The current database returned no records for this problem statement."

    first = frame.iloc[0]

    if analysis_id == 1:
        receiver_only = int(((frame["Provider_Count"] == 0) & (frame["Receiver_Count"] > 0)).sum())
        return (
            f"{receiver_only} cities have receivers but no local provider. "
            f"{first['City']} has a coverage gap of {_number(first['Coverage_Gap'])}."
        )
    if analysis_id == 2:
        return (
            f"{first['Provider_Type']} contributes the most listed quantity "
            f"({_number(first['Total_Quantity'])} units across {_number(first['Listing_Count'])} listings)."
        )
    if analysis_id == 3:
        return f"The selected city has {_number(len(frame))} contactable food providers."
    if analysis_id == 4:
        return (
            f"{first['Name']} has the highest claim activity with {_number(first['Total_Claims'])} "
            f"claims and a {_pct(first['Completion_Rate'])} completion rate."
        )
    if analysis_id == 5:
        return (
            f"Only {_number(first['Claimable_Listings'])} listings and "
            f"{_number(first['Claimable_Quantity'])} units are claimable right now."
        )
    if analysis_id == 6:
        return (
            f"{first['City']} leads marketplace supply with {_number(first['Listing_Count'])} listings "
            f"and {_number(first['Completed_Claims'])} completed claims."
        )
    if analysis_id == 7:
        return (
            f"{first['Food_Type']} has the strongest demand intensity at "
            f"{_number(first['Claims_Per_Listing'])} claims per listing."
        )
    if analysis_id == 8:
        return (
            f"{first['Food_Name']} has the strongest demand intensity with "
            f"{_number(first['Claims_Per_Listing'])} claims per listing."
        )
    if analysis_id == 9:
        return (
            f"{first['Name']} leads with {_number(first['Completed_Claims'])} completed claims "
            f"and a {_pct(first['Completion_Rate'])} completion rate."
        )
    if analysis_id == 10:
        completed = frame.loc[frame["Status"] == "Completed", "Percentage"]
        cancelled = frame.loc[frame["Status"] == "Cancelled", "Percentage"]
        return (
            f"Completed claims represent {_pct(completed.iloc[0]) if not completed.empty else '0%'}, "
            f"while cancellations represent {_pct(cancelled.iloc[0]) if not cancelled.empty else '0%'}."
        )
    if analysis_id == 11:
        return (
            f"{_number(first['Receivers_With_Completed_Claims'])} of "
            f"{_number(first['Registered_Receivers'])} receivers have a completed claim, "
            f"a reach rate of {_pct(first['Receiver_Reach_Rate'])}."
        )
    if analysis_id == 12:
        return (
            f"{first['Meal_Type']} receives the most demand with {_number(first['Total_Claims'])} "
            f"claims and a {_pct(first['Completion_Rate'])} completion rate."
        )
    if analysis_id == 13:
        return (
            f"{first['Name']} leads donated volume with "
            f"{_number(first['Donated_Quantity'])} units and "
            f"{_number(first['Completed_Claims'])} completed claims."
        )
    if analysis_id == 14:
        return (
            f"The query identified {_number(len(frame))} high-priority unclaimed listings in "
            "the displayed action list."
        )
    if analysis_id == 15:
        completed = int((frame["Status"] == "Completed").sum())
        return (
            f"{_number(len(frame))} claims were submitted after expiry, including "
            f"{_number(completed)} completed claims."
        )
    if analysis_id == 16:
        return (
            f"{_number(len(frame))} pending claims require review; the oldest has remained "
            f"pending for {_number(first['Pending_Age_Days'])} days."
        )
    if analysis_id == 17:
        return (
            f"{first['Provider_Type']} has the highest cancellation rate at "
            f"{_pct(first['Cancellation_Rate'])}."
        )
    if analysis_id == 18:
        after_expiry = frame.loc[frame["Expiry_Window"] == "After expiry", "Total_Claims"]
        return (
            f"{_number(after_expiry.iloc[0]) if not after_expiry.empty else '0'} claims were submitted "
            "after expiry; short-expiry claims need urgency-based handling."
        )
    if analysis_id == 19:
        return (
            f"{first['City']} shows weak demand utilization at "
            f"{_number(first['Claims_Per_Listing'])} claims per listing."
        )
    if analysis_id == 20:
        return (
            f"{first['Receiver_Type']} has the highest receiver-segment completion rate at "
            f"{_pct(first['Completion_Rate'])}."
        )
    if analysis_id == 21:
        return (
            f"{_number(len(frame))} food listings have multiple completed claims; the highest "
            f"observed count is {_number(first['Completed_Claims'])} completions for one listing."
        )

    return f"The live query returned {_number(len(frame))} records."
