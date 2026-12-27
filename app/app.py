import streamlit as st
import plotly.express as px
import pandas as pd

from database.queries import (
    get_overview_metrics,
    get_monthly_revenue,
    get_top_products_by_revenue,
    get_country_revenue,
    get_top_customers_by_revenue,
    get_filter_options,
    get_rfm_data,
    get_product_performance,
    detect_transaction_anomalies
)


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="E-Commerce Sales Analytics",
    page_icon="📊",
    layout="wide"
)


# ============================================================
# 2. CUSTOM DASHBOARD STYLING
# ============================================================

st.markdown("""
<style>

/* ---------------- GLOBAL DESIGN SYSTEM ---------------- */

:root {
    --page-bg: #F5F7FB;
    --surface: #FFFFFF;
    --surface-muted: #F8FAFC;
    --navy: #14213D;
    --navy-soft: #243B64;
    --blue: #356AE6;
    --blue-hover: #2455C7;
    --text-primary: #17243B;
    --text-secondary: #64748B;
    --border: #E5EAF2;
    --shadow: 0 4px 18px rgba(20, 33, 61, 0.045);
    --radius: 14px;
}

.stApp {
    background: var(--page-bg);
    color: var(--text-primary);
    font-family: "Inter", "Segoe UI", sans-serif;
}

/* ---------------- MAIN CONTENT ---------------- */

.block-container {
    max-width: 1540px;
    padding: 2rem 2.6rem 3rem 2.6rem;
}

h1, h2, h3 {
    color: var(--navy) !important;
    letter-spacing: -0.45px;
}

h1 {
    font-weight: 750 !important;
}

h2, h3 {
    font-weight: 700 !important;
}

p, label {
    color: var(--text-secondary);
}

/* ---------------- SIDEBAR ---------------- */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #111D35 0%,
        #192B4B 100%
    );
    border-right: 1px solid #263B5E;
}

[data-testid="stSidebar"] * {
    color: #E8EEF8;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #B8C6DA !important;
}

[data-testid="stSidebar"] hr {
    border-color: #344966 !important;
}


/* Sidebar date picker */
[data-testid="stSidebar"] [data-testid="stDateInput"] input,
[data-testid="stSidebar"] [data-testid="stDateInput"] button,
[data-testid="stSidebar"] [data-testid="stDateInput"] button * {
    background-color: #FFFFFF !important;
    color: #17243B !important;
    -webkit-text-fill-color: #17243B !important;
    opacity: 1 !important;
}

/* Sidebar country dropdown */
[data-testid="stSidebar"] [data-baseweb="select"] {
    background-color: #FFFFFF !important;
    border-radius: 9px !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] *,
[data-testid="stSidebar"] [data-baseweb="select"] input {
    color: #17243B !important;
    -webkit-text-fill-color: #17243B !important;
    opacity: 1 !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] {
    background: #FFFFFF;
    border-radius: 9px;
}

[data-testid="stSidebar"] [data-baseweb="select"] * {
    color: #17243B !important;
}

/* ---------------- KPI CARDS ---------------- */

[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px 20px 18px 20px;
    box-shadow: var(--shadow);
    transition: border-color 160ms ease, box-shadow 160ms ease,
                transform 160ms ease;
}

[data-testid="stMetric"]:hover {
    border-color: #B9CCF4;
    box-shadow: 0 8px 24px rgba(20, 33, 61, 0.075);
    transform: translateY(-2px);
}

[data-testid="stMetricLabel"] {
    color: var(--text-secondary) !important;
    font-size: 0.86rem !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: var(--navy) !important;
    font-size: 1.7rem !important;
    font-weight: 750 !important;
}

/* ---------------- CHART SURFACES ---------------- */

[data-testid="stPlotlyChart"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 10px;
    box-shadow: var(--shadow);
}

/* ---------------- TABLES ---------------- */

[data-testid="stDataFrame"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
}

/* ---------------- INPUTS ---------------- */

[data-testid="stSelectbox"] [data-baseweb="select"],
[data-testid="stMultiSelect"] [data-baseweb="select"] {
    border-radius: 9px;
}

/* ---------------- BUTTONS ---------------- */

.stButton > button {
    background: var(--blue);
    color: #FFFFFF;
    border: 1px solid var(--blue);
    border-radius: 9px;
    font-weight: 600;
    transition: background 150ms ease, transform 150ms ease;
}

.stButton > button:hover {
    background: var(--blue-hover);
    border-color: var(--blue-hover);
    color: #FFFFFF;
    transform: translateY(-1px);
}

/* ---------------- DIVIDERS ---------------- */

hr {
    border-color: var(--border) !important;
}

/* ---------------- RESPONSIVE LAYOUT ---------------- */

@media (max-width: 900px) {
    .block-container {
        padding: 1.4rem 1.2rem 2rem 1.2rem;
    }
}

@media (max-width: 600px) {
    .block-container {
        padding: 1rem 0.8rem 1.5rem 0.8rem;
    }

    [data-testid="stMetric"] {
        padding: 14px;
    }

    [data-testid="stMetricValue"] {
        font-size: 1.35rem !important;
    }
}

</style>
""", unsafe_allow_html=True)

# ============================================================
# 3. SIDEBAR BRANDING
# ============================================================
st.sidebar.markdown("""
<div style="padding: 12px 0 18px 0;">
    <div style="
        color: #8FB5FF;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 2px;
        margin-bottom: 9px;
    ">
        BUSINESS INTELLIGENCE
    </div>
    <div style="
        color: #FFFFFF;
        font-size: 21px;
        font-weight: 750;
        letter-spacing: -0.5px;
        line-height: 1.3;
    ">
        Sales Intelligence
    </div>
    <div style="
        color: #AFC0D8;
        font-size: 11px;
        margin-top: 5px;
    ">
        E-Commerce Analytics
    </div>
</div>
""", unsafe_allow_html=True)

st.sidebar.divider()

# ============================================================
# 4. RETRIEVE FILTER OPTIONS FROM DATABASE
# ============================================================

filter_options = get_filter_options()

# Stop safely if the database has no usable sales data
if (
    filter_options["min_date"] is None
    or filter_options["max_date"] is None
    or not filter_options["countries"]
):
    st.error(
        "No sales data is available. "
        "Please build the database before launching the dashboard."
    )
    st.stop()


# ============================================================
# 5. DASHBOARD FILTERS
# ============================================================

st.sidebar.subheader("Dashboard Filters")

# Date range filter
selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(
        filter_options["min_date"],
        filter_options["max_date"]
    ),
    min_value=filter_options["min_date"],
    max_value=filter_options["max_date"]
)

# Country filter
selected_country = st.sidebar.selectbox(
    "Select Country",
    options=["All Countries"] + filter_options["countries"]
)

st.sidebar.divider()


# ============================================================
# 6. DATASET INFORMATION
# ============================================================

st.sidebar.subheader("Dataset Information")

st.sidebar.write("Online Retail II")
st.sidebar.write("December 2009 – December 2011")

st.sidebar.caption(
    "Source: UCI Machine Learning Repository"
)


# ============================================================
# 7. PROCESS SELECTED FILTERS
# ============================================================

# Validate that the database contains a usable date range
min_date = filter_options["min_date"]
max_date = filter_options["max_date"]

if min_date is None or max_date is None:
    st.error(
        "Unable to determine the dataset date range. "
        "Please rebuild the database and try again."
    )
    st.stop()

# Validate the selected date range
if (
    isinstance(selected_dates, (tuple, list))
    and len(selected_dates) == 2
    and selected_dates[0] is not None
    and selected_dates[1] is not None
):

    start_date, end_date = selected_dates

else:

    start_date = min_date
    end_date = max_date

# Ensure the start date is not after the end date
if start_date > end_date:

    st.sidebar.warning(
        "Invalid date range. Showing the complete date range instead."
    )

    start_date = min_date
    end_date = max_date

# Convert dates into strings for SQL queries
start_date = start_date.isoformat()
end_date = end_date.isoformat()

# Handle the selected country
if selected_country == "All Countries":
    country_filter = None
else:
    country_filter = selected_country

# ============================================================
# 8. LOAD FILTERED DATA FROM DATABASE
# ============================================================

metrics = get_overview_metrics(
    start_date,
    end_date,
    country_filter
)


monthly_data = get_monthly_revenue(
    start_date,
    end_date,
    country_filter
)


# Calculate month-over-month revenue changes

# Sort the data chronologically
monthly_data = monthly_data.sort_values(
    "Month"
).reset_index(drop=True)

# Convert Month into a monthly PeriodIndex
monthly_data["Month"] = pd.PeriodIndex(
    monthly_data["Month"],
    freq="M"
)

# Insert missing calendar months
monthly_data = (
    monthly_data
    .set_index("Month")
    .asfreq("M")
)

# Compare each month with the immediately preceding calendar month
monthly_data["previous_month_revenue"] = (
    monthly_data["monthly_revenue"].shift(1)
)

monthly_data["revenue_change"] = (
    monthly_data["monthly_revenue"]
    - monthly_data["previous_month_revenue"]
)

monthly_data["revenue_change_pct"] = (
    monthly_data["monthly_revenue"]
    .pct_change(fill_method=None)
    .mul(100)
)

# Convert the month index back into a readable string
monthly_data["Month"] = monthly_data.index.astype(str)

monthly_data = monthly_data.reset_index(drop=True)

product_data = get_top_products_by_revenue(
    start_date=start_date,
    end_date=end_date,
    country=country_filter
)

# Retrieve complete product performance data
product_performance = get_product_performance(
    start_date=start_date,
    end_date=end_date,
    country=country_filter
)

anomaly_data, anomaly_thresholds = detect_transaction_anomalies(
    start_date=start_date,
    end_date=end_date,
    country=country_filter
)
country_data = get_country_revenue(
    start_date=start_date,
    end_date=end_date,
    country=None
)

customer_data = get_top_customers_by_revenue(
    start_date=start_date,
    end_date=end_date,
    country=country_filter
)

# Retrieve customer RFM data
rfm_data = get_rfm_data(
    start_date=start_date,
    end_date=end_date,
    country=country_filter
)


# ============================================================
# 9. DASHBOARD HEADER
# ============================================================

st.markdown("""
<div style="
    background: linear-gradient(120deg, #14213D 0%, #243B64 100%);
    padding: 28px 32px;
    border-radius: 16px;
    margin-bottom: 22px;
">
    <div style="
        color: #93C5FD;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 8px;
    ">
        BUSINESS INTELLIGENCE
    </div>
    <div style="
        color: #FFFFFF;
        font-size: 30px;
        font-weight: 750;
        letter-spacing: -0.7px;
        line-height: 1.3;
    ">
        E-Commerce Sales Intelligence
    </div>
    <div style="
        color: #D8E2F1;
        font-size: 14px;
        margin-top: 8px;
    ">
        Monitor revenue, understand customer behaviour and explore product performance.
    </div>
</div>
""", unsafe_allow_html=True)

# Display currently selected filters
st.caption(
    f"Showing data from {start_date} to {end_date} | "
    f"Country: {selected_country}"
)


# ============================================================
# 10. BUSINESS OVERVIEW / KPI METRICS
# ============================================================



# KPI metrics
st.markdown("## Business Overview")
st.caption("A snapshot of sales performance for the selected period.")

# Safely convert database values into numbers
def safe_number(value):
    if value is None or pd.isna(value):
        return 0

    return float(value)


total_revenue = safe_number(metrics["total_revenue"])
total_orders = safe_number(metrics["total_orders"])
total_customers = safe_number(metrics["total_customers"])
total_items_sold = safe_number(metrics["total_items_sold"])
average_order_value = safe_number(metrics["average_order_value"])


# ============================================================
# DISPLAY KPI CARDS
# ============================================================

kpi_data = [
    (
        "Total Sales Revenue",
        f"£{total_revenue / 1_000_000:.2f}M",
        "Recorded sales revenue. This is not profit."
    ),
    (
        "Total Orders",
        f"{total_orders:,.0f}",
        "Number of distinct invoices."
    ),
    (
        "Identified Customers",
        f"{total_customers:,.0f}",
        "Customers with an available Customer ID."
    ),
    (
        "Items Sold",
        f"{total_items_sold:,.0f}",
        "Total quantity across filtered transactions."
    ),
    (
        "Average Order Value",
        f"£{average_order_value:,.2f}",
        "Recorded revenue divided by distinct invoices."
    )
]

# First row: three KPI cards
first_row = st.columns(3, gap="medium")

for column, item in zip(first_row, kpi_data[:3]):
    with column:
        st.metric(
            label=item[0],
            value=item[1],
            help=item[2],
            border=True
        )

# Second row: two KPI cards
second_row = st.columns([0.5, 1, 1, 0.5], gap="medium")
for column, item in zip(
    [second_row[1], second_row[2]],
    kpi_data[3:]
):
    with column:
        st.metric(
            label=item[0],
            value=item[1],
            help=item[2],
            border=True
        )


# ============================================================
# MONTHLY REVENUE TREND
# ============================================================

st.subheader("Monthly Revenue Trend")

st.caption(
    "December 2011 is a partial month (data ends on 9 December). "
    "Compare it with other months cautiously."
)

if not monthly_data.empty:

    # --------------------------------------------------------
    # MONTHLY REVENUE LINE CHART
    # --------------------------------------------------------

    monthly_chart = px.line(
        monthly_data,
        x="Month",
        y="monthly_revenue",
        markers=True,
        custom_data=["revenue_change_pct"],
        labels={
            "Month": "Month",
            "monthly_revenue": "Revenue",
            "revenue_change_pct": "Revenue Growth"
        }
    )

    monthly_chart.update_traces(
        line=dict(
            color="#315FA8",
            width=3
        ),
        marker=dict(
            size=7,
            color="#315FA8",
            line=dict(
                color="#FFFFFF",
                width=1.5
            )
        ),
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Revenue: £%{y:,.2f}<br>"
            "Monthly Growth: %{customdata[0]:.2f}%"
            "<extra></extra>"
        )
    )

    monthly_chart.update_layout(
        template="plotly_white",
        height=420,
        hovermode="x unified",
        showlegend=False,
        margin=dict(
            l=20,
            r=20,
            t=30,
            b=40
        ),
        font=dict(
            family="Arial",
            size=12,
            color="#263449"
        ),
        xaxis=dict(
            title="",
            showgrid=False,
            tickangle=-30
        ),
        yaxis=dict(
            title="Revenue (£)",
            tickprefix="£",
            tickformat=",.0f",
            showgrid=True,
            gridcolor="#E9EDF3",
            zeroline=False
        )
    )

    st.plotly_chart(
        monthly_chart,
        width="stretch",
        config={"displayModeBar": False}
    )

    # --------------------------------------------------------
    # MONTH-OVER-MONTH REVENUE GROWTH
    # --------------------------------------------------------

    st.subheader("Monthly Revenue Growth")

    growth_data = monthly_data.dropna(
        subset=["revenue_change_pct"]
    ).copy()

    if not growth_data.empty:

        growth_data["growth_direction"] = growth_data[
            "revenue_change_pct"
        ].apply(
            lambda value: "Increase" if value >= 0 else "Decrease"
        )

        growth_chart = px.bar(
            growth_data,
            x="Month",
            y="revenue_change_pct",
            color="growth_direction",
            color_discrete_map={
                "Increase": "#269B79",
                "Decrease": "#D65B65"
            },
            labels={
                "Month": "Month",
                "revenue_change_pct": "Revenue Growth (%)",
                "growth_direction": "Performance"
            }
        )

        growth_chart.update_traces(
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Revenue Growth: %{y:.2f}%"
                "<extra></extra>"
            )
        )

        growth_chart.add_hline(
            y=0,
            line_dash="dash",
            line_color="#8792A2",
            line_width=1
        )

        growth_chart.update_layout(
            template="plotly_white",
            height=380,
            showlegend=False,
            margin=dict(
                l=20,
                r=20,
                t=30,
                b=40
            ),
            font=dict(
                family="Arial",
                size=12,
                color="#263449"
            ),
            xaxis=dict(
                title="",
                showgrid=False,
                tickangle=-30
            ),
            yaxis=dict(
                title="Revenue Growth (%)",
                ticksuffix="%",
                showgrid=True,
                gridcolor="#E9EDF3",
                zeroline=False
            )
        )

        st.plotly_chart(
            growth_chart,
            width="stretch",
            config={"displayModeBar": False}
        )

    else:

        st.info(
            "Not enough monthly data to calculate revenue growth."
        )

else:

    st.info(
        "No monthly revenue data available for these filters."
    )



# ============================================================
# 12. PRODUCT AND COUNTRY ANALYSIS
# ============================================================

product_col, country_col = st.columns(2, gap="large")

# ------------------------------------------------------------
# TOP PRODUCTS BY REVENUE
# ------------------------------------------------------------

with product_col:

    st.subheader("Top 10 Products by Revenue")

    if not product_data.empty:

        top_10_products = (
            product_data
            .nlargest(10, "total_revenue")
            .sort_values("total_revenue", ascending=True)
            .copy()
        )

        product_chart = px.bar(
            top_10_products,
            x="total_revenue",
            y="Description",
            orientation="h",
            labels={
                "total_revenue": "Revenue (£)",
                "Description": "Product"
            }
        )

        product_chart.update_traces(
            marker_color="#315FA8",
            marker_line_width=0,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Revenue: £%{x:,.2f}"
                "<extra></extra>"
            )
        )

        product_chart.update_layout(
            template="plotly_white",
            height=430,
            showlegend=False,
            margin=dict(l=10, r=20, t=25, b=40),
            font=dict(
                family="Arial",
                size=11,
                color="#263449"
            ),
            xaxis=dict(
                title="Revenue (£)",
                tickprefix="£",
                tickformat=",.0f",
                showgrid=True,
                gridcolor="#E9EDF3",
                zeroline=False
            ),
            yaxis=dict(
                title="",
                showgrid=False,
                automargin=True
            )
        )

        st.plotly_chart(
            product_chart,
            width="stretch",
            config={"displayModeBar": False}
        )

    else:

        st.info("No product data available for these filters.")


# ------------------------------------------------------------
# TOP COUNTRIES BY REVENUE
# ------------------------------------------------------------

with country_col:

    st.subheader("Top 10 Countries by Revenue")

    if not country_data.empty:

        top_10_countries = (
            country_data
            .head(10)
            .sort_values("total_revenue", ascending=True)
            .copy()
        )

        country_chart = px.bar(
            top_10_countries,
            x="total_revenue",
            y="Country",
            orientation="h",
            labels={
                "total_revenue": "Revenue (£)",
                "Country": "Country"
            }
        )

        country_chart.update_traces(
            marker_color="#269B79",
            marker_line_width=0,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Revenue: £%{x:,.2f}"
                "<extra></extra>"
            )
        )

        country_chart.update_layout(
            template="plotly_white",
            height=430,
            showlegend=False,
            margin=dict(l=10, r=20, t=25, b=40),
            font=dict(
                family="Arial",
                size=11,
                color="#263449"
            ),
            xaxis=dict(
                title="Revenue (£)",
                tickprefix="£",
                tickformat=",.0f",
                showgrid=True,
                gridcolor="#E9EDF3",
                zeroline=False
            ),
            yaxis=dict(
                title="",
                showgrid=False,
                automargin=True
            )
        )

        st.plotly_chart(
            country_chart,
            width="stretch",
            config={"displayModeBar": False}
        )

    else:

        st.info(
            "No country data available for these filters."
        )

# ============================================================
# AUTOMATED BUSINESS INSIGHTS
# ============================================================

st.subheader("Automated Business Insights")

if not monthly_data.empty:

    # Exclude months with missing revenue
    available_months = monthly_data.dropna(
        subset=["monthly_revenue"]
    ).copy()

    if not available_months.empty:

        # 1. Month with the highest revenue
        highest_revenue_month = available_months.loc[
            available_months["monthly_revenue"].idxmax()
        ]

        # 2. Average revenue across months with available data
        average_monthly_revenue = available_months[
            "monthly_revenue"
        ].mean()

        # 3. Identify valid month-over-month growth values
        valid_growth = monthly_data.dropna(
            subset=["revenue_change_pct"]
        ).copy()

        # Remove infinite growth percentages
        valid_growth = valid_growth[
            valid_growth["revenue_change_pct"].apply(
                lambda value: pd.notna(value)
                and value not in [float("inf"), float("-inf")]
            )
        ]

        st.markdown("### Key Findings")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.info(
                f"**Highest Revenue Month**\n\n"
                f"{highest_revenue_month['Month']} generated "
                f"£{highest_revenue_month['monthly_revenue']:,.2f} "
                f"in revenue."
            )

        with col2:
            st.info(
                f"**Average Revenue per Available Month**\n\n"
                f"The average revenue across months with available "
                f"data was £{average_monthly_revenue:,.2f}."
            )

        with col3:

            if not valid_growth.empty:

                strongest_growth = valid_growth.loc[
                    valid_growth["revenue_change_pct"].idxmax()
                ]

                growth_value = strongest_growth["revenue_change_pct"]

                if growth_value > 0:

                    growth_message = (
                        f"{strongest_growth['Month']} recorded the "
                        f"largest month-over-month increase at "
                        f"{growth_value:.2f}%."
                    )

                elif growth_value < 0:

                    growth_message = (
                        f"{strongest_growth['Month']} had the smallest "
                        f"month-over-month decline at "
                        f"{growth_value:.2f}%. No positive growth "
                        f"was recorded in the selected period."
                    )

                else:

                    growth_message = (
                        f"{strongest_growth['Month']} recorded "
                        f"0% month-over-month growth."
                    )

                st.info(
                    f"**Revenue Growth Insight**\n\n{growth_message}"
                )

            else:

                st.info(
                    "Not enough consecutive monthly data to calculate "
                    "revenue growth."
                )

    else:

        st.info(
            "No monthly revenue values are available for the selected filters."
        )

else:

    st.info(
        "No monthly revenue data is available for the selected filters. "
        "Try selecting a different date range or country."
    )

# ============================================================
# CUSTOMER INTELLIGENCE - RFM ANALYSIS
# ============================================================

st.subheader("Customer Intelligence")
st.markdown("### RFM Customer Segmentation")

if not rfm_data.empty:

    # --------------------------------------------------------
    # CUSTOMER SEGMENT METRICS
    # --------------------------------------------------------

    champions_count = (
        rfm_data["segment"] == "Champions"
    ).sum()

    at_risk_count = (
        rfm_data["segment"] == "At Risk"
    ).sum()

    potential_loyalists_count = (
        rfm_data["segment"] == "Potential Loyalists"
    ).sum()

    total_identified_customers = len(rfm_data)

    metric1, metric2, metric3 = st.columns(3, gap="medium")

    with metric1:
        st.metric(
            "Champions",
            f"{champions_count:,}",
            help="Customers with strong recency, frequency and monetary scores.",
            border=True
        )

    with metric2:
        st.metric(
            "At-Risk Customers",
            f"{at_risk_count:,}",
            help="Previously active customers who have not purchased recently.",
            border=True
        )

    with metric3:
        st.metric(
            "Potential Loyalists",
            f"{potential_loyalists_count:,}",
            help="Recent customers with potential to develop repeat-purchase behaviour.",
            border=True
        )

    st.caption(
        f"Analysis covers {total_identified_customers:,} identified customers "
        "within the selected filters."
    )

    # --------------------------------------------------------
    # CUSTOMER SEGMENT DISTRIBUTION
    # --------------------------------------------------------

    segment_data = (
        rfm_data["segment"]
        .value_counts()
        .rename_axis("Customer Segment")
        .reset_index(name="Customers")
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:

        segment_chart = px.pie(
            segment_data,
            names="Customer Segment",
            values="Customers",
            hole=0.58,
            color_discrete_sequence=[
                "#315FA8",
                "#269B79",
                "#E5A443",
                "#D65B65",
                "#8172B3",
                "#6B879F"
            ]
        )

        segment_chart.update_traces(
            textposition="inside",
            textinfo="percent",
            textfont=dict(
                size=12,
                color="white"
            ),
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Customers: %{value:,}<br>"
                "Share: %{percent}"
                "<extra></extra>"
            )
        )

        segment_chart.update_layout(
            template="plotly_white",
            title="Customer Segment Distribution",
            height=400,
            margin=dict(l=15, r=15, t=55, b=20),
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.08,
                xanchor="center",
                x=0.5
            )
        )

        st.plotly_chart(
            segment_chart,
            width="stretch",
            config={"displayModeBar": False}
        )

    with col2:

        segment_bar_data = segment_data.sort_values(
            "Customers",
            ascending=True
        )

        segment_bar = px.bar(
            segment_bar_data,
            x="Customers",
            y="Customer Segment",
            orientation="h",
            text="Customers",
            color="Customer Segment",
            color_discrete_sequence=[
                "#315FA8",
                "#269B79",
                "#E5A443",
                "#D65B65",
                "#8172B3",
                "#6B879F"
            ]
        )

        segment_bar.update_traces(
            texttemplate="%{text:,}",
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Customers: %{x:,}"
                "<extra></extra>"
            )
        )

        segment_bar.update_layout(
            template="plotly_white",
            title="Customers by Segment",
            height=400,
            showlegend=False,
            margin=dict(l=15, r=45, t=55, b=35),
            xaxis=dict(
                title="Number of Customers",
                showgrid=True,
                gridcolor="#E9EDF3",
                zeroline=False
            ),
            yaxis=dict(
                title="",
                showgrid=False,
                automargin=True
            )
        )

        st.plotly_chart(
            segment_bar,
            width="stretch",
            config={"displayModeBar": False}
        )

    # --------------------------------------------------------
    # CUSTOMER-LEVEL RFM DETAILS
    # --------------------------------------------------------

    st.markdown("### Customer RFM Details")

    available_segments = sorted(
        rfm_data["segment"].dropna().unique().tolist()
    )

    selected_segment = st.selectbox(
        "Filter customers by segment",
        options=["All Segments"] + available_segments,
        help="Select a customer segment to inspect its individual customers."
    )

    if selected_segment == "All Segments":
        filtered_rfm_data = rfm_data.copy()
    else:
        filtered_rfm_data = rfm_data[
            rfm_data["segment"] == selected_segment
        ].copy()

    st.caption(
        f"Showing {len(filtered_rfm_data):,} of "
        f"{len(rfm_data):,} identified customers."
    )

    st.dataframe(
        filtered_rfm_data[
            [
                "customer_id",
                "recency",
                "frequency",
                "monetary",
                "RFM_score",
                "segment"
            ]
        ].sort_values(
            "monetary",
            ascending=False
        ),
        width="stretch",
        hide_index=True,
        column_config={
            "customer_id": st.column_config.NumberColumn(
                "Customer ID",
                format="%d"
            ),
            "recency": st.column_config.NumberColumn(
                "Recency (Days)",
                help="Days since the customer's last purchase."
            ),
            "frequency": st.column_config.NumberColumn(
                "Frequency",
                help="Number of distinct invoices."
            ),
            "monetary": st.column_config.NumberColumn(
                "Monetary Value (£)",
                format="£%.2f",
                help="Total recorded revenue generated by the customer."
            ),
            "RFM_score": st.column_config.TextColumn(
                "RFM Score"
            ),
            "segment": st.column_config.TextColumn(
                "Customer Segment"
            )
        }
    )

    # --------------------------------------------------------
    # RECOMMENDED BUSINESS ACTIONS
    # --------------------------------------------------------

    recommendations = {
        "Champions": "Reward your best customers with exclusive offers, early access and loyalty benefits.",
        "Loyal Customers": "Encourage repeat purchases through loyalty points, bundles and personalised recommendations.",
        "Potential Loyalists": "Use targeted promotions and product recommendations to encourage repeat purchases.",
        "At Risk": "Launch re-engagement campaigns with personalised offers to bring these customers back.",
        "Lost Customers": "Test win-back campaigns and discounts, while monitoring whether customers respond.",
        "Need Attention": "Monitor purchasing behaviour and use relevant offers to encourage another purchase."
    }

    with st.expander("View recommended business actions"):

        for segment, recommendation in recommendations.items():

            count = (
                rfm_data["segment"] == segment
            ).sum()

            if count > 0:
                st.markdown(
                    f"**{segment} — {count:,} customers**"
                )
                st.write(recommendation)

else:

    st.info(
        "No identified customer data available for the selected filters."
    )

# ============================================================
# 13. CUSTOMER ANALYSIS
# ============================================================

st.divider()

st.subheader("Top 10 Customers by Revenue")


if not customer_data.empty:

    st.dataframe(
        customer_data,
        width="stretch",
        hide_index=True
    )

else:

    st.info(
        "No identified customer data available for these filters."
    )


# ============================================================
# PRODUCT INTELLIGENCE
# ============================================================

st.divider()
st.header("Product Intelligence")

st.caption(
    "Explore product revenue, sales volume and order performance."
)

if not product_performance.empty:

    # --------------------------------------------------------
    # KEY PRODUCT METRICS
    # --------------------------------------------------------

    top_revenue_product = product_performance.loc[
        product_performance["total_revenue"].idxmax()
    ]

    top_quantity_product = product_performance.loc[
        product_performance["total_quantity_sold"].idxmax()
    ]

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        st.metric(
            "Products Analysed",
            f"{len(product_performance):,}",
            help="Number of distinct products in the selected data.",
            border=True
        )

    with col2:
        st.metric(
            "Total Product Revenue",
            f"£{product_performance['total_revenue'].sum():,.2f}",
            help="Combined recorded revenue across the analysed products. This is not profit.",
            border=True
        )

    with col3:
        st.metric(
            "Total Units Sold",
            f"{product_performance['total_quantity_sold'].sum():,.0f}",
            help="Combined quantity sold across the analysed products.",
            border=True
        )

    # --------------------------------------------------------
    # PRODUCT PERFORMANCE HIGHLIGHTS
    # --------------------------------------------------------

    st.markdown("### Product Performance Highlights")

    highlight1, highlight2 = st.columns(2, gap="medium")

    with highlight1:
        st.metric(
            "Highest Revenue Product",
            f"£{top_revenue_product['total_revenue']:,.2f}",
            help=f"Product: {top_revenue_product['Description']}"
        )

    with highlight2:
        st.metric(
            "Highest Quantity Product",
            f"{top_quantity_product['total_quantity_sold']:,.0f} units",
            help=f"Product: {top_quantity_product['Description']}"
        )
    # --------------------------------------------------------
    # PRODUCT PERFORMANCE CHARTS
    # --------------------------------------------------------

    revenue_tab, quantity_tab = st.tabs(
        ["Top Products by Revenue", "Top Products by Quantity"]
    )

    with revenue_tab:

        top_revenue = (
            product_performance
            .nlargest(10, "total_revenue")
            .sort_values("total_revenue", ascending=True)
            .copy()
        )

        fig_revenue = px.bar(
            top_revenue,
            x="total_revenue",
            y="Description",
            orientation="h",
            labels={
                "total_revenue": "Revenue (£)",
                "Description": "Product",
                "total_quantity_sold": "Units Sold",
                "total_orders": "Orders"
            },
            hover_data={
                "total_revenue": ":,.2f",
                "total_quantity_sold": ":,.0f",
                "total_orders": ":,.0f"
            }
        )

        fig_revenue.update_traces(
            marker_color="#315FA8",
            marker_line_width=0,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Revenue: £%{x:,.2f}<br>"
                "<extra></extra>"
            )
        )

        fig_revenue.update_layout(
            template="plotly_white",
            height=450,
            showlegend=False,
            margin=dict(l=10, r=25, t=25, b=40),
            xaxis=dict(
                title="Revenue (£)",
                tickprefix="£",
                tickformat=",.0f",
                showgrid=True,
                gridcolor="#E9EDF3",
                zeroline=False
            ),
            yaxis=dict(
                title="",
                showgrid=False,
                automargin=True
            )
        )

        st.plotly_chart(
            fig_revenue,
            width="stretch",
            config={"displayModeBar": False}
        )

    with quantity_tab:

        top_quantity = (
            product_performance
            .nlargest(10, "total_quantity_sold")
            .sort_values("total_quantity_sold", ascending=True)
            .copy()
        )

        fig_quantity = px.bar(
            top_quantity,
            x="total_quantity_sold",
            y="Description",
            orientation="h",
            labels={
                "total_quantity_sold": "Quantity Sold",
                "Description": "Product",
                "total_revenue": "Revenue (£)",
                "total_orders": "Orders"
            },
            hover_data={
                "total_revenue": ":,.2f",
                "total_quantity_sold": ":,.0f",
                "total_orders": ":,.0f"
            }
        )

        fig_quantity.update_traces(
            marker_color="#269B79",
            marker_line_width=0,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Quantity Sold: %{x:,.0f} units<br>"
                "<extra></extra>"
            )
        )

        fig_quantity.update_layout(
            template="plotly_white",
            height=450,
            showlegend=False,
            margin=dict(l=10, r=25, t=25, b=40),
            xaxis=dict(
                title="Quantity Sold",
                tickformat=",.0f",
                showgrid=True,
                gridcolor="#E9EDF3",
                zeroline=False
            ),
            yaxis=dict(
                title="",
                showgrid=False,
                automargin=True
            )
        )

        st.plotly_chart(
            fig_quantity,
            width="stretch",
            config={"displayModeBar": False}
        )

    # --------------------------------------------------------
    # COMPLETE PRODUCT PERFORMANCE TABLE
    # --------------------------------------------------------

    st.markdown("### Product Performance Details")

    st.dataframe(
        product_performance.sort_values(
            "total_revenue",
            ascending=False
        ).reset_index(drop=True),
        width="stretch",
        hide_index=True,
        column_config={
            "Description": st.column_config.TextColumn(
                "Product"
            ),
            "total_revenue": st.column_config.NumberColumn(
                "Total Revenue (£)",
                format="£%.2f"
            ),
            "total_quantity_sold": st.column_config.NumberColumn(
                "Units Sold",
                format="%d"
            ),
            "total_orders": st.column_config.NumberColumn(
                "Total Orders",
                format="%d"
            )
        }
    )

else:

    st.info(
        "No product data available for the selected filters."
    )



# ============================================================
# SALES ANOMALY DETECTION
# ============================================================

st.divider()
st.header("Sales Anomaly Detection")

st.caption(
    "Identify unusual transaction patterns using the "
    "Interquartile Range (IQR) method."
)

if not anomaly_data.empty:

    flagged_data = anomaly_data[
        anomaly_data["is_anomaly"]
    ].copy()

    single_count = (
        anomaly_data["anomaly_severity"] == "Single Pattern"
    ).sum()

    multiple_count = (
        anomaly_data["anomaly_severity"] == "Multiple Patterns"
    ).sum()

    insufficient_count = (
        anomaly_data["anomaly_severity"] == "Insufficient Data"
    ).sum()

    # --------------------------------------------------------
    # ANOMALY SUMMARY METRICS
    # --------------------------------------------------------

    col1, col2, col3, col4 = st.columns(4, gap="medium")

    with col1:
        st.metric(
            "Transactions Analysed",
            f"{len(anomaly_data):,}",
            border=True
        )

    with col2:
        st.metric(
            "Flagged Transactions",
            f"{len(flagged_data):,}",
            border=True,
            help="Transactions exceeding at least one IQR threshold."
        )

    with col3:
        st.metric(
            "Single Pattern",
            f"{single_count:,}",
            border=True,
            help="Transactions exceeding one statistical threshold."
        )

    with col4:
        st.metric(
            "Multiple Patterns",
            f"{multiple_count:,}",
            border=True,
            help="Transactions exceeding two or more statistical thresholds."
        )

    # --------------------------------------------------------
    # INSUFFICIENT DATA HANDLING
    # --------------------------------------------------------

    if insufficient_count > 0:

        st.info(
            "Insufficient data for reliable anomaly detection. "
            "At least 5 transactions are required for IQR analysis. "
            "Available transactions are shown without anomaly classifications."
        )

        st.dataframe(
            anomaly_data[
                [
                    "Invoice",
                    "invoice_date",
                    "Country",
                    "total_quantity",
                    "total_revenue",
                    "product_lines",
                    "anomaly_severity"
                ]
            ],
            width="stretch",
            hide_index=True
        )

    else:

        # ----------------------------------------------------
        # VISUAL ANOMALY INVESTIGATION
        # ----------------------------------------------------

        st.markdown("### Visual Anomaly Investigation")

        scatter_data = anomaly_data.copy()

        scatter_data["Transaction Type"] = (
            scatter_data["is_anomaly"]
            .map({
                True: "Flagged Transaction",
                False: "Normal Transaction"
            })
        )

        scale_option = st.radio(
            "Chart scale",
            options=["Linear", "Logarithmic"],
            horizontal=True,
            help=(
                "Logarithmic scaling helps compare transactions "
                "with very different revenue and quantity values."
            )
        )

        scatter_chart = px.scatter(
            scatter_data,
            x="total_quantity",
            y="total_revenue",
            color="Transaction Type",
            color_discrete_map={
                "Normal Transaction": "#315FA8",
                "Flagged Transaction": "#D65B65"
            },
            hover_data=[
                "Invoice",
                "Country",
                "invoice_date",
                "product_lines",
                "anomaly_severity",
                "anomaly_reason"
            ],
            labels={
                "total_quantity": "Transaction Quantity",
                "total_revenue": "Transaction Revenue (£)"
            },
            opacity=0.7
        )

        scatter_chart.update_traces(
            marker=dict(size=7),
            hovertemplate=(
                "<b>Invoice:</b> %{customdata[0]}<br>"
                "<b>Quantity:</b> %{x:,.0f}<br>"
                "<b>Revenue:</b> £%{y:,.2f}"
                "<extra></extra>"
            )
        )

        scatter_chart.update_layout(
            template="plotly_white",
            height=480,
            title="Transaction Revenue vs Quantity",
            margin=dict(l=20, r=20, t=55, b=40),
            font=dict(
                family="Arial",
                size=12,
                color="#263449"
            ),
            xaxis=dict(
                title="Transaction Quantity",
                showgrid=True,
                gridcolor="#E9EDF3",
                zeroline=False
            ),
            yaxis=dict(
                title="Transaction Revenue (£)",
                tickprefix="£",
                showgrid=True,
                gridcolor="#E9EDF3",
                zeroline=False
            ),
            legend_title="Classification"
        )

        if scale_option == "Logarithmic":
            scatter_chart.update_xaxes(type="log")
            scatter_chart.update_yaxes(type="log")

        st.plotly_chart(
            scatter_chart,
            width="stretch",
            config={"displayModeBar": False}
        )

        # ----------------------------------------------------
        # TRANSACTION CLASSIFICATION
        # ----------------------------------------------------

        st.markdown("### Transaction Classification")

        severity_counts = (
            anomaly_data["anomaly_severity"]
            .value_counts()
            .rename_axis("Severity")
            .reset_index(name="Transactions")
        )

        fig_severity = px.pie(
            severity_counts,
            names="Severity",
            values="Transactions",
            hole=0.58,
            color="Severity",
            color_discrete_map={
                "Normal": "#315FA8",
                "Single Pattern": "#E5A443",
                "Multiple Patterns": "#D65B65"
            }
        )

        fig_severity.update_traces(
            textposition="inside",
            textinfo="percent",
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Transactions: %{value:,}<br>"
                "Share: %{percent}"
                "<extra></extra>"
            )
        )

        fig_severity.update_layout(
            template="plotly_white",
            title="Distribution of Transaction Patterns",
            height=390,
            margin=dict(l=20, r=20, t=55, b=30),
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.08,
                xanchor="center",
                x=0.5
            )
        )

        st.plotly_chart(
            fig_severity,
            width="stretch",
            config={"displayModeBar": False}
        )

        # ----------------------------------------------------
        # DETECTION THRESHOLDS
        # ----------------------------------------------------

        st.markdown("### Detection Thresholds")

        threshold_data = pd.DataFrame([
            {
                "Metric": "Transaction Revenue (£)",
                "Upper Threshold": round(
                    anomaly_thresholds["total_revenue"]["upper_bound"], 2
                )
            },
            {
                "Metric": "Transaction Quantity",
                "Upper Threshold": round(
                    anomaly_thresholds["total_quantity"]["upper_bound"], 2
                )
            },
            {
                "Metric": "Product Lines",
                "Upper Threshold": round(
                    anomaly_thresholds["product_lines"]["upper_bound"], 2
                )
            }
        ])

        st.dataframe(
            threshold_data,
            width="stretch",
            hide_index=True,
            column_config={
                "Metric": st.column_config.TextColumn("Metric"),
                "Upper Threshold": st.column_config.NumberColumn(
                    "Upper Threshold",
                    format="%,.2f"
                )
            }
        )

        # ----------------------------------------------------
        # FLAGGED TRANSACTION INVESTIGATION
        # ----------------------------------------------------

        st.markdown("### Investigate Flagged Transactions")

        if not flagged_data.empty:

            severity_filter = st.selectbox(
                "Filter by anomaly severity",
                options=[
                    "All",
                    "Single Pattern",
                    "Multiple Patterns"
                ]
            )

            if severity_filter != "All":

                display_data = flagged_data[
                    flagged_data["anomaly_severity"] == severity_filter
                ].copy()

            else:

                display_data = flagged_data.copy()

            display_data = display_data.sort_values(
                "total_revenue",
                ascending=False
            )

            st.caption(
                f"Showing {len(display_data):,} flagged transactions."
            )

            st.dataframe(
                display_data[
                    [
                        "Invoice",
                        "invoice_date",
                        "Country",
                        "total_quantity",
                        "total_revenue",
                        "product_lines",
                        "anomaly_severity",
                        "anomaly_reason"
                    ]
                ],
                width="stretch",
                hide_index=True,
                column_config={
                    "total_revenue": st.column_config.NumberColumn(
                        "Transaction Revenue (£)",
                        format="£%.2f"
                    ),
                    "total_quantity": st.column_config.NumberColumn(
                        "Quantity",
                        format="%d"
                    ),
                    "product_lines": st.column_config.NumberColumn(
                        "Product Lines",
                        format="%d"
                    )
                }
            )

        else:

            st.success(
                "No unusual transactions detected for these filters."
            )

else:

    st.info(
        "No transaction data available for the selected filters."
    )

st.caption(
    "Methodology: Transactions are flagged when revenue, quantity, "
    "or product-line count exceeds its IQR upper bound. "
    "Statistical outliers are not necessarily errors or fraudulent transactions. "
    "IQR analysis requires at least five transactions."
)


# ============================================================
# 14. FOOTER
# ============================================================

st.divider()

st.caption(
    "Dataset: UCI Online Retail II | "
    "Revenue represents filtered positive-sales transactions, "
    "not net revenue or profit."
)
 