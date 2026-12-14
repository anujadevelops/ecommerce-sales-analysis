
from pathlib import Path
from sqlalchemy import create_engine
import pandas as pd

from sqlalchemy import inspect, text

from sqlalchemy import text


# Find the main project folder
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Create the database folder if it doesn't exist
DATABASE_DIR = PROJECT_ROOT / "database"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

# Define the SQLite database file
DATABASE_PATH = DATABASE_DIR / "ecommerce.db"

# Create the database connection
engine = create_engine(
    f"sqlite:///{DATABASE_PATH}"
)

def save_data_to_database(
    sales_data: pd.DataFrame,
    product_data: pd.DataFrame
):
    """
    Save processed sales and product data
    into separate SQLite tables.
    """

    # Make copies so the original DataFrames remain unchanged
    sales_to_save = sales_data.copy()
    products_to_save = product_data.copy()

    # Convert nullable Customer ID values into SQL-compatible values
    for df in [sales_to_save, products_to_save]:
        df["Customer ID"] = (
            df["Customer ID"]
            .astype(object)
            .where(df["Customer ID"].notna(), None)
        )

    # Save sales transactions
    sales_to_save.to_sql(
        "sales",
        con=engine,
        if_exists="replace",
        index=False,
        chunksize=10000
    )

    # Save product transactions
    products_to_save.to_sql(
        "products",
        con=engine,
        if_exists="replace",
        index=False,
        chunksize=10000
    )

    print("Sales and product data saved successfully!")

def verify_database():
    """
    Check whether both tables exist and
    report the number of records in each.
    """

    # Get the names of all database tables
    inspector = inspect(engine)
    tables = inspector.get_table_names()

    print("Tables found:", tables)

    # Count records in each table
    with engine.connect() as connection:
        for table in ["sales", "products"]:
            if table in tables:
                result = connection.execute(
                    text(f"SELECT COUNT(*) FROM {table}")
                )
                count = result.scalar_one()

                print(f"{table} records: {count}")
            else:
                print(f"{table} table is missing!")

def get_overview_metrics():
    """
    Retrieve the main business metrics
    from the sales table.
    """

    query = text("""
        SELECT
            ROUND(SUM(Revenue), 2) AS total_revenue,
            COUNT(DISTINCT Invoice) AS total_orders,
            COUNT(DISTINCT "Customer ID") AS total_customers,
            SUM(Quantity) AS total_items_sold
        FROM sales
    """)

    result = pd.read_sql_query(query, engine)

    return result.iloc[0].to_dict()
