"""Page 6: Seasonal Demand Forecasting & Revenue Scenario Simulator."""

from __future__ import annotations

import streamlit as st

from src.charts import chart_demand_forecast, chart_revenue_sensitivity
from src.data_prep import convert_currency, currency_symbol, format_currency
from src.forecasting import run_demand_forecast, simulate_revenue_scenarios
from src.ui import render_footer, render_kpi_strip, render_page_header, setup_page

data, ctx = setup_page("Demand & Revenue Scenarios")

dest = ctx["destination"]
currency = ctx["currency"]
sym = currency_symbol(currency)

render_page_header(
    title="Demand forecast and revenue scenarios",
    subtitle=(
        f"Seasonal demand forecast with a holdout backtest, and price-elasticity "
        f"revenue scenarios for <strong>{dest}</strong>."
    ),
)

# Forecasting Controls
fc_col1, fc_col2, fc_col3 = st.columns(3)
with fc_col1:
    target_choice = st.selectbox(
        "Forecast target",
        options=["Room Demand (Room-Nights)", "Total Visitors"],
        help="Switch between accommodation room-nights and total monthly visitors.",
    )
with fc_col2:
    model_choice = st.selectbox(
        "Seasonal model",
        options=["Holt-Winters", "Seasonal Regression"],
        help="Holt-Winters Exponential Smoothing or Trend + Fourier Harmonics Regression.",
    )
with fc_col3:
    horizon = st.slider("Forecast horizon (months)", min_value=6, max_value=24, value=12, step=3)

with st.spinner("Fitting seasonal time-series model and running 12-month backtest..."):
    if target_choice == "Room Demand (Room-Nights)":
        fc_res = run_demand_forecast(
            data.revenue,
            destination=dest,
            target_col="demand_rooms",
            horizon_months=horizon,
            prefer_model=model_choice,
        )
        y_axis_label = "Occupied Room-Nights"
    else:
        fc_res = run_demand_forecast(
            data.visitors,
            destination=dest,
            target_col="total_visitors",
            horizon_months=horizon,
            prefer_model=model_choice,
        )
        y_axis_label = "Monthly Visitors"

st.caption(f"Active model: **{fc_res.model_used}**. Evaluated on a trailing 12-month holdout backtest.")

# Backtest accuracy
avg_fc = fc_res.forecast_df["forecast"].mean()
render_kpi_strip(
    [
        {"label": "Backtest MAE", "value": f"{fc_res.mae:,.0f}", "sub": "Mean absolute error"},
        {"label": "Backtest RMSE", "value": f"{fc_res.rmse:,.0f}", "sub": "Root mean squared error"},
        {"label": "Backtest MAPE", "value": f"{fc_res.mape:.2f}%", "sub": "Mean absolute percentage error", "featured": True},
        {"label": f"Average {horizon}-month forecast", "value": f"{avg_fc:,.0f}", "sub": y_axis_label},
    ]
)


st.plotly_chart(
    chart_demand_forecast(
        history_df=fc_res.history_df,
        backtest_df=fc_res.backtest_df,
        forecast_df=fc_res.forecast_df,
        destination=dest,
        y_label=y_axis_label,
    ),
    use_container_width=True,
    theme=None,
)

with st.expander("Forecast table with 95% confidence intervals"):
    fc_table = fc_res.forecast_df.copy()
    fc_table["month"] = fc_table["month"].dt.strftime("%Y-%m")
    fc_table = fc_table.rename(
        columns={
            "month": "Month",
            "forecast": "Point Forecast (Est.)",
            "lower_95": "Lower 95% CI",
            "upper_95": "Upper 95% CI",
        }
    )
    st.dataframe(fc_table, use_container_width=True, hide_index=True)

st.subheader("Revenue scenarios (estimated)")
st.caption(
    "Model: `Estimated Revenue = Effective Demand × Adjusted Room Price`, "
    "where `Effective Demand = min(Base Demand × (1 + ΔPrice)^Elasticity, Capacity × Occupancy Cap)`."
)

s1, s2, s3, s4 = st.columns(4)
with s1:
    scen_season = st.selectbox(
        "Target season",
        options=["Peak", "Shoulder", "Off-Peak", "All Seasons"],
        index=0,
    )
with s2:
    price_change = st.slider(
        "Room price change (%)",
        min_value=-25,
        max_value=40,
        value=5,
        step=5,
    )
with s3:
    elasticity = st.slider(
        "Price elasticity",
        min_value=-1.5,
        max_value=-0.1,
        value=-0.6,
        step=0.1,
        help="More negative = travelers are more price-sensitive.",
    )
with s4:
    occ_cap = st.slider(
        "Max occupancy cap (%)",
        min_value=60,
        max_value=98,
        value=90,
        step=2,
    )

scenario_df, sensitivity_df = simulate_revenue_scenarios(
    revenue_df=data.revenue,
    destination=dest,
    season=scen_season,
    price_change_pct=float(price_change),
    elasticity=float(elasticity),
    occupancy_cap=float(occ_cap) / 100.0,
)

if scenario_df.empty:
    st.info("No revenue baseline records available for this destination.")
    render_footer()
    st.stop()

# Scenario Cards (Pessimistic / Base / Optimistic)
render_kpi_strip(
    [
        {
            "label": f"{row['Scenario']} scenario",
            "value": format_currency(row["Estimated Monthly Revenue (INR)"], currency),
            "sub": (
                f"Avg room price {format_currency(row['Avg Room Price (INR)'], currency)}, "
                f"occupancy {row['Projected Occupancy (%)']:.1f}%, "
                f"{row['vs Current Baseline (%)']:+.1f}% vs baseline"
            ),
            "featured": "Base" in str(row["Scenario"]),
        }
        for _, row in scenario_df.iterrows()
    ]
)


st.plotly_chart(
    chart_revenue_sensitivity(sensitivity_df, currency),
    use_container_width=True,
    theme=None,
)

# Clean formatted scenario table
scen_display = scenario_df.copy()
scen_display[f"Avg Room Price ({sym})"] = scen_display["Avg Room Price (INR)"].apply(
    lambda v: format_currency(v, currency)
)
scen_display[f"Estimated Monthly Revenue ({sym})"] = scen_display[
    "Estimated Monthly Revenue (INR)"
].apply(lambda v: format_currency(v, currency))
scen_display = scen_display.drop(
    columns=["Avg Room Price (INR)", "Estimated Monthly Revenue (INR)"]
)
st.dataframe(scen_display, use_container_width=True, hide_index=True)

render_footer()
