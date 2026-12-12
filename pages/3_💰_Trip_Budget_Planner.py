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
from src.ui import render_footer, render_hero, render_kpi_card, setup_page

data, ctx = setup_page("Trip Budget Planner", page_icon="💰")

dest = ctx["destination"]
currency = ctx["currency"]

render_hero(
    title="Trip Budget Planner (Estimated)",
    subtitle=(
        f"Itemized cost estimate for <strong>{dest}</strong> • {ctx['nights']} nights • "
        f"{ctx['travelers']} traveler(s) • <strong>{ctx['trip_style']}</strong> style."
    ),
    badge="Page 3 • Budget & Seasonal Pricing",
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
    f"ℹ️ All figures below are **estimates** in {currency}. "
    f"Dates fall in **{est.season_type}** season (multiplier **{est.season_multiplier:.2f}x** applied to transit & lodging; "
    f"assuming **{est.rooms}** double-occupancy room(s))."
)

k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi_card(
        "Expected Total (Est.)",
        format_currency(est.expected_inr, currency),
        f"{est.nights} nights • {est.travelers} traveler(s)",
        accent=True,
    )
with k2:
    render_kpi_card(
        "Per-Person Cost (Est.)",
        format_currency(est.per_person_inr, currency),
        f"Style: {est.trip_style}",
    )
with k3:
    render_kpi_card(
        "Estimated Range (Low – High)",
        f"{format_currency(est.low_inr, currency)} – {format_currency(est.high_inr, currency)}",
        "-15% frugal to +22% buffer",
    )
with k4:
    render_kpi_card(
        "Seasonal Adjustment",
        f"{est.season_type} ({est.season_multiplier:.2f}x)",
        f"{ctx['start_date']:%d %b} → {ctx['end_date']:%d %b}",
    )

st.markdown("<div style='height: 0.8rem;'></div>", unsafe_allow_html=True)

breakdown_df = est.to_breakdown_df()
c_left, c_right = st.columns(2)
with c_left:
    st.plotly_chart(chart_budget_donut(breakdown_df, currency), use_container_width=True)
with c_right:
    st.plotly_chart(chart_budget_bar(breakdown_df, currency), use_container_width=True)

# Itemized table + CSV download
st.subheader("📋 Itemized Cost Estimate Breakdown")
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
    label="⬇️ Download Budget Estimate (CSV)",
    data=csv_bytes,
    file_name=f"travelwise_budget_{dest.lower()}_{ctx['trip_style'].lower()}.csv",
    mime="text/csv",
)

st.markdown("---")
st.subheader("🌏 Destination Cost Comparison (Same Dates & Travelers)")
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
