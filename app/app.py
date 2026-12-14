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
    /* Main page */
    .stApp {
        background-color: #F5F7FB;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* Main heading */
    h1 {
        color: #14213D;
        font-weight: 750;
    }

    h2, h3 {
        color: #243B64;
    }

/* Sidebar background */
[data-testid="stSidebar"] {
    background-color: #14213D;
}

/* Sidebar headings, labels and normal text */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #FFFFFF;
}

/* Date picker */
[data-testid="stSidebar"] [data-testid="stDateInput"] input {
    background-color: #FFFFFF !important;
    color: #14213D !important;
    -webkit-text-fill-color: #14213D !important;
    opacity: 1 !important;
    font-weight: 500 !important;
}

/* Country dropdown */
[data-testid="stSidebar"] [data-baseweb="select"] input,
[data-testid="stSidebar"] [data-baseweb="select"] [role="combobox"] {
    color: #14213D !important;
    -webkit-text-fill-color: #14213D !important;
    background-color: #FFFFFF !important;
}
/* Country dropdown */
[data-testid="stSidebar"] [data-baseweb="select"] * {
    color: #14213D !important;
}

    /* KPI cards */
    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E5EAF2;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(20, 33, 61, 0.05);
    }

    [data-testid="stMetricLabel"] {
        color: #64748B;
    }

    [data-testid="stMetricValue"] {
        color: #14213D;
        font-weight: 700;
    }

    /* Dividers */
    hr {
        border-color: #E2E8F0;
    }

</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. SIDEBAR BRANDING
# ============================================================

st.sidebar.title("📊 SALES INTELLIGENCE")
st.sidebar.caption("E-Commerce Analytics Platform")

st.sidebar.divider()


# ============================================================
# 4. RETRIEVE FILTER OPTIONS FROM DATABASE
# ============================================================

filter_options = get_filter_options()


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

# Handle the selected date range
if len(selected_dates) == 2:

    start_date = selected_dates[0]
    end_date = selected_dates[1]

else:

    start_date = filter_options["min_date"]
    end_date = filter_options["max_date"]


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
monthly_data = monthly_data.sort_values("Month").reset_index(drop=True)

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
    start_date,
    end_date,
    country_filter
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
# 9. DASHBOARD TITLE
# ============================================================

st.title("E-Commerce Sales Analytics Dashboard")

st.caption(
    "Explore sales performance, products and customers."
)


# Display currently selected filters
st.caption(
    f"Showing data from {start_date} to {end_date} | "
    f"Country: {selected_country}"
)


# ============================================================
# 10. BUSINESS OVERVIEW / KPI METRICS
# ============================================================


# KPI metrics
st.subheader("Business Overview")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Total Revenue",
    f"£{metrics['total_revenue'] / 1_000_000:.2f}M"
)

col2.metric(
    "Total Orders",
    f"{metrics['total_orders']:,.0f}"
)

col3.metric(
    "Identified Customers",
    f"{metrics['total_customers']:,.0f}"
)

col4.metric(
    "Items Sold",
    f"{metrics['total_items_sold']:,.0f}"
)

col5.metric(
    "Average Order Value",
    f"£{metrics['average_order_value']:,.2f}"
)

st.divider()


# ============================================================
# MONTHLY REVENUE TREND
# ============================================================

st.subheader("Monthly Revenue Trend")

if not monthly_data.empty:

    monthly_chart = px.line(
        monthly_data,
        x="Month",
        y="monthly_revenue",
        markers=True,
        title="Monthly Revenue and Growth",
        labels={
            "Month": "Month",
            "monthly_revenue": "Revenue (£)",
            "revenue_change_pct": "Revenue Growth (%)"
        },
        custom_data=["revenue_change_pct"]
    )

    monthly_chart.update_traces(
        hovertemplate=(
            "<b>Month:</b> %{x}<br>"
            "<b>Revenue:</b> £%{y:,.2f}<br>"
            "<b>Growth:</b> %{customdata[0]:.2f}%"
            "<extra></extra>"
        )
    )

    monthly_chart.update_layout(
        hovermode="x unified",
        yaxis_title="Revenue (£)",
        xaxis_title="Month"
    )

    st.plotly_chart(
        monthly_chart,
        width="stretch"
    )

else:

    st.info("No monthly revenue data available for these filters.")


# ============================================================
# 12. PRODUCT AND COUNTRY ANALYSIS
# ============================================================

col1, col2 = st.columns(2)


# ------------------------------------------------------------
# TOP PRODUCTS BY REVENUE
# ------------------------------------------------------------

with col1:

    st.subheader("Top 10 Products by Revenue")

    if not product_data.empty:

        product_chart = px.bar(
            product_data.sort_values(
                "total_revenue",
                ascending=True
            ),
            x="total_revenue",
            y="Description",
            orientation="h",
            labels={
                "total_revenue": "Revenue (£)",
                "Description": "Product"
            }
        )

        st.plotly_chart(
            product_chart,
            width="stretch"
        )

    else:

        st.info(
            "No product data available for these filters."
        )


# ============================================================
# AUTOMATED BUSINESS INSIGHTS
# ============================================================

st.subheader("Automated Business Insights")

if not monthly_data.empty:

    # 1. Month with the highest revenue
    highest_revenue_month = monthly_data.loc[
        monthly_data["monthly_revenue"].idxmax()
    ]

    # 2. Average monthly revenue
    average_monthly_revenue = monthly_data["monthly_revenue"].mean()

    # 3. Strongest month-over-month growth
    valid_growth = monthly_data.dropna(
        subset=["revenue_change_pct"]
    )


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
        f"**Average Monthly Revenue**\n\n"
        f"The average monthly revenue was "
        f"£{average_monthly_revenue:,.2f}."
    )

with col3:
    if not valid_growth.empty:
        strongest_growth = valid_growth.loc[
            valid_growth["revenue_change_pct"].idxmax()
        ]

        growth_message = (
            f"{strongest_growth['Month']} recorded the "
            f"strongest month-over-month growth at "
            f"{strongest_growth['revenue_change_pct']:.2f}%."
        )

        st.info(
            f"**Revenue Growth Insight**\n\n{growth_message}"
        )
    else:
        st.info("Not enough data to calculate revenue growth.")


# ============================================================
# CUSTOMER INTELLIGENCE - RFM ANALYSIS
# ============================================================

st.subheader("Customer Intelligence")
st.markdown("### RFM Customer Segmentation")

if not rfm_data.empty:

    # Segment distribution
    segment_data = (
        rfm_data["segment"]
        .value_counts()
        .reset_index()
    )

    segment_data.columns = ["Customer Segment", "Customers"]

    col1, col2 = st.columns([1, 1])

    with col1:
        segment_chart = px.pie(
            segment_data,
            names="Customer Segment",
            values="Customers",
            title="Customer Segment Distribution",
            hole=0.45
        )

        segment_chart.update_traces(
            textposition="inside",
            textinfo="percent+label"
        )

        st.plotly_chart(
            segment_chart,
            width="stretch"
        )

    with col2:
        segment_bar = px.bar(
            segment_data.sort_values(
                "Customers",
                ascending=True
            ),
            x="Customers",
            y="Customer Segment",
            orientation="h",
            title="Customers by Segment",
            text="Customers"
        )

        segment_bar.update_layout(
            xaxis_title="Number of Customers",
            yaxis_title="Customer Segment"
        )

        st.plotly_chart(
            segment_bar,
            width="stretch"
        )

    # Customer-level RFM table
    st.markdown("### Customer RFM Details")

    st.dataframe(
        rfm_data[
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
        hide_index=True
    )


    # Customer segment recommendations
    st.markdown("### Recommended Business Actions")

    recommendations = {
        "Champions": "Reward your best customers with exclusive offers, early access and loyalty benefits.",
        "Loyal Customers": "Encourage repeat purchases through loyalty points, bundles and personalised recommendations.",
        "Potential Loyalists": "Use targeted promotions and product recommendations to encourage repeat purchases.",
        "At Risk": "Launch re-engagement campaigns with personalised offers to bring these customers back.",
        "Lost Customers": "Test win-back campaigns and discounts, while monitoring whether customers respond.",
        "Need Attention": "Monitor purchasing behaviour and use relevant offers to encourage another purchase."
    }

    for segment, recommendation in recommendations.items():
        count = (rfm_data["segment"] == segment).sum()

        if count > 0:
            st.markdown(
                f"**{segment} ({count:,} customers):** "
                f"{recommendation}"
            )

else:
    st.info("No identified customer data available for the selected filters.")


# ------------------------------------------------------------
# TOP COUNTRIES BY REVENUE
# ------------------------------------------------------------

with col2:

    st.subheader("Top 10 Countries by Revenue")

    if not country_data.empty:

        country_chart = px.bar(
            country_data.head(10).sort_values(
                "total_revenue",
                ascending=True
            ),
            x="total_revenue",
            y="Country",
            orientation="h",
            labels={
                "total_revenue": "Revenue (£)",
                "Country": "Country"
            }
        )

        st.plotly_chart(
            country_chart,
            width="stretch"
        )

    else:

        st.info(
            "No country data available for these filters."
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

# PRODUCT INTELLIGENCE
st.markdown("---")
st.header("📦 Product Intelligence")
st.caption("Explore product revenue, sales volume and order performance.")

if not product_performance.empty:

    # Key product insights
    top_revenue_product = product_performance.loc[
        product_performance["total_revenue"].idxmax()
    ]

    top_quantity_product = product_performance.loc[
        product_performance["total_quantity_sold"].idxmax()
    ]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Products Analysed",
        f"{len(product_performance):,}"
    )

    col2.metric(
        "Total Product Revenue",
        f"£{product_performance['total_revenue'].sum():,.2f}"
    )

    col3.metric(
        "Total Units Sold",
        f"{product_performance['total_quantity_sold'].sum():,}"
    )

    st.markdown("### Product Performance Highlights")

    st.write(
        f"**Highest Revenue Product:** "
        f"{top_revenue_product['Description']} "
        f"(£{top_revenue_product['total_revenue']:,.2f})"
    )

    st.write(
        f"**Highest Quantity Product:** "
        f"{top_quantity_product['Description']} "
        f"({top_quantity_product['total_quantity_sold']:,.0f} units)"
    )

    # Top 10 products by revenue and quantity
    revenue_tab, quantity_tab = st.tabs(
        ["Top Products by Revenue", "Top Products by Quantity"]
    )

    with revenue_tab:
        top_revenue = product_performance.nlargest(
            10, "total_revenue"
        ).sort_values("total_revenue")

        fig_revenue = px.bar(
            top_revenue,
            x="total_revenue",
            y="Description",
            orientation="h",
            title="Top 10 Products by Revenue",
            labels={
                "total_revenue": "Revenue (£)",
                "Description": "Product"
            },
            hover_data=["total_quantity_sold", "total_orders"]
        )

        st.plotly_chart(fig_revenue, width="stretch")

    with quantity_tab:
        top_quantity = product_performance.nlargest(
            10, "total_quantity_sold"
        ).sort_values("total_quantity_sold")

        fig_quantity = px.bar(
            top_quantity,
            x="total_quantity_sold",
            y="Description",
            orientation="h",
            title="Top 10 Products by Quantity Sold",
            labels={
                "total_quantity_sold": "Quantity Sold",
                "Description": "Product"
            },
            hover_data=["total_revenue", "total_orders"]
        )

        st.plotly_chart(fig_quantity, width="stretch")

    # Complete product performance table
    st.markdown("### Product Performance Details")

    st.dataframe(
        product_performance.sort_values(
            "total_revenue", ascending=False
        ).reset_index(drop=True),
        width="stretch",
        hide_index=True
    )

else:
    st.info("No product data available for the selected filters.")


# ============================================================
# SALES ANOMALY DETECTION
# ============================================================

st.divider()
st.header("🚨 Sales Anomaly Detection")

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

    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Transactions Analysed",
        f"{len(anomaly_data):,}"
    )

    col2.metric(
        "Flagged Transactions",
        f"{len(flagged_data):,}"
    )

    col3.metric(
        "Single Pattern",
        f"{single_count:,}"
    )

    col4.metric(
        "Multiple Patterns",
        f"{multiple_count:,}"
    )

    # Severity distribution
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
        hole=0.55,
        title="Distribution of Transaction Patterns"
    )

    st.plotly_chart(
        fig_severity,
        width="stretch"
    )

    # Detection thresholds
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
        hide_index=True
    )

    # Transaction investigation
    st.markdown("### Investigate Flagged Transactions")

    if not flagged_data.empty:

        severity_filter = st.selectbox(
            "Filter by anomaly severity",
            ["All", "Single Pattern", "Multiple Patterns"]
        )

        if severity_filter != "All":
            display_data = flagged_data[
                flagged_data["anomaly_severity"] == severity_filter
            ]
        else:
            display_data = flagged_data

        display_data = display_data.sort_values(
            "total_revenue",
            ascending=False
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
            hide_index=True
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
    "Statistical outliers are not necessarily errors or fraudulent transactions."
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
 