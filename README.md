# PhonePe Pulse Explorer

## Run
1. Install Python 3.10 or newer.
2. In this folder: `pip install -r requirements.txt`
3. `streamlit run app.py`
4. Open http://localhost:8501

## Pages
Live Map, Analysis, Trends & KPIs, Users & Devices, Insights, Data.

## Map boundaries (optional)
The map shows one bubble per state. To show state shapes, save an India state GeoJSON as
`india_states.geojson` next to `app.py`, or upload it on the Live Map page. Use a file that
shows official boundaries.

## Data notes
- Covers 2018 Q1 to 2022 Q4. Phone brand data ends at 2022 Q1.
- No city, pincode, merchant or revenue fields. Districts stand in for cities.
- Registered users are cumulative, so they are not added across quarters.
- CAGR uses full-year totals (year-end value for users).
