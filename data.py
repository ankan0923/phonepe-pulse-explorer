"""Loading, cleaning and calculations. No Streamlit code here."""
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).parent / "data"
FILES = ["aggregated_transaction", "aggregated_user", "map_transaction",
         "map_user", "top_transaction", "top_user"]


def pretty_state(slug):
    return slug.replace("&", "and").replace("-", " ").title().replace(" And ", " and ")


def load():
    out = {}
    for name in FILES:
        df = pd.read_csv(DATA_DIR / f"{name}.csv")
        df = df.drop(columns=["Unnamed: 0"], errors="ignore")
        df = df.rename(columns={"states": "state", "trans_counts": "count",
                                "registered_user_counts": "users"})
        df["state"] = df["state"].map(pretty_state)
        if "district" in df:
            df["district"] = (df["district"].str.replace(r"\s+district$", "", regex=True)
                              .str.title())
        df["period"] = df["year"].astype(str) + " Q" + df["quarter"].astype(str)
        out[name] = df
    return out


def state_summary(d, year, quarter, trans_type="All"):
    """One row per state for a quarter. Registered users are a running total."""
    t = d["aggregated_transaction"]
    t = t[(t.year == year) & (t.quarter == quarter)]
    if trans_type != "All":
        t = t[t.trans_type == trans_type]
    t = t.groupby("state")[["count", "amount"]].sum()
    u = d["map_user"]
    u = u[(u.year == year) & (u.quarter == quarter)].groupby("state")["users"].sum()
    s = t.join(u, how="outer").fillna(0).reset_index()
    s["avg_value"] = s["amount"] / s["count"].where(s["count"] > 0)
    s["per_user"] = s["count"] / s["users"].where(s["users"] > 0)
    return s


def districts(d, year, quarter):
    """One row per state and district for a quarter."""
    keys = ["state", "district"]
    pick = lambda f: f[(f.year == year) & (f.quarter == quarter)]
    t = pick(d["map_transaction"]).groupby(keys)[["count", "amount"]].sum()
    u = pick(d["map_user"]).groupby(keys)["users"].sum()
    s = t.join(u, how="outer").fillna(0).reset_index()
    s["avg_value"] = s["amount"] / s["count"].where(s["count"] > 0)
    s["per_user"] = s["count"] / s["users"].where(s["users"] > 0)
    return s


def trend(d, state="All India", trans_type="All"):
    """Quarterly series for the country or one state."""
    t, u = d["aggregated_transaction"], d["map_user"]
    if state != "All India":
        t, u = t[t.state == state], u[u.state == state]
    if trans_type != "All":
        t = t[t.trans_type == trans_type]
    keys = ["year", "quarter", "period"]
    s = t.groupby(keys)[["count", "amount"]].sum().join(
        u.groupby(keys)["users"].sum()).reset_index().sort_values(["year", "quarter"])
    s["avg_value"] = s["amount"] / s["count"]
    s["per_user"] = s["count"] / s["users"]
    return s


def annual(series):
    """Yearly totals. Users take the year-end value because they are cumulative."""
    a = series.sort_values(["year", "quarter"]).groupby("year").agg(
        count=("count", "sum"), amount=("amount", "sum"),
        users=("users", "last"), quarters=("quarter", "nunique")).reset_index()
    a["avg_value"] = a["amount"] / a["count"]
    a["per_user"] = a["count"] / a["users"]
    return a


def growth(new, old):
    return None if old is None or not old > 0 else new / old - 1


def cagr(first, last, years):
    return None if not first > 0 or years <= 0 else (last / first) ** (1 / years) - 1


def money(v):
    if v != v:
        return "-"
    if abs(v) >= 1e7:
        return f"₹{v / 1e7:,.0f} Cr"
    return f"₹{v:,.0f}"


def number(v):
    if v != v:
        return "-"
    for size, suffix in ((1e7, " Cr"), (1e5, " L")):
        if abs(v) >= size:
            return f"{v / size:,.2f}{suffix}"
    return f"{v:,.0f}"


def pct(v):
    return "-" if v is None or v != v else f"{v:+.1%}"
