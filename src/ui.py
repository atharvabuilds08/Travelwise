"""Shared UI components, theme CSS, persistent sidebar, and disclaimers."""

from __future__ import annotations

import html
from datetime import date, timedelta
from functools import lru_cache
from typing import Any

import streamlit as st
from streamlit.errors import StreamlitAPIException

from src.data_prep import TravelWiseData, get_cached_data

# (script path relative to app.py, sidebar label)
NAV_ITEMS: list[tuple[str, str]] = [
    ("app.py", "Overview"),
    ("pages/2_Tourism_Trends.py", "Tourism trends"),
    ("pages/3_Trip_Budget_Planner.py", "Trip budget planner"),
    ("pages/4_Hotel_Value_Analyzer.py", "Hotel value analyzer"),
    ("pages/5_Review_Sentiment.py", "Review sentiment"),
    ("pages/6_Demand_and_Revenue_Scenarios.py", "Demand and revenue"),
    ("pages/7_Data_and_Methodology.py", "Data and methodology"),
]

BRAND_MARK = (
    '<svg width="30" height="30" viewBox="0 0 30 30" xmlns="http://www.w3.org/2000/svg" '
    'aria-hidden="true">'
    '<circle cx="15" cy="15" r="13.5" fill="none" stroke="#6FC3D1" stroke-width="1.6"/>'
    '<path d="M15 5.5 L18.2 15 L11.8 15 Z" fill="#C98A1B"/>'
    '<path d="M15 24.5 L18.2 15 L11.8 15 Z" fill="#E6EEEE"/>'
    "</svg>"
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Serif:wght@400;500;600&display=swap');

:root {
    --tw-ink: #14262B;
    --tw-muted: #566669;
    --tw-rule: #D6DEDD;
    --tw-canvas: #F4F6F5;
    --tw-surface: #FFFFFF;
    --tw-primary: #0A6B7F;
    --tw-brass: #BF7A0E;
    --tw-serif: 'IBM Plex Serif', Georgia, 'Times New Roman', serif;
    --tw-sans: 'IBM Plex Sans', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
}

/* ---------- Base ---------- */
html, body, .stApp {
    font-family: var(--tw-sans);
    color: var(--tw-ink);
    font-variant-numeric: tabular-nums;
}
.stApp, [data-testid="stAppViewContainer"] { background: var(--tw-canvas); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMainBlockContainer"], .block-container {
    max-width: 1240px;
    padding-top: 2.4rem;
    padding-bottom: 3rem;
}
button, input, textarea, select { font-family: inherit; }

/* ---------- Headings ---------- */
h1, h2, h3, h4,
[data-testid="stHeading"] h1,
[data-testid="stHeading"] h2,
[data-testid="stHeading"] h3 {
    font-family: var(--tw-serif);
    color: var(--tw-ink);
    letter-spacing: -0.008em;
}
[data-testid="stHeading"] h3 {
    font-size: 1.32rem;
    font-weight: 500;
    line-height: 1.3;
    margin-top: 1.4rem;
    padding-top: 1.1rem;
    border-top: 1px solid var(--tw-rule);
}
[data-testid="stMarkdownContainer"] h4 {
    font-size: 1.05rem;
    font-weight: 600;
}
[data-testid="stCaptionContainer"], .stCaption {
    color: var(--tw-muted);
    font-size: 0.86rem;
}

/* ---------- Page header ---------- */
.tw-head { margin: 0 0 1.8rem 0; }
.tw-head h1 {
    margin: 0 0 0.55rem 0;
    padding: 0;
    font-size: 2.3rem;
    font-weight: 500;
    line-height: 1.15;
    letter-spacing: -0.015em;
}
.tw-lede {
    margin: 0;
    max-width: 68ch;
    color: var(--tw-muted);
    font-size: 1.02rem;
    line-height: 1.6;
}
.tw-lede strong { color: var(--tw-ink); font-weight: 600; }
.tw-context {
    display: flex;
    flex-wrap: wrap;
    margin: 1.4rem 0 0 0;
    padding: 0;
    border-top: 1px solid var(--tw-rule);
    border-bottom: 1px solid var(--tw-rule);
}
.tw-context > div {
    padding: 0.7rem 1.4rem 0.7rem 0;
    margin-right: 1.4rem;
    border-right: 1px solid var(--tw-rule);
}
.tw-context > div:last-child { border-right: 0; margin-right: 0; }
.tw-context dt {
    margin: 0;
    font-size: 0.78rem;
    color: var(--tw-muted);
}
.tw-context dd {
    margin: 0.1rem 0 0 0;
    font-size: 0.96rem;
    font-weight: 500;
}

/* ---------- KPI strip ---------- */
.tw-kpis {
    display: grid;
    grid-template-columns: repeat(var(--tw-n, 4), minmax(0, 1fr));
    margin: 0.4rem 0 1.4rem 0;
    background: var(--tw-surface);
    border: 1px solid var(--tw-rule);
    border-radius: 8px;
    overflow: hidden;
}
.tw-kpi {
    padding: 1.05rem 1.25rem 1.1rem 1.25rem;
    border-left: 1px solid var(--tw-rule);
    min-width: 0;
}
.tw-kpi:first-child { border-left: 0; }
.tw-kpi.featured { box-shadow: inset 3px 0 0 var(--tw-brass); }
.tw-kpi-label { font-size: 0.82rem; color: var(--tw-muted); }
.tw-kpi-value {
    margin-top: 0.3rem;
    font-family: var(--tw-serif);
    font-size: 1.6rem;
    font-weight: 500;
    line-height: 1.2;
    letter-spacing: -0.01em;
    overflow-wrap: anywhere;
}
.tw-kpi-value.long { font-size: 1.2rem; line-height: 1.5; }
.tw-kpi-sub {
    margin-top: 0.4rem;
    font-size: 0.82rem;
    line-height: 1.45;
    color: var(--tw-muted);
    overflow-wrap: anywhere;
}

/* ---------- Inline code ---------- */
[data-testid="stMarkdownContainer"] code,
[data-testid="stHeading"] code {
    color: var(--tw-primary);
    background: #E3EAE9;
    border-radius: 4px;
    padding: 0.08rem 0.35rem;
    font-size: 0.85em;
}

/* ---------- Review quotes and method blocks ---------- */
.tw-quote {
    margin: 0 0 0.9rem 0;
    padding: 0.9rem 1.1rem 1rem 1.1rem;
    background: var(--tw-surface);
    border: 1px solid var(--tw-rule);
    border-left: 3px solid var(--tw-muted);
    border-radius: 6px;
}
.tw-quote.pos { border-left-color: #3A8A55; }
.tw-quote.neg { border-left-color: #C4473A; }
.tw-quote-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 0.2rem 1rem;
    margin-top: 0.15rem;
    font-size: 0.82rem;
    color: var(--tw-muted);
}
.tw-quote p { margin: 0.55rem 0 0 0; line-height: 1.6; max-width: 70ch; }
.tw-block { margin: 0 0 1.8rem 0; max-width: 70ch; }
.tw-block h4 {
    margin: 0 0 0.6rem 0;
    font-family: var(--tw-serif);
    font-size: 1.1rem;
    font-weight: 600;
}
.tw-block ul { margin: 0; padding-left: 1.1rem; }
.tw-block li { margin-bottom: 0.45rem; line-height: 1.6; }
.tw-block code {
    padding: 0.08rem 0.35rem;
    background: #E8EDEC;
    border-radius: 4px;
    font-size: 0.85em;
}

/* ---------- Footer ---------- */
.tw-footer {
    margin-top: 3rem;
    padding-top: 1rem;
    border-top: 1px solid var(--tw-rule);
    max-width: 90ch;
    color: var(--tw-muted);
    font-size: 0.82rem;
    line-height: 1.6;
}

/* ---------- Notes (info / success / warning / error) ---------- */
[data-testid="stAlert"] {
    background: var(--tw-surface);
    color: var(--tw-ink);
    border: 1px solid var(--tw-rule);
    border-left: 3px solid var(--tw-primary);
    border-radius: 6px;
}
[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) { border-left-color: #3A8A55; }
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) { border-left-color: var(--tw-brass); }
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) { border-left-color: #C4473A; }
[data-testid="stAlert"] [data-testid="stAlertContainer"] {
    background: var(--tw-surface);
    color: var(--tw-ink);
}
[data-testid="stAlert"] [data-testid="stAlertContainer"] p,
[data-testid="stAlert"] [data-testid="stAlertContainer"] strong { color: var(--tw-ink); }
[data-testid="stAlert"] p { font-size: 0.95rem; line-height: 1.6; }

/* ---------- Tabs ---------- */
[data-baseweb="tab-list"] { gap: 0.4rem; border-bottom: 1px solid var(--tw-rule); }
button[data-baseweb="tab"] {
    padding: 0.7rem 1rem;
    color: var(--tw-muted);
}
button[data-baseweb="tab"] p { font-size: 0.95rem; font-weight: 500; }
button[data-baseweb="tab"][aria-selected="true"] { color: var(--tw-ink); }
button[data-baseweb="tab"][aria-selected="true"] p { font-weight: 600; }

/* ---------- Expanders, buttons, tables ---------- */
[data-testid="stExpander"] details {
    background: var(--tw-surface);
    border: 1px solid var(--tw-rule);
    border-radius: 8px;
}
[data-testid="stExpander"] summary p { font-weight: 500; }
.stButton > button, .stDownloadButton > button {
    background: var(--tw-surface);
    color: var(--tw-ink);
    border: 1px solid #B9C5C4;
    border-radius: 6px;
    font-weight: 500;
    box-shadow: none;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: var(--tw-primary);
    color: var(--tw-primary);
}
[data-testid="stDataFrame"] {
    border: 1px solid var(--tw-rule);
    border-radius: 8px;
    overflow: hidden;
}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] { border-right: 1px solid #1C353D; }
[data-testid="stSidebar"] [data-testid="stSidebarHeader"] { display: none; }
[data-testid="stSidebarUserContent"] { padding-top: 1.6rem; }
.tw-brand { display: flex; align-items: center; gap: 0.7rem; margin-bottom: 1.3rem; }
.tw-brand-name {
    font-family: var(--tw-serif);
    font-size: 1.4rem;
    font-weight: 500;
    line-height: 1.1;
    color: #F2F7F7;
}
.tw-brand-tag { font-size: 0.78rem; color: #9FB4B8; margin-top: 0.15rem; }
.tw-side-title {
    margin: 1.4rem 0 0.5rem 0;
    font-size: 0.88rem;
    font-weight: 600;
    color: #9FB4B8;
}
[data-testid="stSidebar"] [data-testid="stElementContainer"]:has([data-testid="stPageLink"]) {
    margin-bottom: -0.62rem;
}
[data-testid="stSidebar"] [data-testid="stPageLink"] a {
    padding: 0.42rem 0.7rem;
    border-radius: 6px;
    color: #CBD9DB;
    font-size: 0.93rem;
}
[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {
    background: rgba(255, 255, 255, 0.06);
    color: #FFFFFF;
}
[data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"] {
    background: rgba(255, 255, 255, 0.09);
    color: #FFFFFF;
    font-weight: 600;
    box-shadow: inset 3px 0 0 #C98A1B;
}
[data-testid="stSidebar"] [data-testid="stPageLink"] p { font-size: 0.93rem; }
[data-testid="stSidebar"] hr { border-color: #26414A; margin: 1.1rem 0 0.4rem 0; }
[data-testid="stSidebar"] label p { font-size: 0.86rem; font-weight: 500; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: #9FB4B8; }

/* ---------- Small screens ---------- */
@media (max-width: 900px) {
    .tw-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .tw-kpi:nth-child(odd) { border-left: 0; }
    .tw-kpi:nth-child(n+3) { border-top: 1px solid var(--tw-rule); }
}
@media (max-width: 560px) {
    .tw-head h1 { font-size: 1.75rem; }
    .tw-context > div { border-right: 0; margin-right: 0; padding-right: 1.2rem; }
    .tw-kpis { grid-template-columns: minmax(0, 1fr); }
    .tw-kpi { border-left: 0; }
    .tw-kpi + .tw-kpi { border-top: 1px solid var(--tw-rule); }
    .tw-kpi-value { font-size: 1.4rem; }
    [data-testid="stMainBlockContainer"], .block-container { padding-top: 1.4rem; }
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


def _render_nav() -> None:
    """Render the page navigation. Skipped quietly if a page is run on its own."""
    for path, label in NAV_ITEMS:
        try:
            st.page_link(path, label=label)
        except StreamlitAPIException:
            return


def render_sidebar(data: TravelWiseData | None = None) -> dict[str, Any]:
    """Render the shared TravelWise planning sidebar across all pages."""
    if data is None:
        data = get_cached_data()

    destinations = data.destinations
    init_global_state(destinations)

    with st.sidebar:
        st.markdown(
            f"""
            <div class="tw-brand">
                {BRAND_MARK}
                <div>
                    <div class="tw-brand-name">TravelWise</div>
                    <div class="tw-brand-tag">Tourism planning and market insights</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        _render_nav()
        st.divider()
        st.markdown('<div class="tw-side-title">Trip settings</div>', unsafe_allow_html=True)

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
                "Start date",
                value=st.session_state["tw_start_date"],
                help="Trip departure date.",
            )
        with col2:
            min_end = start_date + timedelta(days=1)
            default_end = max(st.session_state["tw_end_date"], min_end)
            end_date = st.date_input(
                "End date",
                value=default_end,
                min_value=min_end,
                help="Trip return date (minimum 1 night).",
            )
        st.session_state["tw_start_date"] = start_date
        st.session_state["tw_end_date"] = end_date

        travelers = st.number_input(
            "Number of travelers",
            min_value=1,
            max_value=20,
            value=int(st.session_state["tw_travelers"]),
            step=1,
            help="Used for transport, food, activities, and double-occupancy rooms.",
        )
        st.session_state["tw_travelers"] = int(travelers)

        styles = ["Budget", "Mid-range", "Luxury"]
        trip_style = st.radio(
            "Trip style",
            options=styles,
            index=styles.index(st.session_state["tw_trip_style"]),
            horizontal=True,
            help="Adjusts accommodation tier and dining/activity multipliers.",
        )
        st.session_state["tw_trip_style"] = trip_style

        currencies = ["INR", "USD"]
        currency = st.radio(
            "Display currency",
            options=currencies,
            index=currencies.index(st.session_state["tw_currency"]),
            horizontal=True,
            help="Converts INR figures at the reference rate (1 USD = ₹84).",
        )
        st.session_state["tw_currency"] = currency
        st.caption("Sample data. Amounts shown in INR or USD.")

    nights = max(1, (end_date - start_date).days)
    return {
        "destination": destination,
        "start_date": start_date,
        "end_date": end_date,
        "nights": nights,
        "travelers": int(travelers),
        "trip_style": trip_style,
        "currency": currency,
    }


def _format_trip_dates(start: date, end: date) -> str:
    """Compact date range such as '12 Jan to 17 Jan 2027'."""
    return f"{start.day} {start:%b} to {end.day} {end:%b %Y}"


def render_page_header(title: str, subtitle: str) -> None:
    """Render the page title, a one-line description, and the active trip context."""
    state = st.session_state
    start, end = state["tw_start_date"], state["tw_end_date"]
    nights = max(1, (end - start).days)
    travelers = int(state["tw_travelers"])
    context = [
        ("Destination", html.escape(str(state["tw_destination"]))),
        ("Dates", f"{_format_trip_dates(start, end)} ({nights} night{'s' if nights != 1 else ''})"),
        ("Travelers", str(travelers)),
        ("Trip style", html.escape(str(state["tw_trip_style"]))),
        ("Currency", html.escape(str(state["tw_currency"]))),
    ]
    items = "".join(f"<div><dt>{label}</dt><dd>{value}</dd></div>" for label, value in context)
    st.markdown(
        f"""
        <header class="tw-head">
            <h1>{title}</h1>
            <p class="tw-lede">{subtitle}</p>
            <dl class="tw-context">{items}</dl>
        </header>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_strip(items: list[dict[str, Any]]) -> None:
    """Render a connected row of key figures.

    Each item is a dict with `label`, `value`, optional `sub`, and optional
    `featured` (marks the leading item with a brass edge).
    """
    cells = []
    for item in items:
        cls = "tw-kpi featured" if item.get("featured") else "tw-kpi"
        sub = item.get("sub", "")
        sub_html = f'<div class="tw-kpi-sub">{html.escape(str(sub))}</div>' if sub else ""
        value = str(item["value"])
        value_cls = "tw-kpi-value long" if len(value) > 14 else "tw-kpi-value"
        cells.append(
            f'<div class="{cls}">'
            f'<div class="tw-kpi-label">{html.escape(str(item["label"]))}</div>'
            f'<div class="{value_cls}">{html.escape(value)}</div>'
            f"{sub_html}</div>"
        )
    st.markdown(
        f'<div class="tw-kpis" style="--tw-n:{len(items)}">{"".join(cells)}</div>',
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    """Render the persistent disclaimer footer on every page."""
    st.markdown(
        """
        <div class="tw-footer">
            <strong>Estimates only.</strong> TravelWise uses reproducible synthetic sample datasets
            for demonstration. All trip budgets, hotel scores, sentiment metrics, and demand and
            revenue forecasts are estimates whose accuracy depends on the underlying data and
            model assumptions.
        </div>
        """,
        unsafe_allow_html=True,
    )


@lru_cache(maxsize=1)
def _load_favicon() -> Any:
    """Draw the browser-tab icon (a compass needle) in memory; None if Pillow is missing."""
    try:
        from PIL import Image, ImageDraw

        size = 256
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle([0, 0, size - 1, size - 1], radius=56, fill="#0F2227")
        c = size / 2
        draw.ellipse([c - 92, c - 92, c + 92, c + 92], outline="#6FC3D1", width=9)
        draw.polygon([(c, c + 78), (c - 26, c), (c + 26, c)], fill="#E6EEEE")
        draw.polygon([(c, c - 78), (c - 26, c), (c + 26, c)], fill="#C98A1B")
        return img.resize((64, 64), Image.LANCZOS)
    except Exception:
        return None


def setup_page(page_title: str) -> tuple[TravelWiseData, dict[str, Any]]:
    """Standard page bootstrap: configure page, inject CSS, load data, render sidebar."""
    st.set_page_config(
        page_title=f"{page_title} | TravelWise",
        page_icon=_load_favicon(),
        layout="wide",
        initial_sidebar_state="auto",
    )
    inject_theme()
    data = get_cached_data()
    ctx = render_sidebar(data)
    return data, ctx
