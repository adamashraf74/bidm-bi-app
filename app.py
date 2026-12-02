from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Executive BI Dashboard", page_icon="📊", layout="wide")

@st.cache_data
def load_data():
    path = Path(__file__).parent / "data" / "sales_clean.csv"
    return pd.read_csv(path, parse_dates=["Order_Date"])

df = load_data()

st.title("📊 Executive Sales Dashboard")
st.caption("Interactive BI dashboard - use the sidebar filters")

# ---------- Sidebar Filters ----------
st.sidebar.header("🎛️ Filters")

min_d, max_d = df["Order_Date"].min().date(), df["Order_Date"].max().date()
date_range = st.sidebar.date_input(
    "Date range", (min_d, max_d), min_value=min_d, max_value=max_d
)
if len(date_range) != 2:
    st.info("Please select both a start date and an end date.")
    st.stop()

regions = st.sidebar.multiselect(
    "Region", sorted(df["Region"].unique()), default=sorted(df["Region"].unique())
)
categories = st.sidebar.multiselect(
    "Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique())
)
segments = st.sidebar.multiselect(
    "Segment", sorted(df["Segment"].unique()), default=sorted(df["Segment"].unique())
)

# ---------- Apply filters ----------
mask = (
    df["Order_Date"].dt.date.between(date_range[0], date_range[1])
    & df["Region"].isin(regions)
    & df["Category"].isin(categories)
    & df["Segment"].isin(segments)
)
df_f = df[mask]

# ---------- Empty state ----------
if df_f.empty:
    st.warning("⚠️ No data matches the selected filters. Try widening your selection.")
    st.stop()

# ---------- Previous period (same length, right before the selected range) ----------
start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
span = end - start
prev_start, prev_end = start - span - pd.Timedelta(days=1), start - pd.Timedelta(days=1)

prev_mask = (
    df["Order_Date"].between(prev_start, prev_end)
    & df["Region"].isin(regions)
    & df["Category"].isin(categories)
    & df["Segment"].isin(segments)
)
df_prev = df[prev_mask]

def summarize(data):
    sales = data["Sales"].sum()
    profit = data["Profit"].sum()
    margin = profit / sales * 100 if sales else 0
    orders = data["Order_ID"].nunique() if "Order_ID" in data.columns else len(data)
    return sales, profit, margin, orders

sales, profit, margin, orders = summarize(df_f)
p_sales, p_profit, p_margin, p_orders = summarize(df_prev)
has_prev = not df_prev.empty

def pct_delta(cur, prev):
    return f"{(cur - prev) / prev * 100:+.1f}%" if has_prev and prev else None

# ---------- KPI cards ----------
TARGET_MARGIN = 12.0  # business target, change it to fit your data

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Sales", f"${sales:,.0f}", pct_delta(sales, p_sales))
k2.metric("Total Profit", f"${profit:,.0f}", pct_delta(profit, p_profit))
k3.metric(
    "Profit Margin",
    f"{margin:.1f}%",
    f"{margin - TARGET_MARGIN:+.1f} pts vs target ({TARGET_MARGIN:.0f}%)",
)
k4.metric("Orders", f"{orders:,}", pct_delta(orders, p_orders))

if not has_prev:
    st.caption("No earlier period inside the dataset to compare with, so deltas are hidden.")
else:
    st.caption(
        f"Deltas compare {start:%Y-%m-%d} to {end:%Y-%m-%d} "
        f"against {prev_start:%Y-%m-%d} to {prev_end:%Y-%m-%d}."
    )

    # ---------- Charts ----------
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.divider()

# ===== Chart 1: Monthly Sales + Margin % (dual axis) =====
monthly = (
    df_f.groupby("YearMonth", as_index=False)
    .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    .sort_values("YearMonth")
)
monthly["Margin_Pct"] = monthly["Profit"] / monthly["Sales"] * 100

fig_trend = make_subplots(specs=[[{"secondary_y": True}]])
fig_trend.add_trace(
    go.Bar(x=monthly["YearMonth"], y=monthly["Sales"], name="Sales", marker_color="#3B82F6"),
    secondary_y=False,
)
fig_trend.add_trace(
    go.Scatter(
        x=monthly["YearMonth"], y=monthly["Margin_Pct"], name="Margin %",
        mode="lines+markers", line=dict(color="#10B981", width=3),
    ),
    secondary_y=True,
)
fig_trend.update_layout(
    title="Monthly Sales vs. Profit Margin %",
    hovermode="x unified",
    legend=dict(orientation="h", y=1.1),
)
fig_trend.update_yaxes(title_text="Sales ($)", secondary_y=False)
fig_trend.update_yaxes(title_text="Margin (%)", secondary_y=True)

# ===== Chart 2: Category ranking colored by margin =====
cat = (
    df_f.groupby("Category", as_index=False)
    .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    .sort_values("Sales")
)
cat["Margin_Pct"] = cat["Profit"] / cat["Sales"] * 100

fig_cat = px.bar(
    cat, x="Sales", y="Category", orientation="h",
    color="Margin_Pct", color_continuous_scale="Tealgrn",
    text_auto=".3s", title="Sales by Category (color = Margin %)",
    labels={"Margin_Pct": "Margin %"},
)

c1, c2 = st.columns(2)
c1.plotly_chart(fig_trend, width="stretch")
c2.plotly_chart(fig_cat, width="stretch")

# ===== Chart 3: Discount vs. Profit (relationship) =====
fig_rel = px.scatter(
    df_f, x="Discount", y="Profit", color="Category", size="Sales",
    hover_data=["Region", "Segment"], opacity=0.7,
    trendline="ols", trendline_scope="overall", trendline_color_override="red",
    title="Does Discounting Hurt Profit? (bubble size = Sales)",
)
st.plotly_chart(fig_rel, width="stretch")

# ---------- Automated Insights ----------
st.divider()
st.subheader("💡 Automated Insights")

# 1) Margin vs. target
if margin < TARGET_MARGIN:
    st.warning(
        f"⚠️ Action needed: overall margin is {margin:.1f}%, "
        f"below the {TARGET_MARGIN:.0f}% target."
    )
else:
    st.success(
        f"✅ Overall margin is {margin:.1f}%, above the {TARGET_MARGIN:.0f}% target."
    )

# 2) Top region by sales
region_sales = df_f.groupby("Region")["Sales"].sum()
top_region = region_sales.idxmax()
top_share = region_sales.max() / region_sales.sum() * 100
st.info(
    f"🏆 Top region: **{top_region}** with ${region_sales.max():,.0f} "
    f"({top_share:.1f}% of filtered sales)."
)

# 3) Best and worst category by margin (uses the `cat` table built for Chart 2)
best_cat = cat.loc[cat["Margin_Pct"].idxmax()]
worst_cat = cat.loc[cat["Margin_Pct"].idxmin()]
st.info(
    f"📈 Best margin: **{best_cat['Category']}** ({best_cat['Margin_Pct']:.1f}%) | "
    f"📉 Lowest margin: **{worst_cat['Category']}** ({worst_cat['Margin_Pct']:.1f}%)."
)

# 4) Loss-making sub-categories (only if the column exists)
if "Sub_Category" in df_f.columns:
    sub = df_f.groupby("Sub_Category")["Profit"].sum()
    losers = sub[sub < 0].sort_values()
    if not losers.empty:
        names = ", ".join(losers.index[:3])
        st.error(
            f"🚨 {len(losers)} sub-categories are losing money in this selection. "
            f"Worst: {names}."
        )

# 5) Heavy discounts
heavy = df_f[df_f["Discount"] > 0.3]
if not heavy.empty:
    heavy_profit = heavy["Profit"].sum()
    share = len(heavy) / len(df_f) * 100
    if heavy_profit < 0:
        st.warning(
            f"⚠️ {share:.1f}% of rows have discounts above 30% and together they lost "
            f"${abs(heavy_profit):,.0f}. Review the discount policy."
        )

# ---------- Download filtered data ----------
st.divider()
csv_bytes = df_f.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download filtered data (CSV)",
    data=csv_bytes,
    file_name="filtered_sales.csv",
    mime="text/csv",
)