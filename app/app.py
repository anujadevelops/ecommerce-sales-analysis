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

from database.bootstrap import ensure_database_available

# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="E-Commerce Sales Analytics",
    page_icon="📊",
    layout="wide"
)


st.markdown("""
<style>

/* ==========================================
   1. GLOBAL DESIGN SYSTEM
========================================== */

:root {
    --page-bg: #F1F4FC;
    --surface: #FFFFFF;
    --navy: #14213D;
    --blue: #4169E1;
    --violet: #7656D6;
    --teal: #0D9B83;
    --orange: #E99A3B;
    --coral: #E36B78;
    --text-primary: #192844;
    --text-secondary: #687790;
    --border: #E3E9F4;
    --shadow: 0 6px 22px rgba(29, 48, 85, 0.065);
    --radius: 16px;
}

.stApp {
    background:
        radial-gradient(
            circle at 8% 0%,
            rgba(65, 105, 225, 0.11),
            transparent 27%
        ),
        radial-gradient(
            circle at 95% 8%,
            rgba(118, 86, 214, 0.09),
            transparent 25%
        ),
        var(--page-bg);
    color: var(--text-primary);
    font-family: "Inter", "Segoe UI", sans-serif;
}

.block-container {
    max-width: 1600px;
    padding: 2rem 2.6rem 3rem 2.6rem;
}

/* ==========================================
   2. TYPOGRAPHY
========================================== */

h1, h2, h3 {
    color: var(--navy) !important;
    letter-spacing: -0.55px;
}

h1 {
    font-size: 2.25rem !important;
    font-weight: 800 !important;
}

h2 {
    font-size: 1.55rem !important;
    font-weight: 750 !important;
}

h3 {
    font-size: 1.18rem !important;
    font-weight: 700 !important;
}

p, label {
    color: var(--text-secondary);
}


/* ==========================================
   3. SIDEBAR
========================================== */

[data-testid="stSidebar"] {
    background: linear-gradient(
        165deg,
        #101B34 0%,
        #192D53 55%,
        #293D70 100%
    ) !important;

    border-right: 1px solid #344970;
}

/* Sidebar headings and descriptive text */

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #B9C7E1 !important;
}

[data-testid="stSidebar"] hr {
    border-color: #405477 !important;
}

/* ------------------------------------------
   DATE RANGE PICKER
------------------------------------------ */

[data-testid="stSidebar"] [data-testid="stDateInput"] div[data-baseweb="input"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCE4F2 !important;
    border-radius: 9px !important;
}

[data-testid="stSidebar"] [data-testid="stDateInput"] input {
    background-color: transparent !important;
    color: #192844 !important;
    -webkit-text-fill-color: #192844 !important;
    opacity: 1 !important;
    font-weight: 550 !important;
    caret-color: #4169E1 !important;
}

[data-testid="stSidebar"] [data-testid="stDateInput"] input::placeholder {
    color: #8290A5 !important;
    -webkit-text-fill-color: #8290A5 !important;
    opacity: 1 !important;
}

[data-testid="stSidebar"] [data-testid="stDateInput"] button {
    background-color: #FFFFFF !important;
    color: #192844 !important;
    opacity: 1 !important;
}

[data-testid="stSidebar"] [data-testid="stDateInput"] button svg {
    fill: #192844 !important;
    color: #192844 !important;
    stroke: #192844 !important;
}

/* ------------------------------------------
   COUNTRY SELECTBOX
------------------------------------------ */

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] {
    background-color: #FFFFFF !important;
    border-radius: 9px !important;
    border: 1px solid #DCE4F2 !important;
}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] * {
    color: #192844 !important;
    -webkit-text-fill-color: #192844 !important;
    opacity: 1 !important;
}

[data-testid="stSidebar"] [data-testid="stSelectbox"] input {
    color: #192844 !important;
    -webkit-text-fill-color: #192844 !important;
    background-color: transparent !important;
    opacity: 1 !important;
}

[data-testid="stSidebar"] [data-testid="stSelectbox"] svg {
    fill: #53627B !important;
    color: #53627B !important;
}

/* ------------------------------------------
   DROPDOWN OPTIONS
------------------------------------------ */

[data-baseweb="popover"] [role="option"] {
    color: #192844 !important;
    background-color: #FFFFFF !important;
}

[data-baseweb="popover"] [role="option"]:hover {
    background-color: #EFF3FF !important;
    color: #3158C8 !important;
}

/* ==========================================
   4. COLOURFUL KPI CARDS
========================================== */

[data-testid="stMetric"] {
    position: relative;
    overflow: hidden;
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-top: 4px solid var(--blue);
    border-radius: var(--radius);
    padding: 21px 20px;
    min-height: 112px;
    box-shadow: var(--shadow);
    transition: transform 180ms ease, box-shadow 180ms ease,
                border-color 180ms ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 28px rgba(29, 48, 85, 0.12);
}

[data-testid="stMetricLabel"] {
    color: var(--text-secondary) !important;
    font-size: 0.86rem !important;
    font-weight: 650 !important;
}

[data-testid="stMetricValue"] {
    color: var(--navy) !important;
    font-size: 1.8rem !important;
    font-weight: 800 !important;
}

/* Different accents for cards within each row */

[data-testid="stHorizontalBlock"]
[data-testid="column"]:nth-child(1)
[data-testid="stMetric"] {
    border-top-color: var(--blue);
    background: linear-gradient(145deg, #FFFFFF, #F1F5FF);
}

[data-testid="stHorizontalBlock"]
[data-testid="column"]:nth-child(2)
[data-testid="stMetric"] {
    border-top-color: var(--violet);
    background: linear-gradient(145deg, #FFFFFF, #F7F3FF);
}

[data-testid="stHorizontalBlock"]
[data-testid="column"]:nth-child(3)
[data-testid="stMetric"] {
    border-top-color: var(--teal);
    background: linear-gradient(145deg, #FFFFFF, #EDFBF7);
}

[data-testid="stHorizontalBlock"]
[data-testid="column"]:nth-child(4)
[data-testid="stMetric"] {
    border-top-color: var(--orange);
    background: linear-gradient(145deg, #FFFFFF, #FFF8EF);
}

/* ==========================================
   5. CHART CONTAINERS
========================================== */

[data-testid="stPlotlyChart"] {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 12px;
    box-shadow: var(--shadow);
    transition: box-shadow 180ms ease,
                border-color 180ms ease;
}

[data-testid="stPlotlyChart"]:hover {
    border-color: #C7D4F4;
    box-shadow: 0 9px 25px rgba(29, 48, 85, 0.09);
}

/* ==========================================
   6. TABLES
========================================== */

[data-testid="stDataFrame"] {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
    box-shadow: var(--shadow);
}

/* ==========================================
   7. TABS
========================================== */

.stTabs [data-baseweb="tab-list"] {
    gap: 9px;
    border-bottom: 1px solid var(--border);
}

.stTabs [data-baseweb="tab"] {
    background: #E9EEFA;
    border-radius: 9px 9px 0 0;
    padding: 10px 17px;
    color: var(--text-secondary);
    font-weight: 650;
}

.stTabs [aria-selected="true"] {
    background: #E4EAFF !important;
    color: #3158C8 !important;
    border-bottom: 3px solid var(--blue) !important;
}

/* ==========================================
   8. INPUTS AND FILTERS
========================================== */

[data-testid="stSelectbox"] [data-baseweb="select"],
[data-testid="stMultiSelect"] [data-baseweb="select"] {
    border-radius: 9px;
}

[data-testid="stSelectbox"] [data-baseweb="select"]:focus-within {
    border-color: var(--blue);
    box-shadow: 0 0 0 2px rgba(65, 105, 225, 0.13);
}

/* ==========================================
   9. BUTTONS
========================================== */

.stButton > button {
    background: linear-gradient(
        110deg,
        var(--blue),
        var(--violet)
    );
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    padding: 0.55rem 1.1rem;
    font-weight: 650;
    transition: transform 160ms ease, box-shadow 160ms ease;
}

.stButton > button:hover {
    color: #FFFFFF;
    border: none;
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(65, 105, 225, 0.25);
}

/* ==========================================
   10. EXPANDERS AND STATUS MESSAGES
========================================== */

[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 12px;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

/* ==========================================
   11. DIVIDERS
========================================== */

hr {
    border-color: var(--border) !important;
    margin-top: 1.5rem;
    margin-bottom: 1.5rem;
}

/* ==========================================
   12. RESPONSIVE LAYOUT
========================================== */

@media (max-width: 900px) {
    .block-container {
        padding: 1.4rem 1.2rem 2rem;
    }
}

@media (max-width: 600px) {
    .block-container {
        padding: 1rem 0.8rem 1.5rem;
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

ensure_database_available()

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

st.markdown(
    f"""<style>
.dashboard-hero {{
    position: relative;
    overflow: hidden;
    background:
        radial-gradient(
            circle at 88% 15%,
            rgba(153, 129, 255, 0.35),
            transparent 28%
        ),
        linear-gradient(
            115deg,
            #111D38 0%,
            #233D73 58%,
            #51458E 100%
        );
    border: 1px solid rgba(255, 255, 255, 0.13);
    border-radius: 22px;
    padding: 36px 40px;
    margin-bottom: 22px;
    box-shadow: 0 14px 35px rgba(24, 39, 79, 0.19);
}}

.hero-eyebrow {{
    display: inline-block;
    color: #BFD0FF;
    background: rgba(255, 255, 255, 0.10);
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 30px;
    padding: 7px 13px;
    font-size: 10px;
    font-weight: 750;
    letter-spacing: 1.8px;
    margin-bottom: 20px;
}}

.hero-title {{
    color: #FFFFFF;
    font-size: clamp(27px, 3vw, 39px);
    font-weight: 800;
    letter-spacing: -1.1px;
    line-height: 1.25;
    margin-bottom: 12px;
}}

.hero-title span {{
    color: #AFC3FF;
}}

.hero-description {{
    color: #D4DEF3;
    font-size: 14px;
    line-height: 1.75;
    max-width: 650px;
    margin-bottom: 25px;
}}

.hero-filters {{
    display: flex;
    flex-wrap: wrap;
    gap: 11px;
}}

.hero-filter-chip {{
    display: inline-flex;
    align-items: center;
    gap: 9px;
    background: rgba(255, 255, 255, 0.10);
    border: 1px solid rgba(255, 255, 255, 0.17);
    border-radius: 9px;
    color: #F3F6FF;
    padding: 10px 14px;
    font-size: 11px;
    font-weight: 600;
}}

.hero-filter-label {{
    color: #AFC3FF;
    font-weight: 750;
    letter-spacing: 0.7px;
}}

.hero-decoration {{
    position: absolute;
    right: 9%;
    top: 50%;
    transform: translateY(-50%);
    width: 155px;
    height: 155px;
    border-radius: 50%;
    border: 1px solid rgba(255, 255, 255, 0.18);
    box-shadow:
        0 0 0 18px rgba(255, 255, 255, 0.035),
        0 0 0 37px rgba(255, 255, 255, 0.025);
    pointer-events: none;
}}

.hero-decoration::before {{
    content: "";
    position: absolute;
    width: 72px;
    height: 72px;
    top: 41px;
    left: 41px;
    border-radius: 50%;
    background: linear-gradient(135deg, #79A4FF, #9677E8);
    box-shadow: 0 0 35px rgba(121, 164, 255, 0.45);
}}

@media (max-width: 850px) {{
    .hero-decoration {{
        display: none;
    }}

    .dashboard-hero {{
        padding: 27px 23px;
    }}
}}
</style>
<div class="dashboard-hero">
<div class="hero-eyebrow">BUSINESS INTELLIGENCE &nbsp; / &nbsp; SALES ANALYTICS</div>
<div class="hero-title">E-Commerce <span>Sales Intelligence</span></div>
<div class="hero-description">
Explore revenue trends, discover high-performing products,
understand customer behaviour and investigate unusual
transaction patterns.
</div>
<div class="hero-filters">
<div class="hero-filter-chip">
<span class="hero-filter-label">PERIOD</span>
{start_date} — {end_date}
</div>
<div class="hero-filter-chip">
<span class="hero-filter-label">COUNTRY</span>
{selected_country}
</div>
</div>
<div class="hero-decoration"></div>
</div>
""",
    unsafe_allow_html=True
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

# Design-only styling for the five KPI cards
st.markdown("""
<style>
/* Shared KPI card appearance */
.st-key-kpi-primary-0 [data-testid="stMetric"],
.st-key-kpi-primary-1 [data-testid="stMetric"],
.st-key-kpi-primary-2 [data-testid="stMetric"],
.st-key-kpi-secondary-0 [data-testid="stMetric"],
.st-key-kpi-secondary-1 [data-testid="stMetric"] {
    min-height: 132px;
    padding: 22px 21px !important;
    border: 1px solid var(--kpi-border) !important;
    border-top: 5px solid var(--kpi-accent) !important;
    border-radius: 17px !important;
    background: linear-gradient(
        140deg,
        #FFFFFF 38%,
        var(--kpi-tint) 100%
    ) !important;
    box-shadow: 0 5px 18px rgba(29, 48, 85, 0.07);
    transition: transform 180ms ease, box-shadow 180ms ease;
}

/* Card hover */
.st-key-kpi-primary-0 [data-testid="stMetric"]:hover,
.st-key-kpi-primary-1 [data-testid="stMetric"]:hover,
.st-key-kpi-primary-2 [data-testid="stMetric"]:hover,
.st-key-kpi-secondary-0 [data-testid="stMetric"]:hover,
.st-key-kpi-secondary-1 [data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 27px rgba(29, 48, 85, 0.12);
}

/* KPI labels */
.st-key-kpi-primary-0 [data-testid="stMetricLabel"],
.st-key-kpi-primary-1 [data-testid="stMetricLabel"],
.st-key-kpi-primary-2 [data-testid="stMetricLabel"],
.st-key-kpi-secondary-0 [data-testid="stMetricLabel"],
.st-key-kpi-secondary-1 [data-testid="stMetricLabel"] {
    color: #65738A !important;
    font-size: 0.88rem !important;
    font-weight: 650 !important;
}

/* KPI values */
.st-key-kpi-primary-0 [data-testid="stMetricValue"],
.st-key-kpi-primary-1 [data-testid="stMetricValue"],
.st-key-kpi-primary-2 [data-testid="stMetricValue"],
.st-key-kpi-secondary-0 [data-testid="stMetricValue"],
.st-key-kpi-secondary-1 [data-testid="stMetricValue"] {
    color: #192844 !important;
    font-size: 1.85rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.7px;
}

/* Individual card colours */
.st-key-kpi-primary-0 {
    --kpi-accent: #4169E1;
    --kpi-tint: #EFF3FF;
    --kpi-border: #DCE5FF;
}

.st-key-kpi-primary-1 {
    --kpi-accent: #8056D8;
    --kpi-tint: #F4EFFF;
    --kpi-border: #E8DEFF;
}

.st-key-kpi-primary-2 {
    --kpi-accent: #0D9B83;
    --kpi-tint: #EAF9F5;
    --kpi-border: #D3F0E8;
}

.st-key-kpi-secondary-0 {
    --kpi-accent: #E99A3B;
    --kpi-tint: #FFF5E9;
    --kpi-border: #F8E5CD;
}

.st-key-kpi-secondary-1 {
    --kpi-accent: #E36B78;
    --kpi-tint: #FFF0F2;
    --kpi-border: #F8DDE1;
}

/* Smaller screens */
@media (max-width: 600px) {
    .st-key-kpi-primary-0 [data-testid="stMetric"],
    .st-key-kpi-primary-1 [data-testid="stMetric"],
    .st-key-kpi-primary-2 [data-testid="stMetric"],
    .st-key-kpi-secondary-0 [data-testid="stMetric"],
    .st-key-kpi-secondary-1 [data-testid="stMetric"] {
        min-height: 110px;
        padding: 15px !important;
    }

    .st-key-kpi-primary-0 [data-testid="stMetricValue"],
    .st-key-kpi-primary-1 [data-testid="stMetricValue"],
    .st-key-kpi-primary-2 [data-testid="stMetricValue"],
    .st-key-kpi-secondary-0 [data-testid="stMetricValue"],
    .st-key-kpi-secondary-1 [data-testid="stMetricValue"] {
        font-size: 1.4rem !important;
    }
}
</style>
""", unsafe_allow_html=True)


# Original KPI data — unchanged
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

for index, (column, item) in enumerate(
    zip(first_row, kpi_data[:3])
):
    with column:
        with st.container(key=f"kpi-primary-{index}"):
            st.metric(
                label=item[0],
                value=item[1],
                help=item[2],
                border=True
            )


# Second row: two centred KPI cards
second_row = st.columns([0.5, 1, 1, 0.5], gap="medium")

for index, (column, item) in enumerate(
    zip(
        [second_row[1], second_row[2]],
        kpi_data[3:]
    )
):
    with column:
        with st.container(key=f"kpi-secondary-{index}"):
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

    # Visual styling only
    monthly_chart.update_traces(
        line=dict(
            color="#4169E1",
            width=3.5
        ),
        marker=dict(
            size=9,
            color="#4169E1",
            line=dict(
                color="#FFFFFF",
                width=2.5
            ),
            symbol="circle"
        ),
        fill="tozeroy",
        fillcolor="rgba(65, 105, 225, 0.10)",
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Revenue: £%{y:,.2f}<br>"
            "Monthly Growth: %{customdata[0]:.2f}%"
            "<extra></extra>"
        )
    )

    monthly_chart.update_layout(
        template="plotly_white",
        height=440,
        hovermode="x unified",
        showlegend=False,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=dict(
            l=25,
            r=25,
            t=35,
            b=50
        ),
        font=dict(
            family="Inter, Segoe UI, sans-serif",
            size=12,
            color="#53627B"
        ),
        hoverlabel=dict(
            bgcolor="#14213D",
            bordercolor="#4169E1",
            font=dict(
                family="Inter, Segoe UI, sans-serif",
                size=12,
                color="#FFFFFF"
            )
        ),
        xaxis=dict(
            title="",
            showgrid=False,
            tickangle=-30,
            tickfont=dict(
                size=11,
                color="#687790"
            ),
            linecolor="#E5EAF2",
            linewidth=1,
            ticks="outside",
            tickcolor="#CBD5E1"
        ),
        yaxis=dict(
            title="Revenue (£)",
            title_font=dict(
                size=12,
                color="#53627B"
            ),
            tickprefix="£",
            tickformat=",.0f",
            showgrid=True,
            gridcolor="#EDF1F7",
            gridwidth=1,
            zeroline=False,
            tickfont=dict(
                size=11,
                color="#687790"
            )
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
                "Increase": "#0DAB87",
                "Decrease": "#E56B79"
            },
            labels={
                "Month": "Month",
                "revenue_change_pct": "Revenue Growth (%)",
                "growth_direction": "Performance"
            }
        )

        # Visual styling only
        growth_chart.update_traces(
            marker_line_color="#FFFFFF",
            marker_line_width=1.3,
            opacity=0.94,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Revenue Growth: %{y:.2f}%"
                "<extra></extra>"
            )
        )

        growth_chart.add_hline(
            y=0,
            line_dash="dash",
            line_color="#8492A8",
            line_width=1.5
        )

        growth_chart.update_layout(
            template="plotly_white",
            height=400,
            showlegend=False,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            margin=dict(
                l=25,
                r=25,
                t=35,
                b=50
            ),
            font=dict(
                family="Inter, Segoe UI, sans-serif",
                size=12,
                color="#53627B"
            ),
            hoverlabel=dict(
                bgcolor="#14213D",
                bordercolor="#7656D6",
                font=dict(
                    family="Inter, Segoe UI, sans-serif",
                    size=12,
                    color="#FFFFFF"
                )
            ),
            xaxis=dict(
                title="",
                showgrid=False,
                tickangle=-30,
                tickfont=dict(
                    size=11,
                    color="#687790"
                ),
                linecolor="#E5EAF2",
                linewidth=1,
                ticks="outside",
                tickcolor="#CBD5E1"
            ),
            yaxis=dict(
                title="Revenue Growth (%)",
                title_font=dict(
                    size=12,
                    color="#53627B"
                ),
                ticksuffix="%",
                showgrid=True,
                gridcolor="#EDF1F7",
                gridwidth=1,
                zeroline=False,
                tickfont=dict(
                    size=11,
                    color="#687790"
                )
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
            color="total_revenue",
            color_continuous_scale=[
                "#DCE6FF",
                "#6389ED",
                "#4169E1",
                "#7656D6"
            ],
            labels={
                "total_revenue": "Revenue (£)",
                "Description": "Product"
            }
        )

        # Product bar appearance
        product_chart.update_traces(
            marker_line_color="#FFFFFF",
            marker_line_width=1.5,
            opacity=0.96,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "<span style='color:#AFC3FF'>Revenue</span><br>"
                "£%{x:,.2f}"
                "<extra></extra>"
            )
        )

        product_chart.update_layout(
            template="plotly_white",
            height=455,
            showlegend=False,
            coloraxis_showscale=False,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            bargap=0.32,
            margin=dict(
                l=12,
                r=25,
                t=25,
                b=45
            ),
            font=dict(
                family="Inter, Segoe UI, sans-serif",
                size=11,
                color="#53627B"
            ),
            hoverlabel=dict(
                bgcolor="#17294D",
                bordercolor="#6389ED",
                font=dict(
                    family="Inter, Segoe UI, sans-serif",
                    size=12,
                    color="#FFFFFF"
                )
            ),
            xaxis=dict(
                title="Revenue (£)",
                tickprefix="£",
                tickformat=",.0f",
                showgrid=True,
                gridcolor="#EDF1F7",
                gridwidth=1,
                zeroline=False,
                linecolor="#E3E9F4",
                tickfont=dict(
                    size=10,
                    color="#687790"
                ),
                title_font=dict(
                    size=12,
                    color="#53627B"
                )
            ),
            yaxis=dict(
                title="",
                showgrid=False,
                automargin=True,
                tickfont=dict(
                    size=10,
                    color="#34425B"
                )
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
            color="total_revenue",
            color_continuous_scale=[
                "#D7F5EB",
                "#71CDB3",
                "#0DAB87",
                "#087A70"
            ],
            labels={
                "total_revenue": "Revenue (£)",
                "Country": "Country"
            }
        )

        # Country bar appearance
        country_chart.update_traces(
            marker_line_color="#FFFFFF",
            marker_line_width=1.5,
            opacity=0.96,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "<span style='color:#9AE6CE'>Revenue</span><br>"
                "£%{x:,.2f}"
                "<extra></extra>"
            )
        )

        country_chart.update_layout(
            template="plotly_white",
            height=455,
            showlegend=False,
            coloraxis_showscale=False,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            bargap=0.32,
            margin=dict(
                l=12,
                r=25,
                t=25,
                b=45
            ),
            font=dict(
                family="Inter, Segoe UI, sans-serif",
                size=11,
                color="#53627B"
            ),
            hoverlabel=dict(
                bgcolor="#123D38",
                bordercolor="#0DAB87",
                font=dict(
                    family="Inter, Segoe UI, sans-serif",
                    size=12,
                    color="#FFFFFF"
                )
            ),
            xaxis=dict(
                title="Revenue (£)",
                tickprefix="£",
                tickformat=",.0f",
                showgrid=True,
                gridcolor="#EDF1F7",
                gridwidth=1,
                zeroline=False,
                linecolor="#E3E9F4",
                tickfont=dict(
                    size=10,
                    color="#687790"
                ),
                title_font=dict(
                    size=12,
                    color="#53627B"
                )
            ),
            yaxis=dict(
                title="",
                showgrid=False,
                automargin=True,
                tickfont=dict(
                    size=10,
                    color="#34425B"
                )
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

st.markdown("""<style>
.insight-card {
    min-height: 180px;
    height: 100%;
    padding: 23px 21px;
    border: 1px solid var(--insight-border);
    border-top: 5px solid var(--insight-accent);
    border-radius: 17px;
    background: linear-gradient(
        145deg,
        #FFFFFF 35%,
        var(--insight-tint) 100%
    );
    box-shadow: 0 5px 18px rgba(29, 48, 85, 0.065);
    transition: transform 180ms ease, box-shadow 180ms ease;
}

.insight-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 27px rgba(29, 48, 85, 0.12);
}

.insight-blue {
    --insight-accent: #4169E1;
    --insight-tint: #EFF3FF;
    --insight-border: #DCE5FF;
}

.insight-violet {
    --insight-accent: #8056D8;
    --insight-tint: #F4EFFF;
    --insight-border: #E8DEFF;
}

.insight-teal {
    --insight-accent: #0D9B83;
    --insight-tint: #EAF9F5;
    --insight-border: #D3F0E8;
}

.insight-kicker {
    color: var(--insight-accent);
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    margin-bottom: 13px;
}

.insight-heading {
    color: #53627B;
    font-size: 13px;
    font-weight: 650;
    margin-bottom: 12px;
}

.insight-value {
    color: #192844;
    font-size: clamp(22px, 2vw, 29px);
    font-weight: 800;
    letter-spacing: -0.8px;
    line-height: 1.3;
    overflow-wrap: anywhere;
}

.insight-detail {
    color: #687790;
    font-size: 12px;
    line-height: 1.65;
    margin-top: 11px;
}

.insight-detail strong {
    color: #34425B;
    font-weight: 750;
}

.insight-message {
    color: #53627B;
    font-size: 13px;
    line-height: 1.8;
    margin-top: 9px;
}

@media (max-width: 600px) {
    .insight-card {
        min-height: 150px;
        padding: 17px;
    }
}
</style>""", unsafe_allow_html=True)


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

        col1, col2, col3 = st.columns(3, gap="medium")

        with col1:
            st.markdown(
                f"""<div class="insight-card insight-blue">
<div class="insight-kicker">REVENUE LEADER</div>
<div class="insight-heading">Highest Revenue Month</div>
<div class="insight-value">{highest_revenue_month['Month']}</div>
<div class="insight-detail">
Generated <strong>£{highest_revenue_month['monthly_revenue']:,.2f}</strong> in revenue.
</div>
</div>""",
                unsafe_allow_html=True
            )

        with col2:
            st.markdown(
                f"""<div class="insight-card insight-violet">
<div class="insight-kicker">MONTHLY AVERAGE</div>
<div class="insight-heading">Average Revenue</div>
<div class="insight-value">£{average_monthly_revenue:,.2f}</div>
<div class="insight-detail">
Average revenue across months with available data.
</div>
</div>""",
                unsafe_allow_html=True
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

                st.markdown(
                    f"""<div class="insight-card insight-teal">
<div class="insight-kicker">GROWTH PERFORMANCE</div>
<div class="insight-heading">Revenue Growth Insight</div>
<div class="insight-message">{growth_message}</div>
</div>""",
                    unsafe_allow_html=True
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

# ------------------------------------------------------------
# RFM VISUAL DESIGN
# ------------------------------------------------------------

st.markdown("""
<style>

/* Customer segment metric cards */

.st-key-rfm-champions [data-testid="stMetric"],
.st-key-rfm-at-risk [data-testid="stMetric"],
.st-key-rfm-loyalists [data-testid="stMetric"] {
    min-height: 125px;
    padding: 21px !important;
    border: 1px solid var(--rfm-border) !important;
    border-top: 5px solid var(--rfm-accent) !important;
    border-radius: 16px !important;
    background: linear-gradient(
        140deg,
        #FFFFFF 35%,
        var(--rfm-tint) 100%
    ) !important;
    box-shadow: 0 5px 18px rgba(29, 48, 85, 0.065);
    transition: transform 180ms ease, box-shadow 180ms ease;
}

.st-key-rfm-champions [data-testid="stMetric"]:hover,
.st-key-rfm-at-risk [data-testid="stMetric"]:hover,
.st-key-rfm-loyalists [data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 27px rgba(29, 48, 85, 0.12);
}

.st-key-rfm-champions {
    --rfm-accent: #7656D6;
    --rfm-tint: #F4EFFF;
    --rfm-border: #E8DEFF;
}

.st-key-rfm-at-risk {
    --rfm-accent: #E36B78;
    --rfm-tint: #FFF0F2;
    --rfm-border: #F8DDE1;
}

.st-key-rfm-loyalists {
    --rfm-accent: #0D9B83;
    --rfm-tint: #EAF9F5;
    --rfm-border: #D3F0E8;
}

.st-key-rfm-champions [data-testid="stMetricLabel"],
.st-key-rfm-at-risk [data-testid="stMetricLabel"],
.st-key-rfm-loyalists [data-testid="stMetricLabel"] {
    color: #687790 !important;
    font-size: 0.88rem !important;
    font-weight: 650 !important;
}

.st-key-rfm-champions [data-testid="stMetricValue"],
.st-key-rfm-at-risk [data-testid="stMetricValue"],
.st-key-rfm-loyalists [data-testid="stMetricValue"] {
    color: #192844 !important;
    font-size: 1.8rem !important;
    font-weight: 800 !important;
}

/* Customer table container */

.st-key-rfm-customer-table [data-testid="stDataFrame"] {
    border: 1px solid #E1E7F2;
    border-radius: 15px;
    box-shadow: 0 5px 18px rgba(29, 48, 85, 0.055);
    overflow: hidden;
}

/* RFM section filter */

.st-key-rfm-customer-filter [data-baseweb="select"] {
    border-radius: 10px;
}

/* RFM recommendation expander */

[data-testid="stExpander"] {
    border: 1px solid #E1E7F2;
    border-radius: 13px;
    background: #FFFFFF;
}

[data-testid="stExpander"] summary {
    font-weight: 650;
}

</style>
""", unsafe_allow_html=True)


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

    metric1, metric2, metric3 = st.columns(
        3,
        gap="medium"
    )

    with metric1:
        with st.container(key="rfm-champions"):
            st.metric(
                "Champions",
                f"{champions_count:,}",
                help="Customers with strong recency, frequency and monetary scores.",
                border=True
            )

    with metric2:
        with st.container(key="rfm-at-risk"):
            st.metric(
                "At-Risk Customers",
                f"{at_risk_count:,}",
                help="Previously active customers who have not purchased recently.",
                border=True
            )

    with metric3:
        with st.container(key="rfm-loyalists"):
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

    # Consistent colours for customer segments
    segment_colors = {
        "Champions": "#7656D6",
        "Loyal Customers": "#4169E1",
        "Potential Loyalists": "#0D9B83",
        "At Risk": "#E36B78",
        "Lost Customers": "#E99A3B",
        "Need Attention": "#8291A8"
    }

    col1, col2 = st.columns(
        2,
        gap="large"
    )

    with col1:

        segment_chart = px.pie(
            segment_data,
            names="Customer Segment",
            values="Customers",
            hole=0.62,
            color="Customer Segment",
            color_discrete_map=segment_colors
        )

        segment_chart.update_traces(
            textposition="inside",
            textinfo="percent",
            textfont=dict(
                size=12,
                color="#FFFFFF",
                family="Inter, Segoe UI, sans-serif"
            ),
            marker=dict(
                line=dict(
                    color="#FFFFFF",
                    width=3
                )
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
            title=dict(
                text="Customer Segment Distribution",
                font=dict(
                    size=17,
                    color="#192844"
                ),
                x=0.03,
                xanchor="left"
            ),
            height=425,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            margin=dict(
                l=15,
                r=15,
                t=65,
                b=35
            ),
            font=dict(
                family="Inter, Segoe UI, sans-serif",
                size=11,
                color="#53627B"
            ),
            hoverlabel=dict(
                bgcolor="#14213D",
                bordercolor="#7656D6",
                font=dict(
                    color="#FFFFFF",
                    size=12
                )
            ),
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.07,
                xanchor="center",
                x=0.5,
                font=dict(
                    size=10,
                    color="#53627B"
                )
            ),
            annotations=[
                dict(
                    text=(
                        f"<b>{total_identified_customers:,}</b>"
                        "<br><span style='font-size:11px;"
                        "color:#687790'>CUSTOMERS</span>"
                    ),
                    x=0.5,
                    y=0.5,
                    showarrow=False,
                    font=dict(
                        size=20,
                        color="#192844",
                        family="Inter, Segoe UI, sans-serif"
                    )
                )
            ]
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
            color_discrete_map=segment_colors
        )

        segment_bar.update_traces(
            texttemplate="%{text:,}",
            textposition="outside",
            cliponaxis=False,
            marker_line_width=0,
            opacity=0.95,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Customers: %{x:,}"
                "<extra></extra>"
            )
        )

        segment_bar.update_layout(
            template="plotly_white",
            title=dict(
                text="Customers by Segment",
                font=dict(
                    size=17,
                    color="#192844"
                ),
                x=0.03,
                xanchor="left"
            ),
            height=425,
            showlegend=False,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            bargap=0.32,
            margin=dict(
                l=15,
                r=45,
                t=65,
                b=35
            ),
            font=dict(
                family="Inter, Segoe UI, sans-serif",
                size=11,
                color="#53627B"
            ),
            hoverlabel=dict(
                bgcolor="#14213D",
                bordercolor="#4169E1",
                font=dict(
                    color="#FFFFFF",
                    size=12
                )
            ),
            xaxis=dict(
                title="Number of Customers",
                showgrid=True,
                gridcolor="#EDF1F7",
                zeroline=False,
                tickfont=dict(
                    size=10,
                    color="#687790"
                ),
                title_font=dict(
                    size=12,
                    color="#53627B"
                )
            ),
            yaxis=dict(
                title="",
                showgrid=False,
                automargin=True,
                tickfont=dict(
                    size=10,
                    color="#34425B"
                )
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

    with st.container(key="rfm-customer-filter"):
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

    with st.container(key="rfm-customer-table"):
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

# ------------------------------------------------------------
# CUSTOMER AND PRODUCT VISUAL DESIGN
# ------------------------------------------------------------

st.markdown("""
<style>

/* ==========================================
   TOP CUSTOMER TABLE
========================================== */

.st-key-top-customers-section h3 {
    color: #192844 !important;
    font-weight: 750 !important;
    letter-spacing: -0.45px;
}

.st-key-top-customers-table {
    background: linear-gradient(
        145deg,
        #FFFFFF 35%,
        #F3F5FF 100%
    );
    border: 1px solid #E2E7F3;
    border-radius: 17px;
    padding: 13px;
    box-shadow: 0 6px 20px rgba(29, 48, 85, 0.06);
}

.st-key-top-customers-table [data-testid="stDataFrame"] {
    border: 1px solid #E6EBF4;
    border-radius: 12px;
    overflow: hidden;
}

/* ==========================================
   PRODUCT INTELLIGENCE SECTION
========================================== */

.st-key-product-intelligence-section h2 {
    color: #192844 !important;
    font-weight: 800 !important;
    letter-spacing: -0.6px;
}

.st-key-product-intelligence-section h3 {
    color: #293B60 !important;
    font-weight: 750 !important;
}

/* Product KPI cards */

.st-key-product-kpi-0 [data-testid="stMetric"],
.st-key-product-kpi-1 [data-testid="stMetric"],
.st-key-product-kpi-2 [data-testid="stMetric"] {
    min-height: 120px;
    padding: 21px !important;
    border: 1px solid var(--product-border) !important;
    border-top: 5px solid var(--product-accent) !important;
    border-radius: 16px !important;
    background: linear-gradient(
        140deg,
        #FFFFFF 35%,
        var(--product-tint) 100%
    ) !important;
    box-shadow: 0 5px 18px rgba(29, 48, 85, 0.065);
    transition: transform 180ms ease, box-shadow 180ms ease;
}

.st-key-product-kpi-0 [data-testid="stMetric"]:hover,
.st-key-product-kpi-1 [data-testid="stMetric"]:hover,
.st-key-product-kpi-2 [data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 27px rgba(29, 48, 85, 0.12);
}

.st-key-product-kpi-0 {
    --product-accent: #4169E1;
    --product-tint: #EFF3FF;
    --product-border: #DCE5FF;
}

.st-key-product-kpi-1 {
    --product-accent: #7656D6;
    --product-tint: #F4EFFF;
    --product-border: #E8DEFF;
}

.st-key-product-kpi-2 {
    --product-accent: #0D9B83;
    --product-tint: #EAF9F5;
    --product-border: #D3F0E8;
}

.st-key-product-kpi-0 [data-testid="stMetricLabel"],
.st-key-product-kpi-1 [data-testid="stMetricLabel"],
.st-key-product-kpi-2 [data-testid="stMetricLabel"] {
    color: #687790 !important;
    font-size: 0.87rem !important;
    font-weight: 650 !important;
}

.st-key-product-kpi-0 [data-testid="stMetricValue"],
.st-key-product-kpi-1 [data-testid="stMetricValue"],
.st-key-product-kpi-2 [data-testid="stMetricValue"] {
    color: #192844 !important;
    font-size: 1.75rem !important;
    font-weight: 800 !important;
}

/* Product highlight cards */

.st-key-product-highlight-0 [data-testid="stMetric"],
.st-key-product-highlight-1 [data-testid="stMetric"] {
    min-height: 110px;
    padding: 19px !important;
    border: 1px solid var(--highlight-border) !important;
    border-left: 5px solid var(--highlight-accent) !important;
    border-radius: 14px !important;
    background: linear-gradient(
        135deg,
        #FFFFFF 35%,
        var(--highlight-tint) 100%
    ) !important;
    box-shadow: 0 4px 15px rgba(29, 48, 85, 0.055);
}

.st-key-product-highlight-0 {
    --highlight-accent: #4169E1;
    --highlight-tint: #EFF3FF;
    --highlight-border: #DCE5FF;
}

.st-key-product-highlight-1 {
    --highlight-accent: #0D9B83;
    --highlight-tint: #EAF9F5;
    --highlight-border: #D3F0E8;
}

/* Product chart containers */

.st-key-product-intelligence-section [data-testid="stPlotlyChart"] {
    border: 1px solid #E3E9F4;
    border-radius: 16px;
    box-shadow: 0 5px 18px rgba(29, 48, 85, 0.055);
    background: #FFFFFF;
    padding: 10px;
}

/* Product performance table */

.st-key-product-performance-table {
    background: linear-gradient(
        145deg,
        #FFFFFF 35%,
        #F5F6FF 100%
    );
    border: 1px solid #E2E7F3;
    border-radius: 17px;
    padding: 13px;
    box-shadow: 0 6px 20px rgba(29, 48, 85, 0.06);
}

.st-key-product-performance-table [data-testid="stDataFrame"] {
    border: 1px solid #E6EBF4;
    border-radius: 12px;
    overflow: hidden;
}

/* Responsive product metrics */

@media (max-width: 600px) {
    .st-key-product-kpi-0 [data-testid="stMetric"],
    .st-key-product-kpi-1 [data-testid="stMetric"],
    .st-key-product-kpi-2 [data-testid="stMetric"] {
        min-height: 105px;
        padding: 14px !important;
    }

    .st-key-product-kpi-0 [data-testid="stMetricValue"],
    .st-key-product-kpi-1 [data-testid="stMetricValue"],
    .st-key-product-kpi-2 [data-testid="stMetricValue"] {
        font-size: 1.35rem !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------
# TOP CUSTOMERS BY REVENUE
# ------------------------------------------------------------

st.divider()

with st.container(key="top-customers-section"):

    st.subheader("Top 10 Customers by Revenue")

    if not customer_data.empty:

        with st.container(key="top-customers-table"):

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

with st.container(key="product-intelligence-section"):

    st.header("Product Intelligence")

    st.caption(
        "Explore product revenue, sales volume and order performance."
    )

    if not product_performance.empty:

        # ----------------------------------------------------
        # KEY PRODUCT METRICS
        # ----------------------------------------------------

        top_revenue_product = product_performance.loc[
            product_performance["total_revenue"].idxmax()
        ]

        top_quantity_product = product_performance.loc[
            product_performance["total_quantity_sold"].idxmax()
        ]

        col1, col2, col3 = st.columns(
            3,
            gap="medium"
        )

        with col1:

            with st.container(key="product-kpi-0"):

                st.metric(
                    "Products Analysed",
                    f"{len(product_performance):,}",
                    help="Number of distinct products in the selected data.",
                    border=True
                )

        with col2:

            with st.container(key="product-kpi-1"):

                st.metric(
                    "Total Product Revenue",
                    f"£{product_performance['total_revenue'].sum():,.2f}",
                    help="Combined recorded revenue across the analysed products. This is not profit.",
                    border=True
                )

        with col3:

            with st.container(key="product-kpi-2"):

                st.metric(
                    "Total Units Sold",
                    f"{product_performance['total_quantity_sold'].sum():,.0f}",
                    help="Combined quantity sold across the analysed products.",
                    border=True
                )

        # ----------------------------------------------------
        # PRODUCT PERFORMANCE HIGHLIGHTS
        # ----------------------------------------------------

        st.markdown("### Product Performance Highlights")

        highlight1, highlight2 = st.columns(
            2,
            gap="medium"
        )

        with highlight1:

            with st.container(key="product-highlight-0"):

                st.metric(
                    "Highest Revenue Product",
                    f"£{top_revenue_product['total_revenue']:,.2f}",
                    help=f"Product: {top_revenue_product['Description']}"
                )

        with highlight2:

            with st.container(key="product-highlight-1"):

                st.metric(
                    "Highest Quantity Product",
                    f"{top_quantity_product['total_quantity_sold']:,.0f} units",
                    help=f"Product: {top_quantity_product['Description']}"
                )

        # ----------------------------------------------------
        # PRODUCT PERFORMANCE CHARTS
        # ----------------------------------------------------

        revenue_tab, quantity_tab = st.tabs(
            [
                "Top Products by Revenue",
                "Top Products by Quantity"
            ]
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
                color="total_revenue",
                color_continuous_scale=[
                    "#DCE6FF",
                    "#6389ED",
                    "#4169E1",
                    "#7656D6"
                ],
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
                marker_line_color="#FFFFFF",
                marker_line_width=1.5,
                opacity=0.96,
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
                coloraxis_showscale=False,
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                bargap=0.32,
                margin=dict(
                    l=10,
                    r=25,
                    t=25,
                    b=40
                ),
                font=dict(
                    family="Inter, Segoe UI, sans-serif",
                    size=11,
                    color="#53627B"
                ),
                hoverlabel=dict(
                    bgcolor="#17294D",
                    bordercolor="#6389ED",
                    font=dict(
                        family="Inter, Segoe UI, sans-serif",
                        size=12,
                        color="#FFFFFF"
                    )
                ),
                xaxis=dict(
                    title="Revenue (£)",
                    tickprefix="£",
                    tickformat=",.0f",
                    showgrid=True,
                    gridcolor="#EDF1F7",
                    zeroline=False,
                    tickfont=dict(
                        size=10,
                        color="#687790"
                    ),
                    title_font=dict(
                        size=12,
                        color="#53627B"
                    )
                ),
                yaxis=dict(
                    title="",
                    showgrid=False,
                    automargin=True,
                    tickfont=dict(
                        size=10,
                        color="#34425B"
                    )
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
                color="total_quantity_sold",
                color_continuous_scale=[
                    "#D7F5EB",
                    "#71CDB3",
                    "#0DAB87",
                    "#087A70"
                ],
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
                marker_line_color="#FFFFFF",
                marker_line_width=1.5,
                opacity=0.96,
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
                coloraxis_showscale=False,
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                bargap=0.32,
                margin=dict(
                    l=10,
                    r=25,
                    t=25,
                    b=40
                ),
                font=dict(
                    family="Inter, Segoe UI, sans-serif",
                    size=11,
                    color="#53627B"
                ),
                hoverlabel=dict(
                    bgcolor="#123D38",
                    bordercolor="#0DAB87",
                    font=dict(
                        family="Inter, Segoe UI, sans-serif",
                        size=12,
                        color="#FFFFFF"
                    )
                ),
                xaxis=dict(
                    title="Quantity Sold",
                    tickformat=",.0f",
                    showgrid=True,
                    gridcolor="#EDF1F7",
                    zeroline=False,
                    tickfont=dict(
                        size=10,
                        color="#687790"
                    ),
                    title_font=dict(
                        size=12,
                        color="#53627B"
                    )
                ),
                yaxis=dict(
                    title="",
                    showgrid=False,
                    automargin=True,
                    tickfont=dict(
                        size=10,
                        color="#34425B"
                    )
                )
            )

            st.plotly_chart(
                fig_quantity,
                width="stretch",
                config={"displayModeBar": False}
            )

        # ----------------------------------------------------
        # COMPLETE PRODUCT PERFORMANCE TABLE
        # ----------------------------------------------------

        st.markdown("### Product Performance Details")

        with st.container(key="product-performance-table"):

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

# ------------------------------------------------------------
# ANOMALY SECTION VISUAL DESIGN
# ------------------------------------------------------------

st.markdown("""
<style>

/* ==========================================
   ANOMALY SUMMARY CARDS
========================================== */

.st-key-anomaly-kpi-0 [data-testid="stMetric"],
.st-key-anomaly-kpi-1 [data-testid="stMetric"],
.st-key-anomaly-kpi-2 [data-testid="stMetric"],
.st-key-anomaly-kpi-3 [data-testid="stMetric"] {
    min-height: 116px;
    padding: 19px !important;
    border: 1px solid var(--anomaly-border) !important;
    border-top: 5px solid var(--anomaly-accent) !important;
    border-radius: 15px !important;
    background: linear-gradient(
        140deg,
        #FFFFFF 35%,
        var(--anomaly-tint) 100%
    ) !important;
    box-shadow: 0 5px 18px rgba(29, 48, 85, 0.065);
    transition: transform 180ms ease, box-shadow 180ms ease;
}

.st-key-anomaly-kpi-0 [data-testid="stMetric"]:hover,
.st-key-anomaly-kpi-1 [data-testid="stMetric"]:hover,
.st-key-anomaly-kpi-2 [data-testid="stMetric"]:hover,
.st-key-anomaly-kpi-3 [data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 25px rgba(29, 48, 85, 0.12);
}

.st-key-anomaly-kpi-0 {
    --anomaly-accent: #4169E1;
    --anomaly-tint: #EFF3FF;
    --anomaly-border: #DCE5FF;
}

.st-key-anomaly-kpi-1 {
    --anomaly-accent: #E36B78;
    --anomaly-tint: #FFF0F2;
    --anomaly-border: #F8DDE1;
}

.st-key-anomaly-kpi-2 {
    --anomaly-accent: #E99A3B;
    --anomaly-tint: #FFF5E9;
    --anomaly-border: #F8E5CD;
}

.st-key-anomaly-kpi-3 {
    --anomaly-accent: #7656D6;
    --anomaly-tint: #F4EFFF;
    --anomaly-border: #E8DEFF;
}

.st-key-anomaly-kpi-0 [data-testid="stMetricLabel"],
.st-key-anomaly-kpi-1 [data-testid="stMetricLabel"],
.st-key-anomaly-kpi-2 [data-testid="stMetricLabel"],
.st-key-anomaly-kpi-3 [data-testid="stMetricLabel"] {
    color: #687790 !important;
    font-size: 0.84rem !important;
    font-weight: 650 !important;
}

.st-key-anomaly-kpi-0 [data-testid="stMetricValue"],
.st-key-anomaly-kpi-1 [data-testid="stMetricValue"],
.st-key-anomaly-kpi-2 [data-testid="stMetricValue"],
.st-key-anomaly-kpi-3 [data-testid="stMetricValue"] {
    color: #192844 !important;
    font-size: 1.7rem !important;
    font-weight: 800 !important;
}

/* ==========================================
   ANOMALY CHART SURFACES
========================================== */

.st-key-anomaly-scatter-chart,
.st-key-anomaly-severity-chart {
    background: linear-gradient(
        145deg,
        #FFFFFF 40%,
        #F5F7FF 100%
    );
    border: 1px solid #E2E7F3;
    border-radius: 17px;
    padding: 10px;
    box-shadow: 0 5px 18px rgba(29, 48, 85, 0.055);
}

/* ==========================================
   ANOMALY TABLE SURFACES
========================================== */

.st-key-anomaly-small-table,
.st-key-anomaly-threshold-table,
.st-key-anomaly-flagged-table {
    background: linear-gradient(
        145deg,
        #FFFFFF 40%,
        #F5F7FF 100%
    );
    border: 1px solid #E2E7F3;
    border-radius: 16px;
    padding: 12px;
    box-shadow: 0 5px 18px rgba(29, 48, 85, 0.055);
}

.st-key-anomaly-small-table [data-testid="stDataFrame"],
.st-key-anomaly-threshold-table [data-testid="stDataFrame"],
.st-key-anomaly-flagged-table [data-testid="stDataFrame"] {
    border: 1px solid #E6EBF4;
    border-radius: 11px;
    overflow: hidden;
}

/* ==========================================
   ANOMALY FILTER
========================================== */

.st-key-anomaly-severity-filter [data-baseweb="select"] {
    border-radius: 10px;
}

/* ==========================================
   METHODOLOGY NOTE
========================================== */

.st-key-anomaly-methodology {
    background: #F0F3FC;
    border-left: 4px solid #7656D6;
    border-radius: 9px;
    padding: 10px 15px;
}

.st-key-anomaly-methodology p {
    color: #53627B !important;
    font-size: 12px;
    line-height: 1.7;
    margin: 0;
}

</style>
""", unsafe_allow_html=True)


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

    col1, col2, col3, col4 = st.columns(
        4,
        gap="medium"
    )

    with col1:
        with st.container(key="anomaly-kpi-0"):
            st.metric(
                "Transactions Analysed",
                f"{len(anomaly_data):,}",
                border=True
            )

    with col2:
        with st.container(key="anomaly-kpi-1"):
            st.metric(
                "Flagged Transactions",
                f"{len(flagged_data):,}",
                border=True,
                help="Transactions exceeding at least one IQR threshold."
            )

    with col3:
        with st.container(key="anomaly-kpi-2"):
            st.metric(
                "Single Pattern",
                f"{single_count:,}",
                border=True,
                help="Transactions exceeding one statistical threshold."
            )

    with col4:
        with st.container(key="anomaly-kpi-3"):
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

        with st.container(key="anomaly-small-table"):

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
                "Normal Transaction": "#4169E1",
                "Flagged Transaction": "#E36B78"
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
            opacity=0.78
        )

        scatter_chart.update_traces(
            marker=dict(
                size=8,
                line=dict(
                    color="#FFFFFF",
                    width=0.8
                )
            ),
            hovertemplate=(
                "<b>Invoice:</b> %{customdata[0]}<br>"
                "<b>Quantity:</b> %{x:,.0f}<br>"
                "<b>Revenue:</b> £%{y:,.2f}"
                "<extra></extra>"
            )
        )

        scatter_chart.update_layout(
            template="plotly_white",
            height=490,
            title=dict(
                text="Transaction Revenue vs Quantity",
                font=dict(
                    size=17,
                    color="#192844"
                ),
                x=0.03,
                xanchor="left"
            ),
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            margin=dict(
                l=25,
                r=25,
                t=65,
                b=45
            ),
            font=dict(
                family="Inter, Segoe UI, sans-serif",
                size=12,
                color="#53627B"
            ),
            hoverlabel=dict(
                bgcolor="#14213D",
                bordercolor="#6389ED",
                font=dict(
                    family="Inter, Segoe UI, sans-serif",
                    size=12,
                    color="#FFFFFF"
                )
            ),
            xaxis=dict(
                title="Transaction Quantity",
                showgrid=True,
                gridcolor="#EDF1F7",
                zeroline=False,
                title_font=dict(
                    size=12,
                    color="#53627B"
                ),
                tickfont=dict(
                    size=11,
                    color="#687790"
                )
            ),
            yaxis=dict(
                title="Transaction Revenue (£)",
                tickprefix="£",
                showgrid=True,
                gridcolor="#EDF1F7",
                zeroline=False,
                title_font=dict(
                    size=12,
                    color="#53627B"
                ),
                tickfont=dict(
                    size=11,
                    color="#687790"
                )
            ),
            legend_title=dict(
                text="Classification"
            ),
            legend=dict(
                bgcolor="rgba(255,255,255,0.75)",
                bordercolor="#E3E9F4",
                borderwidth=1,
                font=dict(
                    size=11,
                    color="#53627B"
                )
            )
        )

        if scale_option == "Logarithmic":
            scatter_chart.update_xaxes(type="log")
            scatter_chart.update_yaxes(type="log")

        with st.container(key="anomaly-scatter-chart"):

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
            hole=0.62,
            color="Severity",
            color_discrete_map={
                "Normal": "#4169E1",
                "Single Pattern": "#E99A3B",
                "Multiple Patterns": "#E36B78"
            }
        )

        fig_severity.update_traces(
            textposition="inside",
            textinfo="percent",
            textfont=dict(
                size=12,
                color="#FFFFFF",
                family="Inter, Segoe UI, sans-serif"
            ),
            marker=dict(
                line=dict(
                    color="#FFFFFF",
                    width=3
                )
            ),
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Transactions: %{value:,}<br>"
                "Share: %{percent}"
                "<extra></extra>"
            )
        )

        fig_severity.update_layout(
            template="plotly_white",
            title=dict(
                text="Distribution of Transaction Patterns",
                font=dict(
                    size=17,
                    color="#192844"
                ),
                x=0.03,
                xanchor="left"
            ),
            height=400,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            margin=dict(
                l=20,
                r=20,
                t=65,
                b=45
            ),
            font=dict(
                family="Inter, Segoe UI, sans-serif",
                size=11,
                color="#53627B"
            ),
            hoverlabel=dict(
                bgcolor="#14213D",
                bordercolor="#7656D6",
                font=dict(
                    color="#FFFFFF",
                    size=12
                )
            ),
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.08,
                xanchor="center",
                x=0.5,
                font=dict(
                    size=11,
                    color="#53627B"
                )
            )
        )

        with st.container(key="anomaly-severity-chart"):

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

        with st.container(key="anomaly-threshold-table"):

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

            with st.container(key="anomaly-severity-filter"):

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

            with st.container(key="anomaly-flagged-table"):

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


with st.container(key="anomaly-methodology"):

    st.caption(
        "Methodology: Transactions are flagged when revenue, quantity, "
        "or product-line count exceeds its IQR upper bound. "
        "Statistical outliers are not necessarily errors or fraudulent transactions. "
        "IQR analysis requires at least five transactions."
    )


# ============================================================
# 14. FOOTER
# ============================================================

st.markdown("""
<style>
.dashboard-footer {
    position: relative;
    overflow: hidden;
    margin-top: 35px;
    padding: 23px 26px;
    border: 1px solid #E0E7F3;
    border-radius: 15px;
    background: linear-gradient(
        110deg,
        #FFFFFF 0%,
        #F2F5FF 65%,
        #F5F0FF 100%
    );
    box-shadow: 0 5px 18px rgba(29, 48, 85, 0.045);
}

.dashboard-footer::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 4px;
    background: linear-gradient(
        90deg,
        #4169E1,
        #7656D6,
        #0D9B83
    );
}

.footer-label {
    color: #4169E1;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.5px;
    margin-bottom: 10px;
}

.footer-content {
    color: #53627B;
    font-size: 12px;
    line-height: 1.8;
}

.footer-source {
    color: #192844;
    font-weight: 700;
}

.footer-disclaimer {
    color: #687790;
    margin-top: 5px;
}

@media (max-width: 600px) {
    .dashboard-footer {
        padding: 19px;
    }
}
</style>
<div class="dashboard-footer">
<div class="footer-label">DATA SOURCE &amp; METHODOLOGY</div>
<div class="footer-content">
<div class="footer-source">Dataset: UCI Online Retail II</div>
<div class="footer-disclaimer">
Revenue represents filtered positive-sales transactions,
not net revenue or profit.
</div>
</div>
</div>
""", unsafe_allow_html=True)
