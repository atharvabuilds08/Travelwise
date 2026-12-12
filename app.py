"""TravelWise: Tourism Planning & Market Insights Platform (Home / Trip Overview)."""

from __future__ import annotations

import streamlit as st

from src.budget import estimate_trip_budget
from src.charts import chart_budget_donut, chart_monthly_visitors
from src.data_prep import format_currency
from src.forecasting import run_demand_forecast
from src.hotels import compute_value_scores, filter_hotels
from src.sentiment import analyze_reviews, score_reviews_vader
from src.ui import (
    render_footer,
    render_kpi_strip,
    render_page_header,
    setup_page,
)

data, ctx = setup_page("Home / Trip Overview")

dest = ctx["destination"]
currency = ctx["currency"]

render_page_header(
    title="Trip overview",
    subtitle=(
        f"Seasonal trends, trip budget, hotel value, traveler sentiment, and demand outlook for "
        f"<strong>{dest}</strong>, with {len(data.destinations) - 1} other destinations to compare. "
        f"All figures come from reproducible synthetic sample data."
    ),
)

# Compute key figures for the active sidebar selection
budget_est = estimate_trip_budget(
    costs_df=data.costs,
    seasonality_df=data.seasonality,
    destination=dest,
    start_date=ctx["start_date"],
    end_date=ctx["end_date"],
    travelers=ctx["travelers"],
    trip_style=ctx["trip_style"],
)

dest_hotels = compute_value_scores(filter_hotels(data.hotels, destination=dest))
best_hotel = dest_hotels.sort_values(["rating", "value_score"], ascending=False).iloc[0] if not dest_hotels.empty else None

scored_reviews = score_reviews_vader(data.reviews)
sent_summary = analyze_reviews(scored_reviews, destination=dest)

with st.spinner("Computing demand outlook..."):
    fc = run_demand_forecast(
        data.revenue, destination=dest, target_col="demand_rooms", horizon_months=6
    )
next_month_demand = int(round(fc.forecast_df["forecast"].iloc[0])) if not fc.forecast_df.empty else 0

render_kpi_strip(
    [
        {
            "label": "Season type",
            "value": budget_est.season_type,
            "sub": f"Price multiplier {budget_est.season_multiplier:.2f}x",
        },
        {
            "label": "Estimated budget",
            "value": format_currency(budget_est.total_inr, currency),
            "sub": f"{format_currency(budget_est.per_person_inr, currency)} per person (est.)",
            "featured": True,
        },
        {
            "label": "Best-rated hotel",
            "value": f"{best_hotel['rating']:.2f} ★" if best_hotel is not None else "N/A",
            "sub": str(best_hotel["name"]) if best_hotel is not None else "No listings found",
        },
        {
            "label": "Sentiment score",
            "value": f"{sent_summary.sentiment_index_100:.1f} / 100",
            "sub": f"{sent_summary.positive_pct:.0f}% positive ({len(sent_summary.scored_df)} reviews)",
        },
        {
            "label": "Expected demand",
            "value": f"{next_month_demand:,}",
            "sub": "Next-month room-nights (est.)",
        },
    ]
)


# Visual preview and usage guide
left_col, right_col = st.columns([1.35, 1])

with left_col:
    st.subheader(f"Visitors to {dest}")
    dest_vis = data.visitors[data.visitors["destination"] == dest]
    if not dest_vis.empty:
        fig_vis = chart_monthly_visitors(
            dest_vis,
            visitor_col="total_visitors",
            title=f"{dest}: monthly total visitors (sample data)",
        )
        st.plotly_chart(fig_vis, use_container_width=True, theme=None)
    else:
        st.info("No visitor trend rows found for this destination.")

with right_col:
    st.subheader("Where the budget goes (estimate)")
    fig_donut = chart_budget_donut(budget_est.to_breakdown_df(), currency=currency)
    st.plotly_chart(fig_donut, use_container_width=True, theme=None)

st.subheader("How to use TravelWise")

g1, g2, g3 = st.columns(3)
with g1:
    st.markdown(
        """
        #### Set up your trip
        Use the **left sidebar** to pick a destination, travel dates, group size,
        trip style (Budget, Mid-range, or Luxury), and display currency (INR or USD).
        Your choices carry across every page.
        """
    )
with g2:
    st.markdown(
        """
        #### Plan and compare
        **Tourism trends** shows peak and off-peak timing. **Trip budget planner** gives an
        itemized seasonal estimate. **Hotel value analyzer** ranks stays using value score
        weights you control.
        """
    )
with g3:
    st.markdown(
        """
        #### Read the market signals
        **Review sentiment** surfaces recurring themes in guest feedback.
        **Demand and revenue** tests pricing and occupancy scenarios.
        **Data and methodology** documents how the data was cleaned.
        """
    )

render_footer()
