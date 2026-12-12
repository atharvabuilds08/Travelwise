"""Page 3: Trip Budget Planner with Seasonal Multipliers."""

from __future__ import annotations

import streamlit as st

from src.budget import compare_destination_budgets, estimate_trip_budget
from src.charts import (
    chart_budget_bar,
    chart_budget_donut,
    chart_destination_cost_comparison,
)
from src.data_prep import convert_currency, format_currency
from src.ui import render_footer, render_kpi_strip, render_page_header, setup_page

data, ctx = setup_page("Trip Budget Planner")

dest = ctx["destination"]
currency = ctx["currency"]

render_page_header(
    title="Trip budget planner",
    subtitle="Estimated transport, stay, food, and activity costs for the trip set in the sidebar, adjusted for season.",
)

est = estimate_trip_budget(
    costs_df=data.costs,
    seasonality_df=data.seasonality,
    destination=dest,
    start_date=ctx["start_date"],
    end_date=ctx["end_date"],
    travelers=ctx["travelers"],
    trip_style=ctx["trip_style"],
)

st.caption(
    f"All figures below are **estimates** in {currency}. "
    f"Dates fall in **{est.season_type}** season (multiplier **{est.season_multiplier:.2f}x** applied to transit & lodging; "
    f"assuming **{est.rooms}** double-occupancy room(s))."
)

render_kpi_strip(
    [
        {
            "label": "Expected total (est.)",
            "value": format_currency(est.expected_inr, currency),
            "sub": f"{est.nights} nights, {est.travelers} traveler(s)",
            "featured": True,
        },
        {
            "label": "Per-person cost (est.)",
            "value": format_currency(est.per_person_inr, currency),
            "sub": f"Style: {est.trip_style}",
        },
        {
            "label": "Estimated range (low to high)",
            "value": f"{format_currency(est.low_inr, currency)} – {format_currency(est.high_inr, currency)}",
            "sub": "-15% frugal to +22% buffer",
        },
        {
            "label": "Seasonal adjustment",
            "value": f"{est.season_type} ({est.season_multiplier:.2f}x)",
            "sub": f"{ctx['start_date'].day} {ctx['start_date']:%b} to {ctx['end_date'].day} {ctx['end_date']:%b}",
        },
    ]
)


breakdown_df = est.to_breakdown_df()
c_left, c_right = st.columns(2)
with c_left:
    st.plotly_chart(chart_budget_donut(breakdown_df, currency), use_container_width=True, theme=None)
with c_right:
    st.plotly_chart(chart_budget_bar(breakdown_df, currency), use_container_width=True, theme=None)

# Itemized table + CSV download
st.subheader("Itemized cost estimate")
display_bd = breakdown_df.copy()
display_bd[f"Estimated Cost ({currency})"] = display_bd["Estimated Cost (INR)"].apply(
    lambda v: round(convert_currency(v, currency), 2)
)
display_bd["Share (%)"] = display_bd["Share (%)"].round(1)
st.dataframe(
    display_bd[["Category", f"Estimated Cost ({currency})", "Share (%)"]],
    use_container_width=True,
    hide_index=True,
)

csv_bytes = display_bd.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download budget estimate (CSV)",
    data=csv_bytes,
    file_name=f"travelwise_budget_{dest.lower()}_{ctx['trip_style'].lower()}.csv",
    mime="text/csv",
)

st.subheader("Destination cost comparison (same dates and travelers)")
comp_df = compare_destination_budgets(
    costs_df=data.costs,
    seasonality_df=data.seasonality,
    start_date=ctx["start_date"],
    end_date=ctx["end_date"],
    travelers=ctx["travelers"],
    trip_style=ctx["trip_style"],
)
st.plotly_chart(
    chart_destination_cost_comparison(comp_df, dest, currency),
    use_container_width=True,
    theme=None,
)

comp_view = comp_df.copy()
for col in [
    "Transport (INR)",
    "Accommodation (INR)",
    "Food (INR)",
    "Activities (INR)",
    "Total Estimate (INR)",
    "Per Person (INR)",
]:
    new_col = col.replace("(INR)", f"({currency})")
    comp_view[new_col] = comp_view[col].apply(lambda v: format_currency(v, currency))
    comp_view = comp_view.drop(columns=[col])

st.dataframe(comp_view, use_container_width=True, hide_index=True)

render_footer()
