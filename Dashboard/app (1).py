"""Olist Analytics • Streamlit 1.51 / Plotly 6.3 • run with streamlit run Dashboard/app.py"""

from pathlib import Path
import base64, json, zlib
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Olist | Delivery analytics", page_icon="📦", layout="wide"
)
ink, teal, blue, gold, red = "#113F40", "#087F75", "#3665A6", "#D88E20", "#C74939"
statuses = ["Early", "On-time", "Late"]
colors = dict(zip(statuses, [teal, gold, red]))
st.html("""
<style>
.stApp{background:#f2f6f5;color:#153e40}
[data-testid=stHeader]{background:transparent}
.block-container{max-width:1550px;padding:3.7rem 4% 3rem}
[data-testid=stSidebar]{background:#103d3b}
[data-testid=stSidebar] label p,[data-testid=stSidebar] [data-testid=stCaptionContainer] p{color:#eefaf6}
[data-testid=stSidebar] [role=radiogroup] label{padding:6px 12px;border-radius:9px}
[data-testid=stSidebar] [role=radiogroup] label:has(input:checked),[data-baseweb=tag]{background:#087f75!important}
[data-testid=stSidebar] button[kind=secondary]{background:#087f75;color:white;border:1px solid #61bfb3}
[data-testid=stSidebar] [data-baseweb=select]>div,[data-testid=stSidebar] [data-baseweb=input]{background:#fff;color:#153e40}
[data-testid=stSidebar] input{color:#153e40}
[data-testid=stPlotlyChart],.tile,.note{background:white;border:1px solid #dae6e4;border-radius:15px;box-shadow:0 3px 10px #173d3805;overflow:hidden}
.tile{padding:16px 18px;min-height:140px;color:#51696a;font-size:14px}
.tile strong{display:block;color:#113f40;font-size:clamp(22px,2vw,34px);margin:7px 0;letter-spacing:-1px}
.tile small{font-size:12px}
.note{padding:16px 21px;line-height:1.65;color:#284e4c;border-left:4px solid #13998a;margin:5px 0}
.note b{color:#066d64}
h1,h2,h3,[data-testid=stMain] [data-testid=stCaptionContainer] p{color:#214b4b!important}
.brand{font-size:39px;font-weight:900;color:white;letter-spacing:-2px}
.tagline{font-size:11px;letter-spacing:2px;font-weight:700;color:#92dfd2;margin-bottom:12px}
</style>
""")


@st.cache_data
def read(path, stamp):
    df = pd.read_csv(path, parse_dates=["order_purchase_timestamp"])
    df["month"] = df.order_purchase_timestamp.dt.to_period("M").dt.to_timestamp()
    df["late"] = df.delivery_delay.gt(0).astype(int)
    df["low"] = df.review_score.le(2).where(df.review_score.notna()).astype(float) * 100
    return df


roots = [Path(__file__).resolve().parent.parent, Path(__file__).resolve().parent]
path = next(
    (
        p / "Cleaned_Data" / f
        for p in roots
        for f in ("olist_cleaned.csv.gz", "olist_cleaned.csv")
        if (p / "Cleaned_Data" / f).is_file()
    ),
    None,
)
if not path:
    st.error("Missing Cleaned_Data/olist_cleaned.csv.gz or olist_cleaned.csv")
    st.stop()
df = read(path, path.stat().st_mtime)
dates = (
    df.order_purchase_timestamp.min().date(),
    df.order_purchase_timestamp.max().date(),
)
pages = [
    "Overview",
    "Delivery Performance",
    "Customer Satisfaction",
    "Business Insights",
    "About Dashboard",
]


def reset():
    for key in ["state", "category", "delivery", "stars"]:
        st.session_state[key] = []
    st.session_state.period = dates
    for key in ["mincat", "mapmetric", "minday", "fulltrend", "minstate"]:
        st.session_state.pop(key, None)


with st.sidebar:
    st.html(
        '<div class="brand">olist.</div><div class="tagline">BRAZIL  /  ANALYTICS</div>'
    )
    page = st.radio("Navigation", pages, label_visibility="collapsed")
    st.html('<div class="tagline">FILTER ORDERS</div>')
    period = st.date_input(
        "Date Range",
        dates,
        min_value=dates[0],
        max_value=dates[1],
        format="DD/MM/YYYY",
        key="period",
    )

    def multi(label, values, key):
        return st.multiselect(label, list(values), placeholder="All", key=key)

    states = multi("Customer State", sorted(df.customer_state.unique()), "state")
    cats = multi("Product Category", sorted(df.product_category.unique()), "category")
    delivery = multi("Delivery Status", statuses, "delivery")
    stars = multi(
        "Review Score",
        ["5 Stars", "4 Stars", "3 Stars", "2 Stars", "1 Star", "No Review"],
        "stars",
    )
    st.button("↻  Reset Filters", on_click=reset, width="stretch")
    st.caption("Olist • Brazil • 2016–2018")


def note(title, body):
    st.html(f'<div class="note"><b>{title}</b><br>{body}</div>')


def tiles(*items):
    for col, (name, n, detail), color in zip(
        st.columns(len(items)), items, [teal, blue, gold, red, teal]
    ):
        with col:
            st.html(
                f'<div class="tile" style="border-top:4px solid {color}">{name}<strong>{n}</strong><small>{detail}</small></div>'
            )


def show(fig, title, h=375, legend=False):
    fig.update_layout(
        template="plotly_white",
        height=h,
        title=dict(text=title, x=0.05, font_size=16),
        margin=dict(l=26, r=32, t=65, b=45),
        font=dict(color=ink, size=12),
        paper_bgcolor="white",
        plot_bgcolor="white",
        showlegend=legend,
        legend=dict(orientation="h", y=-0.24, x=0.5, xanchor="center"),
        hoverlabel=dict(bgcolor="white"),
    )
    fig.update_xaxes(automargin=True, showgrid=False)
    fig.update_yaxes(automargin=True, gridcolor="#e6efed")
    st.plotly_chart(
        fig,
        width="stretch",
        theme=None,
        config={"displaylogo": False, "scrollZoom": False},
    )


def fmt(x, suffix=""):
    return "N/A" if pd.isna(x) else f"{x:,.2f}{suffix}"


def rank(table, key, title, col=teal):
    a = table.nlargest(10, key).sort_values(key)
    if a.empty:
        st.info("No eligible groups. Lower the minimum order count or reset filters.")
        return
    text = [
        (
            f"{v:,.0f}"
            if key in ["Orders", "Late orders"]
            else fmt(v, "%" if "%" in key else "")
        )
        for v in a[key]
    ]
    fig = go.Figure(
        go.Bar(
            y=a.index,
            x=a[key],
            orientation="h",
            marker_color=col,
            text=text,
            textposition="outside",
            cliponaxis=False,
            customdata=a.Orders,
            hovertemplate="%{y}<br>"
            + key
            + " · %{text}<br>Sample · %{customdata:,} orders<extra></extra>",
        )
    )
    fig.update_xaxes(range=[0, max(1, a[key].max() * 1.34)], title=key)
    show(fig, title, 430)


def group(key):
    g = d.groupby(key).agg(
        Orders=("order_id", "size"),
        Reviews=("review_score", "count"),
        Days=("delivery_duration", "mean"),
        Rating=("review_score", "mean"),
        **{"Late orders": ("late", "sum"), "Low ratings (%)": ("low", "mean")},
    )
    g["Late (%)"] = 100 * g["Late orders"] / g.Orders
    return g


st.html(
    '<div class="tagline" style="color:#087f75;margin:0">OLIST &nbsp; / &nbsp; DELIVERY & CUSTOMER EXPERIENCE</div>'
)
st.title(page if page != "Overview" else "Business Overview")
if page == pages[4]:
    note(
        "Project objective",
        "Help logistics managers identify where orders arrive late and how delivery time and freight costs relate to customer ratings.",
    )
    st.subheader("Research questions")
    st.markdown("""1. How do ratings differ for early, on-time and late orders?
2. Which product categories have the highest late rates and counts?
3. Which states have the longest delivery times?
4. How do ratings vary with freight costs?
5. How does delivery performance change over time?
6. Where should managers investigate first?""")
    st.subheader("Data & methods")
    st.markdown(
        """[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) · Brazil, 2016–2018. Six tables cover orders, customers, items, products, category translations and reviews.

We kept delivered orders with a recorded delivery date, summed product and freight charges per order and retained the latest submitted review. Each order counts once. Rankings exclude unknown and mixed categories. Extreme values remain in the data.

**Delivery duration** measures elapsed time from purchase to receipt. **Delay** compares calendar dates. Negative days mean early delivery. Zero means on time. The late rate uses all selected orders. Ratings use reviewed orders only. Low means 1–2 stars, moderate means 3 and high means 4–5.

**Tools** • Pandas groups orders. Streamlit connects five filters to all analysis pages. Plotly supports hover details, zoom and interactive legends. Lines show change over time, bars compare groups, stacked bars compare shares and the map shows regional patterns. Box plots show spread, scatter plots show grouped averages and the heatmap compares rank correlations.

**Limits** • Reviews are voluntary. Ratings may reflect product quality and service. Associations do not establish causes. Monthly charts group by purchase month and default to January 2017–August 2018 due to sparse 2016 data. The last month may be incomplete. Filtered periods can include partial months.

[State boundaries · Click That ’Hood](https://github.com/codeforamerica/click_that_hood/blob/master/public/data/brazil-states.geojson) · simplified for display. DF represents the Federal District."""
    )
    st.caption(
        f"Full dataset · {len(df):,} delivered orders · {df.review_score.count():,} rated · {df.review_score.isna().sum():,} unrated. This reference page ignores filters."
    )
    st.stop()
if len(period) != 2:
    st.info("Select both dates or reset filters.")
    st.stop()
mask = df.order_purchase_timestamp.between(
    pd.Timestamp(period[0]),
    pd.Timestamp(period[1]) + pd.Timedelta(days=1),
    inclusive="left",
)
for key, values in [
    ("customer_state", states),
    ("product_category", cats),
    ("delivery_status", delivery),
]:
    if values:
        mask &= df[key].isin(values)
if stars:
    mask &= df.review_score.fillna(0).isin(
        [0 if s == "No Review" else int(s[0]) for s in stars]
    )
d = df.loc[mask]
if d.empty:
    st.warning("No matching orders. Change the filters or use Reset Filters.")
    st.stop()
r = d.dropna(subset=["review_score"])
n = len(d)
nr = len(r)
avg = d.delivery_duration.mean()
late = d.late.mean() * 100
rating = r.review_score.mean()
high = r.review_score.ge(4).mean() * 100
st.caption(
    f"{period[0]:%d %b %Y} – {period[1]:%d %b %Y}   •   {n:,} orders   •   {nr:,} rated   •   {n-nr:,} without a review"
)
if n < 30 or 0 < nr < 30:
    st.warning("Small sample. Treat percentages with caution.")
if delivery or stars:
    st.caption(
        "Rates describe only your selected statuses and ratings. Reset filters for an unrestricted comparison."
    )
regions = group("customer_state")
categories = group("product_category").drop(
    ["Multiple Categories", "Unknown"], errors="ignore"
)


def monthly():
    full = st.toggle("Include sparse months from 2016", key="fulltrend")
    g = group("month")
    g["Median days"] = d.groupby("month").delivery_duration.median()
    if not full:
        g = g.loc["2017-01":"2018-08"]
    st.caption(
        "Purchase month · "
        + ("All selected dates" if full else "Jan 2017 – Aug 2018 within the selection")
        + " · KPI cards cover the entire selection."
    )
    if g.empty:
        st.info("Enable 2016 or select dates in 2017–2018.")
    else:
        g = g.reindex(pd.date_range(g.index.min(), g.index.max(), freq="MS"))
    return g


def trend(g, keys, title, axis, palette):
    if g.empty:
        return
    fig = go.Figure()
    for key, c in zip(keys, palette):
        fig.add_scatter(
            x=g.index,
            y=g[key],
            mode="lines+markers",
            name=key,
            line=dict(color=c, width=3),
            customdata=g.Orders,
            hovertemplate="%{x|%b %Y}<br>"
            + key
            + " · %{y:,.2f}<br>%{customdata:,} orders<extra></extra>",
        )
    fig.update_yaxes(title=axis, rangemode="tozero")
    fig.update_xaxes(tickformat="%b %y")
    show(fig, title, 390, len(keys) > 1)


@st.cache_data
def boundaries():
    # Embedded simplified state outlines from Click That 'Hood, Brazil.
    return json.loads(
        zlib.decompress(
            base64.b64decode(
                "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"
            )
        )
    )


if page == pages[0]:
    tiles(
        ("Total Orders", f"{n:,}", "Delivered orders"),
        ("Avg. Delivery", fmt(avg), "Days per order"),
        ("Average Rating", fmt(rating), "Out of 5 stars"),
        ("Late Delivery", fmt(late, "%"), "After the estimate"),
        ("High Satisfaction", fmt(high, "%"), "4 or 5 stars"),
    )
    g = monthly()
    a, b = st.columns([1.4, 1])
    with a:
        trend(g, ["Orders"], "Monthly order volume", "Orders", [teal])
    with b:
        counts = d.delivery_status.value_counts()
        fig = go.Figure(
            go.Pie(
                labels=counts.index,
                values=counts.values,
                hole=0.69,
                marker_colors=[colors[x] for x in counts.index],
                textinfo="percent",
                textposition="outside",
                sort=False,
            )
        )
        fig.add_annotation(
            x=0.5,
            y=0.5,
            text=f"<b>{n:,}</b><br>delivered",
            showarrow=False,
            font_size=17,
        )
        show(fig, "Delivery status", 390, True)
    a, b = st.columns([1, 1.4])
    with a:
        if nr:
            counts = r.review_score.value_counts().reindex(range(1, 6), fill_value=0)
            fig = go.Figure(
                go.Bar(
                    x=counts.index,
                    y=counts.values,
                    marker_color=[red, "#ef823a", gold, "#6aab84", teal],
                    texttemplate="%{y:,}",
                    textposition="outside",
                    cliponaxis=False,
                )
            )
            fig.update_xaxes(title="Stars", dtick=1)
            fig.update_yaxes(title="Reviews", range=[0, counts.max() * 1.15])
            show(fig, "Customer ratings", 430)
        else:
            st.info("No ratings in this selection.")
    with b:
        rank(categories, "Orders", "Leading single-category orders")
    note(
        "Selection summary",
        f"{d.late.sum():,} of {n:,} orders arrived late. Average freight was BRL {d.total_freight.mean():.2f}. "
        + (
            f"{r.review_score.ge(4).sum():,} of {nr:,} ratings were 4 or 5 stars."
            if nr
            else "No ratings available."
        ),
    )

elif page == pages[1]:
    tiles(
        ("Avg. delivery", fmt(avg), "Days per order"),
        ("Early", fmt(100 * d.delivery_delay.lt(0).mean(), "%"), "Before estimate"),
        ("On time", fmt(100 * d.delivery_delay.eq(0).mean(), "%"), "On estimated date"),
        ("Late", fmt(late, "%"), f"{d.late.sum():,} orders"),
    )
    st.subheader("Where are deliveries falling behind?")
    metric = st.radio(
        "Map metric",
        ["Late (%)", "Days", "Late orders", "Rating", "Orders"],
        horizontal=True,
        key="mapmetric",
    )
    geo = boundaries()
    names = {f["id"]: f["properties"]["name"] for f in geo["features"]}
    m = regions.reindex(list(names))
    a, b = st.columns([1.18, 1])
    with a:
        fig = go.Figure()
        # SVG polygons work without WebGL, basemap tiles or external requests.
        palette = (
            ["#ffedcb", "#ec9746", "#ac3024"]
            if metric in ["Late (%)", "Days", "Late orders"]
            else ["#ccece4", "#32a598", "#064941"]
        )
        ceiling = max(1.0, float(m[metric].fillna(0).max()))
        for f in sorted(geo["features"], key=lambda f: f["id"] == "DF"):
            code = f["id"]
            row = m.loc[code]
            value = row[metric]
            geom = f["geometry"]
            polygons = (
                geom["coordinates"]
                if geom["type"] == "MultiPolygon"
                else [geom["coordinates"]]
            )
            x, y = [], []
            for poly in polygons:
                for ring in poly:
                    for lon, lat in ring:
                        x.append(lon)
                        y.append(float(np.degrees(np.arcsinh(np.tan(np.radians(lat))))))
                    x.append(None)
                    y.append(None)
            shade = (
                "#e1e9e8"
                if pd.isna(value)
                else px.colors.sample_colorscale(palette, [value / ceiling])[0]
            )
            tip = f"<b>{names[code]} ({code})</b><br>"
            if pd.isna(row.Orders):
                tip += "No selected orders"
            else:
                tip += f"Orders · {row.Orders:,.0f}<br>Days · {row.Days:.2f}<br>Late · {row['Late (%)']:.2f}% ({row['Late orders']:,.0f})<br>Rating · {fmt(row.Rating)} ({row.Reviews:,.0f} reviews)"
            fig.add_scatter(
                x=x,
                y=y,
                mode="lines",
                line=dict(color="white", width=0.85),
                fill="toself",
                fillcolor=shade,
                hoveron="fills",
                name=tip,
                hoverinfo="name",
                hoverlabel=dict(namelength=-1),
                showlegend=False,
            )
        fig.add_scatter(
            x=[None, None],
            y=[None, None],
            mode="markers",
            marker=dict(
                color=[0, ceiling],
                colorscale=palette,
                cmin=0,
                cmax=ceiling,
                showscale=True,
                colorbar=dict(thickness=11, len=0.75),
            ),
            hoverinfo="skip",
        )
        fig.update_xaxes(visible=False, range=[-75, -33], constrain="domain")
        fig.update_yaxes(
            visible=False,
            range=[-37, 7],
            scaleanchor="x",
            scaleratio=1,
            constrain="domain",
        )
        show(fig, "Brazil · " + metric, 470)
        st.caption(
            "Hover over a state for details. Grey indicates missing data. Days measure average time to delivery."
        )
    with b:
        rank(regions.dropna(subset=[metric]), metric, "Top 10 states · " + metric, blue)
    g = monthly()
    a, b = st.columns(2)
    with a:
        trend(
            g,
            ["Days", "Median days"],
            "Average and median delivery time",
            "Days",
            [teal, gold],
        )
    with b:
        trend(g, ["Late (%)"], "Monthly late delivery rate", "Late orders (%)", [red])
    limit = st.selectbox(
        "Minimum orders per category", [100, 50, 30, 10, 1], key="mincat"
    )
    a, b = st.columns(2)
    with a:
        rank(
            categories[categories.Orders >= limit],
            "Late (%)",
            "Highest category delay rates",
            gold,
        )
    with b:
        fig = px.histogram(
            d,
            x="delivery_duration",
            nbins=60,
            color_discrete_sequence=[teal],
            labels={"delivery_duration": "Days"},
        )
        fig.add_vline(
            x=avg, line_dash="dash", line_color=red, annotation_text=f"Mean {avg:.1f}"
        )
        fig.update_yaxes(title="Orders")
        show(fig, "Delivery time distribution", 430)

elif page == pages[2]:
    if not nr:
        st.info("No reviewed orders. Clear the review filter or reset filters.")
        st.stop()
    tiles(
        ("Total reviews", f"{nr:,}", "Latest per order"),
        ("Average rating", fmt(rating), "Out of 5"),
        ("High satisfaction", fmt(high, "%"), "4 or 5 stars"),
        ("Low satisfaction", fmt(r.low.mean(), "%"), "1 or 2 stars"),
    )
    levels = ["High", "Moderate", "Low"]
    a, b = st.columns([1, 1.4])
    with a:
        counts = r.satisfaction_level.value_counts().reindex(levels, fill_value=0)
        show(
            go.Figure(
                go.Pie(
                    labels=levels,
                    values=counts.values,
                    hole=0.55,
                    marker_colors=[teal, gold, red],
                    textinfo="percent",
                )
            ),
            "Satisfaction levels",
            395,
            True,
        )
    with b:
        table = (
            pd.crosstab(
                r.delivery_status, r.satisfaction_level, normalize="index"
            ).reindex(index=statuses, columns=levels, fill_value=0)
            * 100
        )
        table = table.loc[table.sum(axis=1) > 0]
        fig = go.Figure()
        for level, c in zip(levels, [teal, gold, red]):
            fig.add_bar(
                x=table.index,
                y=table[level],
                name=level,
                marker_color=c,
                text=[f"{v:.1f}%" if v >= 7 else "" for v in table[level]],
                textposition="inside",
                hovertemplate=level + " · %{y:.2f}%<extra></extra>",
            )
        fig.update_layout(barmode="stack", yaxis_title="Reviewed orders (%)")
        show(fig, "Satisfaction by delivery status", 395, True)
    minimum = st.selectbox(
        "Minimum reviews per delay day", [30, 20, 10, 5, 1], key="minday"
    )
    a, b = st.columns(2)
    with a:
        points = group("delivery_delay").query("Reviews >= @minimum").reset_index()
        if len(points):
            fig = px.scatter(
                points,
                x="delivery_delay",
                y="Rating",
                hover_data=["Reviews"],
                labels={
                    "delivery_delay": "Days relative to estimate",
                    "Rating": "Average stars",
                },
                color_discrete_sequence=[teal],
            )
            fig.add_vline(x=0, line_dash="dash", line_color=red)
            fig.update_yaxes(range=[0.8, 5.2])
            show(fig, "Delivery delay vs average rating")
        else:
            st.info("Lower the minimum number of reviews.")
    with b:
        fig = go.Figure()
        for score, c in enumerate([red, "#ee8730", gold, "#86ac53", teal], 1):
            days = r.loc[r.review_score.eq(score), "delivery_duration"]
            if len(days):
                fig.add_box(y=days, name=f"{score} ★", boxpoints=False, marker_color=c)
        fig.update_yaxes(title="Days")
        show(fig, "Delivery time by rating")
    freight = pd.cut(
        r.total_freight,
        [-1, 0, 20, 50, 100, np.inf],
        labels=["Free", "(0, 20]", "(20, 50]", "(50, 100]", "> 100"],
    )
    t = r.groupby(freight, observed=True).review_score.agg(["mean", "size"])
    fig = go.Figure(
        go.Bar(
            x=t.index.astype(str),
            y=t["mean"],
            marker_color=teal,
            texttemplate="%{y:.2f}",
            customdata=t["size"],
            hovertemplate="%{x} BRL · %{y:.2f} stars<br>%{customdata:,} reviews<extra></extra>",
        )
    )
    fig.update_layout(
        xaxis_title="Freight per order (BRL)",
        yaxis_title="Average stars",
        yaxis_range=[0, 5.2],
    )
    show(fig, "Customer ratings by freight cost")
    trend(monthly(), ["Rating"], "Monthly customer ratings", "Average stars", [blue])

else:
    severe = d.delivery_delay.gt(14).sum()
    costly = d.total_freight.gt(d.total_price).sum()
    tiles(
        ("Late orders", f"{d.late.sum():,}", fmt(late, "%") + " of selection"),
        ("Over 14 days late", f"{severe:,}", "Priority follow-up"),
        ("Costly freight", f"{costly:,}", "Above product total"),
        ("Low ratings", fmt(r.low.mean(), "%"), "Reviewed orders only"),
    )
    st.subheader("Where to investigate first")
    if stars or delivery:
        st.warning(
            "Filtering by rating or delivery status changes the comparison groups. Reset filters before setting general priorities."
        )
    limit = st.selectbox(
        "Minimum orders for state and category comparisons",
        [100, 50, 30, 10, 1],
        key="minstate",
    )
    for title, data in [("State", regions), ("Category", categories)]:
        eligible = data[data.Orders >= limit]
        if eligible.empty or not eligible["Late orders"].sum():
            st.info(f"{title} · No eligible groups with late orders.")
            continue
        volume = eligible["Late orders"].idxmax()
        risk = eligible["Late (%)"].idxmax()
        note(
            title + " priorities",
            f"<b>{volume}</b> has the largest late order count ({eligible.at[volume,'Late orders']:,}). <b>{risk}</b> has the highest late rate ({eligible.at[risk,'Late (%)']:.2f}% of {eligible.at[risk,'Orders']:,} orders). Review capacity in high-volume groups and check promised dates in high-rate groups.",
        )
        st.dataframe(
            eligible.sort_values("Late orders", ascending=False).round(2),
            height=240,
            width="stretch",
        )
    early = r.loc[r.delivery_delay < 0, "review_score"]
    delayed = r.loc[r.delivery_delay > 0, "review_score"]
    if len(early) and len(delayed):
        note(
            "Delivery reliability",
            f"Early orders averaged {early.mean():.2f} stars ({len(early):,} reviews). Late orders averaged {delayed.mean():.2f} ({len(delayed):,} reviews). Test proactive delivery updates and track ratings before and after the pilot.",
        )
    else:
        st.info("Select both early and late orders with ratings for a comparison.")
    if severe:
        note(
            "Escalation queue",
            f"Prioritize the {severe:,} orders delayed by more than two weeks for a review of carrier and seller timelines.",
        )
    if costly:
        note(
            "Freight review",
            f"Shipping exceeded product value on {100*costly/n:.2f}% of selected orders. Compare routes and package sizes before testing discounts.",
        )
    if nr >= 30 and r.review_score.nunique() > 1:
        x = r[
            [
                "delivery_duration",
                "delivery_delay",
                "total_price",
                "total_freight",
                "total_order_value",
                "item_count",
                "review_score",
            ]
        ].copy()
        x.columns = [
            "Duration",
            "Delay",
            "Price",
            "Freight",
            "Order value",
            "Items",
            "Rating",
        ]
        corr = x.corr(method="spearman")
        fig = px.imshow(
            corr,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            aspect="auto",
        )
        show(fig, "Spearman correlations · reviewed orders", 490)
        st.caption(
            "Blank cells indicate constant variables. Correlation does not establish causation."
        )
    else:
        st.info("The heatmap requires 30 reviews and at least two rating levels.")

with st.expander("View & download selected orders"):
    out = d[
        [
            "order_year_month",
            "customer_state",
            "product_category",
            "delivery_duration",
            "delivery_delay",
            "delivery_status",
            "total_price",
            "total_freight",
            "review_score",
            "satisfaction_level",
        ]
    ]
    st.dataframe(out.head(100).round(2), hide_index=True, width="stretch")
    st.download_button(
        f"Download {n:,} orders · CSV",
        out.to_csv(index=False).encode("utf-8-sig"),
        "olist_filtered_data.csv",
        "text/csv",
    )
st.caption(
    "CCS3133 · Information Visualisation   /   Olist Brazil   /   Currency in BRL"
)
