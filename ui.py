"""Shared UI components, custom CSS theme, persistent sidebar, and disclaimers."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import streamlit as st

from src.data_prep import TravelWiseData, get_cached_data


CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Soft off-white canvas */
.stApp {
    background-color: #F8FAFC;
}

/* Clean rounded containers */
.tw-hero {
    background: linear-gradient(135deg, #0D7377 0%, #0A5C60 55%, #FF6B35 125%);
    padding: 2rem 2.2rem;
    border-radius: 18px;
    color: #FFFFFF;
    box-shadow: 0 12px 30px rgba(13, 115, 119, 0.18);
    margin-bottom: 1.5rem;
}
.tw-hero h1 {
    margin: 0 0 0.45rem 0;
    font-size: 2.05rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #FFFFFF;
}
.tw-hero p {
    margin: 0;
    font-size: 1.02rem;
    color: rgba(255, 255, 255, 0.92);
    line-height: 1.5;
}
.tw-badge {
    display: inline-block;
    background: rgba(255, 255, 255, 0.18);
    border: 1px solid rgba(255, 255, 255, 0.3);
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    margin-bottom: 0.7rem;
    letter-spacing: 0.03em;
    text-transform: uppercase;
}

.tw-kpi-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-top: 4px solid #0D7377;
    border-radius: 14px;
    padding: 1rem 1.15rem;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
    height: 100%;
}
.tw-kpi-card.accent {
    border-top-color: #FF6B35;
}
.tw-kpi-label {
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #64748B;
    margin-bottom: 0.35rem;
}
.tw-kpi-value {
    font-size: 1.45rem;
    font-weight: 700;
    color: #0F172A;
    line-height: 1.25;
    overflow-wrap: break-word;
    word-break: break-word;
}
.tw-kpi-sub {
    font-size: 0.82rem;
    color: #64748B;
    margin-top: 0.3rem;
    overflow-wrap: break-word;
    word-break: break-word;
}

.tw-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    padding: 1.2rem 1.35rem;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
    margin-bottom: 1rem;
}

.tw-footer {
    margin-top: 2.5rem;
    padding: 1rem 1.25rem;
    border-top: 1px solid #E2E8F0;
    color: #64748B;
    font-size: 0.83rem;
    text-align: center;
}

/* Mobile responsiveness adjustments */
@media (max-width: 768px) {
    .tw-hero {
        padding: 1.35rem 1.2rem;
    }
    .tw-hero h1 {
        font-size: 1.55rem;
    }
    .tw-kpi-value {
        font-size: 1.2rem;
    }
}
</style>
"""


def inject_theme() -> None:
    """Inject global TravelWise CSS styling into the current Streamlit page."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def init_global_state(destinations: list[str]) -> None:
    """Initialize shared sidebar filter defaults in `st.session_state`."""
    if "tw_destination" not in st.session_state or st.session_state["tw_destination"] not in destinations:
        st.session_state["tw_destination"] = destinations[0] if destinations else "Goa"
    if "tw_start_date" not in st.session_state:
        st.session_state["tw_start_date"] = date.today() + timedelta(days=21)
    if "tw_end_date" not in st.session_state:
        st.session_state["tw_end_date"] = date.today() + timedelta(days=26)
    if "tw_travelers" not in st.session_state:
        st.session_state["tw_travelers"] = 2
    if "tw_trip_style" not in st.session_state:
        st.session_state["tw_trip_style"] = "Mid-range"
    if "tw_currency" not in st.session_state:
        st.session_state["tw_currency"] = "INR"


def render_sidebar(data: TravelWiseData | None = None) -> dict[str, Any]:
    """Render the shared TravelWise planning sidebar across all pages."""
    if data is None:
        data = get_cached_data()

    destinations = data.destinations
    init_global_state(destinations)

    with st.sidebar:
        st.markdown("### 🧭 TravelWise Planner")
        st.caption("Sample dataset mode • INR default / USD toggle")

        dest_idx = destinations.index(st.session_state["tw_destination"])
        destination = st.selectbox(
            "Destination",
            options=destinations,
            index=dest_idx,
            help="Select your target Indian or international destination.",
        )
        st.session_state["tw_destination"] = destination

        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input(
                "Start Date",
                value=st.session_state["tw_start_date"],
                help="Trip departure date.",
            )
        with col2:
            min_end = start_date + timedelta(days=1)
            default_end = max(st.session_state["tw_end_date"], min_end)
            end_date = st.date_input(
                "End Date",
                value=default_end,
                min_value=min_end,
                help="Trip return date (minimum 1 night).",
            )
        st.session_state["tw_start_date"] = start_date
        st.session_state["tw_end_date"] = end_date

        travelers = st.number_input(
            "Number of Travelers",
            min_value=1,
            max_value=20,
            value=int(st.session_state["tw_travelers"]),
            step=1,
            help="Used for transport, food, activities, and double-occupancy rooms.",
        )
        st.session_state["tw_travelers"] = int(travelers)

        styles = ["Budget", "Mid-range", "Luxury"]
        trip_style = st.radio(
            "Trip Style",
            options=styles,
            index=styles.index(st.session_state["tw_trip_style"]),
            horizontal=True,
            help="Adjusts accommodation tier and dining/activity multipliers.",
        )
        st.session_state["tw_trip_style"] = trip_style

        currencies = ["INR", "USD"]
        currency = st.radio(
            "Display Currency",
            options=currencies,
            index=currencies.index(st.session_state["tw_currency"]),
            horizontal=True,
            help="Converts INR figures at the reference rate (1 USD = ₹84).",
        )
        st.session_state["tw_currency"] = currency

        nights = max(1, (end_date - start_date).days)
        st.divider()
        st.info(
            f"**Active Trip:** {destination} • {nights} night{'s' if nights != 1 else ''} • "
            f"{travelers} traveler{'s' if travelers != 1 else ''} ({trip_style})"
        )

    return {
        "destination": destination,
        "start_date": start_date,
        "end_date": end_date,
        "nights": nights,
        "travelers": int(travelers),
        "trip_style": trip_style,
        "currency": currency,
    }


def render_hero(title: str, subtitle: str, badge: str = "TravelWise Platform") -> None:
    """Render the ocean-teal to sunset-orange gradient hero banner."""
    st.markdown(
        f"""
        <div class="tw-hero">
            <div class="tw-badge">{badge}</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label: str, value: str, subtext: str = "", accent: bool = False
) -> None:
    """Render a styled KPI metric card."""
    cls = "tw-kpi-card accent" if accent else "tw-kpi-card"
    st.markdown(
        f"""
        <div class="{cls}">
            <div class="tw-kpi-label">{label}</div>
            <div class="tw-kpi-value">{value}</div>
            <div class="tw-kpi-sub">{subtext}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    """Render the persistent disclaimer footer on every page."""
    st.markdown(
        """
        <div class="tw-footer">
            <strong>Disclaimer:</strong> TravelWise uses reproducible synthetic sample datasets
            for demonstration. All trip budgets, hotel scores, sentiment metrics, and demand/revenue
            forecasts are <em>estimates</em> whose accuracy depends on underlying data and model assumptions.
        </div>
        """,
        unsafe_allow_html=True,
    )


def setup_page(
    page_title: str,
    page_icon: str = "🧭",
) -> tuple[TravelWiseData, dict[str, Any]]:
    """Standard page bootstrap: configure page, inject CSS, load data, render sidebar."""
    st.set_page_config(
        page_title=f"{page_title} | TravelWise",
        page_icon=page_icon,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_theme()
    data = get_cached_data()
    ctx = render_sidebar(data)
    return data, ctx
