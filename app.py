"""PhonePe Pulse - data visualisation and exploration (Streamlit)."""
import json
from pathlib import Path
from urllib.request import urlopen

import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components

import data as dm
import style
from mapview import build_html, shapes_from_geojson

st.set_page_config(page_title="PhonePe Pulse Explorer", page_icon="📊", layout="wide")

METRICS = {"Transactions": "count", "Payment value (₹)": "amount",
           "Avg. transaction value (₹)": "avg_value", "Registered users": "users",
           "Transactions per user": "per_user"}
FORMAT = {"count": dm.number, "amount": dm.money, "avg_value": dm.money,
          "users": dm.number, "per_user": lambda v: "-" if v != v else f"{v:,.1f}"}
SCALES = {"PhonePe Purple": style.RAMP, "Sunset": "Sunsetdark", "Viridis": "Viridis", "Turbo": "Turbo"}


@st.cache_data
def get_data():
    return dm.load()


MAP_URL = ("https://github.com/AbhinavSwami28/india-official-geojson/raw/main/"
           "india-states-simplified.geojson")
MAP_FILE = Path(__file__).parent / "india_states.geojson"


@st.cache_data
def default_map():
    """India state shapes: the saved file, or a one-time download. None if neither works."""
    try:
        if MAP_FILE.exists():
            return json.loads(MAP_FILE.read_text(encoding="utf-8"))
        with urlopen(MAP_URL, timeout=20) as response:
            text = response.read(20_000_000).decode("utf-8")
        geo = json.loads(text)
        if not shapes_from_geojson(geo):
            return None
    except (OSError, ValueError, TypeError, AttributeError):
        return None
    try:
        MAP_FILE.write_text(text, encoding="utf-8")
    except OSError:
        pass  # the map still works; it is downloaded again next time
    return geo


def draw(fig, height=430):
    st.plotly_chart(style.polish(fig, height), use_container_width=True, theme=None)


def ranking(df, name, metric_label, n, title, chart, scale):
    col = METRICS[metric_label]
    top = df.nlargest(n, col)
    labels = {col: metric_label, name: name.title()}
    if chart == "Treemap" and col in ("count", "amount", "users"):
        fig = px.treemap(top, path=[name], values=col, color=col,
                         color_continuous_scale=scale, title=title, labels=labels)
    else:
        fig = px.bar(top.iloc[::-1], x=col, y=name, orientation="h", color=col,
                     color_continuous_scale=scale, title=title, labels=labels)
        fig.update_traces(text=[FORMAT[col](v) for v in top[col].iloc[::-1]],
                          textposition="auto")
        fig.update_xaxes(title_text="")
        fig.update_yaxes(title_text="")
    draw(fig, max(380, 28 * n + 90))


def kpis(items):
    for column, (label, value, delta) in zip(st.columns(len(items)), items):
        column.metric(label, value, delta)


d = get_data()
tx = d["aggregated_transaction"]
states = sorted(tx.state.unique())
types = ["All"] + sorted(tx.trans_type.unique())
years = sorted(tx.year.unique().tolist())

st.markdown("""
<style>
section[data-testid="stSidebar"] div[data-testid="stElementContainer"]:has(.stButton){
    width:100% !important; margin-bottom:-0.65rem;
}
section[data-testid="stSidebar"] .stButton,
section[data-testid="stSidebar"] .stButton button{ width:100% !important; }

section[data-testid="stSidebar"] .stButton button{
    justify-content:flex-start !important; text-align:left;
    background:transparent !important; border:0 !important; border-radius:8px;
    color:#E9E3FF !important; box-shadow:none !important;
}
section[data-testid="stSidebar"] .stButton button div{ justify-content:flex-start !important; }
section[data-testid="stSidebar"] .stButton button:hover{
    background:rgba(255,255,255,0.08) !important;
}
section[data-testid="stSidebar"] .stButton button[kind="primary"],
section[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-primary"]{
    background:rgba(255,255,255,0.16) !important; color:#fff !important; font-weight:700;
}
.nav-line{ border:0; border-top:1px solid rgba(167,139,250,0.35); margin:0.9rem 0 0.2rem; }
</style>
""", unsafe_allow_html=True)
st.markdown(style.CSS, unsafe_allow_html=True)
st.markdown('<div class="banner"><div><b>PhonePe Pulse Explorer</b><br>'
            '<span>Student data visualisation project</span></div></div>',
            unsafe_allow_html=True)

# ---------- sidebar filters ----------
logo = next((p for p in (Path(__file__).parent / "assets").glob("logo.*")
             if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".svg")), None)
if logo:
    st.sidebar.image(str(logo), width=180)
st.sidebar.title("PhonePe Pulse Explorer")
PAGES = ["Live Map", "Analysis", "Trends & KPIs", "Users & Devices", "Insights", "Data"]
st.session_state.setdefault("page", PAGES[0])
for name in PAGES:
    st.sidebar.button(name, key=f"nav_{name}", on_click=st.session_state.update,
                      kwargs={"page": name},
                      type="primary" if st.session_state["page"] == name else "secondary")
page = st.session_state["page"]
st.sidebar.markdown('<hr class="nav-line">', unsafe_allow_html=True)
year = st.sidebar.selectbox("Year", years, index=len(years) - 1)
quarters = sorted(tx[tx.year == year].quarter.unique().tolist())
quarter = st.sidebar.selectbox("Quarter", quarters, index=len(quarters) - 1,
                               format_func=lambda q: f"Q{q}")
trans_type = st.sidebar.selectbox("Transaction type", types)
scale = SCALES[st.sidebar.selectbox("Chart colours", list(SCALES))]
st.sidebar.caption("Registered users are a running total up to the selected quarter. "
                   "Transaction type applies to state and country figures only; "
                   "district figures cover all types.")

period = f"Q{quarter} {year}"
summary = dm.state_summary(d, year, quarter, trans_type)
dist = dm.districts(d, year, quarter)


def headline():
    """KPIs for the selected quarter with year-on-year change."""
    series = dm.trend(d, trans_type=trans_type).set_index(["year", "quarter"])
    now = series.loc[(year, quarter)]
    before = series.loc[(year - 1, quarter)] if (year - 1, quarter) in series.index else None
    cards = []
    for label, col in METRICS.items():
        change = dm.growth(now[col], None if before is None else before[col])
        cards.append((label, FORMAT[col](now[col]),
                      None if change is None else f"{dm.pct(change)} YoY"))
    kpis(cards)


# ---------- pages ----------
if page == "Live Map":
    st.title(f"Live Map · {period}")
    headline()
    metric_label = st.selectbox("Colour the map by", list(METRICS))
    col = METRICS[metric_label]

    geo = None
    with st.expander("Map boundaries (optional)"):
        upload = st.file_uploader("India state boundary file (GeoJSON)", type=["geojson", "json"])
    try:
        if upload is not None:
            geo = json.loads(upload.getvalue().decode("utf-8"))
        else:
            geo = default_map()
        if geo is not None and not shapes_from_geojson(geo):
            st.warning("No state names in this file matched the data. Showing bubbles instead.")
            geo = None
    except (ValueError, TypeError, AttributeError):
        st.warning("This file could not be read as GeoJSON. Showing bubbles instead.")
        geo = None

    rows = []
    for r in summary.to_dict("records"):
        top = dist[dist.state == r["state"]].nlargest(5, "count")
        value = r[col]
        rows.append({
            "state": r["state"], "value": float(value) if value == value else 0.0,
            "fields": [[label, FORMAT[c](r[c])] for label, c in METRICS.items()],
            "top": [[x.district, dm.number(x.count_)] for x in
                    top.rename(columns={"count": "count_"}).itertuples()],
        })
    components.html(build_html(rows, metric_label, geo), height=780, scrolling=True)
    if geo is None:
        st.warning("The India map could not be loaded, so bubbles are shown. Check your "
                   "internet connection and restart the app, or upload a boundary file above.")
    else:
        missing = sorted(set(summary.state) - set(shapes_from_geojson(geo)))
        if missing:
            st.caption("Shown as bubbles (not found in the boundary file): " + ", ".join(missing))

    st.subheader("District details")
    c1, c2 = st.columns(2)
    state = c1.selectbox("State", states)
    inside = dist[dist.state == state]
    district = c2.selectbox("District", sorted(inside.district.unique()))
    one = inside[inside.district == district].iloc[0]
    kpis([(label, FORMAT[c](one[c]), None) for label, c in METRICS.items()])

elif page == "Analysis":
    st.title(f"Analysis · {period}")
    c1, c2, c3 = st.columns(3)
    metric_label = c1.selectbox("Rank by", list(METRICS))
    n = c2.selectbox("How many to show", [5, 10, 15, 20])
    chart = c3.selectbox("Chart type", ["Bar", "Treemap"])
    col = METRICS[metric_label]

    st.subheader("State-wise figures")
    ordered = summary.sort_values(col, ascending=False)
    fig = px.bar(ordered, x="state", y=col, color=col, color_continuous_scale=scale,
                 labels={col: metric_label, "state": "State"},
                 title=f"{metric_label} by state")
    fig.add_hline(y=ordered[col].mean(), line_dash="dot", line_color=style.TEAL,
                  annotation_text="State average", annotation_position="top right")
    fig.update_xaxes(tickangle=-45, title_text="")
    draw(fig, 520)

    left, right = st.columns(2)
    with left:
        ranking(summary, "state", metric_label, n, f"Top {n} states", chart, scale)
    with right:
        # district names repeat across states, so the label carries both
        named = dist.assign(city=dist.district + " (" + dist.state + ")")
        ranking(named, "city", metric_label, n, f"Top {n} cities / districts", chart, scale)
    st.caption("The dataset has no city field, so districts stand in for cities.")

    st.subheader("City / district use within a state")
    state = st.selectbox("State", states, index=states.index("Maharashtra"))
    ranking(dist[dist.state == state], "district", metric_label, n,
            f"{state}: {metric_label}", chart, scale)

    st.subheader("Transaction types")
    mix = tx[(tx.year == year) & (tx.quarter == quarter)].groupby("trans_type")[
        ["count", "amount"]].sum().reset_index()
    left, right = st.columns(2)
    for column, c, title in ((left, "count", "Share of transactions"),
                             (right, "amount", "Share of payment value")):
        with column:
            fig = px.pie(mix, names="trans_type", values=c, hole=0.65, title=title,
                         color_discrete_sequence=style.SEQUENCE)
            total = dm.number(mix[c].sum()) if c == "count" else dm.money(mix[c].sum())
            fig.add_annotation(text=f"<b>{total}</b>", x=0.5, y=0.5, showarrow=False,
                               font=dict(size=15))
            draw(fig, 420)

elif page == "Trends & KPIs":
    st.title("Trends & KPIs")
    c1, c2, c3 = st.columns(3)
    area = c1.selectbox("Region", ["All India"] + states)
    compare = c2.selectbox("Compare with", ["None"] + states)
    metric_label = c3.selectbox("Trend metric", list(METRICS))
    view = st.selectbox("View", ["Quarterly", "Yearly"])
    col = METRICS[metric_label]

    series = dm.trend(d, area, trans_type)
    yearly = dm.annual(series)
    full = yearly[yearly.quarters == 4]
    if len(full) >= 2:
        first, last, prev = full.iloc[0], full.iloc[-1], full.iloc[-2]
        span = int(last.year - first.year)
        st.subheader(f"Growth for {area}")
        kpis([(f"{label} {int(last.year)}", FORMAT[c](last[c]),
               f"{dm.pct(dm.growth(last[c], prev[c]))} YoY") for label, c in METRICS.items()])
        kpis([(f"{label} CAGR {int(first.year)}-{int(last.year)}",
               dm.pct(dm.cagr(first[c], last[c], span)), None) for label, c in METRICS.items()])

    frames = [series.assign(region=area)]
    if compare != "None" and compare != area:
        frames.append(dm.trend(d, compare, trans_type).assign(region=compare))
    if view == "Yearly":
        frames = [dm.annual(f).assign(region=f.region.iloc[0]) for f in frames]
    both = pd.concat(frames)
    x = "period" if view == "Quarterly" else "year"
    fig = px.line(both, x=x, y=col, color="region", markers=True,
                  title=f"{metric_label} over time", labels={col: metric_label, x: view[:-2]},
                  color_discrete_sequence=style.SEQUENCE)
    fig.update_traces(line=dict(width=3, shape="spline", smoothing=0.6), marker=dict(size=8))
    if len(frames) == 1:
        fig.update_traces(fill="tozeroy", fillcolor="rgba(139,92,246,.18)")
    if view == "Yearly":
        fig.update_xaxes(dtick=1)
    draw(fig)

    table = series[["period", "year", "quarter", col]].copy()
    last_year = series.set_index(["year", "quarter"])[col]
    table["YoY growth %"] = [
        100 * (v / last_year[(y - 1, q)] - 1) if (y - 1, q) in last_year.index else None
        for y, q, v in zip(table.year, table.quarter, table[col])]
    grown = table.dropna()
    if not grown.empty:
        fig = px.bar(grown, x="period", y="YoY growth %",
                     title=f"Year-on-year growth: {metric_label}")
        fig.update_traces(marker_color=[style.TEAL if v >= 0 else style.PINK
                                        for v in grown["YoY growth %"]],
                          texttemplate="%{y:.0f}%", textposition="outside", cliponaxis=False)
        draw(fig, 360)

    by_type = tx if area == "All India" else tx[tx.state == area]
    by_type = by_type.groupby(["year", "quarter", "period", "trans_type"])[
        ["count", "amount"]].sum().reset_index()
    c = "amount" if col == "amount" else "count"
    fig = px.area(by_type, x="period", y=c, color="trans_type",
                  color_discrete_sequence=style.SEQUENCE,
                  title="Payment value by type" if c == "amount" else "Transactions by type")
    fig.update_traces(line=dict(width=1.5, shape="spline", smoothing=0.6))
    draw(fig, 460)

elif page == "Users & Devices":
    st.title(f"Users & Devices · {period}")
    area = st.selectbox("Region", ["All India"] + states)
    users = dist if area == "All India" else dist[dist.state == area]
    kpis([("Registered users", dm.number(users.users.sum()), None),
          ("Districts", f"{len(users):,}", None)])

    top = d["top_user"]
    top = top[(top.year == year) & (top.quarter == quarter)]
    if area != "All India":
        top = top[top.state == area]
    top = top.assign(city=top.district + " (" + top.state + ")")
    ranking(top, "city", "Registered users", 10, "Top 10 cities / districts by users",
            "Bar", scale)

    devices = d["aggregated_user"]
    if area != "All India":
        devices = devices[devices.state == area]
    chosen = devices[(devices.year == year) & (devices.quarter == quarter)]
    st.subheader("Phone brands")
    if chosen.empty:
        latest = devices.sort_values(["year", "quarter"]).period.iloc[-1]
        st.info(f"The dataset has no phone brand figures for {period}. "
                f"The latest available is {latest}.")
    else:
        brands = chosen.groupby("brand").user_counts.sum().sort_values().reset_index()
        fig = px.bar(brands, x="user_counts", y="brand", orientation="h", color="user_counts",
                     color_continuous_scale=scale, labels={"user_counts": "Users", "brand": "Brand"},
                     title=f"Users by phone brand, {period}")
        fig.update_traces(text=[dm.number(v) for v in brands.user_counts], textposition="auto")
        draw(fig, 600)

    brand = st.selectbox("Brand trend", sorted(devices.brand.unique()))
    totals = devices.groupby(["year", "quarter", "period"]).user_counts.sum()
    mine = devices[devices.brand == brand].groupby(["year", "quarter", "period"]).user_counts.sum()
    share = (100 * mine / totals).fillna(0).rename("share").reset_index()
    fig = px.line(share, x="period", y="share", markers=True,
                  title=f"{brand}: share of users (%)", labels={"share": "Share %"},
                  color_discrete_sequence=style.SEQUENCE)
    fig.update_traces(line=dict(width=3, shape="spline", smoothing=0.6), marker=dict(size=8),
                      fill="tozeroy", fillcolor="rgba(139,92,246,.18)")
    draw(fig, 360)

elif page == "Insights":
    st.title(f"Insights · {period}")
    base = dm.state_summary(d, year, quarter, trans_type)
    total_n, total_v = base["count"].sum(), base["amount"].sum()
    top5 = base.nlargest(5, "amount")
    best = base.loc[base["count"].idxmax()]
    low = base.loc[base["count"].idxmin()]
    ticket = base.loc[base["avg_value"].idxmax()]
    busy = dist.loc[dist["count"].idxmax()]
    mix = tx[(tx.year == year) & (tx.quarter == quarter)].groupby("trans_type")[
        ["count", "amount"]].sum()
    lines = [
        f"**{best.state}** has the most transactions ({dm.number(best['count'])}, "
        f"{best['count'] / total_n:.1%} of India).",
        f"**{low.state}** has the fewest ({dm.number(low['count'])}).",
        f"The top 5 states by value ({', '.join(top5.state)}) make up "
        f"**{top5.amount.sum() / total_v:.1%}** of payment value.",
        f"**{ticket.state}** has the highest average transaction value "
        f"({dm.money(ticket.avg_value)}).",
        f"The busiest district is **{busy.district}, {busy.state}** "
        f"({dm.number(busy['count'])} transactions, all types).",
        f"**{mix['count'].idxmax()}** leads by number of transactions "
        f"({mix['count'].max() / mix['count'].sum():.1%}), while "
        f"**{mix.amount.idxmax()}** leads by value ({mix.amount.max() / mix.amount.sum():.1%}).",
    ]
    if year - 1 in years:
        old = dm.state_summary(d, year - 1, quarter, trans_type).set_index("state")["count"]
        change = (base.set_index("state")["count"] / old - 1).dropna()
        lines.append(f"Fastest year-on-year transaction growth: **{change.idxmax()}** "
                     f"({dm.pct(change.max())}). Slowest: **{change.idxmin()}** "
                     f"({dm.pct(change.min())}).")
    for line in lines:
        st.markdown(f"- {line}")
    st.caption("Payment value is the money moved by users. It is not PhonePe's revenue, "
               "which this dataset does not contain.")

else:
    st.title("Data")
    name = st.selectbox("Dataset", dm.FILES)
    state = st.selectbox("State", ["All India"] + states)
    frame = d[name]
    frame = frame[(frame.year == year) & (frame.quarter == quarter)]
    if state != "All India":
        frame = frame[frame.state == state]
    st.caption(f"{len(frame):,} rows for {period}")
    st.dataframe(frame, use_container_width=True, hide_index=True)
    st.download_button("Download as CSV", frame.to_csv(index=False).encode("utf-8"),
                       file_name=f"{name}_{year}_Q{quarter}.csv", mime="text/csv")
