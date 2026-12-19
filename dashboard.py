"""streamlit run dashboard.py : reads only the small CSV files in reports/."""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

REPORTS = Path(__file__).parent / "reports"
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"


@st.cache_data
def read(name: str, modified: float) -> pd.DataFrame:
    return pd.read_csv(REPORTS / f"{name}.csv")


def load(name: str) -> pd.DataFrame:
    return read(name, (REPORTS / f"{name}.csv").stat().st_mtime)


def style(chart: alt.Chart, height: int) -> alt.Chart:
    return (
        chart.properties(height=height)
        .configure_view(strokeWidth=0)
        .configure_axis(labelColor=MUTED, titleColor=MUTED, gridColor=GRID, domainColor=GRID, tickColor=GRID, labelLimit=260)
        .configure_legend(labelColor=INK, title=None, orient="top")
    )


def show(chart: alt.Chart, height: int, table: pd.DataFrame) -> None:
    st.altair_chart(style(chart, height), width="stretch", theme=None)
    with st.expander("Show the numbers"):
        st.dataframe(table, hide_index=True, width="stretch")


def bars(data: pd.DataFrame, name: str, tooltip: list) -> alt.Chart:
    base = alt.Chart(data).encode(
        y=alt.Y(f"{name}:N", sort="-x", title=None),
        x=alt.X("net_revenue:Q", title="Net revenue (£)", axis=alt.Axis(format="~s", tickCount=4)),
        tooltip=tooltip,
    )
    text = base.mark_text(align="left", dx=5, color=INK).encode(text=alt.Text("net_revenue:Q", format=".3~s"))
    return base.mark_bar(color=BLUE, height=16, cornerRadiusEnd=4) + text


st.set_page_config(page_title="Retail Insights", layout="wide")
st.title("Retail Insights")
st.caption("A UK online gift shop, December 2009 to November 2011. Data: UCI Online Retail II. "
           "Net revenue = sales minus returns, products only.")

market = st.segmented_control("Market", ["All", "UK", "International"], default="All") or "All"

monthly = load("monthly")
monthly["month"] = pd.to_datetime(monthly["month"])
monthly = monthly[(monthly["market"] == market) & monthly["is_complete"]].sort_values("month")
last, before = monthly.tail(12), monthly.iloc[-24:-12]


def change(column: str) -> str:
    return f"{100 * (last[column].sum() / before[column].sum() - 1):+.1f}% vs year before"


order_value = last["gross_revenue"].sum() / last["orders"].sum()
order_value_before = before["gross_revenue"].sum() / before["orders"].sum()
st.subheader("Last 12 complete months")
tiles = st.columns(4)
tiles[0].metric("Net revenue", f"£{last['net_revenue'].sum() / 1e6:.2f}M", change("net_revenue"))
tiles[1].metric("Orders", f"{last['orders'].sum():,}", change("orders"))
tiles[2].metric("Average order value", f"£{order_value:,.0f}",
                f"{100 * (order_value / order_value_before - 1):+.1f}% vs year before")
tiles[3].metric("Returns, share of sales", f"{100 * last['returns'].sum() / last['gross_revenue'].sum():.1f}%",
                f"{100 * before['returns'].sum() / before['gross_revenue'].sum():.1f}% year before", delta_color="off",
                delta_arrow="off")

st.subheader("Net revenue by month")
hover = alt.selection_point(on="pointerover", nearest=True, fields=["month"], empty=False)
base = alt.Chart(monthly).encode(
    x=alt.X("month:T", title=None, axis=alt.Axis(format="%b %Y", grid=False, labelAngle=0, tickCount=8)),
    y=alt.Y("net_revenue:Q", title="Net revenue (£)", axis=alt.Axis(format="~s", tickCount=5)),
)
points = base.mark_circle(color=BLUE, size=80).encode(
    opacity=alt.condition(hover, alt.value(1), alt.value(0)),
    tooltip=[alt.Tooltip("month:T", format="%B %Y"), alt.Tooltip("net_revenue:Q", format=",.0f", title="Net revenue (£)"),
             alt.Tooltip("orders:Q", format=",", title="Orders"), alt.Tooltip("yoy_pct:Q", title="vs year before (%)")],
).add_params(hover)
rule = base.mark_rule(color=GRID).transform_filter(hover)
show(rule + base.mark_line(color=BLUE, strokeWidth=2) + points, 280, monthly)

left, right = st.columns(2)
with left:
    st.subheader("Top 10 products")
    products = load("products")
    products = products[products["market"] == market].sort_values("net_rank").head(10)
    show(bars(products, "product", [alt.Tooltip("product:N", title="Product"),
                                    alt.Tooltip("net_revenue:Q", format=",.0f", title="Net revenue (£)"),
                                    alt.Tooltip("net_units:Q", format=",", title="Units")]), 320, products)
with right:
    st.subheader("Top 10 countries outside the UK")
    countries = load("countries")
    uk = countries.loc[countries["country"] == "United Kingdom", "pct_of_revenue"].item()
    abroad = countries[countries["country"] != "United Kingdom"].head(10)
    show(bars(abroad, "country", [alt.Tooltip("country:N", title="Country"),
                                  alt.Tooltip("net_revenue:Q", format=",.0f", title="Net revenue (£)"),
                                  alt.Tooltip("orders:Q", format=",", title="Orders")]), 320, countries)
    st.caption(f"The UK makes {uk:.0f}% of net revenue, so it is left out. Not changed by the market filter.")

st.divider()
st.header("Customers")
st.caption("All markets. Only orders with a customer number.")
left, right = st.columns(2)
with left:
    st.subheader("Who brings the money?")
    segments = load("segments")
    long = segments.melt("segment", ["pct_of_customers", "pct_of_revenue"], "measure", "percent")
    long["measure"] = long["measure"].map({"pct_of_customers": "% of customers", "pct_of_revenue": "% of net revenue"})
    order = ["Loyal", "Regular", "New", "At risk", "One-time", "Lost"]
    kinds = ["% of customers", "% of net revenue"]
    base = alt.Chart(long).encode(
        y=alt.Y("segment:N", sort=order, title=None, scale=alt.Scale(paddingInner=0.35)),
        yOffset=alt.YOffset("measure:N", sort=kinds, scale=alt.Scale(paddingInner=0.12)),
        x=alt.X("percent:Q", title="Percent", axis=alt.Axis(tickCount=4)),
        tooltip=[alt.Tooltip("segment:N", title="Segment"), alt.Tooltip("measure:N", title="Measure"),
                 alt.Tooltip("percent:Q", title="Percent")],
    )
    bar = base.mark_bar(cornerRadiusEnd=4).encode(
        color=alt.Color("measure:N", sort=kinds, scale=alt.Scale(domain=kinds, range=[BLUE, ORANGE])))
    show(bar + base.mark_text(align="left", dx=5, color=INK).encode(text=alt.Text("percent:Q", format=".1f")), 340, segments)
with right:
    st.subheader("Do customers come back?")
    cohorts = load("cohorts")
    cohorts["cohort"] = pd.to_datetime(cohorts["cohort"]).dt.strftime("%Y-%m")
    later = cohorts[cohorts["months_later"].between(1, 12)]
    heat = alt.Chart(later).mark_rect(stroke="white", strokeWidth=2).encode(
        x=alt.X("months_later:O", title="Months after the first order", axis=alt.Axis(labelAngle=0, domain=False, ticks=False)),
        y=alt.Y("cohort:O", title="Month of first order", axis=alt.Axis(domain=False, ticks=False)),
        color=alt.Color("retention_pct:Q", title="% who ordered", legend=alt.Legend(title="% who ordered", gradientLength=160),
                        scale=alt.Scale(range=["#cce3fd", "#6aabf1", "#2370cd", "#0e3d7e"], domainMin=0)),
        tooltip=[alt.Tooltip("cohort:N", title="First order"), alt.Tooltip("months_later:Q", title="Months later"),
                 alt.Tooltip("retention_pct:Q", title="% who ordered"), alt.Tooltip("cohort_size:Q", title="Group size")],
    )
    show(heat, 440, later)
    st.caption("The first group (2009-12) looks very loyal because the data starts there: it mixes old and new customers.")

st.subheader("Test: do the segments predict who buys next?")
st.caption("Segments were made 90 days before the end of the data, then compared with what customers really did.")
st.dataframe(load("backtest").rename(columns={"segment": "Segment", "customers": "Customers",
             "bought_next_90_days": "Bought in the next 90 days", "pct_bought": "% who bought"}), hide_index=True, width="stretch")
