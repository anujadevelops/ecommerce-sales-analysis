
import pandas as pd
from sqlalchemy import text

from database.db_manager import engine


def get_filter_params(start_date=None, end_date=None, country=None):
    """Prepare parameters shared by dashboard queries."""

    return {
        "start_date": start_date,
        "end_date": end_date,
        "country": country
    }



def get_overview_metrics(start_date=None, end_date=None, country=None):
    """Retrieve business metrics using the selected filters."""

    query = text("""
        SELECT
            ROUND(SUM(Revenue), 2) AS total_revenue,
            COUNT(DISTINCT Invoice) AS total_orders,
            COUNT(DISTINCT "Customer ID") AS total_customers,
            SUM(Quantity) AS total_items_sold,
            ROUND(
                SUM(Revenue) * 1.0 /
                NULLIF(COUNT(DISTINCT Invoice), 0),
                2
            ) AS average_order_value
        FROM sales
        WHERE
            (:start_date IS NULL OR DATE(InvoiceDate) >= :start_date)
            AND (:end_date IS NULL OR DATE(InvoiceDate) <= :end_date)
            AND (:country IS NULL OR Country = :country)
    """)

    return pd.read_sql_query(
        query,
        engine,
        params=get_filter_params(start_date, end_date, country)
    ).iloc[0].to_dict()


def get_monthly_revenue(start_date=None, end_date=None, country=None):
    """Retrieve monthly revenue using the selected filters."""

    query = text("""
        SELECT
            Month,
            ROUND(SUM(Revenue), 2) AS monthly_revenue
        FROM sales
        WHERE
            (:start_date IS NULL OR DATE(InvoiceDate) >= :start_date)
            AND (:end_date IS NULL OR DATE(InvoiceDate) <= :end_date)
            AND (:country IS NULL OR Country = :country)
        GROUP BY Month
        ORDER BY Month
    """)

    return pd.read_sql_query(
        query,
        engine,
        params=get_filter_params(start_date, end_date, country)
    )


def get_top_products_by_revenue(
    limit=10, start_date=None, end_date=None, country=None
):
    """Retrieve top products using the selected filters."""

    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
        raise ValueError("limit must be a positive integer.")
    
    query = text("""
        SELECT
            StockCode,
            Description,
            ROUND(SUM(Revenue), 2) AS total_revenue
        FROM products
        WHERE
            (:start_date IS NULL OR DATE(InvoiceDate) >= :start_date)
            AND (:end_date IS NULL OR DATE(InvoiceDate) <= :end_date)
            AND (:country IS NULL OR Country = :country)
        GROUP BY StockCode, Description
        ORDER BY total_revenue DESC
        LIMIT :limit
    """)

    params = get_filter_params(start_date, end_date, country)
    params["limit"] = limit

    return pd.read_sql_query(query, engine, params=params)


def get_product_performance(start_date=None, end_date=None, country=None):
    """Retrieve product revenue and quantity performance."""

    query = text("""
        SELECT
            StockCode,
            Description,
            SUM(Quantity) AS total_quantity_sold,
            ROUND(SUM(Revenue), 2) AS total_revenue,
            COUNT(DISTINCT Invoice) AS total_orders
        FROM products
        WHERE
            (:start_date IS NULL OR DATE(InvoiceDate) >= :start_date)
            AND (:end_date IS NULL OR DATE(InvoiceDate) <= :end_date)
            AND (:country IS NULL OR Country = :country)
        GROUP BY StockCode, Description
        ORDER BY total_revenue DESC
    """)

    return pd.read_sql_query(
        query,
        engine,
        params=get_filter_params(start_date, end_date, country)
    )


def get_country_revenue(start_date=None, end_date=None, country=None):
    """Retrieve country revenue using the selected filters."""

    query = text("""
        SELECT
            Country,
            ROUND(SUM(Revenue), 2) AS total_revenue
        FROM sales
        WHERE
            (:start_date IS NULL OR DATE(InvoiceDate) >= :start_date)
            AND (:end_date IS NULL OR DATE(InvoiceDate) <= :end_date)
            AND (:country IS NULL OR Country = :country)
        GROUP BY Country
        ORDER BY total_revenue DESC
    """)

    return pd.read_sql_query(
        query,
        engine,
        params=get_filter_params(start_date, end_date, country)
    )


def get_top_customers_by_revenue(
    limit=10, start_date=None, end_date=None, country=None
):
    """Retrieve top identified customers using the selected filters."""

    query = text("""
        SELECT
            "Customer ID",
            ROUND(SUM(Revenue), 2) AS total_revenue
        FROM sales
        WHERE
            "Customer ID" IS NOT NULL
            AND (:start_date IS NULL OR DATE(InvoiceDate) >= :start_date)
            AND (:end_date IS NULL OR DATE(InvoiceDate) <= :end_date)
            AND (:country IS NULL OR Country = :country)
        GROUP BY "Customer ID"
        ORDER BY total_revenue DESC
        LIMIT :limit
    """)

    params = get_filter_params(start_date, end_date, country)
    params["limit"] = limit

    return pd.read_sql_query(query, engine, params=params)


def get_rfm_data(start_date=None, end_date=None, country=None):
    """Calculate Recency, Frequency and Monetary value for each customer."""

    query = text("""
        SELECT
            "Customer ID" AS customer_id,
            MAX(DATE(InvoiceDate)) AS last_purchase_date,
            COUNT(DISTINCT Invoice) AS frequency,
            ROUND(SUM(Revenue), 2) AS monetary
        FROM sales
        WHERE
            "Customer ID" IS NOT NULL
            AND (:start_date IS NULL OR DATE(InvoiceDate) >= :start_date)
            AND (:end_date IS NULL OR DATE(InvoiceDate) <= :end_date)
            AND (:country IS NULL OR Country = :country)
        GROUP BY "Customer ID"
    """)

    rfm_data = pd.read_sql_query(
        query,
        engine,
        params=get_filter_params(start_date, end_date, country)
    )

    if rfm_data.empty:
        return rfm_data

    # Use the day after the latest transaction as the snapshot date
    snapshot_date = (
        pd.to_datetime(rfm_data["last_purchase_date"]).max()
        + pd.Timedelta(days=1)
    )

    # Calculate how recently each customer purchased
    rfm_data["recency"] = (
        snapshot_date
        - pd.to_datetime(rfm_data["last_purchase_date"])
    ).dt.days

    rfm_data["frequency"] = rfm_data["frequency"].astype(int)

    
    # Assign RFM scores from 1 to 5.
    # Lower recency is better, so its scoring is reversed.

    number_of_customers = len(rfm_data)
    number_of_groups = min(number_of_customers, 5)

    score_labels = list(range(1, number_of_groups + 1))

    rfm_data["R_score"] = pd.qcut(
        rfm_data["recency"].rank(method="first"),
        q=number_of_groups,
        labels=score_labels[::-1]
    ).astype(int)

    rfm_data["F_score"] = pd.qcut(
        rfm_data["frequency"].rank(method="first"),
        q=number_of_groups,
        labels=score_labels
    ).astype(int)

    rfm_data["M_score"] = pd.qcut(
        rfm_data["monetary"].rank(method="first"),
        q=number_of_groups,
        labels=score_labels
    ).astype(int)

# Keep the scoring scale consistent from 1 to 5.
    if number_of_groups < 5:
        rfm_data["R_score"] = (
            rfm_data["R_score"] * 5 / number_of_groups
        ).round().astype(int)

        rfm_data["F_score"] = (
            rfm_data["F_score"] * 5 / number_of_groups
        ).round().astype(int)

        rfm_data["M_score"] = (
            rfm_data["M_score"] * 5 / number_of_groups
        ).round().astype(int)
 
    # Combine individual scores
    rfm_data["RFM_score"] = (
        rfm_data["R_score"].astype(str)
        + rfm_data["F_score"].astype(str)
        + rfm_data["M_score"].astype(str)
    )

    # Assign customer segments
    def assign_segment(row):

        if row["R_score"] >= 4 and row["F_score"] >= 4 and row["M_score"] >= 4:
            return "Champions"

        elif row["R_score"] >= 3 and row["F_score"] >= 3:
            return "Loyal Customers"

        elif row["R_score"] >= 4 and row["F_score"] <= 2:
            return "Potential Loyalists"

        elif row["R_score"] <= 2 and row["F_score"] >= 3:
            return "At Risk"

        elif row["R_score"] <= 2 and row["F_score"] <= 2:
            return "Lost Customers"

        else:
            return "Need Attention"

    rfm_data["segment"] = rfm_data.apply(
        assign_segment, axis=1
    )

    return rfm_data


def get_filter_options():
    """Retrieve available countries and transaction dates."""

    query = text("""
        SELECT
            MIN(DATE(InvoiceDate)) AS min_date,
            MAX(DATE(InvoiceDate)) AS max_date
        FROM sales
    """)

    date_result = pd.read_sql_query(query, engine)

    country_query = text("""
        SELECT DISTINCT Country
        FROM sales
        WHERE Country IS NOT NULL
        ORDER BY Country
    """)

    country_result = pd.read_sql_query(country_query, engine)

    min_date = date_result.loc[0, "min_date"]
    max_date = date_result.loc[0, "max_date"]

    return {
        "min_date": (
            pd.to_datetime(min_date).date()
            if pd.notna(min_date) else None
        ),
        "max_date": (
            pd.to_datetime(max_date).date()
            if pd.notna(max_date) else None
        ),
        "countries": country_result["Country"].tolist()
    }


def get_transaction_data(start_date=None, end_date=None, country=None):
    """Retrieve invoice-level data for transaction anomaly analysis."""

    query = text("""
        SELECT
            Invoice,
            DATE(InvoiceDate) AS invoice_date,
            Country,
            "Customer ID" AS customer_id,
            SUM(Quantity) AS total_quantity,
            ROUND(SUM(Revenue), 2) AS total_revenue,
            COUNT(*) AS product_lines
        FROM sales
        WHERE
            (:start_date IS NULL OR DATE(InvoiceDate) >= :start_date)
            AND (:end_date IS NULL OR DATE(InvoiceDate) <= :end_date)
            AND (:country IS NULL OR Country = :country)
        GROUP BY Invoice, DATE(InvoiceDate), Country, "Customer ID"
        ORDER BY total_revenue DESC
    """)

    return pd.read_sql_query(
        query,
        engine,
        params=get_filter_params(start_date, end_date, country)
    )


def detect_transaction_anomalies(
    start_date=None,
    end_date=None,
    country=None
):
    """Flag unusually large transactions using the IQR method."""

    transactions = get_transaction_data(
        start_date=start_date,
        end_date=end_date,
        country=country
    )
    if transactions.empty:
        return transactions, {}

# Avoid unreliable IQR analysis on very small datasets
    if len(transactions) < 5:
        transactions["anomaly_count"] = 0
        transactions["is_anomaly"] = False
        transactions["anomaly_severity"] = "Insufficient Data"
        transactions["anomaly_reason"] = ""

        for column in [
            "total_revenue",
            "total_quantity",
            "product_lines"
        ]:
             transactions[f"{column}_anomaly"] = False
        return transactions, {}

    if transactions.empty:
        return transactions, {}

    columns_to_check = [
        "total_revenue",
        "total_quantity",
        "product_lines"
    ]

    thresholds = {}

    for column in columns_to_check:
        q1 = transactions[column].quantile(0.25)
        q3 = transactions[column].quantile(0.75)
        iqr = q3 - q1

        upper_bound = q3 + (1.5 * iqr)

        thresholds[column] = {
            "q1": q1,
            "q3": q3,
            "upper_bound": upper_bound
        }

        transactions[f"{column}_anomaly"] = (
            transactions[column] > upper_bound
        )

    transactions["anomaly_count"] = transactions[
        [f"{column}_anomaly" for column in columns_to_check]
    ].sum(axis=1)

    transactions["is_anomaly"] = (
        transactions["anomaly_count"] > 0
    )
    transactions["anomaly_severity"] = transactions[
        "anomaly_count"
    ].map(
        lambda count: (
            "Multiple Patterns" if count >= 2
            else "Single Pattern" if count == 1
            else "Normal"
        )
    )

    transactions["anomaly_reason"] = transactions.apply(
        lambda row: ", ".join(
            label
            for column, label in [
                ("total_revenue", "Unusually high revenue"),
                ("total_quantity", "Unusually high quantity"),
                ("product_lines", "Unusually many product lines")
            ]
            if row[f"{column}_anomaly"]
        ),
        axis=1
    )

    return transactions, thresholds
