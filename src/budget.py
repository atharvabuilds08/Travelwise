"""Trip budget estimation engine with seasonal price multipliers.

Computes transport, accommodation, food, and activity estimates in INR (canonical)
and formats comparisons across trip styles, date ranges, and destinations.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date
from typing import Any

import numpy as np
import pandas as pd


TRIP_STYLE_MULTIPLIERS: dict[str, dict[str, float]] = {
    "Budget": {"transport": 0.85, "food": 0.75, "activities": 0.70},
    "Mid-range": {"transport": 1.00, "food": 1.00, "activities": 1.00},
    "Luxury": {"transport": 1.55, "food": 1.65, "activities": 1.75},
}

STYLE_ACCOM_COLUMN: dict[str, str] = {
    "Budget": "accom_budget_inr",
    "Mid-range": "accom_midrange_inr",
    "Luxury": "accom_luxury_inr",
}


@dataclass
class BudgetEstimate:
    """Structured trip budget estimate (all monetary figures stored in INR)."""

    destination: str
    nights: int
    travelers: int
    rooms: int
    trip_style: str
    season_type: str
    season_multiplier: float
    transport_inr: float
    accommodation_inr: float
    food_inr: float
    activities_inr: float
    total_inr: float
    per_person_inr: float
    low_inr: float
    expected_inr: float
    high_inr: float

    def to_breakdown_df(self) -> pd.DataFrame:
        """Return category-level cost breakdown DataFrame in INR."""
        rows = [
            {"Category": "Transport", "Estimated Cost (INR)": self.transport_inr},
            {"Category": "Accommodation", "Estimated Cost (INR)": self.accommodation_inr},
            {"Category": "Food & Dining", "Estimated Cost (INR)": self.food_inr},
            {"Category": "Activities & Sightseeing", "Estimated Cost (INR)": self.activities_inr},
        ]
        df = pd.DataFrame(rows)
        total = df["Estimated Cost (INR)"].sum()
        df["Share (%)"] = np.where(total > 0, (df["Estimated Cost (INR)"] / total) * 100.0, 0.0)
        return df


def compute_trip_seasonality(
    seasonality_df: pd.DataFrame,
    destination: str,
    start_date: date,
    end_date: date,
) -> tuple[float, str]:
    """Compute average seasonal index & price multiplier over the selected travel dates.

    Returns:
        (season_multiplier, dominant_season_type)
    """
    dest_season = seasonality_df[seasonality_df["destination"] == destination]
    if dest_season.empty:
        return 1.0, "Shoulder"

    # Collect calendar months spanned by the trip
    start_ts = pd.Timestamp(start_date)
    end_ts = pd.Timestamp(max(start_date, end_date))
    trip_months = pd.date_range(
        start_ts.replace(day=1), end_ts.replace(day=1), freq="MS"
    ).month.tolist()
    if not trip_months:
        trip_months = [start_ts.month]

    matched = dest_season[dest_season["month_num"].isin(trip_months)]
    if matched.empty:
        return 1.0, "Shoulder"

    avg_idx = float(matched["seasonal_index"].mean())
    # Map visitor seasonal index (typically 0.5 - 1.55) to a realistic price multiplier (0.85 - 1.38)
    multiplier = float(np.clip(0.80 + 0.30 * avg_idx, 0.85, 1.38))

    if avg_idx >= 1.12:
        season_label = "Peak"
    elif avg_idx <= 0.88:
        season_label = "Off-Peak"
    else:
        season_label = "Shoulder"

    return round(multiplier, 3), season_label


def estimate_trip_budget(
    costs_df: pd.DataFrame,
    seasonality_df: pd.DataFrame,
    destination: str,
    start_date: date,
    end_date: date,
    travelers: int = 2,
    trip_style: str = "Mid-range",
) -> BudgetEstimate:
    """Calculate itemized trip cost estimates in INR with seasonal price adjustment."""
    if travelers < 1:
        raise ValueError("travelers must be at least 1")
    if trip_style not in TRIP_STYLE_MULTIPLIERS:
        raise ValueError(f"Unsupported trip_style: {trip_style}")

    row_match = costs_df[costs_df["destination"] == destination]
    if row_match.empty:
        raise ValueError(f"Destination '{destination}' not found in destination_costs.csv")
    cost_row = row_match.iloc[0]

    nights = max(1, (end_date - start_date).days)
    rooms = math.ceil(travelers / 2)

    season_mult, season_label = compute_trip_seasonality(
        seasonality_df, destination, start_date, end_date
    )
    style_mult = TRIP_STYLE_MULTIPLIERS[trip_style]
    accom_col = STYLE_ACCOM_COLUMN[trip_style]

    # Transport and accommodation fluctuate most strongly with peak/off-peak demand
    transport_inr = float(cost_row["transport_inr"]) * travelers * style_mult["transport"] * (
        0.5 + 0.5 * season_mult
    )
    accommodation_inr = float(cost_row[accom_col]) * rooms * nights * season_mult
    food_inr = float(cost_row["food_per_day_inr"]) * travelers * nights * style_mult["food"]
    activities_inr = (
        float(cost_row["activities_per_day_inr"]) * travelers * nights * style_mult["activities"]
    )

    total_inr = transport_inr + accommodation_inr + food_inr + activities_inr
    per_person_inr = total_inr / travelers

    return BudgetEstimate(
        destination=destination,
        nights=nights,
        travelers=travelers,
        rooms=rooms,
        trip_style=trip_style,
        season_type=season_label,
        season_multiplier=season_mult,
        transport_inr=round(transport_inr, 2),
        accommodation_inr=round(accommodation_inr, 2),
        food_inr=round(food_inr, 2),
        activities_inr=round(activities_inr, 2),
        total_inr=round(total_inr, 2),
        per_person_inr=round(per_person_inr, 2),
        low_inr=round(total_inr * 0.85, 2),
        expected_inr=round(total_inr, 2),
        high_inr=round(total_inr * 1.22, 2),
    )


def compare_destination_budgets(
    costs_df: pd.DataFrame,
    seasonality_df: pd.DataFrame,
    start_date: date,
    end_date: date,
    travelers: int = 2,
    trip_style: str = "Mid-range",
) -> pd.DataFrame:
    """Estimate and compare trip costs across every destination in the dataset."""
    records: list[dict[str, Any]] = []
    for dest in sorted(costs_df["destination"].unique()):
        est = estimate_trip_budget(
            costs_df=costs_df,
            seasonality_df=seasonality_df,
            destination=dest,
            start_date=start_date,
            end_date=end_date,
            travelers=travelers,
            trip_style=trip_style,
        )
        records.append(
            {
                "Destination": dest,
                "Season": est.season_type,
                "Season Multiplier": est.season_multiplier,
                "Transport (INR)": est.transport_inr,
                "Accommodation (INR)": est.accommodation_inr,
                "Food (INR)": est.food_inr,
                "Activities (INR)": est.activities_inr,
                "Total Estimate (INR)": est.total_inr,
                "Per Person (INR)": est.per_person_inr,
            }
        )
    return pd.DataFrame(records).sort_values("Total Estimate (INR)").reset_index(drop=True)
