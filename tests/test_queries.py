
from database.queries import (
    get_overview_metrics,
    get_transaction_data,
    get_product_performance,
    get_rfm_data,
    detect_transaction_anomalies,
    get_filter_options

)

from unittest.mock import patch
import pandas as pd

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


def test_rfm_data_with_fewer_than_five_customers():
    sample_data = pd.DataFrame({
        "customer_id": [101, 102, 103],
        "last_purchase_date": [
            "2011-12-01",
            "2011-12-05",
            "2011-12-09"
        ],
        "frequency": [1, 3, 5],
        "monetary": [100.0, 300.0, 500.0]
    })

    with patch(
        "database.queries.pd.read_sql_query",
        return_value=sample_data
    ):
        result = get_rfm_data()

    assert len(result) == 3

    for column in ["R_score", "F_score", "M_score"]:
        assert result[column].between(1, 5).all()

    assert result["RFM_score"].notna().all()
    assert result["segment"].notna().all()


def test_get_filter_options_with_empty_database():
    empty_dates = pd.DataFrame({
        "min_date": [None],
        "max_date": [None]
    })

    empty_countries = pd.DataFrame({
        "Country": []
    })

    with patch(
        "database.queries.pd.read_sql_query",
        side_effect=[empty_dates, empty_countries]
    ):
        options = get_filter_options()

    assert options["min_date"] is None
    assert options["max_date"] is None
    assert options["countries"] == []


def test_anomaly_detection_with_fewer_than_five_transactions():
    sample_transactions = pd.DataFrame({
        "Invoice": ["A001", "A002", "A003"],
        "invoice_date": ["2011-12-01", "2011-12-02", "2011-12-03"],
        "Country": ["United Kingdom"] * 3,
        "customer_id": [101, 102, 103],
        "total_quantity": [2, 5, 3],
        "total_revenue": [20.0, 50.0, 30.0],
        "product_lines": [1, 2, 1]
    })

    with patch(
        "database.queries.get_transaction_data",
        return_value=sample_transactions
    ):
        transactions, thresholds = detect_transaction_anomalies()

    assert len(transactions) == 3
    assert thresholds == {}

    assert not transactions["is_anomaly"].any()

    assert (
        transactions["anomaly_severity"] == "Insufficient Data"
    ).all()

    assert (transactions["anomaly_count"] == 0).all()
    assert transactions["anomaly_reason"].eq("").all()
