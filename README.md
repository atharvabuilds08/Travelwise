# TravelWise

**Tourism Planning and Market Insights Platform**

Undergraduate project | Python data analysis

Live app: https://atharvabuilds08-travelwise-app-vumuk9.streamlit.app/

---

## Project summary

TravelWise is an interactive web app that brings together destination trends, trip budgeting, hotel comparisons, traveler review insights, and tourism demand scenarios. It helps travelers make more informed plans while demonstrating how Python can turn tourism data into useful product features.

This repository is that app. It covers eight destinations (Goa, Jaipur, Kerala, Manali, Mumbai, Bali, Dubai, and Singapore) across seven pages, built with pandas, statsmodels, scikit-learn, VADER, Streamlit, and Plotly.

> **About the data.** The datasets bundled in this repository are **synthetic sample data**, generated reproducibly by `scripts/generate_data.py`. They are designed to mimic real tourism seasonality and growth, but they are not real measurements. Every page says so, and the loaders are built so real datasets can replace them (see [Using real data](#using-real-data-or-adding-a-destination)).

---

## Core features

| # | Feature | What the brief asks for | Page |
|---|---|---|---|
| 1 | Tourism trends | Explore visitor numbers by destination and season; identify popular periods and changes over time. | Tourism trends |
| 2 | Trip budget planner | Estimate transport, accommodation, food, and activity costs for a chosen trip. | Trip budget planner |
| 3 | Hotel value analyzer | Compare hotel prices, ratings, locations, and facilities to help assess value. | Hotel value analyzer |
| 4 | Review sentiment | Summarize positive and negative feedback and surface recurring review topics. | Review sentiment |
| 5 | Demand and revenue scenarios | Forecast demand and let users explore how assumptions such as season or price may affect estimated revenue. | Demand and revenue |

The app also has an **Overview** page that pulls one key figure from each feature, and a **Data and methodology** page that documents the datasets, cleaning, models, and limitations.

### 1. Tourism trends

- Monthly visitor line chart for any set of destinations, with filters for destinations, year range, and visitor segment (total, domestic, or international).
- Year-over-year change chart and a month-by-year seasonal heatmap.
- Each calendar month is classified as **Peak**, **Shoulder**, or **Off-Peak** from a seasonal index: the average visitors for that month across all years, divided by the destination's overall monthly average. An index of 1.12 or higher is Peak, 0.88 or lower is Off-Peak, and anything between is Shoulder.
- An automatic "best time to visit" note and a monthly season table.

### 2. Trip budget planner

The sidebar inputs (destination, start and end dates, number of travelers, trip style, currency) drive the estimate.

| Component | How it is estimated |
|---|---|
| Transport | Round-trip cost per traveler, times travelers, times a trip-style factor, softened by half the seasonal multiplier |
| Accommodation | Nightly room rate for the chosen tier, times rooms (double occupancy), times nights, times the seasonal multiplier |
| Food | Daily food cost per person, times travelers, times nights, times a trip-style factor |
| Activities | Daily activity cost per person, times travelers, times nights, times a trip-style factor |

- **Seasonal multiplier:** derived from the visitor seasonal index over your travel dates and kept between 0.85 and 1.38.
- **Trip style:** Budget, Mid-range, or Luxury. This changes the accommodation tier and scales transport, food, and activities (Budget 0.85 / 0.75 / 0.70, Luxury 1.55 / 1.65 / 1.75).
- **Output:** total and per-person cost, a low-to-high range (expected cost minus 15% to plus 22%), a donut and bar breakdown, a same-dates comparison across all destinations, and a CSV download.
- **Currency:** INR or USD, using a fixed reference rate of 1 USD = ₹84.

### 3. Hotel value analyzer

- Filters for nightly price, minimum rating, maximum distance to the center, star category, and required facilities.
- A sortable table, a price-versus-rating scatter (bubble size is review count, shade is value score), and a top-picks strip.
- A side-by-side comparison of up to three hotels, with a radar chart.
- A transparent **value score** from 0 to 100. Each factor is min-max normalized across the filtered hotels, then weighted. You can change the weights with sliders, and they are rescaled to total 100%.

| Factor | Default weight | Direction |
|---|---|---|
| Guest rating | 0.35 | Higher is better |
| Price per night | 0.30 | Lower is better |
| Distance to center | 0.15 | Closer is better |
| Review count (log scale) | 0.10 | More is better |
| Number of facilities | 0.10 | More is better |

### 4. Review sentiment

- **Sentiment scoring:** VADER compound score for every review. A score of +0.05 or higher is positive, -0.05 or lower is negative, and anything between is neutral. The 0 to 100 sentiment index is `(compound + 1) × 50`.
- **Views:** sentiment distribution, sentiment trend over time, the most positive and most critical reviews, and sample reviews. Scope can be the whole destination or a single hotel.
- **Recurring topics, two ways:**
  - Keyword frequency across seven themes: cleanliness, location, staff and service, food and breakfast, price and value, amenities and WiFi, and noise and comfort.
  - TF-IDF with NMF, which discovers latent topics from the review text without a preset keyword list.

### 5. Demand and revenue scenarios

- **Forecast:** monthly demand (room-nights or total visitors) for a horizon of 6 to 24 months (default 12). The default model is **Holt-Winters exponential smoothing** (additive trend and seasonality, via statsmodels). **Seasonal regression** (a linear trend plus seasonal harmonics, via scikit-learn) is selectable, and it is also the automatic fallback when a series is too short or the Holt-Winters fit does not converge.
- **Accuracy:** a trailing 12-month holdout backtest reports MAE, RMSE, and MAPE. The 95% confidence band is scaled from the backtest RMSE and widens with the forecast step.
- **Scenario inputs:** target season (Peak, Shoulder, Off-Peak, or all), room price change in percent, price elasticity (default -0.6), and a maximum occupancy cap.
- **Revenue:** estimated revenue is demand times price, where demand responds to price as `demand multiplier = (1 + price change) ^ elasticity`.
- **Comparison:** Base, Optimistic, and Pessimistic scenarios side by side. Pessimistic uses 1.25 times the elasticity and a 0.88 demand shock; Optimistic uses 0.75 times the elasticity and a 1.12 demand shock. A sensitivity chart shows estimated revenue for each scenario across price changes from -30% to +40%.

---

## Execution plan

The brief sets four steps. Here is where each one lives in the repository.

1. **Gather tourism, destination cost, hotel, review, and revenue datasets, starting with a small set of destinations.**
   Five CSV files in `data/`, covering eight destinations. They are produced by `scripts/generate_data.py` with a fixed seed (`SEED = 42`) and described in `data/data_dictionary.md`.

2. **Clean and combine the data with pandas, and document missing values and assumptions.**
   `src/data_prep.py` validates each file against its expected columns, trims whitespace, removes duplicates, fills gaps (linear interpolation within each destination's time series for visitors, medians for costs and hotels), clips values to valid ranges, and combines everything into one data object. It also produces a data-quality report that lists what was found, what was done, and what was assumed. The report is shown on the Data and methodology page. The generator deliberately injects missing values, stray whitespace, and duplicates so the cleaning step has real work to do.

3. **Analyze trends and costs, summarize review sentiment, and build and evaluate demand or revenue estimates.**
   `src/budget.py` (costs and seasonality), `src/hotels.py` (value score), `src/sentiment.py` (VADER, keyword topics, TF-IDF and NMF), and `src/forecasting.py` (forecasts, backtest, scenarios).

4. **Build an interactive Streamlit dashboard with charts, filters, comparisons, and scenario inputs.**
   `app.py` and `pages/` for the screens, `src/charts.py` for the Plotly charts, and `src/ui.py` for the shared sidebar, page header, and styling.

---

## Tools

| Area | Tools used |
|---|---|
| Language | Python 3.11 or newer |
| Data | pandas, NumPy |
| Forecasting | statsmodels (Holt-Winters), scikit-learn (seasonal regression) |
| NLP | VADER (vaderSentiment), scikit-learn TF-IDF and NMF |
| Dashboard | Streamlit |
| Charts | Plotly |

---

## Final product

A dashboard where users select a destination and travel dates, estimate a budget, compare hotels, review traveler feedback, and explore demand or revenue estimates.

The trip settings live in a sidebar that is shared by every page: destination, start and end dates, number of travelers, trip style, and display currency. Change them once and every page updates.

1. **Pick a trip** in the sidebar.
2. **Overview** shows the season type, estimated budget, best-rated hotel, sentiment score, and expected demand for that trip.
3. **Tourism trends** shows when the destination is busy or quiet.
4. **Trip budget planner** itemizes the cost estimate and compares other destinations.
5. **Hotel value analyzer** ranks the stays and compares your shortlist.
6. **Review sentiment** shows what guests praise and complain about.
7. **Demand and revenue** projects demand and tests price and season assumptions.

---

## Limits

**Datasets and coverage.** The bundled data is synthetic sample data. Its coverage is:

| File | Content | Rows | Period |
|---|---|---|---|
| `tourism_visitors.csv` | Monthly domestic and international visitors | 578 | 2021-01 to 2026-12 |
| `destination_costs.csv` | Transport, accommodation by tier, food, and activity costs (INR) | 8 | Baseline values |
| `hotels.csv` | Price, rating, review count, distance, star category, facilities | 96 | Current listing |
| `reviews.csv` | Review text, rating, date | 1,440 | 2023-01 to 2026-11 |
| `revenue.csv` | Average room price, occupancy, demand, revenue | 576 | 2021-01 to 2026-12 |

Row counts are raw, before cleaning. The visitors file has two more rows than 8 destinations times 72 months because it includes injected duplicates that the cleaning step removes.

**Estimates, not predictions.** All trip budgets, hotel scores, sentiment metrics, forecasts, and revenue figures are estimates. Their accuracy depends on the data and on the assumptions behind them, including the seasonal multiplier, trip-style factors, the 1 USD = ₹84 reference rate, the price elasticity, and the scenario shocks. Because the bundled data is synthetic, the numbers show how the methods work rather than what real travelers will pay or do.

---

## Suggested scope

The brief suggests building the core dashboard for a limited set of destinations first, then adding forecasting and review analysis as extensions.

- **Core dashboard:** tourism trends, trip budget planner, and hotel value analyzer, for eight destinations.
- **Extensions:** review sentiment and topics, and demand and revenue scenarios with forecasting.

---

## Run it locally

You need Python 3.11 or newer.

```bash
git clone https://github.com/atharvabuilds08/travelwise.git
cd travelwise

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501.

### Tests

```bash
pip install pytest
pytest
```

The suite has 17 tests. It checks that every page renders without errors, that sidebar choices carry across pages, that empty filter results do not crash the app, and the budget, value score, sentiment, and forecast calculations.

### Docker

```bash
docker build -t travelwise .
docker run -p 8501:8501 travelwise
```

---

## Project structure

```
travelwise/
├── app.py                              Overview page and app entry point
├── pages/
│   ├── 2_Tourism_Trends.py
│   ├── 3_Trip_Budget_Planner.py
│   ├── 4_Hotel_Value_Analyzer.py
│   ├── 5_Review_Sentiment.py
│   ├── 6_Demand_and_Revenue_Scenarios.py
│   └── 7_Data_and_Methodology.py
├── src/
│   ├── data_prep.py                    Load, validate, clean, combine; data-quality report
│   ├── budget.py                       Trip cost estimate and seasonal multiplier
│   ├── hotels.py                       Filters and value score
│   ├── sentiment.py                    VADER scoring, keyword topics, TF-IDF and NMF
│   ├── forecasting.py                  Forecasts, backtest, revenue scenarios
│   ├── charts.py                       Plotly charts and theme
│   └── ui.py                           Sidebar, page header, key figures, styling
├── data/                               Bundled sample CSVs and data_dictionary.md
├── scripts/generate_data.py            Reproducible sample-data generator
├── tests/                              pytest suite
├── .streamlit/config.toml              App theme and settings
├── Dockerfile
├── requirements.txt
└── LICENSE
```

---

## Using real data, or adding a destination

The loaders in `src/data_prep.py` check column names rather than hardcoding destinations, so the app picks up whatever destinations are in the files.

- **Real datasets:** replace the CSVs in `data/` with files that follow the column definitions in [`data/data_dictionary.md`](data/data_dictionary.md). Suitable sources include Kaggle, data.gov.in, the Ministry of Tourism (India), and UN Tourism.
- **A new destination:** add its rows to all five CSVs, or add a destination profile in `scripts/generate_data.py` and regenerate the sample data:

  ```bash
  python scripts/generate_data.py
  ```

  The generator uses a fixed seed, so it rebuilds the same sample data every time.

---

## Deploy to Streamlit Community Cloud

1. Push this repository to GitHub.
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Choose **Create app**, pick this repository and the `main` branch, and set the main file path to `app.py`.
4. Choose **Deploy**. Streamlit installs `requirements.txt` and publishes the app at a public link.

After that, every push to `main` redeploys the app automatically.

---

## License

Released under the Apache License 2.0. See [LICENSE](LICENSE).
