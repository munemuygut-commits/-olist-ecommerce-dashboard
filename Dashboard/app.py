
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Olist | E-Commerce Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# 2. COLOR PALETTE
# ==================================================

TEAL = "#0D9488"
DARK_TEAL = "#103E3B"
GREEN = "#16A34A"
BLUE = "#2563EB"
ORANGE = "#F59E0B"
RED = "#DC2626"
NAVY = "#163C38"
GRAY = "#64748B"
LIGHT_GRAY = "#E5E7EB"

RATING_COLORS = [
    "#DC2626",
    "#F97316",
    "#FBBF24",
    "#65A30D",
    "#0D9488"
]


# ==================================================
# 3. CUSTOM CSS DESIGN
# ==================================================

st.html("""
<style>

.stApp {
    background-color: #F4F7F6;
}

.block-container {
    padding-top: 3rem;
    padding-bottom: 2rem;
    max-width: 1600px;
}

[data-testid="stHeader"] {
    background-color: transparent;
}

[data-testid="stSidebar"] {
    background-color: #103E3B;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #FFFFFF;
}

.logo {
    font-size: 42px;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: -1.5px;
    line-height: 1.1;
}

.logo-subtitle {
    font-size: 12px;
    color: #A7D9D2;
    letter-spacing: 3px;
    margin-top: 6px;
    margin-bottom: 20px;
}

.main-title {
    font-size: 32px;
    font-weight: 750;
    color: #163C38;
    margin-bottom: 5px;
}

.main-subtitle {
    font-size: 15px;
    color: #64748B;
    margin-bottom: 20px;
}

.section-title {
    font-size: 21px;
    font-weight: 700;
    color: #163C38;
    margin-top: 22px;
    margin-bottom: 12px;
}

.kpi-card {
    background-color: #FFFFFF;
    border-radius: 16px;
    padding: 20px;
    border: 1px solid #E2EBE8;
    box-shadow: 0px 3px 10px rgba(0,0,0,0.035);
    min-height: 155px;
    transition: transform 0.2s;
}

.kpi-card:hover {
    transform: translateY(-3px);
    box-shadow: 0px 6px 18px rgba(0,0,0,0.08);
}

.kpi-label {
    font-size: 14px;
    color: #64748B;
    font-weight: 500;
    margin-bottom: 12px;
}

.kpi-value {
    font-size: clamp(21px, 2vw, 32px);
    font-weight: 750;
    color: #163C38;
    margin-bottom: 8px;
}

.kpi-description {
    font-size: 12px;
    color: #64748B;
}

.sidebar-section {
    color: #A7D9D2;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.5px;
    margin-top: 12px;
    margin-bottom: 8px;
}

[data-testid="stSidebar"] .stButton button {
    background-color: #0D9488;
    color: white;
    border: 1px solid #14B8A6;
    border-radius: 10px;
    min-height: 44px;
    font-weight: 600;
    transition: 0.2s;
}

[data-testid="stSidebar"] .stButton button:hover {
    background-color: #0F766E;
    border-color: #5EEAD4;
    color: white;
}

[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 5px;
}

[data-testid="stSidebar"] div[role="radiogroup"] label {
    padding: 8px 10px;
    border-radius: 9px;
    transition: 0.2s;
}

[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background-color: #195650;
}

[data-testid="stSidebar"]
div[role="radiogroup"] label:has(input:checked) {
    background-color: #0D9488;
    font-weight: 600;
}

[data-testid="stSidebar"] [data-baseweb="tag"] {
    background-color: #0D9488 !important;
    border-radius: 6px !important;
    color: white !important;
}

[data-testid="stSidebar"] [data-baseweb="tag"] span {
    color: white !important;
}

[data-testid="stPlotlyChart"] {
    background-color: white;
    border-radius: 16px;
    border: 1px solid #E2EBE8;
    padding: 10px;
    overflow: hidden;
    box-shadow: 0px 3px 10px rgba(0,0,0,0.035);
}

.insight-box {
    background-color: #E5F5F1;
    border-left: 5px solid #0D9488;
    padding: 20px 24px;
    border-radius: 12px;
    color: #163C38;
    font-size: 15px;
    line-height: 1.8;
    margin-top: 15px;
    margin-bottom: 12px;
}

.insight-title {
    font-size: 18px;
    font-weight: 700;
    color: #0F766E;
    margin-bottom: 8px;
}

.note-box {
    background-color: #FFFFFF;
    border: 1px solid #E2EBE8;
    border-radius: 14px;
    padding: 20px;
    color: #475569;
    font-size: 15px;
    line-height: 1.8;
    margin-bottom: 12px;
}

.footer {
    color: #64748B;
    font-size: 12px;
    text-align: center;
    padding-top: 25px;
    padding-bottom: 10px;
}

</style>
""")


# ==================================================
# 4. LOAD DATA
# ==================================================

@st.cache_data
def load_data(file_path, modified_time):

    data = pd.read_csv(file_path)

    data["order_purchase_timestamp"] = pd.to_datetime(
        data["order_purchase_timestamp"]
    )

    data["order_year_month"] = (
        data["order_purchase_timestamp"]
        .dt.strftime("%Y-%m")
    )

    return data


file_path = (
    Path(__file__).resolve().parent.parent
    / "Cleaned_Data"
    / "olist_cleaned.csv.gz"
)

if not file_path.exists():

    st.error(
        "The cleaned dataset could not be found. "
        "Please check the Cleaned_Data folder."
    )

    st.stop()


df = load_data(
    file_path,
    file_path.stat().st_mtime
)


# ==================================================
# 5. REUSABLE FUNCTIONS
# ==================================================

def page_header(title, subtitle):

    st.html(f"""
    <div class="main-title">{title}</div>
    <div class="main-subtitle">{subtitle}</div>
    """)


def section_title(title):

    st.html(f"""
    <div class="section-title">{title}</div>
    """)


def kpi_card(label, value, description, color):

    st.html(f"""
    <div class="kpi-card"
         style="border-top: 4px solid {color};">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-description">{description}</div>
    </div>
    """)


def insight_box(title, content):

    st.html(f"""
    <div class="insight-box">
        <div class="insight-title">{title}</div>
        {content}
    </div>
    """)


def style_chart(fig, height=400):

    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(
            color=NAVY,
            size=12,
            family="Arial"
        ),
        title_font=dict(
            size=17,
            color=NAVY
        ),
        height=height,
        margin=dict(
            l=35,
            r=35,
            t=70,
            b=45
        ),
        hoverlabel=dict(
            bgcolor="white",
            font_size=13
        )
    )

    return fig


def format_value(value, decimals=2, suffix=""):

    if pd.isna(value):
        return "N/A"

    return f"{value:,.{decimals}f}{suffix}"


def reset_filters():

    st.session_state["date_filter"] = (
        min_date,
        max_date
    )

    st.session_state["state_filter"] = []
    st.session_state["category_filter"] = []
    st.session_state["status_filter"] = []
    st.session_state["rating_filter"] = []


# ==================================================
# 6. SIDEBAR AND INTERACTIVE FILTERS
# ==================================================

min_date = df["order_purchase_timestamp"].min().date()
max_date = df["order_purchase_timestamp"].max().date()


with st.sidebar:

    st.html("""
    <div class="logo">olist.</div>
    <div class="logo-subtitle">ANALYTICS</div>
    """)

    st.html("""
    <div class="sidebar-section">NAVIGATION</div>
    """)

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Delivery Performance",
            "Customer Satisfaction",
            "Business Insights"
        ],
        label_visibility="collapsed",
        key="navigation"
    )

    st.divider()

    st.html("""
    <div class="sidebar-section">DATA FILTERS</div>
    """)

    # Date range

    selected_dates = st.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        format="DD/MM/YYYY",
        key="date_filter"
    )

    # Customer state

    selected_states = st.multiselect(
        "Customer State",
        options=sorted(
            df["customer_state"].dropna().unique()
        ),
        placeholder="All States",
        key="state_filter"
    )

    # Product category

    selected_categories = st.multiselect(
        "Product Category",
        options=sorted(
            df["product_category"].dropna().unique()
        ),
        placeholder="All Categories",
        key="category_filter"
    )

    # Delivery status

    selected_status = st.multiselect(
        "Delivery Status",
        options=["Early", "On-time", "Late"],
        placeholder="All Delivery Statuses",
        key="status_filter"
    )

    # Review score

    selected_ratings = st.multiselect(
        "Review Score",
        options=[
            "5 Stars",
            "4 Stars",
            "3 Stars",
            "2 Stars",
            "1 Star",
            "No Review"
        ],
        placeholder="All Ratings",
        key="rating_filter"
    )

    st.write("")

    st.button(
        "↻ Reset Filters",
        on_click=reset_filters,
        width="stretch"
    )

    st.divider()

    st.caption("Olist E-Commerce Dataset")
    st.caption("Brazil | 2016–2018")
    st.caption("CCS3133 Information Visualisation")


# ==================================================
# 7. APPLY FILTERS
# ==================================================

filtered_df = df.copy()

# Date filter

if len(selected_dates) == 2:

    start_date = pd.Timestamp(selected_dates[0])

    end_date = (
        pd.Timestamp(selected_dates[1])
        + pd.Timedelta(days=1)
    )

    filtered_df = filtered_df[
        (filtered_df["order_purchase_timestamp"] >= start_date)
        &
        (filtered_df["order_purchase_timestamp"] < end_date)
    ]

elif len(selected_dates) == 1:

    st.info("Please select an end date.")
    st.stop()


# State filter

if selected_states:

    filtered_df = filtered_df[
        filtered_df["customer_state"].isin(
            selected_states
        )
    ]


# Product category filter

if selected_categories:

    filtered_df = filtered_df[
        filtered_df["product_category"].isin(
            selected_categories
        )
    ]


# Delivery status filter

if selected_status:

    filtered_df = filtered_df[
        filtered_df["delivery_status"].isin(
            selected_status
        )
    ]


# Review score filter

if selected_ratings:

    rating_map = {
        "5 Stars": 5,
        "4 Stars": 4,
        "3 Stars": 3,
        "2 Stars": 2,
        "1 Star": 1
    }

    rating_values = [
        rating_map[r]
        for r in selected_ratings
        if r in rating_map
    ]

    rating_mask = filtered_df[
        "review_score"
    ].isin(rating_values)

    if "No Review" in selected_ratings:

        rating_mask = (
            rating_mask
            |
            filtered_df["review_score"].isna()
        )

    filtered_df = filtered_df[rating_mask]


# Handle empty results

if filtered_df.empty:

    st.warning(
        "No orders match the selected filters. "
        "Please adjust or reset the filters."
    )

    st.stop()


# Reviewed orders only

reviewed_df = filtered_df.dropna(
    subset=["review_score"]
).copy()


# ==================================================
# 8. CALCULATE KEY PERFORMANCE INDICATORS
# ==================================================

total_orders = len(filtered_df)

total_reviews = len(reviewed_df)

avg_delivery = filtered_df[
    "delivery_duration"
].mean()

avg_rating = reviewed_df[
    "review_score"
].mean()

avg_freight = filtered_df[
    "total_freight"
].mean()

late_rate = (
    filtered_df["delivery_delay"] > 0
).mean() * 100

early_rate = (
    filtered_df["delivery_delay"] < 0
).mean() * 100

ontime_rate = (
    filtered_df["delivery_delay"] == 0
).mean() * 100

late_orders_count = (
    filtered_df["delivery_delay"] > 0
).sum()

high_satisfaction = (
    reviewed_df["review_score"] >= 4
).mean() * 100

low_satisfaction = (
    reviewed_df["review_score"] <= 2
).mean() * 100


# ==================================================
# 9. OVERVIEW PAGE
# ==================================================

if page == "Overview":

    page_header(
        "Business Overview",
        "Delivery Performance & Customer Satisfaction"
    )

    # KPI cards

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:

        kpi_card(
            "Total Orders",
            f"{total_orders:,}",
            "Delivered orders",
            TEAL
        )

    with col2:

        kpi_card(
            "Avg. Delivery",
            f"{avg_delivery:.2f}",
            "Days per order",
            BLUE
        )

    with col3:

        kpi_card(
            "Average Rating",
            format_value(avg_rating),
            "Out of 5 stars",
            ORANGE
        )

    with col4:

        kpi_card(
            "Late Delivery",
            f"{late_rate:.2f}%",
            "Orders delivered late",
            RED
        )

    with col5:

        kpi_card(
            "High Satisfaction",
            format_value(
                high_satisfaction,
                suffix="%"
            ),
            "4 and 5-star reviews",
            GREEN
        )


    # ----------------------------------------------
    # Order Analytics
    # ----------------------------------------------

    section_title("Order Analytics")

    left, right = st.columns([1.6, 1])


    # Monthly order volume

    with left:

        monthly_orders = (
            filtered_df.groupby("order_year_month")
            .size()
            .reset_index(name="Orders")
        )

        fig1 = px.line(
            monthly_orders,
            x="order_year_month",
            y="Orders",
            markers=True,
            title="Monthly Order Volume"
        )

        fig1.update_traces(
            line=dict(
                color=TEAL,
                width=3
            ),
            marker=dict(size=7),
            fill="tozeroy",
            fillcolor="rgba(13,148,136,0.10)",
            hovertemplate=(
                "%{x}<br>"
                "Orders: %{y:,}"
                "<extra></extra>"
            )
        )

        fig1 = style_chart(fig1)

        fig1.update_layout(
            xaxis_title="Order Month",
            yaxis_title="Number of Orders",
            hovermode="x unified"
        )

        fig1.update_yaxes(
            rangemode="tozero",
            gridcolor=LIGHT_GRAY
        )

        st.plotly_chart(
            fig1,
            width="stretch"
        )


    # Delivery status donut chart

    with right:

        delivery_counts = (
            filtered_df["delivery_status"]
            .value_counts()
            .reset_index()
        )

        delivery_counts.columns = [
            "Delivery Status",
            "Orders"
        ]

        fig2 = px.pie(
            delivery_counts,
            names="Delivery Status",
            values="Orders",
            hole=0.65,
            color="Delivery Status",
            color_discrete_map={
                "Early": TEAL,
                "On-time": ORANGE,
                "Late": RED
            },
            title="Delivery Status Distribution"
        )

        fig2.update_traces(
            textposition="outside",
            textinfo="percent",
            marker=dict(
                line=dict(
                    color="white",
                    width=2
                )
            ),
            hovertemplate=(
                "%{label}<br>"
                "Orders: %{value:,}<br>"
                "Percentage: %{percent}"
                "<extra></extra>"
            )
        )

        fig2 = style_chart(fig2)

        order_word = (
            "Order" if total_orders == 1 else "Orders"
        )

        fig2.update_layout(
            margin=dict(
                l=45,
                r=45,
                t=75,
                b=50
            ),
            legend=dict(
                orientation="h",
                x=0.5,
                xanchor="center",
                y=-0.10
            ),
            annotations=[
                dict(
                    text=(
                        f"<b>{total_orders:,}</b>"
                        f"<br>{order_word}"
                    ),
                    x=0.5,
                    y=0.5,
                    font_size=17,
                    showarrow=False
                )
            ]
        )

        st.plotly_chart(
            fig2,
            width="stretch"
        )


    # ----------------------------------------------
    # Customer and Product Analytics
    # ----------------------------------------------

    section_title("Customer & Product Analytics")

    chart3, chart4 = st.columns([1, 1.3])


    # Customer rating distribution

    with chart3:

        if not reviewed_df.empty:

            rating_counts = (
                reviewed_df["review_score"]
                .value_counts()
                .reindex(
                    [1, 2, 3, 4, 5],
                    fill_value=0
                )
            )

            fig3 = go.Figure()

            fig3.add_trace(
                go.Bar(
                    x=[
                        "1 Star",
                        "2 Stars",
                        "3 Stars",
                        "4 Stars",
                        "5 Stars"
                    ],
                    y=rating_counts.values,
                    marker_color=RATING_COLORS,
                    text=[
                        f"{v:,}"
                        for v in rating_counts.values
                    ],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate=(
                        "%{x}<br>"
                        "Orders: %{y:,}"
                        "<extra></extra>"
                    )
                )
            )

            fig3.update_layout(
                title="Customer Rating Distribution"
            )

            fig3 = style_chart(fig3, 430)

            fig3.update_layout(
                xaxis_title="Customer Rating",
                yaxis_title="Number of Reviews",
                showlegend=False,
                yaxis=dict(
                    gridcolor=LIGHT_GRAY,
                    range=[
                        0,
                        rating_counts.max() * 1.2
                    ]
                )
            )

            st.plotly_chart(
                fig3,
                width="stretch"
            )

        else:

            st.info(
                "No customer reviews available."
            )


    # Top product categories

    with chart4:

        top_categories = (
            filtered_df[
                ~filtered_df["product_category"].isin(
                    ["Unknown", "Multiple Categories"]
                )
            ]["product_category"]
            .value_counts()
            .head(10)
            .sort_values()
        )

        if not top_categories.empty:

            fig4 = go.Figure()

            fig4.add_trace(
                go.Bar(
                    x=top_categories.values,
                    y=top_categories.index,
                    orientation="h",
                    marker_color=TEAL,
                    text=[
                        f"{v:,}"
                        for v in top_categories.values
                    ],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate=(
                        "%{y}<br>"
                        "Orders: %{x:,}"
                        "<extra></extra>"
                    )
                )
            )

            fig4.update_layout(
                title="Top Product Categories by Orders"
            )

            fig4 = style_chart(fig4, 430)

            fig4.update_layout(
                xaxis_title="Number of Orders",
                margin=dict(
                    l=20,
                    r=60,
                    t=70,
                    b=45
                ),
                xaxis=dict(
                    gridcolor=LIGHT_GRAY,
                    range=[
                        0,
                        top_categories.max() * 1.22
                    ]
                ),
                yaxis=dict(
                    automargin=True
                ),
                showlegend=False
            )

            st.plotly_chart(
                fig4,
                width="stretch"
            )

        else:

            st.info(
                "No individual product categories available."
            )


    # ----------------------------------------------
    # Dynamic business summary
    # ----------------------------------------------

    if not reviewed_df.empty:

        satisfaction_text = (
            f"Among {total_reviews:,} reviewed orders, "
            f"<b>{high_satisfaction:.2f}%</b> "
            f"received 4 or 5 stars, with an "
            f"average rating of "
            f"<b>{avg_rating:.2f} out of 5</b>."
        )

    else:

        satisfaction_text = (
            "No customer reviews are available "
            "for the selected filters."
        )

    insight_box(
        "Business Summary",
        f"""
        The selected data contains
        <b>{total_orders:,}</b> delivered orders.
        The average delivery duration is
        <b>{avg_delivery:.2f} days</b>, and the average
        freight cost is <b>BRL {avg_freight:.2f}</b>.
        <br>
        <b>{early_rate:.2f}%</b> of orders arrived early,
        while <b>{late_orders_count:,}</b> orders
        ({late_rate:.2f}%) arrived late.
        <br>
        {satisfaction_text}
        """
    )


# ==================================================
# 10. DELIVERY PERFORMANCE PAGE
# ==================================================

elif page == "Delivery Performance":

    page_header(
        "Delivery Performance",
        "Monitor delivery efficiency and identify logistics problems."
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        kpi_card(
            "Average Delivery",
            f"{avg_delivery:.2f}",
            "Days per order",
            BLUE
        )

    with col2:

        kpi_card(
            "Early Delivery",
            f"{early_rate:.2f}%",
            "Before estimated date",
            TEAL
        )

    with col3:

        kpi_card(
            "On-time Delivery",
            f"{ontime_rate:.2f}%",
            "On estimated date",
            ORANGE
        )

    with col4:

        kpi_card(
            "Late Delivery",
            f"{late_rate:.2f}%",
            f"{late_orders_count:,} late orders",
            RED
        )


    # Monthly delivery performance

    section_title("Monthly Delivery Trends")

    monthly_delivery = (
        filtered_df.groupby("order_year_month")
        .agg(
            Average_Duration=(
                "delivery_duration", "mean"
            ),
            Median_Duration=(
                "delivery_duration", "median"
            ),
            Total_Orders=(
                "order_id", "count"
            ),
            Late_Rate=(
                "delivery_delay",
                lambda x: (x > 0).mean() * 100
            )
        )
        .reset_index()
    )

    d1, d2 = st.columns(2)

    with d1:

        fig5 = go.Figure()

        fig5.add_trace(
            go.Scatter(
                x=monthly_delivery["order_year_month"],
                y=monthly_delivery["Average_Duration"],
                mode="lines+markers",
                name="Average",
                line=dict(
                    color=TEAL,
                    width=3
                ),
                hovertemplate=(
                    "%{x}<br>"
                    "Average: %{y:.2f} days"
                    "<extra></extra>"
                )
            )
        )

        fig5.add_trace(
            go.Scatter(
                x=monthly_delivery["order_year_month"],
                y=monthly_delivery["Median_Duration"],
                mode="lines+markers",
                name="Median",
                line=dict(
                    color=ORANGE,
                    width=2,
                    dash="dash"
                ),
                hovertemplate=(
                    "%{x}<br>"
                    "Median: %{y:.2f} days"
                    "<extra></extra>"
                )
            )
        )

        fig5.update_layout(
            title="Monthly Delivery Duration",
            xaxis_title="Order Month",
            yaxis_title="Delivery Duration (Days)",
            legend=dict(
                orientation="h",
                y=-0.25
            )
        )

        fig5 = style_chart(fig5, 430)

        st.plotly_chart(
            fig5,
            width="stretch"
        )

    with d2:

        fig6 = px.line(
            monthly_delivery,
            x="order_year_month",
            y="Late_Rate",
            markers=True,
            title="Monthly Late Delivery Rate"
        )

        fig6.update_traces(
            line=dict(
                color=RED,
                width=3
            ),
            fill="tozeroy",
            fillcolor="rgba(220,38,38,0.08)",
            customdata=monthly_delivery[
                ["Total_Orders"]
            ].values,
            hovertemplate=(
                "%{x}<br>"
                "Late Rate: %{y:.2f}%<br>"
                "Orders: %{customdata[0]:,}"
                "<extra></extra>"
            )
        )

        fig6 = style_chart(fig6, 430)

        fig6.update_layout(
            xaxis_title="Order Month",
            yaxis_title="Late Delivery Rate (%)"
        )

        st.plotly_chart(
            fig6,
            width="stretch"
        )

    st.caption(
        "Monthly charts include all selected dates. "
        "Months with very few orders may show extreme rates."
    )


    # Regional performance

    section_title("Regional & Product Performance")

    state_data = (
        filtered_df.groupby("customer_state")
        .agg(
            Orders=("order_id", "count"),
            Average_Duration=(
                "delivery_duration", "mean"
            ),
            Late_Rate=(
                "delivery_delay",
                lambda x: (x > 0).mean() * 100
            )
        )
        .reset_index()
    )

    category_data = (
        filtered_df[
            ~filtered_df["product_category"].isin(
                ["Unknown", "Multiple Categories"]
            )
        ]
        .groupby("product_category")
        .agg(
            Orders=("order_id", "count"),
            Late_Rate=(
                "delivery_delay",
                lambda x: (x > 0).mean() * 100
            )
        )
        .reset_index()
    )

    d3, d4 = st.columns(2)

    with d3:

        top_states = (
            state_data.nlargest(
                10,
                "Average_Duration"
            )
            .sort_values("Average_Duration")
        )

        fig7 = px.bar(
            top_states,
            x="Average_Duration",
            y="customer_state",
            orientation="h",
            title="Longest Delivery Duration by State",
            text="Average_Duration",
            custom_data=["Orders"]
        )

        fig7.update_traces(
            marker_color=BLUE,
            texttemplate="%{text:.2f}",
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "State: %{y}<br>"
                "Average: %{x:.2f} days<br>"
                "Orders: %{customdata[0]:,}"
                "<extra></extra>"
            )
        )

        fig7 = style_chart(fig7, 450)

        fig7.update_layout(
            xaxis_title="Average Delivery Days",
            yaxis_title="State",
            xaxis_range=[
                0,
                top_states["Average_Duration"].max()
                * 1.25
            ]
        )

        st.plotly_chart(
            fig7,
            width="stretch"
        )

    with d4:

        minimum_orders = st.selectbox(
            "Minimum orders per category",
            [100, 50, 30, 10, 1],
            key="category_minimum"
        )

        top_delays = (
            category_data[
                category_data["Orders"] >= minimum_orders
            ]
            .nlargest(10, "Late_Rate")
            .sort_values("Late_Rate")
        )

        if not top_delays.empty:

            fig8 = px.bar(
                top_delays,
                x="Late_Rate",
                y="product_category",
                orientation="h",
                title="Highest Delay Rates by Category",
                text="Late_Rate",
                custom_data=["Orders"]
            )

            fig8.update_traces(
                marker_color=ORANGE,
                texttemplate="%{text:.2f}%",
                textposition="outside",
                cliponaxis=False,
                hovertemplate=(
                    "%{y}<br>"
                    "Late Rate: %{x:.2f}%<br>"
                    "Orders: %{customdata[0]:,}"
                    "<extra></extra>"
                )
            )

            fig8 = style_chart(fig8, 375)

            fig8.update_layout(
                xaxis_title="Late Delivery Rate (%)",
                yaxis_title=None,
                yaxis=dict(automargin=True),
                xaxis_range=[
                    0,
                    max(
                        top_delays["Late_Rate"].max()
                        * 1.35,
                        1
                    )
                ]
            )

            st.plotly_chart(
                fig8,
                width="stretch"
            )

        else:

            st.info(
                "No categories meet the minimum order "
                "requirement. Select a lower threshold."
            )


    # Delivery duration histogram

    section_title("Delivery Duration Distribution")

    fig9 = px.histogram(
        filtered_df,
        x="delivery_duration",
        nbins=60,
        title="Distribution of Delivery Duration",
        color_discrete_sequence=[TEAL]
    )

    fig9.add_vline(
        x=avg_delivery,
        line_dash="dash",
        line_color=RED,
        annotation_text=f"Mean: {avg_delivery:.2f} days"
    )

    fig9 = style_chart(fig9)

    fig9.update_layout(
        xaxis_title="Delivery Duration (Days)",
        yaxis_title="Number of Orders",
        bargap=0.05
    )

    st.plotly_chart(
        fig9,
        width="stretch"
    )


# ==================================================
# 11. CUSTOMER SATISFACTION PAGE
# ==================================================

elif page == "Customer Satisfaction":

    page_header(
        "Customer Satisfaction",
        "Explore customer ratings and delivery experience."
    )

    if reviewed_df.empty:

        st.info(
            "No reviewed orders are available. "
            "Please adjust your filters."
        )

        st.stop()

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        kpi_card(
            "Total Reviews",
            f"{total_reviews:,}",
            "Reviewed orders",
            TEAL
        )

    with c2:

        kpi_card(
            "Average Rating",
            f"{avg_rating:.2f}",
            "Out of 5 stars",
            BLUE
        )

    with c3:

        kpi_card(
            "High Satisfaction",
            f"{high_satisfaction:.2f}%",
            "4 and 5-star reviews",
            GREEN
        )

    with c4:

        kpi_card(
            "Low Satisfaction",
            f"{low_satisfaction:.2f}%",
            "1 and 2-star reviews",
            RED
        )


    # Satisfaction distribution

    section_title("Customer Experience Analysis")

    s1, s2 = st.columns(2)

    with s1:

        satisfaction_counts = (
            reviewed_df["satisfaction_level"]
            .value_counts()
            .reset_index()
        )

        satisfaction_counts.columns = [
            "Satisfaction",
            "Orders"
        ]

        fig10 = px.pie(
            satisfaction_counts,
            names="Satisfaction",
            values="Orders",
            color="Satisfaction",
            hole=0.60,
            title="Customer Satisfaction Distribution",
            color_discrete_map={
                "High": TEAL,
                "Moderate": ORANGE,
                "Low": RED
            }
        )

        fig10 = style_chart(fig10, 430)

        fig10.update_traces(
            textinfo="percent+label",
            hovertemplate=(
                "%{label}<br>"
                "Orders: %{value:,}<br>"
                "Percentage: %{percent}"
                "<extra></extra>"
            )
        )

        fig10.update_layout(
            legend=dict(
                orientation="h",
                y=-0.1
            ),
            annotations=[
                dict(
                    text=f"<b>{avg_rating:.2f}</b><br>Rating",
                    x=0.5,
                    y=0.5,
                    font_size=17,
                    showarrow=False
                )
            ]
        )

        st.plotly_chart(
            fig10,
            width="stretch"
        )


    # Satisfaction by delivery status

    with s2:

        satisfaction_table = pd.crosstab(
            reviewed_df["delivery_status"],
            reviewed_df["satisfaction_level"],
            normalize="index"
        ) * 100

        available_status = [
            status for status in
            ["Early", "On-time", "Late"]
            if status in satisfaction_table.index
        ]

        satisfaction_table = (
            satisfaction_table.reindex(
                index=available_status,
                columns=["High", "Moderate", "Low"],
                fill_value=0
            )
        )

        fig11 = go.Figure()

        for level, color in [
            ("High", TEAL),
            ("Moderate", ORANGE),
            ("Low", RED)
        ]:

            values = satisfaction_table[level]

            fig11.add_trace(
                go.Bar(
                    name=level,
                    x=satisfaction_table.index,
                    y=values,
                    marker_color=color,
                    text=[
                        f"{v:.1f}%" if v >= 6 else ""
                        for v in values
                    ],
                    textposition="inside",
                    hovertemplate=(
                        f"{level} Satisfaction"
                        "<br>%{x}: %{y:.2f}%"
                        "<extra></extra>"
                    )
                )
            )

        fig11.update_layout(
            title="Satisfaction by Delivery Status",
            barmode="stack",
            xaxis_title="Delivery Status",
            yaxis_title="Reviewed Orders (%)",
            yaxis_range=[0, 100],
            legend=dict(
                orientation="h",
                y=-0.23
            )
        )

        fig11 = style_chart(fig11, 430)

        st.plotly_chart(
            fig11,
            width="stretch"
        )


    # Customer rating and delivery analysis

    section_title("Delivery & Customer Ratings")

    s3, s4 = st.columns(2)

    with s3:

        delay_groups = (
            reviewed_df.groupby("delivery_delay")
            .agg(
                Average_Rating=(
                    "review_score", "mean"
                ),
                Orders=("order_id", "count")
            )
            .reset_index()
        )

        minimum_group = st.selectbox(
            "Minimum orders per delay group",
            [30, 20, 10, 5, 1],
            key="delay_group_min"
        )

        delay_groups = delay_groups[
            delay_groups["Orders"] >= minimum_group
        ]

        if not delay_groups.empty:

            fig12 = px.scatter(
                delay_groups,
                x="delivery_delay",
                y="Average_Rating",
                title="Delivery Delay vs Average Rating",
                custom_data=["Orders"]
            )

            fig12.update_traces(
                marker=dict(
                    color=TEAL,
                    size=10,
                    opacity=0.8
                ),
                hovertemplate=(
                    "Delay: %{x} days<br>"
                    "Rating: %{y:.2f}<br>"
                    "Orders: %{customdata[0]:,}"
                    "<extra></extra>"
                )
            )

            fig12.add_vline(
                x=0,
                line_dash="dash",
                line_color=RED
            )

            fig12 = style_chart(fig12, 370)

            fig12.update_layout(
                xaxis_title="Delivery Delay (Days)",
                yaxis_title="Average Rating",
                yaxis_range=[0.8, 5.2]
            )

            st.plotly_chart(
                fig12,
                width="stretch"
            )

        else:

            st.info(
                "Select a lower minimum order threshold."
            )


    # Delivery duration box plot

    with s4:

        box_data = reviewed_df.copy()

        box_data["Rating"] = (
            box_data["review_score"]
            .astype(int)
            .astype(str)
        )

        fig13 = px.box(
            box_data,
            x="Rating",
            y="delivery_duration",
            color="Rating",
            category_orders={
                "Rating": ["1", "2", "3", "4", "5"]
            },
            color_discrete_map={
                "1": RED,
                "2": "#F97316",
                "3": "#FBBF24",
                "4": "#65A30D",
                "5": TEAL
            },
            points=False,
            title="Delivery Duration by Review Score"
        )

        fig13 = style_chart(fig13, 445)

        fig13.update_layout(
            xaxis_title="Review Score",
            yaxis_title="Delivery Duration (Days)",
            showlegend=False
        )

        st.plotly_chart(
            fig13,
            width="stretch"
        )


    # Freight cost analysis

    section_title("Freight Cost & Customer Ratings")

    freight_data = reviewed_df.copy()

    freight_data["Freight_Group"] = pd.cut(
        freight_data["total_freight"],
        bins=[-1, 0, 20, 50, 100, np.inf],
        labels=[
            "Free Shipping",
            "0–20 BRL",
            "20–50 BRL",
            "50–100 BRL",
            "Above 100 BRL"
        ]
    )

    freight_ratings = (
        freight_data.groupby(
            "Freight_Group",
            observed=True
        )
        .agg(
            Average_Rating=("review_score", "mean"),
            Orders=("order_id", "count")
        )
        .reset_index()
    )

    fig14 = px.bar(
        freight_ratings,
        x="Freight_Group",
        y="Average_Rating",
        text="Average_Rating",
        title="Average Rating by Freight Cost",
        custom_data=["Orders"]
    )

    fig14.update_traces(
        marker_color=TEAL,
        texttemplate="%{text:.2f}",
        textposition="outside",
        hovertemplate=(
            "%{x}<br>"
            "Rating: %{y:.2f}<br>"
            "Orders: %{customdata[0]:,}"
            "<extra></extra>"
        )
    )

    fig14 = style_chart(fig14)

    fig14.update_layout(
        xaxis_title="Freight Cost Range",
        yaxis_title="Average Rating",
        yaxis_range=[0, 5.5]
    )

    st.plotly_chart(
        fig14,
        width="stretch"
    )


# ==================================================
# 12. BUSINESS INSIGHTS PAGE
# ==================================================

elif page == "Business Insights":

    page_header(
        "Business Insights",
        "Key findings and recommendations for decision-making."
    )

    section_title("Performance Summary")

    b1, b2, b3, b4 = st.columns(4)

    with b1:

        kpi_card(
            "Total Orders",
            f"{total_orders:,}",
            "Selected orders",
            TEAL
        )

    with b2:

        kpi_card(
            "Late Orders",
            f"{late_orders_count:,}",
            "Orders requiring attention",
            RED
        )

    with b3:

        kpi_card(
            "Average Freight",
            f"{avg_freight:.2f}",
            "Brazilian Real (BRL)",
            BLUE
        )

    with b4:

        kpi_card(
            "Low Satisfaction",
            format_value(
                low_satisfaction,
                suffix="%"
            ),
            "1 and 2-star reviews",
            ORANGE
        )


    # Delivery insights

    section_title("Data-Driven Findings")

    early_review = reviewed_df[
        reviewed_df["delivery_status"] == "Early"
    ]

    late_review = reviewed_df[
        reviewed_df["delivery_status"] == "Late"
    ]

    if not early_review.empty and not late_review.empty:

        early_rating = early_review["review_score"].mean()

        late_rating = late_review["review_score"].mean()

        rating_gap = early_rating - late_rating

        insight_box(
            "01 — Delivery Reliability",
            f"""
            Early deliveries received an average rating of
            <b>{early_rating:.2f}</b>, while late deliveries
            received <b>{late_rating:.2f}</b>.
            The difference (early minus late) is
            <b>{rating_gap:+.2f} rating points</b>.
            <br><br>
            <b>Recommendation</b><br>
            Monitor delayed shipments and introduce
            early customer notifications.
            """
        )

    else:

        st.info(
            "Select both early and late deliveries "
            "with available reviews to compare ratings."
        )


    # Regional insights

    regional_risk = (
        filtered_df.groupby("customer_state")
        .agg(
            Total_Orders=("order_id", "count"),
            Average_Duration=(
                "delivery_duration", "mean"
            ),
            Late_Orders=(
                "delivery_delay",
                lambda x: (x > 0).sum()
            ),
            Average_Rating=(
                "review_score", "mean"
            )
        )
        .reset_index()
    )

    regional_risk["Delay Rate (%)"] = (
        regional_risk["Late_Orders"]
        / regional_risk["Total_Orders"] * 100
    )

    if late_orders_count > 0:

        most_late_state = regional_risk.loc[
            regional_risk["Late_Orders"].idxmax()
        ]

        insight_box(
            "02 — Regional Logistics",
            f"""
            Within the selected data,
            <b>{most_late_state['customer_state']}</b>
            recorded the highest number of late orders,
            with <b>{int(most_late_state['Late_Orders']):,}</b>
            delayed deliveries.
            Its delay rate was
            <b>{most_late_state['Delay Rate (%)']:.2f}%</b>.
            <br><br>
            <b>Recommendation</b><br>
            Review regional delivery capacity, transportation
            routes and logistics provider performance.
            """
        )

    else:

        insight_box(
            "02 — Regional Logistics",
            "No late orders were found in the selected data."
        )


    # Freight cost insights

    expensive_freight = (
        filtered_df["total_freight"]
        > filtered_df["total_price"]
    ).sum()

    expensive_percentage = (
        expensive_freight / total_orders * 100
    )

    insight_box(
        "03 — Shipping Cost Management",
        f"""
        The average freight cost was
        <b>BRL {avg_freight:.2f}</b>.
        A total of <b>{expensive_freight:,}</b> orders
        ({expensive_percentage:.2f}%) had shipping
        costs higher than their product prices.
        <br><br>
        <b>Recommendation</b><br>
        Investigate expensive shipping routes and consider
        targeted shipping discounts where financially suitable.
        """
    )


    # Severe delay insights

    severe_delays = filtered_df[
        filtered_df["delivery_delay"] > 14
    ]

    severe_count = len(severe_delays)

    insight_box(
        "04 — Serious Delivery Delays",
        f"""
        A total of <b>{severe_count:,}</b> selected orders
        arrived more than 14 days after the estimated
        delivery date.
        <br><br>
        <b>Recommendation</b><br>
        Introduce priority customer support for serious
        delays and investigate recurring logistics problems.
        """
    )


    # Regional risk table

    section_title("Regional Performance Ranking")

    regional_risk = regional_risk.sort_values(
        "Late_Orders",
        ascending=False
    )

    regional_risk = regional_risk.rename(
        columns={
            "customer_state": "State",
            "Total_Orders": "Total Orders",
            "Average_Duration": "Average Days",
            "Late_Orders": "Late Orders",
            "Average_Rating": "Average Rating"
        }
    )

    st.dataframe(
        regional_risk.round(2),
        width="stretch",
        hide_index=True
    )


    # Correlation heatmap

    section_title("Correlation Analysis")

    correlation_columns = [
        "delivery_duration",
        "delivery_delay",
        "total_price",
        "total_freight",
        "total_order_value",
        "item_count",
        "review_score"
    ]

    if (
        len(reviewed_df) >= 30
        and reviewed_df["review_score"].nunique() > 1
    ):

        corr_data = reviewed_df[
            correlation_columns
        ].copy()

        corr_data.columns = [
            "Delivery Duration",
            "Delivery Delay",
            "Product Price",
            "Freight Cost",
            "Order Value",
            "Item Count",
            "Review Score"
        ]

        corr_matrix = corr_data.corr(
            method="spearman"
        )

        fig15 = px.imshow(
            corr_matrix,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            aspect="auto",
            title="Spearman Correlation Matrix"
        )

        fig15 = style_chart(fig15, 540)

        fig15.update_layout(
            xaxis_tickangle=-30,
            coloraxis_colorbar=dict(
                title="Correlation"
            )
        )

        st.plotly_chart(
            fig15,
            width="stretch"
        )

        st.caption(
            "Negative values indicate an inverse relationship. "
            "Blank cells represent undefined correlations. "
            "Correlation does not establish causation."
        )

    else:

        st.info(
            "At least 30 reviewed orders and multiple "
            "rating levels are required for this chart."
        )


    # Data quality and limitations

    section_title("Data Quality & Limitations")

    missing_reviews = total_orders - total_reviews

    st.html(f"""
    <div class="note-box">

        <b>Dataset Source</b><br>
        Brazilian E-Commerce Public Dataset by Olist,
        published on Kaggle.
        <br><br>

        <b>Selected Data</b><br>
        {total_orders:,} delivered orders and
        {total_reviews:,} reviewed orders.
        <br><br>

        <b>Missing Reviews</b><br>
        {missing_reviews:,} orders have no available
        customer ratings. These orders are excluded
        from satisfaction calculations.
        <br><br>

        <b>Analysis Limitations</b><br>
        Customer satisfaction may also depend on product
        quality, seller behaviour and customer service.
        The observed relationships cannot establish causation.
        Filter selections and small sample sizes may
        influence the results.

    </div>
    """)


# ==================================================
# 13. SAMPLE SIZE WARNING
# ==================================================

if total_orders < 30:

    st.warning(
        "Small sample size. "
        "Interpret these results with caution."
    )

elif 0 < total_reviews < 30:

    st.warning(
        "Fewer than 30 customer reviews are available. "
        "Interpret satisfaction results with caution."
    )


# ==================================================
# 14. DATA DOWNLOAD
# ==================================================

st.divider()

with st.expander("View & Download Selected Data"):

    display_columns = [
        "order_year_month",
        "customer_state",
        "product_category",
        "delivery_duration",
        "delivery_delay",
        "delivery_status",
        "total_price",
        "total_freight",
        "review_score",
        "satisfaction_level"
    ]

    export_df = filtered_df[display_columns].copy()

    st.dataframe(
        export_df.head(100).round(2),
        width="stretch",
        hide_index=True
    )

    st.caption(
        f"Showing up to 100 of {total_orders:,} "
        "selected orders."
    )

    st.download_button(
        label="Download Filtered Data (CSV)",
        data=export_df.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="olist_filtered_data.csv",
        mime="text/csv",
        width="stretch"
    )


# ==================================================
# 15. FOOTER
# ==================================================

st.html("""
<div class="footer">
    Olist E-Commerce Analytics
    &nbsp; | &nbsp;
    CCS3133 Information Visualisation
    &nbsp; | &nbsp;
    Brazilian E-Commerce Dataset
</div>
""")
