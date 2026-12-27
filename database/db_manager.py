
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, inspect, text


# Find the main project folder
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Create the database folder if it doesn't exist
DATABASE_DIR = PROJECT_ROOT / "database"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

# Define the SQLite database file
DATABASE_PATH = DATABASE_DIR / "ecommerce.db"

# Create the database connection
engine = create_engine(f"sqlite:///{DATABASE_PATH}")


def save_data_to_database(
    sales_data: pd.DataFrame,
    product_data: pd.DataFrame
):
    """
    Validate and save processed sales and product data
    into separate SQLite tables.
    """

    # Prevent accidental replacement with empty datasets
    if sales_data.empty:
        raise ValueError("Sales data is empty. Database was not updated.")

    if product_data.empty:
        raise ValueError("Product data is empty. Database was not updated.")

    # Make copies so original DataFrames remain unchanged
    sales_to_save = sales_data.copy()
    products_to_save = product_data.copy()

    # Convert nullable Customer ID values into SQL-compatible values
    for df in [sales_to_save, products_to_save]:
        if "Customer ID" not in df.columns:
            raise ValueError("Required column 'Customer ID' is missing.")

        df["Customer ID"] = (
            df["Customer ID"]
            .astype(object)
            .where(df["Customer ID"].notna(), None)
        )

    # Save both tables within one transaction
    with engine.begin() as connection:
        sales_to_save.to_sql(
            "sales",
            con=connection,
            if_exists="replace",
            index=False,
            chunksize=10000
        )

        products_to_save.to_sql(
            "products",
            con=connection,
            if_exists="replace",
            index=False,
            chunksize=10000
        )

    print("Sales and product data saved successfully!")


def verify_database():
    """
    Verify that both database tables exist
    and contain records.
    """

    required_tables = ["sales", "products"]

    inspector = inspect(engine)
    tables = inspector.get_table_names()

    print("Tables found:", tables)

    verification_results = {}

    with engine.connect() as connection:
        for table in required_tables:

            if table not in tables:
                verification_results[table] = False
                print(f"{table} table is missing!")
                continue

            result = connection.execute(
                text(f"SELECT COUNT(*) FROM {table}")
            )

            count = result.scalar_one()
            verification_results[table] = count > 0

            print(f"{table} records: {count}")

    if not all(verification_results.values()):
        raise RuntimeError("Database verification failed.")

    print("Database verification successful!")

    return verification_results
