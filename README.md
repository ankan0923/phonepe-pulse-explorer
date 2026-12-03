# PhonePe Pulse Explorer

Interactive dashboards built on anonymised, aggregated PhonePe Pulse data for 36 states and union territories, from 2018 Q1 to 2022 Q4. The project has a **Streamlit web app** and a **Power BI dashboard**.

> Unofficial student project. Not affiliated with or endorsed by PhonePe.

## Features

- **Live Map:** India map coloured by a chosen metric. Point at a state to see its figures and top 5 districts.
- **Analysis:** state-wise chart, top states and districts, district use within a state, transaction type shares.
- **Trends & KPIs:** quarterly or yearly trends, state comparison, YoY growth and CAGR.
- **Users & Devices:** registered users, top districts by users and phone brand charts.
- **Insights:** findings that update with the selected year, quarter and transaction type.
- **Data:** any of the six files, filtered, with CSV download.
- **16 dropdown filters:** year, quarter, transaction type, chart colours, map metric, state, district, rank by, how many, chart type, region, compare with, trend metric, view, brand trend and dataset.

## Project flow

```mermaid
flowchart TD
    A[PhonePe Pulse data<br/>6 CSV files] --> B[Clean and prepare<br/>pandas]
    B --> C{Data checks}
    C -->|Passed| D[Calculate KPIs<br/>YoY, CAGR, averages]
    C -->|Issues found| E[Note in report<br/>e.g. Chhindwara jump]
    E --> D
    D --> F[Power BI dashboard<br/>3 report pages]
    D --> G[Streamlit app<br/>6 pages, 16 dropdowns]
    H[India state<br/>GeoJSON] --> G
    F --> I[Insights and<br/>project report]
    G --> I
```

## App structure

```mermaid
flowchart LR
    U[User] --> S[Sidebar<br/>page and filters]
    S --> PG[app.py<br/>Live Map, Analysis, Trends & KPIs,<br/>Users & Devices, Insights, Data]
    PG --> DM[data.py<br/>load and calculate]
    PG --> MV[mapview.py<br/>hover map]
    PG --> ST[style.py<br/>theme and charts]
    DM --> CSV[(data/*.csv)]
```

## Data

| File | Rows | Holds |
| --- | --- | --- |
| aggregated_transaction | 3,594 | State, quarter, transaction type, count, amount |
| aggregated_user | 6,732 | State, quarter, phone brand, users, share (to 2022 Q1) |
| map_transaction | 14,636 | State, district, quarter, count, amount |
| map_user | 14,640 | State, district, quarter, registered users |
| top_transaction | 5,920 | Top districts per state and quarter, count, amount |
| top_user | 5,920 | Top districts per state and quarter, registered users |

Notes:

- Registered users are a running total, so yearly figures use the year-end value.
- There is no city, pincode, merchant or revenue field. Districts stand in for cities. Payment value is money moved by users, not PhonePe's revenue.
- Chhindwara (Madhya Pradesh) shows a very large jump in 2022 Q3. It is in the source files and was left unchanged.

## KPIs

| KPI | Definition |
| --- | --- |
| YoY growth | Value divided by the same period a year earlier, minus 1 |
| CAGR | (End value / start value) ^ (1 / years) - 1, 2018 to 2022 |
| Average transaction value | Payment value / transactions |
| Transactions per user | Transactions / registered users |

## Run locally

1. Install Python 3.10 or newer.
2. Install the packages:
   ```
   pip install -r requirements.txt
   ```
3. Start the app:
   ```
   streamlit run app.py
   ```
4. Open http://localhost:8501

The map downloads India's state shapes on first run (internet needed) and saves them as `india_states.geojson`. You can also upload your own GeoJSON on the Live Map page.

## Folder structure

```
phonepe_app/
├── app.py            # Streamlit pages and filters
├── data.py           # Loading, cleaning and KPI calculations
├── mapview.py        # Hover map (SVG and JavaScript)
├── style.py          # Theme and chart styling
├── requirements.txt
├── .streamlit/config.toml
└── data/             # The six CSV files
```

## Tech stack

Python, pandas, Streamlit, Plotly, Power BI.

## Credits

- Data: [PhonePe Pulse](https://github.com/PhonePe/pulse)
- Map shapes: [AbhinavSwami28/india-official-geojson](https://github.com/AbhinavSwami28/india-official-geojson) (MIT licence). Check the boundaries before publishing.

## Logo

This repository does not include the PhonePe logo. If you add one, use an official file and follow the brand owner's terms.
