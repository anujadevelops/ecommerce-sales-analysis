
from pathlib import Path
import pandas as pd


# Find the main project folder
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Location of the original Excel dataset
RAW_FILE = PROJECT_ROOT / "data" / "raw" / "online_retail_II.xlsx"


def load_raw_data(file_path: Path = RAW_FILE) -> pd.DataFrame:
    """
    Load both years of Online Retail II data
    and combine them into one DataFrame.
    """

    # Load the first Excel sheet
    df_year1 = pd.read_excel(
        file_path,
        sheet_name="Year 2009-2010"
    )

    # Load the second Excel sheet
    df_year2 = pd.read_excel(
        file_path,
        sheet_name="Year 2010-2011"
    )

    # Combine both datasets
    df_full = pd.concat(
        [df_year1, df_year2],
        ignore_index=True
    )

    return df_full


def clean_sales_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the raw retail dataset and prepare
    positive sales transactions for analysis.
    """

    # Remove exact duplicate rows
    df = df.drop_duplicates().copy()

    # Identify valid sales records
    is_not_cancellation = ~df["Invoice"].astype("string").str.startswith(
        "C", na=False
    )
    has_positive_quantity = df["Quantity"] > 0
    has_positive_price = df["Price"] > 0
    has_description = df["Description"].notna()

    # Keep only records satisfying all conditions
    df_sales = df[
        is_not_cancellation
        & has_positive_quantity
        & has_positive_price
        & has_description
    ].copy()

    # Calculate sales revenue
    df_sales["Revenue"] = df_sales["Quantity"] * df_sales["Price"]

    # Convert Customer ID to a nullable integer type
    df_sales["Customer ID"] = df_sales["Customer ID"].astype("Int64")

    # Extract year and month in YYYY-MM format
    df_sales["Month"] = (
        pd.to_datetime(df_sales["InvoiceDate"])
        .dt.to_period("M")
        .astype(str)
    )

    return df_sales


def prepare_product_data(df_sales: pd.DataFrame) -> pd.DataFrame:
    """
    Exclude known non-product stock codes
    for product-level analysis.
    """

    non_product_codes = ["M", "m", "DOT", "POST"]

    df_products = df_sales[
        ~df_sales["StockCode"].isin(non_product_codes)
    ].copy()

    return df_products


def process_data():
    """
    Run the complete data-processing pipeline.
    Returns the cleaned sales and product datasets.
    """

    print("Loading raw data...", flush=True)
    raw_data = load_raw_data()

    print("Cleaning sales data...", flush=True)
    sales_data = clean_sales_data(raw_data)

    print("Preparing product data...", flush=True)
    product_data = prepare_product_data(sales_data)

    print("Data processing completed!", flush=True)

    return sales_data, product_data

