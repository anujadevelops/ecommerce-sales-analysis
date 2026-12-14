
from database.queries import (
    get_overview_metrics,
    get_transaction_data,
    get_product_performance,
    get_rfm_data,
    detect_transaction_anomalies
)


def test_overview_metrics():
    metrics = get_overview_metrics()

    assert metrics["total_revenue"] > 0
    assert metrics["total_orders"] > 0
    assert metrics["total_customers"] > 0
    assert metrics["total_items_sold"] > 0
    assert metrics["average_order_value"] > 0


def test_transaction_data():
    transactions = get_transaction_data()

    required_columns = [
        "Invoice",
        "invoice_date",
        "Country",
        "customer_id",
        "total_quantity",
        "total_revenue",
        "product_lines"
    ]

    assert not transactions.empty
    assert all(
        column in transactions.columns
        for column in required_columns
    )

    assert (transactions["total_quantity"] > 0).all()
    assert (transactions["total_revenue"] > 0).all()


def test_product_performance():
    products = get_product_performance()

    assert not products.empty
    assert "StockCode" in products.columns
    assert "total_revenue" in products.columns
    assert "total_quantity_sold" in products.columns

    assert (products["total_revenue"] > 0).all()


def test_rfm_data():
    rfm = get_rfm_data()

    assert not rfm.empty
    assert "recency" in rfm.columns
    assert "frequency" in rfm.columns
    assert "monetary" in rfm.columns
    assert "segment" in rfm.columns

    assert (rfm["recency"] >= 0).all()
    assert (rfm["frequency"] > 0).all()
    assert (rfm["monetary"] > 0).all()


def test_anomaly_detection():
    transactions, thresholds = detect_transaction_anomalies()

    assert not transactions.empty
    assert "is_anomaly" in transactions.columns
    assert "anomaly_severity" in transactions.columns
    assert "anomaly_reason" in transactions.columns

    assert set(transactions["anomaly_severity"].unique()).issubset({
        "Normal",
        "Single Pattern",
        "Multiple Patterns"
    })

    assert transactions["is_anomaly"].equals(
        transactions["anomaly_count"] > 0
    )

    assert all(
        metric in thresholds
        for metric in [
            "total_revenue",
            "total_quantity",
            "product_lines"
        ]
    )
